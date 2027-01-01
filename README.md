# tinyasr-web — TinyASR 100 % dans le navigateur (WebAssembly)

Démo auto-hébergée de [TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) (Telegram) :
reconnaissance vocale **entièrement côté client**, sans serveur d'inférence ni upload audio.
URL : **https://tinyasr-web.ailab.infocepo.com**

## Rapport avec `amx-community/TinyASR-GGUF`

Mêmes poids (Zipformer2 INT4, 63 M param/pack) dans un autre conteneur :

| | GGUF amx-community | cette démo |
|---|---|---|
| Moteur | audio.cpp (natif : CPU/CUDA/Vulkan/Metal) | moteur WASM officiel TinyASR (Rust → WebAssembly) |
| Format | `.gguf` | `.tzf.gz` (packs originaux Telegram) |
| Navigateur | non (WebGPU WASM audio.cpp = expérimental, TinyASR non validé) | oui — SIMD128 + Relaxed SIMD + threads (SharedArrayBuffer) |
| Licence | GPL-3.0 (conversion) | Apache-2.0 (moteur + poids originaux) |

Le GGUF n'est qu'un reconditionnement des mêmes `.tzf.gz` : la démo embarque donc les
poids **originaux** (Apache-2.0) et le moteur WASM pré-buildé du dépôt amont.

## Contenu

- `web/` — page démo + moteur WASM (4 variantes : SIMD/Relaxed-SIMD × mono/threads),
  copiées de `dkaraush/tinyasr@main` (Apache-2.0). **Patch local** : `fetchModelFile`
  retombe sur Hugging Face pour les packs non embarqués (CORS `*` vérifié sur le CDN HF).
- `models/` — packs embarqués : `fr-de`, `en-ru-uk`, `en-es-it-pt` + helpers
  (`silero_vad.onnx`, `tinylid.bin`, `tinypar.tpar`). Les 35 autres langues se
  téléchargent à la demande depuis HF (une fois, cache navigateur).
- `nginx.conf` — headers **COOP/COEP** (isolation cross-origin → SharedArrayBuffer →
  WASM multithread) ; cache `no-store` HTML, 7 j modèles. `sw.js` (amont) n'est plus
  qu'un repli si les headers venaient à manquer.
- `k8s/` + `deploy.sh` + `build.sh` — déploiement demo1 (nginx image, ingress `public`,
  cert-manager `letsencrypt-prod`).

## Studio

Choix direct de langue ou détection automatique. Le signal du micro anime le canevas ;
les fichiers affichent leurs pics audio. Export TXT, copie et sauvegarde WAV du dernier enregistrement.
La vitesse affichée mesure le traitement du moteur, pas le téléchargement ni le décodage.

## Commandes

```bash
python3 serve.py 8087        # serveur local avec COOP/COEP → http://127.0.0.1:8087/web/
mkdir -p qa && TMPDIR="$PWD/qa" python3.12 qa.py             # QA Playwright : moteur + sélection FR + transcription fichier
bash build.sh 1.1.0          # build+push image via le DinD du cluster (demo1)
bash deploy.sh               # apply k8s/ + rollout + vérif HTTPS/SHA/headers
```

Pour ajouter un pack : déposer le `.tzf.gz` dans `models/`, rebuild, redeploy
(entrées déjà dans la liste `MODELS` de la page).

## Sources & licences

- **Ce dépôt : MIT** pour le code original (studio, visualiseur, déploiement) —
  voir [LICENSE](LICENSE) ; les composants tiers conservent leurs licences,
  détaillées dans [NOTICE](NOTICE).
- Moteur + démo : https://github.com/dkaraush/tinyasr (Apache-2.0)
- Poids : https://huggingface.co/TelegramMessenger/TinyASR (Apache-2.0)
- Conversion GGUF (non utilisée ici) : https://huggingface.co/amx-community/TinyASR-GGUF (GPL-3.0)
- VAD : Silero (MIT)