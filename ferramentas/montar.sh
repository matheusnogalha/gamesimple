#!/bin/sh
# Compila o jogo em Blood para WebAssembly e coloca tudo num arquivo só: site/index.html
# A arte sai de arte/pintar.py; rode-o antes, na primeira vez ou depois de mudar o mapa.
set -eu
cd "$(dirname "$0")/.."
mkdir -p site
python3 arte/mapa.py
[ -f arte/saida/terreno.png ] || python3 arte/pintar.py
blood build cozinha.root --target wasm32-unknown-unknown --emit cdylib -o site/jogo.wasm
python3 - <<'PY'
import base64, json, pathlib
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
arte = {p.stem: b64(p) for p in sorted(pathlib.Path('arte/saida').glob('*.png'))}
s = pathlib.Path('pagina/modelo.html').read_text(encoding='utf-8')
s = s.replace('%%WASM%%', b64('site/jogo.wasm')).replace('%%ARTE%%', json.dumps(arte)).replace('%%FIGS%%', pathlib.Path('arte/saida/figuras.json').read_text())
pathlib.Path('site/index.html').write_text(s, encoding='utf-8')
PY
[ "${GUARDA_WASM:-}" ] || rm site/jogo.wasm
echo "Pronto: site/index.html"
