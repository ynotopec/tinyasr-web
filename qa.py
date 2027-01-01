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
        args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"],
    )
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: (print(e),errors.append(str(e))))
    page.on("console", lambda m: print("[console]", m.type, m.text[:160]) if m.type == "error" else None)

    page.goto(URL, wait_until="domcontentloaded")

    page.set_default_timeout(12000)
    page.wait_for_selector('#importer:enabled',timeout=45000)
    assert page.evaluate('crossOriginIsolated')
    for w in [1280,320,390]:
        page.set_viewport_size(dict(width=w,height=880))
        page.wait_for_timeout(150)
        page.screenshot(path=f'qa/{w}.png',full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.select_option('#language','fr')
    page.set_input_files('#file',AUDIO)
    page.wait_for_function("document.querySelector('#status').textContent.startsWith('Terminé')",timeout=90000)
    print(page.inner_text('#status'),page.inner_text('#engine'),page.inner_text('#count'),page.inner_text('#out')[:120])
    assert 'bonjour' in page.inner_text('#out').lower()
    page.screenshot(path='qa/result.png',full_page=True)
    with page.expect_download() as dl: page.click('#txt')
    assert dl.value.path().read_text()==page.inner_text('#out').strip()
    page.context.grant_permissions(['clipboard-read','clipboard-write']);page.click('#copy');page.wait_for_selector('#toast');assert page.inner_text('#toast')=='Texte copié';print('copie OK')
    page.once('dialog',lambda d:d.accept());page.click('#clear')
    assert page.is_disabled('#copy')
    page.click('#mic');page.wait_for_selector('#mic.on');page.wait_for_timeout(1300);page.click('#mic')
    page.wait_for_selector('#save');print('micro simulé OK')
    assert not errors,errors
    browser.close()
