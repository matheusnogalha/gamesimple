#!/usr/bin/env python3
"""Recorta as pinturas de arte/fonte em figuras, camadas e mapa de passagem. Gera site/*.webp, arte/figuras.json e mapa.blood."""
import json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = pathlib.Path(__file__).parent
SITE = AQUI.parent / 'site'
K = 2048 / 2000            # os pontos abaixo foram medidos numa vista de 2000 px
N = 1.5                    # figuras guardadas em 1,5 px por px do mundo
P = lambda pts: [(x * K, y * K) for x, y in pts]
def abre(n):
    f = AQUI / 'fonte' / (n + '.png'); return Image.open(f if f.exists() else f.with_suffix('.jpg')).convert('RGBA')
def sem_branco(n, vaos=0, fino=1):
    """Tira o fundo branco ligado à borda e, se pedido, os vãos brancos maiores que `vaos` pixels."""
    from scipy import ndimage
    img = abre(n); a = np.array(img); perto = 255 - a[..., :3].min(2).astype(int)
    rot, k = ndimage.label(perto < 26); fora = set(np.unique(np.r_[rot[0], rot[-1], rot[:, 0], rot[:, -1]])) - {0}
    if vaos: ids = range(1, k + 1); fora |= set(1 + np.where((ndimage.sum(perto < 26, rot, ids) > vaos) & (ndimage.median(perto, rot, ids) < 14))[0])   # o branco dos olhos não é puro
    dentro = ndimage.binary_erosion(~np.isin(rot, list(fora)), iterations=fino)   # come parte do contorno, mais grosso que o do resto do jogo
    a[..., 3] = np.array(Image.fromarray((dentro * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))); return Image.fromarray(a)

# ── figuras ──
figs, pecas = {}, []
def recorta(folha, cols, lins, nomes, altura, base=0, banda=(.55, .78), so=None):
    img = abre(folha); w, h = img.width / cols, img.height / lins; escala = None
    for i, nome in enumerate(nomes):
        c, l = i % cols, i // cols
        q = img.crop((round(c * w), round(l * h), round((c + 1) * w), round((l + 1) * h)))
        a = np.array(q)[..., 3] > 40
        # tira sobras do vizinho
        from scipy import ndimage
        rot, n = ndimage.label(a); tam = ndimage.sum(a, rot, range(1, n + 1)); a = np.isin(rot, 1 + np.where(tam > tam.max() * .04)[0])
        q.putalpha(Image.fromarray(np.where(ndimage.binary_dilation(a, iterations=2), np.array(q)[..., 3], 0).astype('uint8')))
        rs, cs = np.where(a.any(1))[0], np.where(a.any(0))[0]
        x0, x1, y0, y1 = cs[0], cs[-1] + 1, rs[0], rs[-1] + 1
        corpo = a[y0:y1, x0:x1]; f = a[y0 + int((y1 - y0) * banda[0]):y0 + int((y1 - y0) * banda[1])]
        meio = np.median(np.where(f)[1]) - x0
        if escala is None: escala = altura * N / (y1 - y0)
        q = q.crop((x0, y0, x1, y1)); q = q.resize((max(1, round(q.width * escala)), max(1, round(q.height * escala))), Image.LANCZOS)
        pecas.append((nome, q, meio * escala))
def anda(folha, prefixo, altura): recorta(folha, 5, 2, [f'{prefixo}{i}' for i in range(5)] + [f'{prefixo}_c{i}' for i in range(5)], altura)
def solta(folha, nomes, alturas, lins=1, img=None):
    """Peças separadas por espaço vazio, da esquerda para a direita e de cima para baixo."""
    from scipy import ndimage
    img = img or abre(folha); a = np.array(img)[..., 3]
    rot, n = ndimage.label(ndimage.binary_dilation(a > 90, iterations=3)); caixas = ndimage.find_objects(rot)
    tam = ndimage.sum(a > 90, rot, range(1, n + 1)); maiores = sorted(np.argsort(tam)[::-1][:len(nomes)], key=lambda i: (caixas[i][0].start * 2 // img.height if lins > 1 else 0, caixas[i][1].start))
    for nome, alt, i in zip(nomes, alturas, maiores):
        sy, sx = caixas[i]; m = Image.fromarray(np.where(rot == i + 1, a, 0).astype('uint8')); q = img.copy(); q.putalpha(m); q = q.crop((sx.start, sy.start, sx.stop, sy.stop))
        e = alt * N / q.height; q = q.resize((round(q.width * e), round(q.height * e)), Image.LANCZOS); pecas.append((nome, q, q.width / 2))
anda('moca', 'moca', 100); anda('ferreiro', 'ferreiro', 112); anda('crianca', 'crianca', 70); anda('guarda', 'guarda', 126)
recorta('versoes', 6, 1, ['viuva0', 'viuva_chave'], 96)
solta('criaturas', ['v0', 'v1', 'v2', 'v3', 'boato', 'gato'], [140, 150, 128, 140, 34, 40])
solta('rostos', ['r_moca', 'r_ferreiro', 'r_viuva', 'r_crianca', 'r_guarda', 'r_mae'], [150] * 6, 2)
def quadros(folha, nomes, altura, ref=0, lins=2):
    """Folhas de movimento: cada fila divide o mesmo chão, para o pulo e o agachar aparecerem. O lenço vermelho não conta no eixo."""
    from scipy import ndimage
    img = abre(folha); px = np.array(img).astype(int); a = px[..., 3]
    rot, n = ndimage.label(ndimage.binary_dilation(a > 90, iterations=2)); caixas = ndimage.find_objects(rot)
    tam = ndimage.sum(a > 90, rot, range(1, n + 1)); fila = lambda i: min(lins - 1, int(caixas[i][0].stop / img.height * lins - .12))
    maiores = sorted(np.argsort(tam)[::-1][:len(nomes)], key=lambda i: (fila(i), caixas[i][1].start))
    e = altura * N / (caixas[maiores[ref]][0].stop - caixas[maiores[ref]][0].start)
    for nome, i in zip(nomes, maiores):
        chao = max(caixas[j][0].stop for j in maiores if fila(j) == fila(i)); sy, sx = caixas[i]; m = np.where(rot == i + 1, a, 0)
        lenco = (px[..., 0] > 150) & (px[..., 1] < 95) & (px[..., 2] < 95); corpo = (m > 90) & ~lenco; corpo[:sy.start + (sy.stop - sy.start) // 4] = False
        q = img.copy(); q.putalpha(Image.fromarray(m.astype('uint8'))); q = q.crop((sx.start, sy.start, sx.stop, chao))
        pecas.append((nome, q.resize((round(q.width * e), round(q.height * e)), Image.LANCZOS), (np.where(corpo)[1].mean() - sx.start) * e))
f = lambda p, n=6: [f'{p}{i}' for i in range(n)]
quadros('moca_anda', f('moca_a') + f('moca_ac'), 100); quadros('moca_corre', f('moca_r') + f('moca_rc'), 95, 1); quadros('moca_faz', f('moca_p', 12), 100)
quadros('ferreiro_faz', f('ferreiro_a') + f('ferreiro_p'), 112); quadros('crianca_faz', f('crianca_r') + f('crianca_p'), 70, 1)
quadros('viuva_guarda', f('viuva_a', 4) + ['viuva_l', 'viuva_m'] + f('guarda_p'), 96)
def sem_gola(img):
    """Redesenha o casaco dos retratos sem a lapela, como ele é no jogo: azul, fechado, com um friso vermelho."""
    from scipy import ndimage
    a = np.array(img)[..., 3] > 90; rot, n = ndimage.label(a); alfa = img.getchannel('A')
    for i, (sy, sx) in enumerate(ndimage.find_objects(rot)):
        if sy.stop - sy.start < 300: continue
        G = 2; w, h = 510 * G, 640 * G; t = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(t)   # medidas tiradas do primeiro retrato, ampliado 2x
        azul, sombra, tinta, friso = (41, 50, 74, 255), (31, 38, 60, 255), (24, 14, 26, 255), (176, 52, 44, 255)
        d.polygon([(258, 852), (300, 868), (365, 905), (440, 946), (520, 976), (590, 988), (664, 984), (684, 1060), (706, 1236), (300, 1236), (262, 1100), (245, 980)], fill=azul)
        d.polygon([(258, 852), (365, 905), (440, 946), (520, 976), (590, 988), (664, 984), (667, 1016), (560, 1018), (430, 976), (330, 920), (262, 888)], fill=sombra)
        d.polygon([(560, 990), (664, 984), (684, 1060), (706, 1236), (640, 1236), (612, 1100)], fill=sombra)
        d.line([(556, 992), (590, 1080), (622, 1236)], fill=friso, width=13, joint='curve'); d.line([(548, 992), (581, 1080), (612, 1236)], fill=tinta, width=5, joint='curve')
        d.line([(345, 1000), (372, 1090), (384, 1200)], fill=sombra, width=9, joint='curve')
        d.line([(160, 846), (258, 850), (300, 868), (365, 905), (440, 946), (520, 976), (590, 988), (664, 984)], fill=tinta, width=8, joint='curve'); d.line([(664, 984), (682, 1060), (706, 1236)], fill=tinta, width=7, joint='curve')
        d.polygon([(803, 884), (832, 846), (872, 930), (842, 950)], fill=azul); d.line([(830, 838), (803, 884), (842, 960)], fill=tinta, width=7, joint='curve')
        t = t.filter(ImageFilter.GaussianBlur(1)).resize((510, 640), Image.LANCZOS)
        img.alpha_composite(t, (max(0, sx.start - 14), max(0, sy.start - 37)))
    img.putalpha(Image.fromarray(np.minimum(np.array(alfa), np.array(img.getchannel('A'))))); return img
solta('', [f'h{i}' for i in range(6)], [150] * 6, 2, sem_gola(sem_branco('moca_expressoes', 30, 4)))   # neutra, desconfiada, envergonhada, assustada, triste, sorriso
solta('', ['x0', 'x1', 'x2', 'moca_pega', 'moca_olha', 'moca_medo'], [92, 86, 66, 72, 100, 94], 2, sem_branco('moca_gestos', 30, 2))
pecas = [p for p in pecas if p[0][0] != 'x']
solta('objetos', ['varal0', 'varal1', 'trave', 'fole', 'lanterna', 'caderno'], [112, 112, 38, 40, 30, 30])
W = 2048; x = y = alto = 0; pos = []
for nome, q, meio in sorted(pecas, key=lambda p: -p[1].height):
    if x + q.width > W: x, y, alto = 0, y + alto + 3, 0
    pos.append((x, y, nome, q, meio)); x += q.width + 3; alto = max(alto, q.height)
folha = Image.new('RGBA', (W, y + alto))
for x, y, nome, q, meio in pos: folha.paste(q, (x, y)); figs[nome] = [x, y, q.width, q.height, round(meio)]
folha.save(SITE / 'figuras.webp', quality=88, method=6)

# ── cenas ──
abre('capa').convert('RGB').resize((1792, 1008), Image.LANCZOS).save(SITE / 'capa.webp', quality=86, method=6)
praca = abre('praca').convert('RGB'); praca.save(SITE / 'praca.webp', quality=88, method=6)
abre('casa').convert('RGB').save(SITE / 'casa.webp', quality=88, method=6)
def mascara(pts, suave=1.2):
    m = Image.new('L', praca.size); d = ImageDraw.Draw(m)
    for p in pts: d.polygon(P(p), fill=255)
    return m.filter(ImageFilter.GaussianBlur(suave))
aberto = abre('praca_aberta').convert('RGBA'); PORTAO = [(1430, 255), (1750, 255), (1750, 470), (1735, 560), (1640, 560), (1480, 500), (1430, 470)]
aberto.putalpha(mascara([PORTAO], 7)); cx = [round(v * K) for v in (1410, 240, 1770, 580)]
aberto.crop(cx).save(SITE / 'portao.webp', quality=90)
rgb = np.array(praca).astype(int); folhas = (rgb[..., 0] - rgb[..., 1] > 62) & (rgb[..., 0] - rgb[..., 2] > 45) & (rgb[..., 1] < 92)
camadas = {}
def camada(nome, base, polis, cor=None):
    m = np.array(mascara(polis, .8))
    if cor:
        zona = np.array(mascara(cor, .5)) > 128
        f = Image.fromarray(((folhas & zona) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
        m = np.maximum(m, np.array(f))
    q = praca.convert('RGBA'); q.putalpha(Image.fromarray(m)); b = q.getchannel('A').getbbox()
    q.crop(b).save(SITE / f'c_{nome}.webp', quality=90, method=6); camadas[nome] = [b[0], b[1], round(base * K)]
camada('poco', 640, [[(848,500),(860,500),(866,510),(874,503),(886,503),(890,512),(985,490),(988,482),(1000,482),(1008,494),(1000,500),(1000,560),(1022,575),(1022,630),(985,657),(930,663),(880,655),(842,632),(840,578),(858,562)]])
camada('arvore', 640, [[(1258,595),(1300,570),(1338,570),(1340,520),(1300,480),(1330,470),(1360,500),(1390,470),(1410,480),(1372,530),(1378,565),(1420,575),(1446,595),(1446,628),(1400,652),(1340,660),(1290,650),(1258,628)]], [[(1160,420),(1210,330),(1290,275),(1370,275),(1440,320),(1462,395),(1500,450),(1500,525),(1440,540),(1400,600),(1258,600),(1250,540),(1185,530)]])
camada('barraca', 870, [[(68,620),(90,622),(250,568),(262,575),(440,645),(468,645),(470,668),(458,675),(460,758),(485,765),(486,832),(440,838),(405,842),(345,850),(342,882),(255,905),(220,892),(215,862),(148,842),(118,832),(66,812),(66,740),(80,738),(80,650)]])
camada('carroca', 850, [[(1512,832),(1565,806),(1562,794),(1582,786),(1575,728),(1660,700),(1740,676),(1846,712),(1845,765),(1836,800),(1800,842),(1762,820),(1728,830),(1728,862),(1690,880),(1658,868),(1655,832),(1610,832),(1600,815),(1525,846)]])
camada('frente', 3000, [[(0,805),(92,825),(92,872),(445,1080),(440,1125),(0,1125)],[(1380,1125),(1535,948),(1618,985),(1618,905),(1690,895),(1694,1000),(1910,905),(2000,960),(2000,1125)],[(1128,1052),(1310,1010),(1320,1125),(1128,1125)]], [[(130,840),(660,1000),(660,1125),(440,1125),(440,1080),(140,900)],[(1300,930),(1530,930),(1530,1000),(1400,1125),(1300,1125)],[(1720,860),(2000,860),(2000,980),(1720,980)]])

# ── por onde se anda: . livre, # não passa, % não passa e tapa a vista ──
C = 16
def grade(chao, baixos, altos, w=2048, h=1152):
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
    for p in chao: d.polygon(P(p), fill=255)
    for p in baixos: d.polygon(P(p), fill=80)
    for p in altos: d.polygon(P(p), fill=20)
    a = np.array(m)[C // 2::C, C // 2::C]
    return ''.join('.' if v > 200 else '%' if v == 20 else '#' for v in a.flatten())
def oval(x, y, rx, ry): return [(x + rx * np.cos(t), y + ry * np.sin(t)) for t in np.linspace(0, 6.283, 24)]
g_praca = grade([[(135,512),(215,482),(330,476),(440,450),(440,350),(590,325),(660,312),(830,345),(1000,376),(1170,415),(1290,440),(1475,482),(1530,490),(1690,525),(1735,575),(1850,585),(1850,690),(1760,960),(1700,900),(1600,890),(1530,945),(1400,960),(1300,1010),(1125,1050),(1125,1125),(665,1125),(650,1050),(440,940),(280,925),(140,850),(60,700),(60,540)],
                 [(452,345),(578,320),(508,212),(436,212)]],
                [oval(931, 616, 104, 50)], [oval(1352, 618, 104, 46), [(66,815),(66,745),(240,700),(440,750),(495,765),(495,842),(410,850),(345,890),(250,915)], [(1505,842),(1640,790),(1850,730),(1850,830),(1700,890),(1640,868)], [(1780,905),(1840,790),(1960,790),(1960,905)]])
g_casa = grade([[(200,1125),(320,1068),(540,985),(730,890),(985,762),(1255,630),(1315,580),(1315,480),(1240,447),(1300,428),(1380,440),(1470,440),(1490,425),(1565,425),(1580,455),(1700,520),(1450,600),(1410,670),(1170,790),(870,950),(700,1040),(620,1125)]], [], [])
linhas = lambda s: ' +\n'.join(f'    "{s[i:i + 128]}"' for i in range(0, len(s), 128))
(AQUI.parent / 'mapa.blood').write_text('/// Gerado por arte/preparar.py. Não edite à mão.\nnamespace vila\n\npub const COLS: i64 = 128\npub const LINS: i64 = 72\npub const CELA: f64 = 16.0\n\n'
    + f'pub const PRACA: str = "{g_praca}"\n\npub const CASA: str = "{g_casa}"\n')
# Qualquer arte/trocas/<nome>.svg ou .png entra no lugar da figura de mesmo nome, com a mesma altura.
trocas = {}
for f in sorted((AQUI / 'trocas').glob('*.*')):
    if f.stem in figs and f.suffix in ('.svg', '.png', '.webp'): (SITE / f.name).write_bytes(f.read_bytes()); trocas[f.stem] = f.name
(AQUI / 'figuras.json').write_text(json.dumps({'figs': figs, 'camadas': camadas, 'portao': [cx[0], cx[1]], 'trocas': trocas}))

# ── folha de conferência ──
if __name__ == '__main__':
    import sys
    if 'ver' in sys.argv:
        for nome, g in (('praca', g_praca), ('casa', g_casa)):
            q = abre(nome); d = Image.new('RGBA', q.size); p = ImageDraw.Draw(d)
            for i, c in enumerate(g):
                if c == '.': p.rectangle([i % 128 * 16, i // 128 * 16, i % 128 * 16 + 14, i // 128 * 16 + 14], fill=(80, 255, 160, 70))
            Image.alpha_composite(q, d).convert('RGB').resize((1024, 576)).save(f'/tmp/ver_{nome}.png')
        o = Image.new('RGBA', praca.size, (60, 160, 120, 255))
        for n, (x, y, b) in camadas.items(): c = Image.open(SITE / f'c_{n}.webp').convert('RGBA'); o.alpha_composite(c, (x, y))
        o.convert('RGB').resize((1024, 576)).save('/tmp/ver_camadas.png')
        o = Image.new('RGBA', folha.size, (90, 110, 100, 255)); o.alpha_composite(folha); o.convert('RGB').save('/tmp/ver_figs.png')
        for grupo in ('moca_a', 'moca_ac', 'moca_r', 'moca_rc', 'moca_p', 'ferreiro_a', 'ferreiro_p', 'crianca_r', 'crianca_p', 'viuva_a', 'guarda_p'): print(grupo, [figs[n][2:] for n in figs if n.startswith(grupo) and n[len(grupo):].isdigit()])
        o = Image.new('RGBA', (2100, 1500), (110, 130, 120, 255)); nomes = f('moca_a') + f('moca_ac') + f('moca_r') + f('moca_rc') + f('moca_p', 12) + f('ferreiro_a') + f('ferreiro_p') + f('crianca_r') + f('crianca_p') + f('viuva_a', 4) + ['viuva_l', 'viuva_m'] + f('guarda_p') + ['h0', 'h1', 'h2', 'h3', 'h4', 'h5', 'moca_pega', 'moca_olha', 'moca_medo', 'moca0', 'ferreiro0', 'crianca0', 'viuva0', 'guarda0', 'varal0', 'varal1', 'trave', 'fole', 'lanterna', 'caderno']
        for i, n in enumerate(nomes):
            x, y, w, h, m = figs[n]; ox, oy = 90 + i % 12 * 170, 215 + i // 12 * 210; o.alpha_composite(folha.crop((x, y, x + w, y + h)), (max(0, ox - m), oy - h)); ImageDraw.Draw(o).line([ox - 60, oy, ox + 60, oy], fill=(255, 255, 255, 120)); ImageDraw.Draw(o).line([ox, oy, ox, oy - 40], fill=(255, 255, 255, 160))
        o.convert('RGB').save('/tmp/ver_quadros.png')
