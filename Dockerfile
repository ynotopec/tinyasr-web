# TinyASR WebAssembly demo — site statique (nginx NON-ROOT) avec packs de langue embarqués.
# Contexte : racine du repo (web/ + models/ + nginx.conf + security-headers.conf).
# Image unprivileged : tourne en uid 101 (nginx), écoute sur 8080, pas de root.
FROM nginxinc/nginx-unprivileged:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY security-headers.conf /etc/nginx/security-headers.conf
COPY web/ /usr/share/nginx/html/
COPY models/ /usr/share/nginx/html/models/
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO /dev/null http://127.0.0.1:8080/ || exit 1