# TinyASR WebAssembly demo — site statique (nginx) avec packs de langue embarqués.
# Contexte : racine du repo (web/ + models/ + nginx.conf).
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY web/ /usr/share/nginx/html/
COPY models/ /usr/share/nginx/html/models/
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -qO /dev/null http://127.0.0.1/ || exit 1