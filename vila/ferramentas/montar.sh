#!/bin/sh
# Compila a vila em Blood para WebAssembly e monta site/index.html ao lado das imagens.
# As imagens saem de arte/preparar.py; rode-o antes, depois de mudar arte/fonte ou arte/trocas.
set -eu
cd "$(dirname "$0")/.."
[ -f site/praca.webp ] || python3 arte/preparar.py
mkdir -p site/som && cp som/*.mp3 site/som/
blood build vila.root --target wasm32-unknown-unknown --emit cdylib -o site/vila.wasm
python3 - <<'PY'
import base64, pathlib
le = lambda p: pathlib.Path(p).read_text(encoding='utf-8')
s = le('pagina/modelo.html').replace('%%WASM%%', base64.b64encode(pathlib.Path('site/vila.wasm').read_bytes()).decode())
s = s.replace('%%ARTE%%', le('arte/figuras.json')).replace('%%NOTA%%', le('pagina/nota.js'))
pathlib.Path('site/index.html').write_text(s, encoding='utf-8')
PY
[ "${GUARDA_WASM:-}" ] || rm site/vila.wasm
echo "Pronto: site/index.html"
