#!/bin/sh
set -eu
REPO_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
case "${TRUSTED_PROXY_IPS:-}" in
  *\**|*' '*|*';'*) echo "Invalid trusted proxy configuration" >&2; exit 1 ;;
esac
if [ -n "${TRUSTED_PROXY_IPS:-}" ]; then
  exec uvicorn app.main:app --app-dir "$REPO_ROOT/backend" --host 0.0.0.0 --port "${PORT:-10000}" --workers 1 \
    --no-access-log --proxy-headers --forwarded-allow-ips "$TRUSTED_PROXY_IPS"
fi
exec uvicorn app.main:app --app-dir "$REPO_ROOT/backend" --host 0.0.0.0 --port "${PORT:-10000}" --workers 1 \
  --no-access-log --no-proxy-headers
