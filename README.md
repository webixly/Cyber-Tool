# 🛡️ Webixly Cyber Tool

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python\&logoColor=white)
![License](https://img.shields.io/github/license/webixly/Cyber-Tool)
![Stars](https://img.shields.io/github/stars/webixly/Cyber-Tool?style=social)
![Forks](https://img.shields.io/github/forks/webixly/Cyber-Tool?style=social)
![Issues](https://img.shields.io/github/issues/webixly/Cyber-Tool)
![Last Commit](https://img.shields.io/github/last-commit/webixly/Cyber-Tool)
![Release](https://img.shields.io/github/v/release/webixly/Cyber-Tool)
![Build](https://img.shields.io/github/workflow/status/webixly/Cyber-Tool/CI)
![Coverage](https://img.shields.io/codecov/c/github/webixly/Cyber-Tool)

---

> ⚠️ **Legal & Ethical Notice**
> This project is intended **strictly for educational purposes and controlled lab environments**.
> Do **NOT** use it against any system you do not own or lack explicit permission to test.
> The author assumes **no responsibility for misuse**.

---

## 📌 نبذة سريعة — Quick Summary

**Webixly Cyber Tool** هي أداة تعليمية مبنية على بايثون تهدف إلى توفير مجموعة أدوات آمنة للتعلم والتدريب العملي في مجال الأمن السيبراني داخل بيئات معملية ومؤسسات للتدريب.
This repository contains non-destructive utilities for learning, CTF practice, and lab-based red-team exercises — all designed to be safe by default.

---

## 🚀 Overview

Webixly Cyber Tool is a Python-based framework offering **educational cybersecurity utilities** for:

* Controlled red-team practice in isolated labs
* CTF (Capture The Flag) challenges and training
* Classroom exercises and workshops on network concepts and defensive detection
* Safe simulations of common reconnaissance techniques (configured to run in `--test-mode` only)

> **Important:** Offensive capabilities such as DDoS or unauthorized exploitation are **not included** in public releases. Any scanning or probing features are intentionally limited to safe, permissioned, and auditable modes.

---

## ✨ Features (Safe-by-default)

* 🔎 **IP & DNS lookup** – passive lookups using public, non-intrusive sources
* 📡 **Server information retrieval** – collection of public metadata for lab servers (e.g., service banners)
* 🔍 **Safe port discovery** — low-rate, permissioned scans with explicit `--test-mode` and allowlist checks
* 📜 **Allowlist & logging** — require explicit target allowlists and generate detailed logs for auditing
* 🔒 **Configuration-driven** — all potentially intrusive behavior must be enabled in config and is off by default
* 🧪 **Simulation modules** — simulated vulnerability checks for training without performing real exploitation

---

## ⚙️ Installation

```bash
# Clone the repository
git clone https://github.com/webixly/Cyber-Tool.git
cd Cyber-Tool

# Create virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

---

## ▶️ Quickstart (Safe mode)

> All commands below run the tool in **test / lab mode**. Do **not** use against external systems.

```bash
# Example: display help and global options
python Cyber-tool.py --help

# Run a safe information-gathering job (requires allowlist config)
python Cyber-tool.py gather --config config/example-allowlist.yml --test-mode
```

* `--test-mode` must be present for any reconnaissance or scan command.
* Ensure `config/example-allowlist.yml` lists only IPs/hosts you control or have explicit permission to test.

---

## 🛠️ Configuration

* `config/default.yml` — global defaults (test mode = true)
* `config/example-allowlist.yml` — permitted targets for lab runs

Always review configuration files before running the tool. Sensitive options are disabled by default.

---

## 🧪 Testing

Run the included unit & integration tests locally:

```bash
pytest tests/ --maxfail=1 -q
```

Tests are written to exercise simulation code and safe parsing logic. They do not perform destructive network actions.

---

## 📚 Contributing

Contributions are welcome under the following rules:

1. Keep changes educational and non-destructive by default.
2. New features must include tests and documentation.
3. Any code that could be used offensively must include a clear safety rationale and be gated behind explicit config options.
4. Follow the repository's `CODE_OF_CONDUCT.md` and `CONTRIBUTING.md`.

---

## 🧾 License

This project is released under the MIT License. See `LICENSE` for details.

---

## 📬 Contact / Support

* Maintainer: Webixly
* Issues & feature requests: use GitHub Issues
