#!/usr/bin/env bash
set -euo pipefail
: "${VNC_PASSWORD:?VNC_PASSWORD is required; set it in .env}"
if [ "${#VNC_PASSWORD}" -lt 6 ]; then
  echo "VNC_PASSWORD must contain at least 6 characters." >&2
  exit 1
fi
AUTH_FILE="$(mktemp /tmp/x11vnc-auth.XXXXXX)"
chmod 600 "$AUTH_FILE"
cleanup() { rm -f "$AUTH_FILE"; }
trap cleanup EXIT INT TERM
x11vnc -storepasswd "$VNC_PASSWORD" "$AUTH_FILE" >/dev/null
unset VNC_PASSWORD
exec x11vnc -display :99 -rfbauth "$AUTH_FILE" -rfbport 5901 -localhost -forever -shared -noxdamage -repeat
