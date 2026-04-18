#!/bin/bash

# ─────────────────────────────────────────────────────────────
#  Plagiarism Detection System — Mac Setup & Run Script
# ─────────────────────────────────────────────────────────────

set -e

BOLD="\033[1m"
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
BLUE="\033[0;34m"
RESET="\033[0m"

echo ""
echo -e "${BOLD}${BLUE}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${BOLD}${BLUE}║   Plagiarism Detection System — Mac Setup    ║${RESET}"
echo -e "${BOLD}${BLUE}╚══════════════════════════════════════════════╝${RESET}"
echo ""

# ── Step 1: Check Homebrew ──────────────────────────────────
echo -e "${BOLD}[1/5] Checking Homebrew...${RESET}"
if ! command -v brew &>/dev/null; then
  echo -e "${YELLOW}Homebrew not found. Installing...${RESET}"
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
  echo -e "${GREEN}✓ Homebrew found${RESET}"
fi

# ── Step 2: Install Tesseract OCR ──────────────────────────
echo ""
echo -e "${BOLD}[2/5] Checking Tesseract OCR...${RESET}"
if ! command -v tesseract &>/dev/null; then
  echo -e "${YELLOW}Installing Tesseract OCR (needed for image/scanned PDF text)...${RESET}"
  brew install tesseract
else
  echo -e "${GREEN}✓ Tesseract found: $(tesseract --version 2>&1 | head -1)${RESET}"
fi

# ── Step 3: Check Python 3 ─────────────────────────────────
echo ""
echo -e "${BOLD}[3/5] Checking Python 3...${RESET}"
if ! command -v python3 &>/dev/null; then
  echo -e "${YELLOW}Python 3 not found. Installing via Homebrew...${RESET}"
  brew install python3
else
  PYVER=$(python3 --version)
  echo -e "${GREEN}✓ $PYVER found${RESET}"
fi

# ── Step 4: Create virtualenv & install packages ───────────
echo ""
echo -e "${BOLD}[4/5] Setting up Python virtual environment...${RESET}"

if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo -e "${GREEN}✓ Virtual environment created${RESET}"
else
  echo -e "${GREEN}✓ Virtual environment already exists${RESET}"
fi

source venv/bin/activate

echo "Installing Python packages (this may take a minute)..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo -e "${GREEN}✓ All packages installed${RESET}"

# ── Step 5: Launch the app ─────────────────────────────────
echo ""
echo -e "${BOLD}[5/5] Starting Plagiarism Detection System...${RESET}"
echo ""
echo -e "${GREEN}${BOLD}✓ Setup complete!${RESET}"
echo ""
echo -e "  ${BOLD}Open your browser at:${RESET}  ${BLUE}http://localhost:5000${RESET}"
echo ""
echo -e "  Press ${RED}Ctrl+C${RESET} to stop the server."
echo ""

# Open browser automatically after 2 seconds
(sleep 2 && open "http://localhost:5000") &

python3 app.py
