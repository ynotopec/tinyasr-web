#!/usr/bin/env python3
"""Serveur local de test avec les en-têtes de sécurité (équivalent nginx).

Lit `security-headers.conf` (source unique de vérité, même fichier que l'image)
pour rejouer CSP/COOP/COEP/nosniff/… localement — la QA Playwright valide donc
que l'app tourne bien sous CSP avant tout build/déploiement.

Usage : python3 serve.py [PORT]   puis ouvrir http://127.0.0.1:PORT/web/
"""
import http.server
import re
import sys
from pathlib import Path

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8087
HERE = Path(__file__).resolve().parent

# Parse `add_header Name "value" always;` depuis le snippet nginx (source unique).
SECURITY_HEADERS = []
_conf = HERE / "security-headers.conf"
if _conf.exists():
    SECURITY_HEADERS = re.findall(r'add_header\s+(\S+)\s+"([^"]*)"\s+always;', _conf.read_text())


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for name, value in SECURITY_HEADERS:
            self.send_header(name, value)
        super().end_headers()

    def guess_type(self, path):
        if path.endswith(".wasm"):
            return "application/wasm"
        return super().guess_type(path)


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()