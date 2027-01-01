#!/usr/bin/env python3
"""Vérifie le fallback HF d'un pack non embarqué (en-km) sur l'URL live.

Lit uniquement le premier chunk (puis cancel) : prouve la chaîne
404 local → HF 302 → CDN 200 + CORS sous COEP, sans télécharger les 30 Mo.
"""
from playwright.sync_api import sync_playwright

URL = "https://tinyasr-web.ailab.infocepo.com/"
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/snap/bin/chromium", args=["--no-sandbox"])
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_function("!document.getElementById('file').disabled", timeout=120_000)
    res = page.evaluate(
        """async () => {
            const r = await fetchModelFile('../models/en-km.tzf');
            const reader = r.body.getReader();
            const {value} = await reader.read();
            reader.cancel();
            return {ok: r.ok, status: r.status, url: r.url.slice(0, 60),
                    magic: value ? [value[0], value[1]] : null};
        }"""
    )
    print("FALLBACK:", res)
    assert res["ok"] and res["magic"] == [31, 139], f"échec fallback: {res}"
    browser.close()
print("FB OK — pack non embarqué récupéré depuis HF (magic gzip 1f 8b)")