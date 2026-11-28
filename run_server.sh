#!/usr/bin/env bash
# =============================================================================
#   PyRank 2026 - LAN Server Launcher (Linux)
#   Supports 60+ concurrent systems on a local network
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
BACKEND_DIR="$SCRIPT_DIR/backend"
PORT="${1:-8000}"

# ── Color helpers ─────────────────────────────────────────────────────────────
CYAN='\033[0;36m'; YELLOW='\033[1;33m'; GREEN='\033[0;32m'
RED='\033[0;31m'; GRAY='\033[0;90m'; BOLD='\033[1m'; NC='\033[0m'

print_banner() {
  echo -e "${CYAN}"
  echo "  ╔══════════════════════════════════════════════════════════╗"
  echo "  ║        PyRank 2026 — LAN Host (60+ Concurrent Users)     ║"
  echo "  ╚══════════════════════════════════════════════════════════╝"
  echo -e "${NC}"
}

# ── Detect LAN IP ─────────────────────────────────────────────────────────────
detect_lan_ip() {
  local ip
  # Try ip route first (most reliable on modern Linux)
  ip=$(ip route get 1.1.1.1 2>/dev/null | awk '/src/ {print $7; exit}') \
    || ip=$(hostname -I 2>/dev/null | awk '{print $1}') \
    || ip="127.0.0.1"
  echo "${ip:-127.0.0.1}"
}

# ── Check required commands ───────────────────────────────────────────────────
check_deps() {
  local missing=()
  command -v python3 &>/dev/null || missing+=("python3")
  command -v npm    &>/dev/null || missing+=("npm / Node.js")
  if [[ ${#missing[@]} -gt 0 ]]; then
    echo -e "${RED}[ERROR]${NC} Missing required tools: ${missing[*]}"
    echo "        Install them and re-run this script."
    exit 1
  fi
}

# ── Build frontend if dist is missing or stale ────────────────────────────────
ensure_frontend_build() {
  if [[ ! -f "$FRONTEND_DIR/dist/index.html" ]]; then
    echo -e "${YELLOW}[BUILD]${NC} No production build found — building frontend..."
    cd "$FRONTEND_DIR"
    npm install --prefer-offline --loglevel warn
    npm run build
    cd "$SCRIPT_DIR"
    echo -e "${GREEN}[OK]${NC}    Frontend built successfully."
  else
    echo -e "${GREEN}[OK]${NC}    Frontend production build found."
  fi
}

# ── Main ──────────────────────────────────────────────────────────────────────
main() {
  print_banner
  check_deps

  local LAN_IP
  LAN_IP="$(detect_lan_ip)"

  echo -e "${GRAY}[1/2]${NC} Checking frontend build..."
  ensure_frontend_build

  echo ""
  echo -e "${CYAN}  ┌──────────────────────────────────────────────────────────┐"
  echo -e "  │  ${YELLOW}${BOLD}Connect all systems via browser:${NC}${CYAN}                        │"
  echo -e "  │                                                            │"
  echo -e "  │      ${BOLD}http://${LAN_IP}:${PORT}${NC}${CYAN}                          │"
  echo -e "  │                                                            │"
  echo -e "  │  ${GRAY}Admin: username = admin  |  password = pg123${CYAN}             │"
  echo -e "  └──────────────────────────────────────────────────────────┘"
  echo -e "${NC}"
  echo -e "${GRAY}[2/2]${NC} Starting high-concurrency server on 0.0.0.0:${PORT}..."
  echo -e "       ${GRAY}Press Ctrl+C to stop.${NC}"
  echo ""

  cd "$BACKEND_DIR"
  exec "/home/neko/prog/spidiverse/backend/.venv/bin/python3" -m uvicorn main:app \
    --host 0.0.0.0 \
    --port "${PORT}" \
    --limit-concurrency 500 \
    --backlog 512
}

main "$@"
