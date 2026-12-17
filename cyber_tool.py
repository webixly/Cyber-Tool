#!/usr/bin/env python3
"""
Webixly Cyber Tool — safe, educational network utilities.

Every active check (port scan, banner grab) runs only against hosts in an
allowlist and only after explicit consent, so the tool stays usable in
classrooms, CTFs and labs without being usable against systems you don't own.

There are deliberately NO flooding, DDoS or spam features here. Those are
illegal against systems you don't control and have no educational value that
a packet-capture lab can't teach more safely.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import logging
import socket
import ssl
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

try:
    import requests
except ImportError:  # requests is optional; only the HTTP info command needs it
    requests = None

# ---- optional pretty output -------------------------------------------------
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel

    console = Console()

    def info(msg: str) -> None:
        console.print(f"[cyan][*][/cyan] {msg}")

    def ok(msg: str) -> None:
        console.print(f"[green][+][/green] {msg}")

    def warn(msg: str) -> None:
        console.print(f"[yellow][!][/yellow] {msg}")

    def err(msg: str) -> None:
        console.print(f"[red][x][/red] {msg}")
except ImportError:  # fall back to plain print if rich isn't installed
    console = None

    def info(msg: str) -> None:
        print(f"[*] {msg}")

    def ok(msg: str) -> None:
        print(f"[+] {msg}")

    def warn(msg: str) -> None:
        print(f"[!] {msg}")

    def err(msg: str) -> None:
        print(f"[x] {msg}")


# ---- configuration & safety -------------------------------------------------
DEFAULT_CONFIG = {
    "allowlist": ["127.0.0.1", "localhost", "::1"],
    "logging": {"enabled": True, "dir": "logs"},
    "scan": {"timeout": 0.5, "max_threads": 100},
}


def load_config(path: Path) -> dict:
    """Load config.json if present, otherwise return safe defaults."""
    if path.exists():
        try:
            data = json.loads(path.read_text())
            # merge shallowly over defaults so missing keys still work
            cfg = {**DEFAULT_CONFIG, **data}
            return cfg
        except (json.JSONDecodeError, OSError) as e:
            warn(f"Could not read {path} ({e}); using defaults.")
    return dict(DEFAULT_CONFIG)


def setup_logging(cfg: dict) -> None:
    log_cfg = cfg.get("logging", {})
    if not log_cfg.get("enabled", True):
        return
    logdir = Path(log_cfg.get("dir", "logs"))
    logdir.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=str(logdir / "run.log"),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )


def resolve(target: str) -> str | None:
    """Resolve a hostname to an IP. Returns None on failure."""
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        return None


def is_allowed(target: str, allowlist: list[str]) -> bool:
    """
    A target is allowed if it (or its resolved IP) is listed verbatim, or if
    it falls inside an allowlisted CIDR range (e.g. "192.168.1.0/24").
    """
    if target in allowlist:
        return True

    resolved = resolve(target)
    candidates = {target}
    if resolved:
        candidates.add(resolved)

    for entry in allowlist:
        if entry in candidates:
            return True
        # support CIDR ranges in the allowlist
        try:
            net = ipaddress.ip_network(entry, strict=False)
        except ValueError:
            continue
        for cand in candidates:
            try:
                if ipaddress.ip_address(cand) in net:
                    return True
            except ValueError:
                pass
    return False


def require_consent(target: str, assume_yes: bool) -> bool:
    """Block active checks until the user confirms they own/are permitted."""
    if assume_yes:
        return True
    warn(
        f"You are about to run active checks against {target}. "
        "Only continue for a host you own or have written permission to test."
    )
    answer = input("Type 'I HAVE PERMISSION' to continue: ").strip()
    return answer == "I HAVE PERMISSION"


# ---- passive lookups (safe, no consent needed) ------------------------------
def cmd_lookup(args, cfg) -> None:
    """Resolve a domain to its IP(s) and show reverse DNS. Purely passive."""
    target = args.target
    info(f"Resolving {target} ...")
    try:
        # getaddrinfo returns every A/AAAA record, not just the first
        results = socket.getaddrinfo(target, None)
    except socket.gaierror as e:
        err(f"Could not resolve {target}: {e}")
        return

    ips = sorted({r[4][0] for r in results})
    for ip in ips:
        try:
            host, *_ = socket.gethostbyaddr(ip)
            ok(f"{ip}  (PTR: {host})")
        except socket.herror:
            ok(f"{ip}")
    logging.info(f"lookup {target} -> {ips}")


def cmd_http_info(args, cfg) -> None:
    """Fetch public HTTP response headers for a URL. Passive, single request."""
    if requests is None:
        err("The 'requests' package is required for http-info (pip install requests).")
        return
    url = args.url
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    info(f"Requesting headers from {url} ...")
    try:
        resp = requests.get(url, timeout=10, allow_redirects=True)
    except requests.RequestException as e:
        err(f"Request failed: {e}")
        return

    ok(f"Status: {resp.status_code}  Final URL: {resp.url}")
    interesting = ["Server", "X-Powered-By", "Content-Type", "Location"]
    for key in interesting:
        if key in resp.headers:
            print(f"    {key}: {resp.headers[key]}")
    logging.info(f"http-info {url} -> {resp.status_code}")


# ---- active checks (allowlist + consent required) ---------------------------
def _scan_one(target: str, port: int, timeout: float) -> tuple[int, bool, str]:
    """Try a single TCP connect. Returns (port, open?, banner)."""
    banner = ""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        if s.connect_ex((target, port)) != 0:
            return port, False, ""
        # port is open — try a light banner grab
        try:
            s.settimeout(1.0)
            data = s.recv(128)
            banner = data.decode("latin-1", "replace").strip()
        except (socket.timeout, OSError):
            pass
    return port, True, banner


def parse_ports(spec: str) -> list[int]:
    """Parse '22,80,443' or '1-1024' or a mix into a sorted list of ports."""
    ports: set[int] = set()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            lo, hi = chunk.split("-", 1)
            ports.update(range(int(lo), int(hi) + 1))
        else:
            ports.add(int(chunk))
    return sorted(p for p in ports if 0 < p <= 65535)


def cmd_portscan(args, cfg) -> None:
    target = args.target
    allowlist = cfg.get("allowlist", [])
    if not is_allowed(target, allowlist):
        err(f"{target} is not in the allowlist. Add it to config.json first.")
        logging.warning(f"portscan blocked (not allowlisted): {target}")
        return
    if not require_consent(target, args.yes):
        err("Consent not given. Aborting.")
        return

    try:
        ports = parse_ports(args.ports)
    except ValueError:
        err("Invalid port spec. Use e.g. 22,80,443 or 1-1024.")
        return
    if not ports:
        err("No valid ports to scan.")
        return

    resolved = resolve(target) or target
    scan_cfg = cfg.get("scan", {})
    timeout = float(scan_cfg.get("timeout", 0.5))
    max_threads = int(scan_cfg.get("max_threads", 100))
    workers = min(max_threads, len(ports))

    info(f"Scanning {target} ({resolved}) — {len(ports)} ports, {workers} threads")
    open_ports: list[tuple[int, str]] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_scan_one, resolved, p, timeout) for p in ports]
        for fut in as_completed(futures):
            port, is_open, banner = fut.result()
            if is_open:
                open_ports.append((port, banner))
                ok(f"Port {port} open" + (f"  — {banner}" if banner else ""))

    open_ports.sort()
    info(f"Done. {len(open_ports)} open port(s): {[p for p, _ in open_ports]}")
    logging.info(f"portscan {target} open={[p for p, _ in open_ports]}")


# ---- banner / cert info -----------------------------------------------------
def cmd_tls_info(args, cfg) -> None:
    """Show the TLS certificate of an allowlisted host:port. Active, so gated."""
    target = args.target
    port = args.port
    allowlist = cfg.get("allowlist", [])
    if not is_allowed(target, allowlist):
        err(f"{target} is not in the allowlist. Add it to config.json first.")
        return
    if not require_consent(target, args.yes):
        err("Consent not given. Aborting.")
        return

    ctx = ssl.create_default_context()
    info(f"Fetching TLS certificate from {target}:{port} ...")
    try:
        with socket.create_connection((target, port), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=target) as ssock:
                cert = ssock.getpeercert()
    except (socket.error, ssl.SSLError) as e:
        err(f"TLS connection failed: {e}")
        return

    subject = dict(x[0] for x in cert.get("subject", []))
    issuer = dict(x[0] for x in cert.get("issuer", []))
    ok(f"Subject CN: {subject.get('commonName', '?')}")
    ok(f"Issuer   : {issuer.get('commonName', '?')}")
    ok(f"Valid to : {cert.get('notAfter', '?')}")
    logging.info(f"tls-info {target}:{port}")


# ---- CLI --------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="cyber_tool.py",
        description="Safe, educational network utilities (allowlist-gated).",
    )
    p.add_argument("--config", default="config.json", help="Path to config file")
    p.add_argument("-y", "--yes", action="store_true",
                   help="Skip the consent prompt (only for your own lab hosts)")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("lookup", help="Resolve a domain to IP(s) + reverse DNS (passive)")
    s.add_argument("target")
    s.set_defaults(func=cmd_lookup)

    s = sub.add_parser("http-info", help="Show public HTTP response headers (passive)")
    s.add_argument("url")
    s.set_defaults(func=cmd_http_info)

    s = sub.add_parser("portscan", help="TCP connect scan of an allowlisted host")
    s.add_argument("target")
    s.add_argument("--ports", default="21,22,23,25,53,80,110,143,443,3306,8080",
                   help="e.g. 22,80,443 or 1-1024")
    s.set_defaults(func=cmd_portscan)

    s = sub.add_parser("tls-info", help="Show the TLS certificate of an allowlisted host")
    s.add_argument("target")
    s.add_argument("--port", type=int, default=443)
    s.set_defaults(func=cmd_tls_info)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(Path(args.config))
    setup_logging(cfg)
    logging.info(f"start {args.command} at {datetime.now(timezone.utc).isoformat()}")
    try:
        args.func(args, cfg)
    except KeyboardInterrupt:
        warn("Interrupted by user.")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
