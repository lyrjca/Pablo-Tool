<div align="center">

```
 ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
██║  ███╗███████║██║   ██║███████╗   ██║   
██║   ██║██╔══██║██║   ██║╚════██║   ██║   
╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   
 ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   
    ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗
    ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║
    ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║
    ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║
    ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║
    ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝
```

# 🛡️ GhostRecon — AI-Powered Security Assessment Framework

**Automated Vulnerability Assessment & Security Posture Validation for Lab Environments**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Required-blue.svg)](https://www.docker.com/)
[![NIST SP 800-115](https://img.shields.io/badge/Methodology-NIST%20SP%20800--115-orange.svg)](#-assessment-methodology)
[![Multi-LLM](https://img.shields.io/badge/LLM-Groq%20|%20Gemini%20|%20OpenRouter%20|%20Cerebras-purple.svg)](#-supported-llm-providers)

*AI-driven security assessment automation for authorized lab environments — asset discovery, vulnerability correlation, finding verification, and remediation reporting.*

</div>

---

## 🎯 What Is This?

GhostRecon is an **AI-powered security assessment framework** designed for **authorized lab environments**. It automates the repetitive tasks that security engineers perform daily during internal audits and vulnerability assessments.

Given an authorized target IP, the agent:
1. 🔍 **Discovers assets** — maps open ports, services, versions, and operating systems
2. 📋 **Audits configurations** — identifies exposed directories, technology stacks, and information disclosure
3. 🔎 **Correlates vulnerabilities** — cross-references service versions against CVE databases
4. ✅ **Validates findings** — eliminates false positives through evidence-based verification
5. 🔐 **Tests credential policies** — assesses password strength and identifies default credential exposure
6. 📊 **Generates remediation reports** — CVSS scoring, MITRE ATT&CK mapping, and actionable fix guidance

All powered by the **ReAct (Reason + Act) + Reflection** cognitive framework: the AI thinks, acts, observes results, and adapts its assessment strategy — just like a senior security engineer would.

---

## 📋 Intended Use & Legal Notice

> **This tool is designed for authorized security assessments only.** It is intended to be used by:
> - Security professionals conducting **authorized internal audits**
> - IT teams performing **vulnerability assessments** on their own infrastructure
> - Students and researchers working in **isolated lab environments** (Metasploitable, DVWA, HackTheBox, etc.)
>
> **Using this tool against systems without explicit written authorization is illegal and unethical.** The authors assume no liability for misuse.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    HOST SYSTEM (Windows/Ubuntu)          │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🧠 Orchestrator│  │ 💾 SQLite DB │  │ 🌐 Dashboard │  │
│  │  (AI Engine)  │  │ (Findings)   │  │ (Real-time)  │  │
│  └──────┬───────┘  └──────────────┘  └──────────────┘  │
│         │                                               │
│  ┌──────┴───────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🤖 Sub-Agents │  │ 🔌 Plugins   │  │ 🎚️ Profiles  │  │
│  │ Recon/Verify  │  │ (JSON Tools) │  │ (Intensity)  │  │
│  └──────┬───────┘  └──────────────┘  └──────────────┘  │
│         │  docker exec                                  │
├─────────┼───────────────────────────────────────────────┤
│         ▼            DOCKER SANDBOX (Isolated)          │
│  ┌─────────────────────────────────────────────────┐    │
│  │  🐳 Kali Linux Rolling                          │    │
│  │  Nmap | Nuclei | SQLmap | Hydra | Gobuster      │    │
│  │  WhatWeb | Nikto | SecLists | curl               │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## 📐 Assessment Methodology

GhostRecon follows established security assessment frameworks:

| Standard | How It's Applied |
|----------|-----------------|
| **NIST SP 800-115** | Technical Guide for Information Security Testing |
| **PTES** | Penetration Testing Execution Standard phases |
| **OWASP** | Web application security verification |
| **MITRE ATT&CK** | Findings mapped to adversary technique taxonomy |

## 🤖 Supported LLM Providers

| Provider | Free Models | Speed | Get API Key |
|----------|-------------|-------|-------------|
| **Groq** | Llama 3.3 70B, Mixtral 8x7B | ⚡⚡⚡ | [console.groq.com](https://console.groq.com/keys) |
| **Google Gemini** | Gemini 2.0 Flash (1M tok/min!) | ⚡⚡⚡ | [aistudio.google.com](https://aistudio.google.com/apikey) |
| **OpenRouter** | Llama 70B, Qwen 72B, DeepSeek V3 | ⚡⚡ | [openrouter.ai](https://openrouter.ai/keys) |
| **Cerebras** | Llama 3.3 70B (~2000 tok/s) | ⚡⚡⚡⚡⚡ | [cloud.cerebras.ai](https://cloud.cerebras.ai/) |

> 💡 **All free!** Choose your preferred provider or enable **Fallback Chain** — if one fails, it automatically switches to the next.

---

## 🚀 Installation

### Requirements
- **Python 3.10+**
- **Docker Desktop** (Windows) or **Docker Engine** (Ubuntu/Linux)
- **API Key** (at least one provider — all are free)

### ⚡ Quick Install (One-Click)

**Ubuntu/Linux:**
```bash
git clone https://github.com/lyrjca/Pablo-Tool.git
cd Pablo-Tool
chmod +x install.sh
./install.sh
```

**Windows:**
```powershell
git clone https://github.com/lyrjca/Pablo-Tool.git
cd Pablo-Tool
python setup_wizard.py
```

### 🧙 Interactive Setup Wizard (Recommended!)

The Setup Wizard handles everything automatically with a beautiful terminal GUI:

```bash
python setup_wizard.py
```

<div align="center">

| Step | What It Does |
|------|-------------|
| 📋 System Check | Validates Python, Docker, disk space |
| 🐍 Virtual Env | Creates `venv/` |
| 📦 Dependencies | Installs `requirements.txt` |
| 🔑 API Keys | Interactive API key configuration |
| 🐳 Docker Sandbox | Builds isolated Kali Linux container |
| 🎉 Ready! | Shows usage commands |

</div>

<details>
<summary>📝 Manual Installation (Step-by-Step)</summary>

#### Step 1: Clone Repository
```bash
git clone https://github.com/lyrjca/Pablo-Tool.git
cd Pablo-Tool
```

#### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Ubuntu/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Configure API Keys
```bash
cp .env.example .env
# Edit .env and add at least one provider's API key
```

#### Step 5: Start Docker Sandbox
```bash
docker-compose up -d
```

</details>

---

## 🎮 Usage

### Security Assessment
```bash
# Standard assessment (Groq + Normal intensity)
python main.py scan --target 192.168.1.10

# Using Google Gemini
python main.py scan --target 192.168.1.10 --provider gemini

# Minimal intensity (low-noise assessment)
python main.py scan --target 192.168.1.10 --profile stealth

# Thorough assessment, 50 steps max
python main.py scan --target 10.0.0.5 --profile aggressive --max-steps 50 --provider cerebras

# Fallback chain (Groq → Gemini → OpenRouter → Cerebras)
python main.py scan --target 192.168.1.10 --provider fallback
```

### Real-Time Dashboard
```bash
python main.py dashboard
# Open in browser: http://127.0.0.1:8443
```

### Last Assessment Status
```bash
python main.py status
```

---

## 📁 Project Structure

```
GhostRecon/
├── main.py                          # CLI entry point
├── config.yaml                      # Configuration (providers, profiles, scope)
├── requirements.txt                 # Python dependencies
├── setup_wizard.py                  # Interactive setup GUI
├── install.sh                       # One-click Linux installer
├── Dockerfile.kali                  # Kali sandbox Dockerfile
├── docker-compose.yml               # Docker Compose
├── .env.example                     # API key template
│
├── core/                            # 🧠 AI Engine
│   ├── orchestrator.py              # Assessment coordinator
│   ├── react_engine.py              # ReAct + Reflection cognitive loop
│   ├── state_machine.py             # Assessment phase transitions
│   ├── llm_provider.py              # Multi-Provider LLM interface
│   └── prompts.py                   # Defensive security assessment prompts
│
├── sandbox/                         # 🐳 Docker Sandbox
│   ├── docker_manager.py            # Container lifecycle management
│   ├── sanitizer.py                 # Command injection protection
│   └── output_parser.py             # Tool output parsers (Nmap, Nuclei, etc.)
│
├── agents/                          # 🤖 Assessment Sub-Agents
│   ├── recon_agent.py               # Asset discovery (Nmap, WhatWeb)
│   ├── exploit_agent.py             # Vulnerability verification (Nuclei, SQLmap)
│   └── post_exploit_agent.py        # Impact assessment & credential policy testing
│
├── memory/                          # 💾 Findings Database (SQLite)
│   ├── database.py                  # Async SQLite CRUD
│   ├── models.py                    # 20+ Pydantic data models
│   └── evidence.py                  # SHA-256 evidence chain
│
├── plugins/                         # 🔌 Plugin System
│   ├── registry.py                  # Dynamic tool loader
│   └── tools/                       # Tool JSON schemas
│       ├── nmap.json                # Asset discovery
│       ├── nuclei.json              # CVE correlation
│       ├── sqlmap.json              # Input validation testing
│       ├── hydra.json               # Credential policy testing
│       ├── gobuster.json            # Content discovery
│       ├── nikto.json               # Compliance scanning
│       └── whatweb.json             # Technology fingerprinting
│
├── stealth/                         # 🎚️ Assessment Profiles
│   └── evasion.py                   # Minimal/Standard/Thorough profiles
│
├── credentials/                     # 🔐 Credential Findings
│   └── vault.py                     # Password policy validation & cross-service testing
│
├── dashboard/                       # 🌐 Web Dashboard
│   ├── server.py                    # FastAPI + WebSocket
│   └── static/                      # Frontend
│       ├── index.html
│       ├── style.css
│       └── app.js
│
├── reporting/                       # 📊 Remediation Reports
│   ├── generator.py                 # MD/HTML/JSON report generator
│   ├── mitre_mapper.py              # MITRE ATT&CK mapping
│   └── templates/
│
└── tests/                           # 🧪 Tests
    ├── test_sandbox.py
    ├── test_memory.py
    ├── test_react.py
    └── test_plugins.py
```

---

## 🔧 Configuration

All settings are managed via `config.yaml`:

```yaml
# LLM Provider
llm:
  provider: "groq"  # groq | openrouter | gemini | cerebras | fallback

# Assessment behavior
agent:
  max_steps: 30              # Maximum assessment steps
  aggression_profile: "normal"  # stealth | normal | aggressive

# Authorized scope (only these subnets are allowed)
scope:
  allowed_subnets:
    - "192.168.1.0/24"
    - "10.0.0.0/8"
```

### Assessment Intensity Profiles

| Profile | Nmap | Nuclei | Hydra | When To Use |
|---------|------|--------|-------|-------------|
| `stealth` | T1, fragment, random | 10 req/s | 2 threads | Production-adjacent environments |
| `normal` | T3, service detection | 50 req/s | 8 threads | General lab assessment |
| `aggressive` | T4, full scripts | 150 req/s | 16 threads | Fully isolated lab environments |

---

## 🔌 Adding New Tools

No code changes needed! Simply add a JSON file to `plugins/tools/`:

```json
{
  "tool_name": "dirb",
  "description": "Web content discovery scanner",
  "docker_command": "dirb {target_url} /usr/share/wordlists/dirb/common.txt -o /results/dirb.txt",
  "input_schema": {
    "target_url": {"type": "string", "required": true}
  },
  "output_parser": "raw",
  "applicable_when": "Web server discovered — additional content discovery for access control validation",
  "mitre_technique": "T1595.003"
}
```

The agent will automatically discover and use the tool when appropriate.

---

## 📊 Report Output

After assessment, reports are generated in `reports/`:

- `report_YYYYMMDD_HHMMSS.md` — Markdown report
- `report_YYYYMMDD_HHMMSS.html` — HTML report (browser-viewable)
- `report_YYYYMMDD_HHMMSS.json` — JSON (machine-readable)

Each finding includes:
- CVSS score and severity rating
- MITRE ATT&CK Tactic/Technique mapping
- Evidence and proof (tool output)
- SHA-256 evidence integrity hash
- False positive analysis
- Step-by-step remediation guidance

---

## 🧪 Tests

```bash
# Run all tests
pytest tests/ -v

# Specific module
pytest tests/test_sandbox.py -v
```

---

## 🛡️ Safety & Security Features

- **Command Injection Protection** — All commands pass through whitelist + dangerous pattern validation
- **Docker Sandbox Isolation** — All tools run in an isolated container; the host system stays clean
- **Scope Guard** — Only authorized subnets can be assessed
- **Evidence Chain** — Every finding is sealed with SHA-256 hash for forensic integrity
- **No Credential Leaks** — API keys stored in `.env`, protected by `.gitignore`
- **Input Sanitization** — All AI-generated commands are sanitized before execution

---

## 📋 System Requirements

| Component | Minimum |
|-----------|---------|
| Python | 3.10+ |
| Docker | 20.10+ |
| RAM | 4 GB (8 GB recommended) |
| Disk | 5 GB (for Kali image) |
| OS | Windows 10/11, Ubuntu 20.04+ |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-assessment-tool`)
3. Commit your changes (`git commit -m 'Add new assessment tool'`)
4. Push to the branch (`git push origin feature/new-assessment-tool`)
5. Open a Pull Request

---

## 📄 License

MIT License — See `LICENSE` file for details.

---

<div align="center">

**⭐ If you find this project useful, please give it a star!**

*GhostRecon — AI-Powered Security Assessment Framework for Lab Environments*

</div>
