#!/bin/sh
# Compila o jogo em Blood para WebAssembly e coloca tudo num arquivo só: site/index.html
set -eu
cd "$(dirname "$0")/.."
mkdir -p site
blood build cozinha.root --target wasm32-unknown-unknown --emit cdylib -o site/jogo.wasm
python3 - <<'PY'
import base64, pathlib
wasm = base64.b64encode(pathlib.Path('site/jogo.wasm').read_bytes()).decode()
modelo = pathlib.Path('pagina/modelo.html').read_text(encoding='utf-8')
pathlib.Path('site/index.html').write_text(modelo.replace('%%WASM%%', wasm), encoding='utf-8')
PY
rm site/jogo.wasm
echo "Pronto: site/index.html"
