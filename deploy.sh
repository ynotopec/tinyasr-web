#!/usr/bin/env bash
# deploy.sh — déploie tinyasr-web sur demo1 (idempotent) et vérifie le HTTPS servi.
# Usage : bash deploy.sh
set -euo pipefail
NS=demo1
HERE="$(cd "$(dirname "$0")" && pwd)"
HOST=tinyasr-web.ailab.infocepo.com
export PATH="$PATH:/snap/bin:$HOME/.local/bin"

command -v kubectl >/dev/null || { echo "kubectl introuvable" >&2; exit 1; }

echo "==> 1/3 apply manifests"
kubectl -n "$NS" apply -f "$HERE/k8s/"
kubectl -n "$NS" rollout status deploy/tinyasr-web --timeout=180s

echo "==> 2/3 certificat TLS (cert-manager : secret émis après challenge HTTP-01)"
for i in $(seq 1 45); do
  if kubectl -n "$NS" get secret tinyasr-web-tls >/dev/null 2>&1; then echo "secret tinyasr-web-tls présent"; break; fi
  sleep 4
done
kubectl -n "$NS" get secret tinyasr-web-tls >/dev/null 2>&1 || echo "AVERTISSEMENT : secret TLS absent après 3 min (challenge HTTP-01 en cours ?)" >&2

echo "==> 3/3 vérification HTTPS + parité SHA + headers"
LOCAL_SHA=$(sha256sum "$HERE/web/index.html" | cut -d' ' -f1)
for i in 1 2 3 4 5; do
  LIVE_SHA=$(curl -sS --max-time 10 "https://$HOST/" | sha256sum | cut -d' ' -f1) || true
  if [[ "$LIVE_SHA" == "$LOCAL_SHA" ]]; then break; fi
  sleep 4
done
[[ "$LIVE_SHA" == "$LOCAL_SHA" ]] || { echo "ÉCHEC parité SHA : local=$LOCAL_SHA live=$LIVE_SHA" >&2; exit 1; }
HEADERS=$(curl -sSI --max-time 10 "https://$HOST/" | tr -d '\r')
grep -qi "cross-origin-opener-policy: same-origin" <<<"$HEADERS" || { echo "ÉCHEC : header COOP absent" >&2; exit 1; }
grep -qi "cross-origin-embedder-policy: require-corp" <<<"$HEADERS" || { echo "ÉCHEC : header COEP absent" >&2; exit 1; }
grep -qi "content-security-policy:" <<<"$HEADERS" || { echo "ÉCHEC : header CSP absent" >&2; exit 1; }
grep -qi "x-content-type-options: nosniff" <<<"$HEADERS" || echo "AVERTISSEMENT : nosniff absent" >&2
grep -qi "cache-control: no-store" <<<"$HEADERS" || echo "AVERTISSEMENT : Cache-Control no-store absent du HTML" >&2
echo "OK — https://$HOST sert le bon index.html (SHA $LOCAL_SHA), COOP/COEP présents."