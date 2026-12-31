# O vale que acorda

Jogo de plataforma e culinária, com a lógica toda em [Blood](https://github.com/anomalyco/blood) e uma página que só pinta, toca e lê o teclado.

## Montar

    python3 -m pip install numpy pillow
    ferramentas/montar.sh      # gera site/index.html, um arquivo só

A arte é pintada por código. Depois de mudar o mapa ou uma figura: `python3 arte/pintar.py` (ou só uma parte, como `python3 arte/pintar.py terreno`).

## Onde está cada coisa

| Arquivo | O que faz |
| --- | --- |
| `arte/mapa.py` | O mapa do vale, em blocos. Gera `mapa.blood`. |
| `arte/pintar.py` | Céus, gigante, terreno e figuras. |
| `jogo.blood` | Estado e ordem dos dias. |
| `vale.blood` | Corpo, máscaras, ingredientes e a fome. |
| `mesa.blood` | O jantar e o que ele muda amanhã. |
| `historia.blood` | Todas as falas. |
| `tela.blood` | Lista de comandos de desenho. |
| `web.blood` | Ponte com o navegador. |
| `pagina/modelo.html` | Pintura, som, música e teclado. |

O protótipo anterior, a cozinha na masmorra, está no commit `cc832d8`.
