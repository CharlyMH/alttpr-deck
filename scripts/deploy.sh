#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 deck@<STEAM-DECK-IP> [remote_path]"
  echo "Example: $0 deck@steamdeck.local"
  exit 1
fi

REMOTE_HOST="$1"
REMOTE_DIR="${2:-/home/deck/alttpr-deck}"
LOCAL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SSH_SOCK="/tmp/alttpr-deck-ssh-$$.sock"
SSH_OPTS=(-o ControlMaster=auto -o "ControlPath=${SSH_SOCK}" -o ControlPersist=120)

cleanup() {
  ssh -O exit -o "ControlPath=${SSH_SOCK}" "$REMOTE_HOST" >/dev/null 2>&1 || true
  rm -f "$SSH_SOCK"
}
trap cleanup EXIT

echo "==> Connecting to ${REMOTE_HOST} and preparing ${REMOTE_DIR} ..."
ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "mkdir -p '$REMOTE_DIR'"

echo "==> Syncing ALTTPR Deck to ${REMOTE_HOST}:${REMOTE_DIR} ..."
rsync -avz --delete \
  -e "ssh -o ControlPath=${SSH_SOCK}" \
  --exclude '.git/' \
  --exclude '.venv/' \
  --exclude 'data/' \
  --exclude '__pycache__/' \
  --exclude '.pytest_cache/' \
  --exclude 'vendor/alttptracker/.git/' \
  --exclude 'vendor/alttptracker/tracker.zip' \
  --exclude 'vendor/ALttPDoorRandomizer/.git/' \
  "$LOCAL_DIR/" "${REMOTE_HOST}:${REMOTE_DIR}/"

echo "==> Running remote setup on Steam Deck..."
ssh "${SSH_OPTS[@]}" -t "$REMOTE_HOST" "bash '${REMOTE_DIR}/scripts/setup-steamdeck.sh'"
