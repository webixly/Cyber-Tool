# 🛡️ Webixly Cyber Tool

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> ⚠️ **Legal & Ethical Notice**
> For **educational use and controlled lab environments only**. The active
> checks (`portscan`, `tls-info`) run **only** against hosts you add to your
> own allowlist, and only after you confirm you have permission. Do **not**
> use them against any system you don't own or lack written permission to test.

---

## 📌 What this is

A small set of **safe, defensive network utilities** for learning, CTF
practice and classroom labs. Everything is auditable, logged, and gated behind
an allowlist + consent prompt.

There are deliberately **no flooding, DDoS or spam features**. They're illegal
against systems you don't control and teach nothing a packet-capture lab can't
teach more safely.

---

## ✨ Commands

| Command | What it does | Safety |
|---|---|---|
| `lookup <domain>` | Resolve a domain to its IP(s) + reverse DNS | Passive — no consent needed |
| `http-info <url>` | Show public HTTP response headers | Passive — single request |
| `portscan <host>` | Threaded TCP connect scan + light banner grab | **Allowlist + consent required** |
| `tls-info <host>` | Show the host's TLS certificate details | **Allowlist + consent required** |

---

## ⚙️ Installation

```bash
git clone https://github.com/webixly/Cyber-Tool.git
cd Cyber-Tool

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp config.example.json config.json
```

---

## ▶️ Usage

```bash
# Passive lookups (safe anywhere)
python3 cyber_tool.py lookup example.com
python3 cyber_tool.py http-info https://example.com

# Active checks — host must be in config.json allowlist
python3 cyber_tool.py portscan 127.0.0.1 --ports 1-1024
python3 cyber_tool.py tls-info 127.0.0.1 --port 443

# -y skips the consent prompt (only for your own lab hosts)
python3 cyber_tool.py -y portscan 192.168.1.10 --ports 22,80,443
```

---

## 🛠️ Configuration (`config.json`)

```json
{
  "allowlist": ["127.0.0.1", "localhost", "192.168.1.0/24"],
  "logging": { "enabled": true, "dir": "logs" },
  "scan": { "timeout": 0.5, "max_threads": 100 }
}
```

- `allowlist` accepts single hosts/IPs **and CIDR ranges** (e.g. your lab subnet).
- A target that resolves to an allowlisted IP is allowed too.
- All runs are written to `logs/run.log` for auditing.

---

## 🧾 License

MIT. See `LICENSE`.

## 📬 Maintainer

Webixly — issues & feature requests via GitHub Issues.
