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

# 👻 GhostRecon — God-Mode AI Red Team Agent

**Tam Avtonom Kibertəhlükəsizlik Penetrasiya Test Agenti**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Required-blue.svg)](https://www.docker.com/)
[![Multi-LLM](https://img.shields.io/badge/LLM-Groq%20|%20Gemini%20|%20OpenRouter%20|%20Cerebras-red.svg)](#-dəstəklənən-llm-providerlər)

*Bir IP ünvanı ver — qalanını AI özü etsin: kəşfiyyat, zəiflik analizi, təsdiqləmə, credential harvesting və hesabatlama.*

</div>

---

## 🎯 Nədir Bu?

GhostRecon, yerli laboratoriya mühitində **heç bir insan müdaxiləsi olmadan** tam avtomatik penetrasiya testi həyata keçirən AI agentidir. 

Siz sadəcə hədəf IP-ni verirsiz, agent:
1. 🔍 **Kəşfiyyat aparır** — açıq portları, xidmətləri, OS-i tapır
2. 📋 **Enumerasiya edir** — gizli qovluqları, texnologiya stack-ini kəşf edir
3. 💉 **Zəiflik tapır** — CVE-ləri, misconfiguration-ları aşkarlayır
4. ✅ **Təsdiqləyir** — hər tapıntını sübut edərək false positive-ləri yox edir
5. 🔐 **Credential toplayır** — parolları tapır və digər servislərə qarşı sınayır
6. 📊 **Detallı hesabat yazır** — CVSS, MITRE ATT&CK mapping, PoC, remediation

Bütün bunları **ReAct (Reason + Act) + Reflection** framework-ü ilə edir: hər addımda düşünür, hərəkət edir, nəticəni qiymətləndirir və strategiyasını uyğunlaşdırır.

---

## ⚠️ Xəbərdarlıq

> **Bu alət YALNIZ öz laboratoriya mühitinizdə və ya yazılı icazəniz olan sistemlərdə istifadə edilməlidir.** İcazəsiz sistemlərə qarşı istifadə etmək qanunsuzdur. Müəllif heç bir sui-istifadəyə görə məsuliyyət daşımır.

---

## 🏗️ Arxitektura

```
┌─────────────────────────────────────────────────────────┐
│                    HOST SİSTEM (Windows/Ubuntu)          │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🧠 Orchestrator│  │ 💾 SQLite DB │  │ 🌐 Dashboard │  │
│  │  (Baş Beyin)  │  │ (Yaddaş)     │  │ (Real-time)  │  │
│  └──────┬───────┘  └──────────────┘  └──────────────┘  │
│         │                                               │
│  ┌──────┴───────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ 🤖 Sub-Agents │  │ 🔌 Plugins   │  │ 🥷 Stealth   │  │
│  │ Recon/Exploit │  │ (JSON Tools) │  │ (Evasion)    │  │
│  └──────┬───────┘  └──────────────┘  └──────────────┘  │
│         │  docker exec                                  │
├─────────┼───────────────────────────────────────────────┤
│         ▼            DOCKER SANDBOX                     │
│  ┌─────────────────────────────────────────────────┐    │
│  │  🐳 Kali Linux Rolling                          │    │
│  │  Nmap | Nuclei | SQLmap | Hydra | Gobuster      │    │
│  │  WhatWeb | Nikto | SecLists | curl               │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## 🤖 Dəstəklənən LLM Providerlər

| Provider | Pulsuz Modellər | Sürət | API Key Alma |
|----------|----------------|-------|--------------|
| **Groq** | Llama 3.3 70B, Mixtral 8x7B | ⚡⚡⚡ | [console.groq.com](https://console.groq.com/keys) |
| **Google Gemini** | Gemini 2.0 Flash (1M tok/dəq!) | ⚡⚡⚡ | [aistudio.google.com](https://aistudio.google.com/apikey) |
| **OpenRouter** | Llama 70B, Qwen 72B, DeepSeek V3 | ⚡⚡ | [openrouter.ai](https://openrouter.ai/keys) |
| **Cerebras** | Llama 3.3 70B (~2000 tok/san) | ⚡⚡⚡⚡⚡ | [cloud.cerebras.ai](https://cloud.cerebras.ai/) |

> 💡 **Hamısı pulsuz!** İstədiyiniz provideri seçin və ya **Fallback Chain** aktivləşdirin — biri uğursuz olsa avtomatik növbətiyə keçir.

---

## 🚀 Qurulum (Installation)

### Tələblər
- **Python 3.10+**
- **Docker Desktop** (Windows) və ya **Docker Engine** (Ubuntu/Linux)
- **API Key** (ən azı bir provider üçün — hamısı pulsuzdur)

### ⚡ Sürətli Qurulum (One-Click)

**Ubuntu/Linux:**
```bash
git clone https://github.com/kaikushh808-eng/PabloDiscordBot.git
cd PabloDiscordBot
chmod +x install.sh
./install.sh
```

**Windows:**
```powershell
git clone https://github.com/kaikushh808-eng/PabloDiscordBot.git
cd PabloDiscordBot
python setup_wizard.py
```

### 🧙 İnteraktiv Setup Wizard (Tövsiyə Edilir!)

Setup Wizard hər şeyi avtomatik edir — gözəl terminal GUI ilə:

```bash
python setup_wizard.py
```

<div align="center">

| Addım | Nə Edir |
|-------|---------|
| 📋 Sistem Yoxlaması | Python, Docker, disk sahəsi yoxlayır |
| 🐍 Virtual Mühit | `venv/` yaradır |
| 📦 Asılılıqlar | `requirements.txt` quraşdırır |
| 🔑 API Keys | İnteraktiv API key konfiqurasiyası |
| 🐳 Docker Sandbox | Kali Linux konteynerini qaldırır |
| 🎉 Son Təlimat | İstifadə komandaslarını göstərir |

</div>

### 📝 Əllə Qurulum (Addım-addım)

<details>
<summary>Kliklə: Əllə addım-addım qurulum</summary>

#### Addım 1: Repo-nu Klonla
```bash
git clone https://github.com/kaikushh808-eng/PabloDiscordBot.git
cd PabloDiscordBot
```

#### Addım 2: Python Virtual Mühiti Yarat
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Ubuntu/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Addım 3: Asılılıqları Quraşdır
```bash
pip install -r requirements.txt
```

#### Addım 4: API Key-i Təyin Et
```bash
cp .env.example .env
# .env faylını açın və ən azı bir provider üçün API key-i yazın
```

#### Addım 5: Docker-i Hazırla
```bash
docker-compose up -d
```

</details>

---

## 🎮 İstifadə

### Əsas Skan
```bash
# Defolt ayarlarla (Groq + Normal profil)
python main.py scan --target 192.168.1.10

# Google Gemini ilə
python main.py scan --target 192.168.1.10 --provider gemini

# Stealth modda (IDS-dən yayınma)
python main.py scan --target 192.168.1.10 --profile stealth

# Aqressiv modda, 50 addımlıq
python main.py scan --target 10.0.0.5 --profile aggressive --max-steps 50 --provider cerebras

# Fallback zənciri (Groq uğursuz → Gemini → OpenRouter → Cerebras)
python main.py scan --target 192.168.1.10 --provider fallback
```

### Real-Time Dashboard
```bash
python main.py dashboard
# Brauzerdə: http://127.0.0.1:8443
```

### Son Skan Statusu
```bash
python main.py status
```

---

## 📁 Layihə Strukturu

```
GhostRecon/
├── main.py                          # CLI giriş nöqtəsi
├── config.yaml                      # Konfiqurasiya (API keys, profillər, scope)
├── requirements.txt                 # Python asılılıqları
├── Dockerfile.kali                  # Kali sandbox Dockerfile
├── docker-compose.yml               # Docker Compose
├── .env.example                     # API key nümunəsi
│
├── core/                            # 🧠 Beyin
│   ├── orchestrator.py              # Baş komandan — bütün modulları koordinasiya edir
│   ├── react_engine.py              # ReAct + Reflection dövrü
│   ├── state_machine.py             # Kill Chain faza keçidləri
│   ├── llm_provider.py              # Multi-Provider LLM interfeysi
│   └── prompts.py                   # AI sistem promptları
│
├── sandbox/                         # 🐳 Docker Sandbox
│   ├── docker_manager.py            # Konteyner lifecycle idarəsi
│   ├── sanitizer.py                 # Command injection qorunması
│   └── output_parser.py             # Alət çıxışı parser (Nmap, Nuclei, Hydra...)
│
├── agents/                          # 🤖 Sub-Agentlər
│   ├── recon_agent.py               # Kəşfiyyat (Nmap, WhatWeb)
│   ├── exploit_agent.py             # Zəiflik sınağı (Nuclei, SQLmap, Hydra)
│   └── post_exploit_agent.py        # Post-exploitation (credential reuse)
│
├── memory/                          # 💾 Yaddaş (SQLite)
│   ├── database.py                  # Async SQLite CRUD
│   ├── models.py                    # 20+ Pydantic data model
│   └── evidence.py                  # SHA-256 sübut zənciri
│
├── plugins/                         # 🔌 Plugin Sistemi
│   ├── registry.py                  # Dinamik alət yükləyici
│   └── tools/                       # Alət JSON sxemaları
│       ├── nmap.json
│       ├── nuclei.json
│       ├── sqlmap.json
│       ├── hydra.json
│       ├── gobuster.json
│       ├── nikto.json
│       └── whatweb.json
│
├── stealth/                         # 🥷 Evasion
│   └── evasion.py                   # Stealth/Normal/Aggressive profillər
│
├── credentials/                     # 🔐 Credential Vault
│   └── vault.py                     # Parol saxlama & cross-service reuse
│
├── dashboard/                       # 🌐 Web Dashboard
│   ├── server.py                    # FastAPI + WebSocket
│   └── static/                      # Frontend
│       ├── index.html
│       ├── style.css
│       └── app.js
│
├── reporting/                       # 📊 Hesabat
│   ├── generator.py                 # MD/HTML/JSON hesabat yaradıcı
│   ├── mitre_mapper.py              # MITRE ATT&CK xəritələnməsi
│   └── templates/
│
└── tests/                           # 🧪 Testlər
    ├── test_sandbox.py
    ├── test_memory.py
    ├── test_react.py
    └── test_plugins.py
```

---

## 🔧 Konfiqurasiya

`config.yaml` faylından bütün ayarları idarə edə bilərsiniz:

```yaml
# LLM Provider seçimi
llm:
  provider: "groq"  # groq | openrouter | gemini | cerebras | fallback

# Agent davranışı
agent:
  max_steps: 30              # Maksimum dövrü addım
  aggression_profile: "normal"  # stealth | normal | aggressive

# Hədəf scope (yalnız bu subnets-ə icazə)
scope:
  allowed_subnets:
    - "192.168.1.0/24"
    - "10.0.0.0/8"
```

### Stealth Profilləri

| Profil | Nmap | Nuclei | Hydra | Nə Vaxt İstifadə |
|--------|------|--------|-------|-------------------|
| `stealth` | T1, fragment, random | 10 req/s | 2 thread | IDS/IPS olan mühit |
| `normal` | T3, service detect | 50 req/s | 8 thread | Ümumi laboratoriya |
| `aggressive` | T4, full scripts | 150 req/s | 16 thread | İzolyasiya edilmiş mühit |

---

## 🔌 Yeni Alət Əlavə Etmək

Kodu dəyişməyə ehtiyac yoxdur! Sadəcə `plugins/tools/` qovluğuna JSON faylı əlavə edin:

```json
{
  "tool_name": "dirb",
  "description": "Web content scanner",
  "docker_command": "dirb {target_url} /usr/share/wordlists/dirb/common.txt -o /results/dirb.txt",
  "input_schema": {
    "target_url": {"type": "string", "required": true}
  },
  "output_parser": "raw",
  "applicable_when": "Web server tapıldıqda — əlavə directory scanning",
  "mitre_technique": "T1595.003"
}
```

Agent avtomatik olaraq bu aləti kəşf edəcək və lazım olan anda istifadə edəcək.

---

## 📊 Hesabat Nümunəsi

Agent skan bitdikdə `reports/` qovluğunda aşağıdakı faylları yaradır:

- `report_YYYYMMDD_HHMMSS.md` — Markdown hesabat
- `report_YYYYMMDD_HHMMSS.html` — HTML hesabat (brauzerdə açıla bilir)
- `report_YYYYMMDD_HHMMSS.json` — JSON (maşın oxunaqlı)

Hər zəiflik üçün:
- CVSS skoru və ciddilik səviyyəsi
- MITRE ATT&CK Tactic/Technique
- Proof of Concept (sübut)
- SHA-256 Evidence Hash
- False Positive Analizi
- Addım-addım Remediation

---

## 🧪 Testlər

```bash
# Bütün testləri işlət
pytest tests/ -v

# Spesifik modul
pytest tests/test_sandbox.py -v
```

---

## 🛡️ Təhlükəsizlik Xüsusiyyətləri

- **Command Injection Qorunması** — Bütün komandalar whitelist + dangerous pattern yoxlamasından keçir
- **Docker Sandbox** — Alətlər izolyasiya edilmiş konteynerdə icra edilir, host təmiz qalır
- **Scope Guard** — Yalnız icazə verilmiş subnet-lərə skan icazəsi
- **Evidence Chain** — Hər tapıntı SHA-256 ilə mühürlənir
- **No Credential Leak** — API açarları `.env` faylında, `.gitignore`-da qorunur

---

## 📋 Tələblər

| Komponent | Minimum Versiya |
|-----------|----------------|
| Python | 3.10+ |
| Docker | 20.10+ |
| RAM | 4 GB (8 GB tövsiyə) |
| Disk | 5 GB (Kali image üçün) |
| OS | Windows 10/11, Ubuntu 20.04+ |

---

## 🤝 Əlavə Etmək İstəyirsiniz?

1. Fork edin
2. Feature branch yaradın (`git checkout -b feature/yeni-aletler`)
3. Commit edin (`git commit -m 'Yeni alət əlavə edildi'`)
4. Push edin (`git push origin feature/yeni-aletler`)
5. Pull Request açın

---

## 📄 Lisenziya

MIT License — Təfərrüatlar üçün `LICENSE` faylına baxın.

---

<div align="center">

**⭐ Bu layihə xoşunuza gəldisə, star verməyi unutmayın!**

*GhostRecon — AI ilə gücləndirilmiş avtomatik penetrasiya testi*

</div>
