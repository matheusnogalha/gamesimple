"""O mapa do vale, em blocos de 16 pixels. Gera mapa.blood e é lido por arte/pintar.py."""
import pathlib
T = 16
LARG, ALT = 200, 27
# x, y, largura, altura
SOLIDOS = [
    (-2, 0, 2, 27), (200, 0, 2, 27),
    # a carroça e o campo
    (0, 20, 54, 7), (13, 17, 4, 1), (20, 15, 4, 1), (27, 13, 3, 1),
    # as raízes: túnel baixo e poço por dentro
    (40, 7, 5, 12), (45, 7, 3, 2), (48, 7, 6, 4), (51, 11, 3, 3), (48, 14, 6, 5),
    # a vila
    (54, 20, 30, 7), (60, 17, 4, 1), (67, 15, 4, 1), (72, 18, 3, 2),
    # a pedreira: parede rachada, teto baixo, porão
    (77, 0, 9, 14), (84, 20, 2, 1), (89, 20, 11, 1), (84, 24, 10, 3), (94, 21, 6, 6), (83, 21, 1, 6), (88, 22, 1, 2), (92, 17, 3, 1),
    # o lago de sal e as costelas
    (103, 18, 2, 9), (111, 17, 2, 10), (121, 7, 6, 1), (124, 18, 1, 9),
    # a subida do chifre
    (128, 20, 24, 7), (133, 17, 4, 1), (139, 14, 4, 1), (145, 17, 3, 3),
    # além da porta: as três juntas
    (152, 20, 22, 7), (155, 0, 8, 19), (165, 0, 7, 14), (187, 12, 13, 15),
]
RACHADAS = [(79, 14, 2, 6), (86, 20, 3, 1), (168, 14, 2, 6)]
PORTA = (150, 0, 2, 20)
VENTOS = [(116, 5, 3, 20), (178, 8, 4, 17)]
AGUAS = [(100, 23, 28, 4), (174, 23, 13, 4)]
# tipo 0 cogumelo, 1 brasa, 2 mel; +3 é raro
ITENS = [
    (0, 11, 19), (0, 14.5, 16), (2, 21.5, 14), (0, 25, 19), (2, 28.5, 12), (0, 33, 19), (0, 36, 19), (0, 43, 19.6), (0, 51, 19.6),
    (3, 46.5, 15), (5, 50.2, 13), (1, 57, 19), (2, 61.5, 16), (1, 66, 19), (2, 69, 14), (1, 75, 19), (2, 73.5, 17),
    (1, 82, 19), (4, 85.5, 23), (1, 90.5, 19), (4, 92.5, 23), (2, 93.5, 16), (0, 97, 19),
    (2, 104, 17), (2, 108.5, 13), (2, 112, 16), (5, 117.5, 9), (5, 122, 6), (0, 124.5, 17), (1, 130, 19), (2, 135, 16), (3, 141, 13), (1, 143, 19), (0, 148, 19),
]
LEMBRANCAS = [(49.5, 13), (90.5, 23.3), (125.5, 6)]
ENCONTROS = [(31, 19.9), (63.5, 19.9), (97.5, 19.9)]
OLHO = (195, 11.9)
CARROCA = (6, 19.9)

def ret(r): return 'Ret { x: %.1f, y: %.1f, w: %.1f, h: %.1f }' % tuple(v * T for v in r)
def pt(p): return 'Ponto { x: %.1f, y: %.1f }' % (p[0] * T, p[1] * T)
def gera():
    l = ['/// Gerado por arte/mapa.py. Mude o mapa lá.', 'namespace cozinha', '',
         '@derive(Copy)', 'pub struct Ret { x: f64, y: f64, w: f64, h: f64 }', '',
         '@derive(Copy)', 'pub struct Ponto { x: f64, y: f64 }', '',
         '@derive(Copy)', 'pub struct Achado { tipo: i64, x: f64, y: f64 }', '']
    def lista(nome, tipo, itens): l.extend(['pub const %s: [%s; %d] = [' % (nome, tipo, len(itens)), *['    %s,' % i for i in itens], ']', ''])
    lista('SOLIDOS', 'Ret', map_(ret, SOLIDOS)); lista('RACHADAS', 'Ret', map_(ret, RACHADAS)); lista('VENTOS', 'Ret', map_(ret, VENTOS)); lista('AGUAS', 'Ret', map_(ret, AGUAS))
    lista('ACHADOS', 'Achado', ['Achado { tipo: %d, x: %.1f, y: %.1f }' % (t, x * T, y * T) for t, x, y in ITENS])
    lista('LEMBRANCAS', 'Ponto', map_(pt, LEMBRANCAS)); lista('ENCONTROS', 'Ponto', map_(pt, ENCONTROS))
    l += ['pub const PORTA: Ret = ' + ret(PORTA), 'pub const OLHO: Ponto = ' + pt(OLHO), 'pub const CARROCA: Ponto = ' + pt(CARROCA), 'pub const MUNDO_L: f64 = %.1f' % (LARG * T), 'pub const MUNDO_A: f64 = %.1f' % (ALT * T), '']
    pathlib.Path(__file__).parent.parent.joinpath('mapa.blood').write_text('\n'.join(l), encoding='utf-8')
def map_(f, xs): return [f(x) for x in xs]
if __name__ == '__main__': gera()
