<div align="center">

# 🛡️ Webixly Cyber Tool

**Safe, educational network utilities for labs, CTFs and classrooms.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](#)
[![Maintained](https://img.shields.io/badge/maintained-yes-brightgreen)](https://github.com/webixly/Cyber-Tool)
[![Stars](https://img.shields.io/github/stars/webixly/Cyber-Tool?style=social)](https://github.com/webixly/Cyber-Tool/stargazers)

</div>

---

> ### ⚠️ Legal & Ethical Notice
> This project is intended **strictly for education and controlled lab environments**.
> The active checks (`portscan`, `tls-info`) run **only** against hosts you add to
> your own allowlist, and only after you explicitly confirm you have permission.
> Do **NOT** use this tool against any system you do not own or lack written
> authorization to test. The author assumes **no responsibility for misuse**.

---

## 📌 Overview

**Webixly Cyber Tool** is a small, auditable set of **defensive** network
utilities written in Python. It's built for:

- 🎓 Classroom exercises and workshops on networking and reconnaissance concepts
- 🚩 CTF (Capture The Flag) practice in isolated labs
- 🧪 Learning how passive lookups and TCP scanning actually work, safely

Every potentially active operation is **gated behind an allowlist and a consent
prompt**, logged for auditing, and limited to safe, non-destructive behavior.

> **By design, this tool contains no flooding, DDoS, or spam capabilities.**
> Those are illegal against systems you don't control and teach nothing that a
> proper packet-capture lab can't teach more safely and more usefully.

---

## ✨ Features

| Command | Description | Safety level |
|:--|:--|:--|
| 🔎 `lookup <domain>` | Resolve a domain to all its IP(s) and show reverse DNS (PTR) | 🟢 Passive — always safe |
| 📡 `http-info <url>` | Fetch public HTTP response headers (Server, X-Powered-By, …) | 🟢 Passive — single request |
| 🔍 `portscan <host>` | Threaded TCP connect scan with a light banner grab | 🔴 Allowlist + consent required |
| 🔒 `tls-info <host>` | Inspect a host's TLS certificate (subject, issuer, expiry) | 🔴 Allowlist + consent required |

**Built-in safeguards**

- 📜 **Allowlist enforcement** — active checks refuse any target not explicitly permitted (supports single hosts, IPs, and CIDR ranges like `192.168.1.0/24`).
- ✅ **Consent gate** — active checks require typed confirmation unless `-y` is passed for your own lab hosts.
- 🗂️ **Audit logging** — every run is written to `logs/run.log`.
- ⚙️ **Configuration-driven** — timeouts, thread limits and the allowlist all live in `config.json`.
- 🧵 **Bounded concurrency** — uses a capped `ThreadPoolExecutor`, never unbounded threads.

---

## ⚙️ Installation

```bash
# 1. Clone the repository
git clone https://github.com/webixly/Cyber-Tool.git
cd Cyber-Tool

# 2. Create a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your config from the example
cp config.example.json config.json
```

---

## ▶️ Usage

### Passive commands (safe to run anywhere)

```bash
# Resolve a domain to its IP addresses + reverse DNS
python3 cyber_tool.py lookup example.com

# Inspect public HTTP response headers
python3 cyber_tool.py http-info https://example.com
```

### Active commands (target must be in your allowlist)

```bash
# TCP connect scan — prompts for consent first
python3 cyber_tool.py portscan 127.0.0.1 --ports 1-1024

# Inspect a TLS certificate
python3 cyber_tool.py tls-info 127.0.0.1 --port 443

# -y skips the consent prompt (use only for hosts you own)
python3 cyber_tool.py -y portscan 192.168.1.10 --ports 22,80,443
```

### Global options

| Option | Description |
|:--|:--|
| `--config PATH` | Use a config file other than `config.json` |
| `-y`, `--yes` | Skip the consent prompt (your own lab hosts only) |
| `-h`, `--help` | Show help for the tool or any sub-command |

---

## 🛠️ Configuration

All settings live in `config.json` (copied from `config.example.json`):

```json
{
  "allowlist": ["127.0.0.1", "localhost", "192.168.1.0/24"],
  "logging": { "enabled": true, "dir": "logs" },
  "scan": { "timeout": 0.5, "max_threads": 100 }
}
```

| Key | Meaning |
|:--|:--|
| `allowlist` | Hosts, IPs, or CIDR ranges that active checks are permitted against. A target resolving to an allowlisted IP is permitted too. |
| `logging.enabled` | Toggle audit logging on/off. |
| `logging.dir` | Directory for `run.log`. |
| `scan.timeout` | Per-port connection timeout in seconds. |
| `scan.max_threads` | Upper bound on concurrent scan threads. |

> Always review `config.json` before running. Active checks are blocked for any
> host that isn't explicitly listed.

---

## 🗺️ Roadmap

- [ ] `whois` lookup for domains and IPs (passive)
- [ ] DNS record enumeration (A / MX / TXT / NS)
- [ ] Subdomain discovery from public wordlists
- [ ] `pytest` test suite for the parsing and allowlist logic
- [ ] Export scan results to JSON / CSV

Contributions toward these are welcome.

---

## 🤝 Contributing

Contributions are welcome under these rules:

1. Keep every change **educational and non-destructive by default**.
2. New features must stay within the allowlist + consent model.
3. No offensive capabilities (flooding, spam, unauthorized exploitation) — they will not be merged.
4. Keep the code readable and documented.

---

## 🧾 License

Released under the **MIT License**. See [`LICENSE`](LICENSE) for details.

---

<div align="center">

**Maintained by [Webixly](https://github.com/webixly)**
Issues & feature requests → [GitHub Issues](https://github.com/webixly/Cyber-Tool/issues)

</div>
