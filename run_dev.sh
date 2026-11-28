#!/usr/bin/env bash
# =============================================================================
#   PyRank 2026 - Development Mode Launcher (Linux)
#   Runs backend (FastAPI/uvicorn) + frontend (Vite HMR) simultaneously
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
BACKEND_DIR="$SCRIPT_DIR/backend"
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"

CYAN='\033[0;36m'; YELLOW='\033[1;33m'; GREEN='\033[0;32m'
RED='\033[0;31m'; GRAY='\033[0;90m'; BOLD='\033[1m'; NC='\033[0m'

cleanup() {
  echo -e "\n${YELLOW}[STOP]${NC} Shutting down all processes..."
  kill 0  # kill entire process group
}
trap cleanup INT TERM EXIT

print_banner() {
  echo -e "${CYAN}"
  echo "  ╔══════════════════════════════════════════════════════════╗"
  echo "  ║           PyRank 2026 — Development Mode                 ║"
  echo "  ╚══════════════════════════════════════════════════════════╝"
  echo -e "${NC}"
}

check_deps() {
  local missing=()
  command -v python3 &>/dev/null || missing+=("python3")
  command -v npm    &>/dev/null || missing+=("npm / Node.js")
  if [[ ${#missing[@]} -gt 0 ]]; then
    echo -e "${RED}[ERROR]${NC} Missing required tools: ${missing[*]}"
    exit 1
  fi
}

main() {
  print_banner
  check_deps

  # Install frontend deps if needed
  if [[ ! -d "$FRONTEND_DIR/node_modules" ]]; then
    echo -e "${YELLOW}[NPM]${NC}  Installing frontend dependencies..."
    cd "$FRONTEND_DIR" && npm install --prefer-offline --loglevel warn
    cd "$SCRIPT_DIR"
  fi

  echo -e "${GREEN}[INFO]${NC} Backend  → http://localhost:${BACKEND_PORT}"
  echo -e "${GREEN}[INFO]${NC} Frontend → http://localhost:${FRONTEND_PORT}  (HMR enabled)"
  echo -e "${GRAY}       Press Ctrl+C to stop both servers.${NC}"
  echo ""

  # Start backend in background
  (
    cd "$BACKEND_DIR"
    echo -e "${CYAN}[BACKEND]${NC} Starting uvicorn on port ${BACKEND_PORT}..."
    "/home/neko/prog/spidiverse/backend/.venv/bin/python3" -m uvicorn main:app \
      --host 127.0.0.1 \
      --port "${BACKEND_PORT}" \
      --reload \
      --log-level info
  ) &

  # Small delay so backend can bind before Vite starts
  sleep 1

  # Start Vite dev server in foreground (so Ctrl+C is natural)
  (
    cd "$FRONTEND_DIR"
    echo -e "${CYAN}[FRONTEND]${NC} Starting Vite dev server on port ${FRONTEND_PORT}..."
    npm run dev -- --port "${FRONTEND_PORT}"
  ) &

  # Wait for all background jobs
  wait
}

main "$@"
