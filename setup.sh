#!/usr/bin/env bash
# =============================================================================
#   PyRank 2026 - First-time Setup Script (Linux)
#   Installs Python dependencies and Node packages
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
BACKEND_DIR="$SCRIPT_DIR/backend"

CYAN='\033[0;36m'; YELLOW='\033[1;33m'; GREEN='\033[0;32m'
RED='\033[0;31m'; GRAY='\033[0;90m'; BOLD='\033[1m'; NC='\033[0m'

echo -e "${CYAN}${BOLD}"
echo "  ╔══════════════════════════════════════════════════════════╗"
echo "  ║           PyRank 2026 — First-time Setup                 ║"
echo "  ╚══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# ── Check Python ──────────────────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}[ERROR]${NC} python3 not found. Install Python 3.9+ and retry."
  exit 1
fi
PYTHON_VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo -e "${GREEN}[OK]${NC}    Python ${PYTHON_VER} detected."

# ── Check Node ───────────────────────────────────────────────────────────────
if ! command -v npm &>/dev/null; then
  echo -e "${RED}[ERROR]${NC} npm / Node.js not found. Install Node.js 18+ and retry."
  exit 1
fi
NODE_VER=$(node --version)
echo -e "${GREEN}[OK]${NC}    Node.js ${NODE_VER} detected."

# ── Python virtual environment ────────────────────────────────────────────────
VENV_DIR="$BACKEND_DIR/.venv"
if [[ ! -d "$VENV_DIR" ]]; then
  echo -e "${YELLOW}[SETUP]${NC} Creating Python virtual environment..."
  python3 -m venv "$VENV_DIR"
fi

echo -e "${YELLOW}[SETUP]${NC} Installing / upgrading Python packages..."
"$VENV_DIR/bin/pip" install --upgrade pip --quiet
"$VENV_DIR/bin/pip" install \
  fastapi \
  "uvicorn[standard]" \
  pydantic \
  --quiet
echo -e "${GREEN}[OK]${NC}    Python packages installed."

# Patch run scripts to use venv python if available
if [[ -f "$SCRIPT_DIR/run_server.sh" ]]; then
  sed -i "s|exec python3|exec \"$VENV_DIR/bin/python3\"|" "$SCRIPT_DIR/run_server.sh" 2>/dev/null || true
fi
if [[ -f "$SCRIPT_DIR/run_dev.sh" ]]; then
  sed -i "s|python3 -m uvicorn|\"$VENV_DIR/bin/python3\" -m uvicorn|g" "$SCRIPT_DIR/run_dev.sh" 2>/dev/null || true
fi

# ── Node packages ─────────────────────────────────────────────────────────────
echo -e "${YELLOW}[SETUP]${NC} Installing frontend Node packages..."
cd "$FRONTEND_DIR"
npm install --prefer-offline --loglevel warn
echo -e "${GREEN}[OK]${NC}    Frontend packages installed."

cd "$SCRIPT_DIR"

# ── Make scripts executable ───────────────────────────────────────────────────
chmod +x run_server.sh run_dev.sh setup.sh 2>/dev/null || true

echo ""
echo -e "${CYAN}${BOLD}  Setup complete!${NC}"
echo ""
echo -e "  To run the production LAN server:"
echo -e "  ${BOLD}  ./run_server.sh${NC}"
echo ""
echo -e "  To run in development mode (hot reload):"
echo -e "  ${BOLD}  ./run_dev.sh${NC}"
echo ""
