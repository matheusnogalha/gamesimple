# Cozinha dos monstros

Protótipo de um jogo em que você caça ingredientes vivos numa masmorra, volta antes do gongo do jantar e cozinha para monstros. As regras são escritas em [Blood](https://github.com/anomalyco/blood) e rodam no navegador por WebAssembly.

Para jogar, abra `site/index.html` no navegador do computador.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `panela.blood` | Ingredientes, receitas e a conta do sabor |
| `jogo.blood` | Caçada, jantar, compra da faca e noites |
| `tela.blood` | O que aparece em cada tela, como comandos de desenho |
| `web.blood` | Ponte entre o jogo e o navegador |
| `jogo_tests.blood` | Testes das regras, com um robô que joga a caçada |
| `pagina/modelo.html` | Página que pinta os comandos, toca os sons e lê teclado e mouse |

## Mexer no jogo

Precisa do Blood 0.0.28, Clang 16 ou mais novo, `wasm-ld` e Python 3.

```sh
blood test
./ferramentas/montar.sh   # recria site/index.html
```

O Blood ainda é pré-alfa e muda sem manter compatibilidade, então use a versão 0.0.28 ou migre com `blood rewrite`.
