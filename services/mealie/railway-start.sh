#!/bin/bash
# railway-start: Mealie with its default admin login replaced before serving.
#
# On a fresh volume Mealie starts on 127.0.0.1 only; railway_admin.py signs in
# with Mealie's built-in default login and sets the e-mail, name and password
# from MEALIE_ADMIN_*, then Mealie restarts on PORT. A marker on the volume
# skips this on later boots (repeated failed logins would lock the account).
# Any failure exits before the public port opens, so Railway restarts it.
set -Euo pipefail
readonly SETUP_PORT=3999
readonly MARKER=/app/data/.railway-admin-done

log() { printf '[railway-start] %s\n' "$*" >&2; }

PORT="${PORT:-9000}"
if [[ ! "$PORT" =~ ^[1-9][0-9]{0,4}$ ]] || (( PORT > 65535 )) || (( PORT == SETUP_PORT )); then
  log "WARNING: PORT '${PORT}' is not usable. Using 9000."
  PORT=9000
fi
mkdir -p /app/data
rm -rf /app/data/lost+found
if command -v mountpoint > /dev/null 2>&1 && ! mountpoint -q /app/data; then
  log "WARNING: /app/data is not a mounted volume. Recipe images are lost on every redeploy."
fi

if [[ ! -e "$MARKER" ]]; then
  log "First start: setting the admin on a private port."
  API_HOST=127.0.0.1 HOST=127.0.0.1 API_PORT="$SETUP_PORT" /app/run.sh > /tmp/railway-setup.log 2>&1 &
  pid=$!
  ready=0
  for (( i = 0; i < 300; i++ )); do
    if curl -fsS --max-time 3 -o /dev/null "http://127.0.0.1:${SETUP_PORT}/api/app/about" 2> /dev/null; then ready=1; break; fi
    kill -0 "$pid" 2> /dev/null || break
    sleep 1
  done
  status=1
  if (( ready )); then
    /opt/mealie/bin/python /usr/local/lib/railway_admin.py "http://127.0.0.1:${SETUP_PORT}" && status=0
  else
    tail -n 40 /tmp/railway-setup.log >&2
    log "ERROR: Mealie did not start on the private port (database not ready?)."
  fi
  kill "$pid" 2> /dev/null || true
  pkill -TERM -f "mealie" 2> /dev/null || true
  wait "$pid" 2> /dev/null || true
  for (( i = 0; i < 30; i++ )); do
    curl -s --max-time 2 -o /dev/null "http://127.0.0.1:${SETUP_PORT}/" 2> /dev/null || break
    sleep 1
  done
  if (( status != 0 )); then
    log "Exiting so Railway restarts the service; the public port was never opened."
    sleep 5
    exit 1
  fi
  touch "$MARKER"
fi
unset MEALIE_ADMIN_PASSWORD

export API_PORT="$PORT" HOST="${HOST:-0.0.0.0}"
log "Starting Mealie on port ${PORT}."
exec /app/run.sh
