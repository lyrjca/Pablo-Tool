#!/bin/bash
# ============================================
# GhostRecon — One-Click Installer (Ubuntu/Linux)
# ============================================
# İstifadə:
#   chmod +x install.sh
#   ./install.sh
# ============================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
NC='\033[0m' # No Color

echo ""
echo -e "${RED}"
echo " ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗"
echo "██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝"
echo "██║  ███╗███████║██║   ██║███████╗   ██║   "
echo "██║   ██║██╔══██║██║   ██║╚════██║   ██║   "
echo "╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   "
echo " ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   "
echo -e "${CYAN}"
echo "    ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗"
echo "    ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║"
echo "    ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║"
echo "    ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║"
echo "    ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║"
echo "    ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝"
echo -e "${NC}"
echo -e "${BOLD}     God-Mode AI Red Team Agent — Quick Installer${NC}"
echo ""

# ── 1. Python yoxla ──
echo -e "${YELLOW}[1/5] Python yoxlanır...${NC}"
if command -v python3 &> /dev/null; then
    PY_VER=$(python3 --version 2>&1)
    echo -e "  ${GREEN}✅ $PY_VER${NC}"
else
    echo -e "  ${RED}❌ Python3 tapılmadı! Quraşdırılır...${NC}"
    sudo apt update && sudo apt install -y python3 python3-pip python3-venv
fi

# ── 2. Docker yoxla ──
echo -e "${YELLOW}[2/5] Docker yoxlanır...${NC}"
if command -v docker &> /dev/null; then
    DOCKER_VER=$(docker --version 2>&1)
    echo -e "  ${GREEN}✅ $DOCKER_VER${NC}"
else
    echo -e "  ${RED}❌ Docker tapılmadı! Quraşdırılır...${NC}"
    sudo apt update
    sudo apt install -y docker.io docker-compose
    sudo systemctl start docker
    sudo systemctl enable docker
    sudo usermod -aG docker $USER
    echo -e "  ${GREEN}✅ Docker quraşdırıldı. Logout/login lazım ola bilər.${NC}"
fi

# ── 3. Virtual mühit ──
echo -e "${YELLOW}[3/5] Virtual mühit yaradılır...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "  ${GREEN}✅ venv/ yaradıldı${NC}"
else
    echo -e "  ${GREEN}✅ venv/ artıq mövcuddur${NC}"
fi

source venv/bin/activate

# ── 4. Paketlər ──
echo -e "${YELLOW}[4/5] Python paketləri quraşdırılır...${NC}"
pip install -r requirements.txt -q
echo -e "  ${GREEN}✅ Bütün paketlər quraşdırıldı${NC}"

# ── 5. .env ──
echo -e "${YELLOW}[5/5] .env faylı yoxlanır...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "  ${CYAN}📝 .env faylı yaradıldı (.env.example-dən)${NC}"
    echo -e "  ${YELLOW}⚠  Zəhmət olmasa .env faylında API key-lərinizi yazın!${NC}"
else
    echo -e "  ${GREEN}✅ .env artıq mövcuddur${NC}"
fi

echo ""
echo -e "${GREEN}════════════════════════════════════════════${NC}"
echo -e "${GREEN}  ✅ QURULUM TAMAMLANDI!${NC}"
echo -e "${GREEN}════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${BOLD}İnteraktiv Setup Wizard (API key + Docker):${NC}"
echo -e "  ${CYAN}  python setup_wizard.py${NC}"
echo ""
echo -e "  ${BOLD}Və ya birbaşa skanı başlat:${NC}"
echo -e "  ${CYAN}  source venv/bin/activate${NC}"
echo -e "  ${CYAN}  python main.py scan --target 192.168.1.10${NC}"
echo ""
echo -e "  ${BOLD}Dashboard:${NC}"
echo -e "  ${CYAN}  python main.py dashboard${NC}"
echo ""
echo -e "${RED}  ⚠  Yalnız öz laboratoriya mühitinizdə istifadə edin!${NC}"
echo ""
