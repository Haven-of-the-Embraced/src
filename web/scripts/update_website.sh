#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WEB_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# Load optional web/.env overrides for cron and non-interactive SSH runs
if [ -f "$WEB_DIR/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  source "$WEB_DIR/.env"
  set +a
fi

# Optional log file redirection (set NO_LOGFILE=1 or LOGFILE="" to log to stdout)
if [ "${NO_LOGFILE:-0}" != "1" ]; then
  LOGFILE="${LOGFILE-$WEB_DIR/update_website.log}"
  if [ -n "$LOGFILE" ]; then
    exec >> "$LOGFILE" 2>&1
  fi
fi

echo "=========================================="
echo "Starting website update: $(date)"
echo "=========================================="

# 1. Parse live help files
echo "[1/4] Parsing live help files..."
python3 "$SCRIPT_DIR/parse_help.py"

# 2. Compile wiki data structure
echo "[2/4] Compiling wiki data..."
python3 "$SCRIPT_DIR/compile_wiki.py"

# 3. Build Next.js application
echo "[3/4] Rebuilding Next.js application..."
cd "$WEB_DIR"
npm run build

# 4. Restart PM2 web server
if [ "${SKIP_PM2:-0}" = "1" ]; then
  echo "[4/4] Skipping PM2 restart (SKIP_PM2=1)."
else
  echo "[4/4] Restarting PM2 process..."
  # Ensure Node and PM2 are in PATH when executed via cron or SSH
  NVM_BIN=""
  if [ -d "$HOME/.nvm/versions/node" ]; then
    LATEST_NVM="$(ls "$HOME/.nvm/versions/node" 2>/dev/null | tail -n 1 || true)"
    if [ -n "$LATEST_NVM" ]; then
      NVM_BIN=":$HOME/.nvm/versions/node/$LATEST_NVM/bin"
    fi
  fi
  export PATH="$PATH:/usr/local/bin:/usr/bin${NVM_BIN}"
  PM2_APP_NAME="${PM2_APP_NAME:-havenmud-web}"
  pm2 restart "$PM2_APP_NAME" --update-env
fi

echo "Website update completed successfully at $(date)"
echo ""
