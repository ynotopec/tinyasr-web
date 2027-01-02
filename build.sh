#!/usr/bin/env bash
# build.sh — construit et pousse l'image de la démo TinyASR WASM via le DinD du cluster.
# Usage : bash build.sh [TAG]   (défaut : 1.2.0)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TAG="${1:-1.2.0}"
CLI="$HOME/work/docker-build/docker-build-cli.sh"
export KUBE_NAMESPACE=demo1

[[ -f "$HERE/Dockerfile" ]] || { echo "Dockerfile manquant" >&2; exit 1; }
# Contexte propre : exclut .git (race avec les ops git), test-data, qa, __pycache__.
CTX="$(mktemp -d /tmp/tinyasr-ctx.XXXXXX)"
trap 'rm -rf "$CTX"' EXIT
rsync -a --exclude .git --exclude test-data --exclude qa --exclude __pycache__ "$HERE/" "$CTX/"
echo "==> build tinyasr-web:$TAG (contexte $CTX, ~105 Mo)"
"$CLI" build "tinyasr-web:$TAG" "$CTX"
echo "==> push registry:5000/tinyasr-web:$TAG"
"$CLI" push "tinyasr-web:$TAG"
echo "==> catalogue registry"
"$CLI" registry | grep -i tinyasr || { echo "image absente du catalogue !" >&2; exit 1; }
echo "OK — image registry.demo1.ailab.infocepo.com/tinyasr-web:$TAG"