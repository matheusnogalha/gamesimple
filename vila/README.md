# Nos olhos dos outros: a primeira vila

Jogo isométrico em tempo real. O poder da moça é o que cada pessoa pensa dela, e só vale enquanto essa pessoa está olhando. A lógica toda é em Blood; a página pinta, toca e lê os controles.

O portão tem duas travas, uma fechadura e uma trave. Cada uma cede de três jeitos, conforme quem se lembra dela e como, e há um décimo jeito que derruba as duas. Quem ela repara, sem ser vista, passa a ter outro assunto, e cada pessoa tem um rosto de boato e outro de lembrança verdadeira. A partida se guarda sozinha no navegador.

## Montar

    ferramentas/montar.sh      # gera site/index.html ao lado das imagens
    blood test                 # regras da vila

## Trocar uma imagem

1. Ponha `arte/trocas/<nome>.svg` (ou `.png`, `.webp`). Os nomes estão em `arte/figuras.json`: `moca0` a `moca4`, `moca_c0` a `moca_c4` (de costas), `r_ferreiro`, `v0` a `v3` (as versões) e assim por diante.
2. Rode `python3 arte/preparar.py` (precisa de numpy, scipy e pillow) e depois `ferramentas/montar.sh`.

A figura entra na mesma altura da antiga, com os pés no mesmo lugar. Para refazer cenários ou folhas inteiras, troque os arquivos de `arte/fonte`.

## Trocar um som

Troque o MP3 de mesmo nome em `som/` e monte de novo. A origem e a licença de cada um estão em `som/CREDITOS.md`. Se um arquivo faltar, a página usa um som sintetizado.

## Onde está cada coisa

- `jogo.blood`: estado, conversas e escolhas
- `vila.blood`: andar, olhares, versões, perseguição, guarda, boato e portão
- `historia.blood`: todas as falas
- `tela.blood`: o que aparece na tela
- `guarda.blood`: guardar e repor a partida
- `mapa.blood`: onde dá para passar, gerado por `arte/preparar.py`
