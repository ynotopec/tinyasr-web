#!/usr/bin/env bash
# build.sh — construit et pousse l'image de la démo TinyASR WASM via le DinD du cluster.
# Usage : bash build.sh [TAG]   (défaut : 1.0.0)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TAG="${1:-1.0.0}"
CLI="$HOME/work/docker-build/docker-build-cli.sh"
export KUBE_NAMESPACE=demo1

[[ -f "$HERE/Dockerfile" ]] || { echo "Dockerfile manquant" >&2; exit 1; }
echo "==> build tinyasr-web:$TAG (contexte $HERE, ~105 Mo)"
"$CLI" build "tinyasr-web:$TAG" "$HERE"
echo "==> push registry:5000/tinyasr-web:$TAG"
"$CLI" push "tinyasr-web:$TAG"
echo "==> catalogue registry"
"$CLI" registry | grep -i tinyasr || { echo "image absente du catalogue !" >&2; exit 1; }
echo "OK — image registry.demo1.ailab.infocepo.com/tinyasr-web:$TAG"