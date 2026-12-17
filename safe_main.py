#!/usr/bin/env python3
import argparse, json, logging, sys
from pathlib import Path

CONFIG = Path("config.json")
LOGDIR = "logs"

def load_config():
    if CONFIG.exists():
        return json.load(CONFIG.open())
    return {"test_mode": False, "allowlist": ["127.0.0.1", "localhost"], "logging": {"enabled": True, "dir": LOGDIR}}

def is_allowed(target, allowlist):
    return target in allowlist

def setup_logging(logdir=LOGDIR):
    Path(logdir).mkdir(exist_ok=True)
    logging.basicConfig(filename=f"{logdir}/run.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def safe_action(target):
    # Placeholder for a safe lab action (e.g. DNS lookup, public API info).
    # See cyber_tool.py for the full set of allowlist-gated utilities.
    logging.info(f"Running safe action on {target}")
    print(f"[safe] simulated action on {target}")

def main():
    parser = argparse.ArgumentParser(description="Safe wrapper for lab utilities")
    parser.add_argument("--test-mode", action="store_true", help="Enable test mode (required for active checks)")
    parser.add_argument("--target", type=str, help="Target to run against (must be in allowlist)")
    args = parser.parse_args()

    cfg = load_config()
    if cfg.get("logging", {}).get("enabled", True):
        setup_logging(cfg.get("logging", {}).get("dir", LOGDIR))

    if not args.test_mode:
        print("ERROR: This tool runs active checks only in --test-mode. Use --test-mode to proceed.")
        logging.warning("Attempt to run without --test-mode")
        sys.exit(1)

    if not args.target:
        print("Please provide --target TARGET")
        sys.exit(1)

    allowlist = cfg.get("allowlist", ["127.0.0.1", "localhost"])
    if not is_allowed(args.target, allowlist):
        print("ERROR: Target not in allowlist. Add it to config.json or allowlist.txt to proceed.")
        logging.warning(f"Blocked target {args.target}")
        sys.exit(1)

    confirm = input(f"You are about to run lab checks on {args.target}. Type 'I_HAVE_PERMISSION' to confirm: ")
    if confirm.strip() != "I_HAVE_PERMISSION":
        print("Consent not provided. Exiting.")
        logging.warning("Consent not provided by user.")
        sys.exit(1)

    safe_action(args.target)

if __name__ == "__main__":
    main()
