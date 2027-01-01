#!/usr/bin/env python3
"""QA local : démo TinyASR WASM — moteur, sélection FR, transcription d'un fichier.

Usage : python3.12 qa.py   (serve.py doit tourner sur le port 8087)
"""
import os
import sys
import time

from playwright.sync_api import sync_playwright

URL = os.getenv("QA_URL", "http://127.0.0.1:8087/web/")
AUDIO = os.path.join(os.path.dirname(__file__), "test-data", "sample_fr_hibiki_intro.mp3")
QA_DIR = os.path.join(os.path.dirname(__file__), "qa")
os.makedirs(QA_DIR, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.environ.get("CHROME", "/snap/bin/chromium"),
        args=["--no-sandbox"],
    )
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: print("[console]", m.type, m.text[:160]) if m.type == "error" else None)

    page.goto(URL, wait_until="domcontentloaded")

    # 1. Engine ready : l'input fichier s'active quand le WASM est initialisé.
    page.wait_for_function("!document.getElementById('file').disabled", timeout=120_000)
    info = page.evaluate(
        """() => ({
            status: document.getElementById('status').textContent,
            iso: self.crossOriginIsolated,
            sab: typeof SharedArrayBuffer === 'function',
            hwConcurrency: navigator.hardwareConcurrency,
            nModels: document.querySelectorAll('#model option').length,
            modelValue: document.getElementById('model').value,
        })"""
    )
    print("ENGINE:", info)

    # 2. Pack français + langue fr.
    page.evaluate(
        """() => {
            const sel = document.getElementById('model');
            const idx = MODELS.findIndex(m => m.file === 'fr-de.tzf');
            sel.value = String(idx);
            sel.dispatchEvent(new Event('change', {bubbles: true}));
            const lang = document.getElementById('lang');
            lang.value = 'fr';
            lang.dispatchEvent(new Event('change', {bubbles: true}));
            return {idx, lang: lang.value};
        }"""
    )
    print("SELECTED:", page.evaluate("() => ({model: document.getElementById('model').selectedOptions[0].textContent, lang: document.getElementById('lang').value})"))

    # 3. Upload du fichier audio.
    t0 = time.time()
    page.set_input_files("#file", AUDIO)
    print("uploaded", AUDIO, os.path.getsize(AUDIO), "bytes")

    # 4. Attente du texte (le pack fr-de ~32 Mo se décompresse puis infère).
    page.wait_for_function(
        """() => {
            const t = document.getElementById('out').textContent.trim();
            return t && !t.startsWith('Transcript appears');
        }""",
        timeout=240_000,
    )
    elapsed = time.time() - t0
    text = page.evaluate("() => document.getElementById('out').innerText")
    status = page.evaluate("() => document.getElementById('status').textContent")
    print(f"TRANSCRIBED in {elapsed:.1f}s | status: {status}")
    print("--- OUTPUT ---")
    print(text.strip()[:2000])
    print("--- END ---")
    page.screenshot(path=os.path.join(QA_DIR, "transcribed.png"), full_page=True)
    print("errors:", errors[:5])
    assert not errors, f"page errors: {errors}"
    browser.close()
print("QA OK")