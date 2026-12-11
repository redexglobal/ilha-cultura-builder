#!/usr/bin/env bash
# Deploy da Ilha da Cultura Builder: rsync p/ VPS + pm2 + Caddy (idempotente).
# Uso: bash deploy.sh   (VPS_HOST para trocar de servidor, padrão kairos-maestro)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
HOST="${VPS_HOST:-kairos-maestro}"
DEST="/root/ilha-cultura-builder"

echo "== rsync $AQUI -> $HOST:$DEST"
rsync -a --delete --exclude .git "$AQUI/" "$HOST:$DEST/"

echo "== pm2"
ssh "$HOST" "cd $DEST && (pm2 describe ilha-cultura-builder >/dev/null 2>&1 \
  && pm2 restart ilha-cultura-builder --update-env \
  || pm2 start server.mjs --name ilha-cultura-builder) && pm2 save >/dev/null"

echo "== caddy (domínio idempotente)"
ssh "$HOST" "grep -q 'builders.kairosdigital.space' /etc/caddy/Caddyfile || { \
  cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-ilha-cb; \
  printf '\nbuilders.kairosdigital.space {\n  reverse_proxy 127.0.0.1:8796\n}\n' >> /etc/caddy/Caddyfile; }"
ssh "$HOST" "caddy reload --config /etc/caddy/Caddyfile >/dev/null 2>&1 || systemctl reload caddy >/dev/null 2>&1 || true"

echo "== health"
ssh "$HOST" "curl -s localhost:8796/health; echo"
echo "Ilha: https://builders.kairosdigital.space"