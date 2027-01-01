#!/usr/bin/env python3
"""Serveur local de test avec les headers COOP/COEP (équivalent nginx).

Usage : python3 serve.py [PORT]   puis ouvrir http://127.0.0.1:PORT/web/
"""
import http.server
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8087


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()

    def guess_type(self, path):
        if path.endswith(".wasm"):
            return "application/wasm"
        return super().guess_type(path)


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()