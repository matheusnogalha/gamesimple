# Nos olhos dos outros: a primeira vila

Jogo isométrico em tempo real. O poder da moça é o que cada pessoa pensa dela, e só vale enquanto essa pessoa está olhando. A lógica toda é em Blood; a página pinta, toca e lê os controles.

## Montar

    ferramentas/montar.sh      # gera site/index.html ao lado das imagens
    blood test                 # regras da vila

## Trocar uma imagem

1. Ponha `arte/trocas/<nome>.svg` (ou `.png`, `.webp`). Os nomes estão em `arte/figuras.json`: `moca0` a `moca4`, `moca_c0` a `moca_c4` (de costas), `r_ferreiro`, `v0` a `v3` (as versões) e assim por diante.
2. Rode `python3 arte/preparar.py` (precisa de numpy, scipy e pillow) e depois `ferramentas/montar.sh`.

A figura entra na mesma altura da antiga, com os pés no mesmo lugar. Para refazer cenários ou folhas inteiras, troque os arquivos de `arte/fonte`.

## Onde está cada coisa

- `jogo.blood`: estado, conversas e escolhas
- `vila.blood`: andar, olhares, versões, perseguição, guarda, boato e portão
- `historia.blood`: todas as falas
- `tela.blood`: o que aparece na tela
- `mapa.blood`: onde dá para passar, gerado por `arte/preparar.py`
