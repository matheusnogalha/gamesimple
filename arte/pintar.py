"""Pinta o vale: céus, gigante, colinas, terreno e figuras. Salva em arte/saida/."""
import json, math, pathlib, random, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mapa as M
S = pathlib.Path(__file__).parent / 'saida'; S.mkdir(exist_ok=True)
T = M.T
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)

class Quadro:
    """Uma folha com cor e transparência, pintada sem suavizar as bordas."""
    def __init__(q, w, h):
        q.w, q.h = w, h; q.c = np.zeros((h, w, 3)); q.a = np.zeros((h, w))
        q.y, q.x = np.mgrid[0:h, 0:w].astype(float); q.b = np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    def mask(q, f):
        m = Image.new('L', (q.w, q.h)); f(ImageDraw.Draw(m)); return np.asarray(m) / 255.
    def grad(q, stops, t, n=24):
        t = np.clip(np.floor(np.clip(t, 0, 1) * n + q.b + .5) / n, 0, 1); ks = [k for k, _ in stops]; cs = np.array([hx(c) for _, c in stops])
        return np.stack([np.interp(t, ks, cs[:, i]) for i in range(3)], -1)
    def noise(q, seed, oct=5, base=3):
        r = np.random.RandomState(seed); o = np.zeros((q.h, q.w)); a = 1; s = 0
        for k in range(oct):
            n = base * 2 ** k; g = Image.fromarray((r.rand(max(2, int(n * q.h / q.w) + 2), n + 2) * 255).astype('uint8')).resize((q.w, q.h), Image.BICUBIC)
            o += np.asarray(g) / 255 * a; s += a; a *= .55
        return o / s
    def put(q, m, col, op=1):
        c = hx(col) if isinstance(col, str) else col; k = (m * op)[..., None]
        q.c = q.c * (1 - k) + c * k; q.a = np.maximum(q.a, m * op)
    def sobre(q, m, col, op=1):  # pinta só onde já existe algo
        q.put(m * (q.a > 0), col, op)
    def borda(q, m, dx, dy): return np.clip(m - np.roll(np.roll(m, dy, 0), dx, 1), 0, 1)
    def salva(q, nome, cores=64):
        im = Image.fromarray(np.dstack([np.clip(q.c, 0, 255), np.where(q.a > .5, 255, 0) if q.a.min() < 1 else np.full(q.a.shape, 255)]).astype('uint8'), 'RGBA')
        im.quantize(cores, method=Image.FASTOCTREE, dither=0).save(S / (nome + '.png'), optimize=True)

def spline(P, passos=12):
    P = [P[0]] + P + [P[-1]]; o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = [np.array(p, float) for p in P[i - 1:i + 3]]
        for k in range(passos):
            t = k / passos; o.append(tuple(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-1])]

def ceus():
    for nome, st, est, nuv in (('ceu_dia', [(0, '#2f5f86'), (.4, '#6fa3ad'), (.75, '#e8c79a'), (1, '#f7dfb0')], 0, '#fff0d0'),
                               ('ceu_tarde', [(0, '#141a3a'), (.3, '#3a2c58'), (.55, '#8a3f58'), (.78, '#dd6a42'), (1, '#ffc56e')], 60, '#ffab66'),
                               ('ceu_noite', [(0, '#050818'), (.5, '#101a38'), (.85, '#24304f'), (1, '#4a3a55')], 260, '#3b4a72')):
        q = Quadro(480, 270); q.c = q.grad(st, q.y / 215, 26); q.a[:] = 1; n = q.noise(12, 5, 4)
        f = np.clip((n - .5) * 5, 0, 1) * np.exp(-((q.y - 95 - 40 * (q.noise(8, 3, 2) - .5)) / 38) ** 2); q.put(np.clip(np.floor(f * 5 + q.b + .5) / 5, 0, 1) * .55, nuv); q.a[:] = 1
        r = np.random.RandomState(4)
        for _ in range(est): x, y = r.randint(0, 480), int(r.rand() ** 1.4 * 150); q.c[y, x] = hx('#e6ebff') * (.4 + .6 * r.rand())
        q.salva(nome, 96)

def gigante():
    q = Quadro(620, 230); dx = 30
    P = [(-30, 215), (6, 178), (20, 150), (36, 126), (56, 110), (78, 104), (96, 106), (106, 113), (113, 121), (120, 117), (128, 101), (138, 83), (147, 79), (152, 87), (154, 103), (160, 111), (168, 107), (175, 109), (176, 115), (182, 119), (180, 125), (188, 128), (198, 122), (210, 124), (218, 135), (226, 153), (240, 158), (258, 140), (284, 112), (316, 96), (348, 97), (376, 112), (400, 133), (430, 146), (470, 160), (520, 172), (600, 200)]
    P = [(x + dx, y) for x, y in P]
    ch = q.mask(lambda d: d.polygon(spline([(x + dx, y) for x, y in [(44, 128), (30, 104), (26, 76), (38, 50), (62, 34), (52, 54), (50, 76), (58, 96), (72, 112)]]), fill=255))
    q.put(ch, q.grad([(0, '#8d7480'), (1, '#4d4058')], (q.y - 34) / 90 + (q.noise(9, 4, 20) - .5) * .5, 7)); q.put(q.borda(ch, -1, 1), '#d9a08a')
    g = q.mask(lambda d: d.polygon(spline(P) + [(620, 230), (0, 230)], fill=255))
    q.put(g, q.grad([(0, '#6a5470'), (.5, '#4a4262'), (1, '#3c4262')], (q.y - 80) / 130 + (q.noise(31, 6, 9) - .5) * .7, 10)); q.put(q.borda(g, -1, 1) * (q.y < 215), '#d0937e'); q.put(q.borda(g, -2, 2) * (q.y < 210), '#9a6a72', .6)
    top = np.argmax(g > 0, 0); r = random.Random(3)
    q.put(q.mask(lambda d: [d.polygon([(x - 2, top[x] + 2), (x + 2, top[x] + 2), (x, top[x] - r.randint(3, 8))], fill=255) for x in list(range(66, 130)) + list(range(288, 560)) if r.random() < .5]), '#38415a')
    for k in range(7):
        c = q.mask(lambda d: d.line(spline([(298 + k * 20, 122 + abs(k - 3) * 4), (292 + k * 21, 150), (302 + k * 20, 186)]), fill=255, width=2)); q.sobre(c, '#37304e', .8); q.sobre(np.roll(c, 2, 1), '#8a6478', .5)
    q.sobre(q.mask(lambda d: d.line(spline([(190, 113), (180, 119), (168, 122)]), fill=255)), '#2c2540')
    q.sobre(q.mask(lambda d: d.arc([127, 114, 152, 128], 10, 170, fill=255)), '#2c2540')
    q.salva('gigante', 48)

def colinas():
    for nome, w, h, base, amp, cor, cor2, seed in (('serra', 960, 120, 50, 60, '#5d6f86', '#74818f', 21), ('colina', 1280, 130, 62, 66, '#3b4a5e', '#4d5c66', 33)):
        q = Quadro(w, h); r = random.Random(seed); x = np.arange(w)
        t = sum(a * np.sin(x / w * 2 * np.pi * k + p) for k, a, p in ((1, .5, 1), (3, .3, 2.2), (5, .18, .4), (11, .07, 3), (23, .035, 1.4))); top = base - amp * .55 * t
        m = (q.y > top[None, :]).astype(float); q.put(m, q.grad([(0, cor2), (1, cor)], (q.y - top[None, :]) / 60 + (q.noise(seed, 5, 14) - .5) * .6, 6)); q.put(q.borda(m, -1, 1), '#c79c86', .6)
        if nome == 'colina':
            C = [(int(a + i * 9 + r.randint(-2, 2)), r.randint(6, 10), r.randint(7, 13)) for a in (150, 720) for i in range(17)]
            c = q.mask(lambda d: [(d.rectangle([a, top[a] - hh, a + ww, top[a] + 5], fill=255), d.polygon([(a - 2, top[a] - hh), (a + ww + 2, top[a] - hh), (a + ww // 2, top[a] - hh - 6)], fill=255)) for a, ww, hh in C]); q.put(c, '#2c3346'); q.put(q.borda(c, -1, 1), '#a87e72')
            for a, ww, hh in C:
                if r.random() < .75: y = int(top[a] - hh // 2); q.c[y - 1:y + 1, a + ww // 2 - 1:a + ww // 2 + 1] = hx('#ffd98a')
        q.put(q.mask(lambda d: [d.polygon([(a - 3, top[a] + 3), (a + 3, top[a] + 3), (a, top[a] - r.randint(5, 13))], fill=255) for a in range(4, w - 4) if r.random() < (.22 if nome == 'colina' else .1)]), '#303d50' if nome == 'colina' else '#566880')
        q.salva(nome, 40)

def terreno():
    W, H = M.LARG * T, M.ALT * T; q = Quadro(W, H); r = random.Random(7)
    R = lambda l: q.mask(lambda d: [d.rectangle([x * T, y * T, (x + w) * T - 1, (y + h) * T - 1], fill=255) for x, y, w, h in l])
    n1, n2 = q.noise(5, 6, 60), q.noise(6, 4, 220)
    # fundo escuro dos túneis e da pedreira
    tras = R([(40, 8, 14, 12), (76, 13, 25, 12), (154, 6, 18, 14)]); jag = 26 * n2 + 40 * (n1 - .5); tras = tras * ((q.x < 101 * T - 8 - jag - np.clip(17 * T - q.y, 0, 90) * .5) | (q.x > 110 * T)) * ((q.y > 13 * T + jag * .4) | (q.x < 60 * T) | (q.x > 110 * T)); q.put(tras, q.grad([(0, '#2a2a40'), (1, '#1b1c30')], n1 * 1.3 - .1, 5)); 
    # costelas do gigante, saindo do lago
    q.put(q.borda(tras, -1, 1), '#b98468', .8)
    for cx in (104, 112, 124.5):
        o = q.mask(lambda d: d.line(spline([(cx * T, 27 * T), (cx * T - 6, 18.5 * T), (cx * T + 14, 11 * T), (cx * T + 46, 6 * T)]), fill=255, width=11)); q.put(o, q.grad([(0, '#b9a48e'), (1, '#5f5a6e')], (q.y - 6 * T) / (18 * T) + (n2 - .5) * .5, 7)); q.put(q.borda(o, -1, 1), '#ffe0b0'); q.put(q.borda(o, 2, -1), '#4a4660')
    # casas da vila, atrás do caminho
    for i, (cx, w, h) in enumerate(((55.5, 4, 4.4), (61, 5, 6), (67.5, 5, 7.4), (73.4, 3.2, 4.8))):
        x, y = cx * T, 20 * T; w *= T; h *= T; c = q.mask(lambda d: d.rectangle([x, y - h, x + w, y], fill=255)); q.put(c, q.grad([(0, '#7a5f5f'), (1, '#4b4357')], (q.y - y + h) / h + (n2 - .5) * .6, 6))
        for k in range(0, int(w), 9): q.put(q.mask(lambda d: d.line([(x + k, y - h), (x + k, y)], fill=255)), '#3f374a', .5)
        t = q.mask(lambda d: d.polygon([(x - 8, y - h + 2), (x + w + 8, y - h + 2), (x + w * .62, y - h - 28), (x + w * .38, y - h - 28)], fill=255)); q.put(t, q.grad([(0, '#a5574a'), (1, '#6b3b46')], (q.y - (y - h - 28)) / 30 + (n2 - .5) * .7, 5)); q.put(q.borda(t, -1, 1), '#ffb98a')
        for wx in (x + w * .25, x + w * .68):
            q.put(q.mask(lambda d: d.rectangle([wx - 6, y - h + 14, wx + 6, y - h + 29], fill=255)), '#33293a'); q.put(q.mask(lambda d: d.rectangle([wx - 5, y - h + 15, wx + 5, y - h + 28], fill=255)), '#ffce7a'); q.put(q.mask(lambda d: (d.line([(wx, y - h + 15), (wx, y - h + 28)], fill=255), d.line([(wx - 5, y - h + 21), (wx + 5, y - h + 21)], fill=255))), '#6d4236')
        q.put(q.mask(lambda d: d.rectangle([x + w / 2 - 7, y - 25, x + w / 2 + 6, y], fill=255)), '#3a2a34'); q.put(q.mask(lambda d: d.line([(x - 4, y - h + 34), (x + w + 4, y - h + 38)], fill=255)), '#2c2636', .7)
    # chão
    sol = R(M.SOLIDOS); prof = np.zeros((H, W)); ac = np.zeros(W)
    for y in range(H): ac = np.where(sol[y] > 0, ac + 1, 0); prof[y] = ac
    osso = ((q.x > 100 * T) & (q.x < 128 * T)); pedra = ((q.x > 76 * T) & (q.x < 94 * T) & (q.y < 14 * T)) | (q.x > 152 * T)
    q.put(sol * ~osso * ~pedra, q.grad([(0, '#6b5148'), (.25, '#4d3c44'), (1, '#1f1c2e')], prof / 90 + (n1 - .5) * .9, 9)); q.put(sol * pedra, q.grad([(0, '#7a7484'), (.3, '#545068'), (1, '#262640')], prof / 110 + (n1 - .5) * 1.1, 8)); q.put(sol * osso, q.grad([(0, '#e0cfae'), (.4, '#a5958c'), (1, '#575468')], prof / 100 + (n2 - .5) * .7, 8))
    veio = (np.abs(q.noise(15, 5, 40) - .5) < .008); q.sobre(sol * veio, '#1d1a2b', .5)
    for _ in range(900):
        x, y = r.randint(2, W - 9), r.randint(4, H - 6)
        if sol[y, x] and prof[y, x] > 9 and not osso[y, x]: a = r.randint(2, 6); q.sobre(q_el(q, x, y, a, a * .6) * sol, '#8a7a78' if r.random() < .4 else '#38324a', .55)
    q.put(q.borda(sol, 1, 0) * sol * (prof > 3), '#8a6a60', .4); q.put(q.borda(sol, -1, 0) * sol * (prof > 3), '#c08a6c', .55); q.put(q.borda(sol, 0, -1) * sol, '#14121f')
    # capim, flores e raízes
    topo = [(x, y) for x in range(W) for y in range(1, H) if sol[y, x] and not sol[y - 1, x] and prof[y, x] == 1]
    g1 = q.mask(lambda d: [d.line([(x, y - 1), (x, y + r.randint(1, 4))], fill=255) for x, y in topo if not osso[y, x] and not pedra[y, x]]); q.put(g1, '#5f8a5a'); q.put(q.borda(g1, 0, 1), '#b9cf7c')
    q.put(q.mask(lambda d: [d.line([(x, y - 1), (x + r.randint(-2, 2), y - r.randint(2, 7))], fill=255) for x, y in topo if not osso[y, x] and not pedra[y, x] and r.random() < .55]), '#6f9a5e')
    q.put(q.mask(lambda d: [d.point((x, y - r.randint(5, 9)), fill=255) for x, y in topo if not osso[y, x] and not pedra[y, x] and r.random() < .1]), '#ffd27a'); q.put(q.mask(lambda d: [d.rectangle([x, y - 6, x + 1, y - 5], fill=255) for x, y in topo if not osso[y, x] and not pedra[y, x] and r.random() < .04]), '#d9756a')
    q.put(q.mask(lambda d: [d.line([(x, y), (x + r.randint(-1, 1), y + r.randint(1, 2))], fill=255) for x, y in topo if pedra[y, x] or osso[y, x]]), '#d5c6b4', .6)
    for x0, y0 in [(x, y) for x, y in topo if r.random() < .035 and prof[min(H - 1, y + 20), x] > 15]:
        q.sobre(q.mask(lambda d: d.line(spline([(x0, y0 + 3), (x0 + r.randint(-8, 8), y0 + 16), (x0 + r.randint(-16, 16), y0 + r.randint(24, 46))]), fill=255, width=r.choice((1, 2)))), '#8f6a50', .7)
    # raízes grandes por cima do túnel
    for k in range(16):
        x = (40.2 + k * .9) * T; q.sobre(q.mask(lambda d: d.line(spline([(x, 7 * T), (x + r.randint(-20, 20), 10 * T), (x + r.randint(-26, 26), 14 * T), (x + r.randint(-20, 20), 19 * T)]), fill=255, width=r.choice((2, 3, 4)))) * sol, r.choice(('#7a5644', '#5b4240', '#93694e')))
    # árvores altas sobre as raízes e na subida
    for cx, by, h in ((42, 7, 70), (47, 7, 92), (52, 7, 64), (18.6, 20, 78), (36, 20, 88), (130.5, 20, 84), (142, 20, 70), (147, 17, 60), (96, 20, 74)):
        x, y = cx * T, by * T; tr = q.mask(lambda d: (d.line(spline([(x, y), (x + 3, y - h * .4), (x - 2, y - h)]), fill=255, width=5), d.line([(x + 1, y - h * .55), (x + 16, y - h * .8)], fill=255, width=2), d.line([(x, y - h * .5), (x - 14, y - h * .72)], fill=255, width=2))) * (sol == 0); q.put(tr, '#4a3742'); q.put(q.borda(tr, -1, 0), '#a3705a', .7)
        f = np.zeros((H, W))
        for _ in range(16): f = np.maximum(f, q_el(q, x + r.randint(-24, 24), y - h + r.randint(-16, 16), r.randint(8, 14), r.randint(6, 10)))
        f *= (q.noise(int(x), 4, 300) > .36) * (sol == 0); q.put(f, q.grad([(0, '#c9a24e'), (.4, '#8a7446'), (1, '#4a4c4a')], (q.y - (y - h - 24)) / 46 + (n2 - .5) * .8, 6))
    # carroça-cozinha
    x, y = M.CARROCA[0] * T - 40, 20 * T
    c = q.mask(lambda d: (d.rectangle([x, y - 46, x + 62, y - 11], fill=255), d.polygon(spline([(x - 6, y - 45), (x + 8, y - 62), (x + 54, y - 62), (x + 69, y - 45)]), fill=255), d.rectangle([x + 40, y - 78, x + 45, y - 58], fill=255), d.line([(x + 62, y - 14), (x + 84, y - 4)], fill=255, width=3)))
    q.put(c, q.grad([(0, '#a5574a'), (.35, '#7a4a42'), (1, '#4a3238')], (q.y - (y - 62)) / 52 + (n2 - .5) * .4, 6)); q.put(q.borda(c, -1, 1), '#ffb98a')
    for k in range(5, 62, 7): q.sobre(q.mask(lambda d: d.line([(x + k, y - 43), (x + k, y - 12)], fill=255)), '#4a3034', .6)
    q.put(q.mask(lambda d: d.rectangle([x + 12, y - 40, x + 42, y - 22], fill=255)), '#ffce7a'); q.put(q.mask(lambda d: (d.line([(x + 27, y - 40), (x + 27, y - 22)], fill=255), d.ellipse([x + 15, y - 30, x + 22, y - 22], fill=255), d.ellipse([x + 31, y - 32, x + 39, y - 22], fill=255), d.rectangle([x + 9, y - 22, x + 45, y - 20], fill=255))), '#6d3a30')
    for wx in (x + 13, x + 49): q.put(q.mask(lambda d: (d.ellipse([wx - 12, y - 23, wx + 12, y + 1], outline=255, width=3), *[d.line([(wx, y - 11), (wx + 11 * math.cos(a), y - 11 + 11 * math.sin(a))], fill=255) for a in np.arange(0, 6.3, .785)])), '#c08a5c')
    q.salva('terreno', 128)

def q_el(q, cx, cy, rx, ry):
    m = np.zeros((q.h, q.w)); x0, x1, y0, y1 = [int(v) for v in (max(0, cx - rx), min(q.w, cx + rx + 1), max(0, cy - ry), min(q.h, cy + ry + 1))]
    m[y0:y1, x0:x1] = (((q.x[y0:y1, x0:x1] - cx) / rx) ** 2 + ((q.y[y0:y1, x0:x1] - cy) / ry) ** 2 <= 1); return m

# ── figuras ──
C = 64; PE = 60
def cel(): return Quadro(C, C)
def vulto(q, m, a, b, y0, seed=1, luz='#ffc890'):
    q.put(m, q.grad([(0, a), (1, b)], (q.y - y0) / (PE - y0) + (q.noise(seed, 3, 8) - .5) * .5, 6)); q.put(q.borda(m, -1, 1), luz, .85)
def lenco(q, x, y, bal, n=1):
    q.put(q.mask(lambda d: (d.rectangle([x - 4 * n, y - 1, x + 4 * n, y + 1 + n], fill=255), d.line(spline([(x - 3 * n, y + 1), (x - 9 * n, y + bal), (x - 15 * n, y + 2 - bal)]), fill=255, width=2 + (n > 1)))), '#d1403a')
def pimenta(f, pose):
    q = cel(); p = f / 6 * 2 * math.pi; corre = pose == 'corre'; b = abs(math.sin(p)) * 2 if corre else (math.sin(p) * .7); y = PE - (b if corre else 0); x = 32; inc = 3 if corre else 0
    pernas = [(math.sin(p) * 7, max(0, math.cos(p)) * 4), (-math.sin(p) * 7, max(0, -math.cos(p)) * 4)] if corre else ([(4, 3), (-5, 6)] if pose == 'pula' else [(2, 0), (-3, 0)])
    q.put(q.mask(lambda d: [(d.line([(x, y - 9), (x + a, PE - e)], fill=255, width=3), d.line([(x + a, PE - e), (x + a + 2, PE - e)], fill=255, width=2)) for a, e in pernas]), '#3a2a38')
    corpo = q.mask(lambda d: d.polygon([(x - 6 - inc, y - 6), (x - 4, y - 17), (x + 4, y - 17), (x + 6, y - 6)], fill=255)); vulto(q, corpo, '#4f6a86', '#2f3a5a', 40)
    q.put(q.mask(lambda d: d.polygon([(x + 1, y - 15), (x + 4, y - 14), (x + 5, y - 6), (x + 1, y - 6)], fill=255)), '#e0c9a6')
    br = math.sin(p) * 5 if corre else 0; q.put(q.mask(lambda d: d.line([(x + 1, y - 15), (x + 3 - br, y - 9)] if pose != 'pula' else [(x + 1, y - 15), (x + 7, y - 19)], fill=255, width=2)), '#e6a980')
    q.put(q.mask(lambda d: (d.ellipse([x - 7 + inc, y - 29, x + 5 + inc, y - 17], fill=255), d.polygon([(x - 6 + inc, y - 26), (x - 11 + inc / 2, y - 17 - b), (x - 4 + inc, y - 17)], fill=255))), '#a03a30'); q.put(q.mask(lambda d: d.ellipse([x - 3 + inc, y - 27, x + 6 + inc, y - 18], fill=255)), '#f0b78c')
    q.put(q.mask(lambda d: d.polygon([(x - 6 + inc, y - 26), (x + 5 + inc, y - 28), (x + 5 + inc, y - 25), (x - 1 + inc, y - 23)], fill=255)), '#c04a38'); q.put(q.mask(lambda d: d.line([(x + 3 + inc, y - 23), (x + 3 + inc, y - 21)], fill=255)), '#2a1a28')
    lenco(q, x + inc // 2, y - 17, math.sin(p + 1) * 3); return q
def pelos(q, m, n, seed, c=4):
    r = random.Random(seed); ys, xs = np.where(q.borda(m, 1, 0) + q.borda(m, -1, 0) + q.borda(m, 0, 1) > 0)
    return np.maximum(m, q.mask(lambda d: [d.line([(xs[i], ys[i]), (xs[i] + r.randint(-2, 2), ys[i] + r.randint(1, c))], fill=255) for i in (r.randrange(len(xs)) for _ in range(n))]))
def grumo(f, pose):
    q = cel(); p = f / 6 * 2 * math.pi; corre = pose == 'corre'; acao = pose == 'acao'; b = abs(math.sin(p)) * 2 if corre else math.sin(p); y = PE - b; x = 30; k = 6 if acao else 0
    q.put(q.mask(lambda d: [d.line([(x + s * 6, y - 8), (x + s * 6 + (math.sin(p + (s > 0) * 3.1) * 6 if corre else 0), PE)], fill=255, width=7) for s in (-1, 1)]), '#2a3432')
    m = q.mask(lambda d: (d.ellipse([x - 16, y - 36, x + 15 + k, y - 4], fill=255), d.ellipse([x - 4 + k, y - 43, x + 18 + k, y - 23], fill=255), d.ellipse([x - 6 + k, y - 40, x + 0 + k, y - 33], fill=255))); m = pelos(q, m, 90, 4); vulto(q, m, '#6f8a68', '#2f3f44', 16, 5)
    g = q.mask(lambda d: (d.line([(x + 3 + k, y - 42), (x + 1 + k, y - 50), (x - 3 + k, y - 53)], fill=255, width=2), d.line([(x + 11 + k, y - 42), (x + 14 + k, y - 50)], fill=255, width=2))); q.put(g, '#6d4a3c'); q.put(sum(q_el(q, a + k, c, 3, 2.6) for a, c in ((x - 4, y - 54), (x + 1, y - 51), (x + 15, y - 52))) > 0, '#b9b456')
    q.put(q.mask(lambda d: (d.rectangle([x + 9 + k, y - 35, x + 11 + k, y - 33], fill=255),)), '#ffe9a8'); q.put(q.mask(lambda d: d.line([(x + 9 + k, y - 28), (x + 16 + k, y - 28)], fill=255)), '#1f2a2c'); q.put(q.mask(lambda d: d.rectangle([x + 13 + k, y - 30, x + 14 + k, y - 28], fill=255)), '#fff3dc')
    bra = q.mask(lambda d: d.line([(x + 4, y - 24), (x + (24 if acao else 12 + (math.sin(p) * 4 if corre else 0)), y - (24 if acao else 9))], fill=255, width=8)); vulto(q, pelos(q, bra, 20, 8, 3), '#7d9a72', '#40544e', 24, 3)
    lenco(q, x + 5 + k // 2, y - 22, math.sin(p) * 3, 2); return q
def traca(f, pose):
    q = cel(); p = f / 6 * 2 * math.pi; plana = pose == 'acao'; b = math.sin(p) * 1.5; y = PE - 1 + (b if plana else 0); x = 32; ab = 1 if plana else .55 + .1 * math.sin(p) + (.12 if pose == 'corre' else 0)
    for s in (-1, 1):
        a = q.mask(lambda d: d.polygon(spline([(x, y - 19), (x + s * 18 * ab, y - 34 - (4 * math.sin(p) if plana else 0)), (x + s * 29 * ab, y - 25 - (5 * math.sin(p) if plana else 0)), (x + s * 21 * ab, y - 11), (x, y - 10)]), fill=255)); vulto(q, a, '#d18aa0', '#6a4470', 22, 7)
        q.sobre(q_el(q, x + s * 17 * ab, y - 23, 4 * ab + 1, 4), '#ffd9a0'); q.sobre(q_el(q, x + s * 17 * ab, y - 23, 2 * ab, 2), '#4a2a4a')
    m = q.mask(lambda d: (d.ellipse([x - 5, y - 19, x + 5, y], fill=255), d.ellipse([x - 6, y - 29, x + 7, y - 17], fill=255))); vulto(q, pelos(q, m, 26, 6, 2), '#f0dcba', '#9a8078', 30, 2)
    q.put(q.mask(lambda d: (d.line(spline([(x, y - 28), (x - 1, y - 36), (x - 5, y - 39)]), fill=255), d.line(spline([(x + 4, y - 28), (x + 7, y - 36), (x + 12, y - 38)]), fill=255))), '#f0dcba'); q.put(q.mask(lambda d: d.ellipse([x + 1, y - 26, x + 5, y - 21], fill=255)), '#2a1a30'); q.c[int(y) - 25, x + 2] = 255
    lenco(q, x, y - 17, math.sin(p) * 3); return q
def ossinho(f, pose):
    q = cel(); p = f / 6 * 2 * math.pi; corre = pose == 'corre'; y = PE - (abs(math.sin(p)) * 2 if corre else 0); x = 32
    q.put(q.mask(lambda d: [d.line([(x + s * 3, y - 3), (x + s * 3 + (math.sin(p + s) * 4 if corre else 0), PE)], fill=255, width=2) for s in (-1, 1)]), '#5a4a50')
    m = q.mask(lambda d: (d.ellipse([x - 7, y - 11, x + 7, y - 1], fill=255), d.polygon([(x - 5, y - 9), (x - 8, y - 17), (x - 1, y - 10)], fill=255), d.polygon([(x + 1, y - 10), (x + 6, y - 17), (x + 6, y - 8)], fill=255))); vulto(q, pelos(q, m, 22, 9, 3), '#c98a5a', '#6a4a4c', 44, 3)
    q.put(q.mask(lambda d: d.rectangle([x + 2, y - 8, x + 3, y - 6], fill=255)), '#fff0c0'); lenco(q, x - 1, y - 4, math.sin(p) * 2); return q
def fera(q):
    m = (q.a > 0).astype(float); n = cel(); n.put(np.maximum(m, pelos(n, m, 70, 3, 5)), n.grad([(0, '#2a2038'), (1, '#0f0c1a')], (n.y - 16) / 44, 5)); n.put(n.borda(m, -1, 1), '#8a4a6a', .8)
    olhos = (np.abs(q.c - hx('#ffe9a8')).sum(-1) < 12) | (np.abs(q.c - hx('#fff0c0')).sum(-1) < 12); n.put((olhos * (q.a > 0)).astype(float), '#ff7a5a'); return n
def coisas():
    o = {}
    def ing(cor, f): q = cel(); f(q); return q
    for raro in (0, 1):
        z = '_raro' if raro else ''
        q = cel(); q.put(q.mask(lambda d: d.rectangle([30, 52, 33, 60], fill=255)), '#f3e2c4'); m = q_el(q, 32, 51, 8, 6) * (q.y < 53); vulto(q, m, '#a8e0e8' if raro else '#d9a070', '#5a7ab0' if raro else '#8a4a40', 44); q.put(sum(q_el(q, a, b, 1.6, 1.4) for a, b in ((28, 50), (33, 47), (36, 51))) > 0, '#fff3dc'); o['cogumelo' + z] = q
        q = cel(); m = q.mask(lambda d: d.polygon(spline([(32, 41), (39, 50), (37, 59), (27, 59), (25, 50), (32, 41)]), fill=255)); vulto(q, m, '#fff0a0' if raro else '#ff9a4a', '#e88a2a' if raro else '#b0302c', 42); q.put(q_el(q, 32, 55, 3, 3.6), '#fff6d0' if raro else '#ffd98a'); q.put(q.mask(lambda d: d.line([(32, 42), (34, 38)], fill=255)), '#7a4a34'); o['brasa' + z] = q
        q = cel(); m = q.mask(lambda d: d.polygon([(32, 42), (39, 46), (39, 55), (32, 59), (25, 55), (25, 46)], fill=255)); vulto(q, m, '#fff3c0' if raro else '#ffd45a', '#d0a0e0' if raro else '#c07a20', 42); q.put(q.mask(lambda d: d.polygon([(32, 47), (35, 49), (35, 53), (32, 55), (29, 53), (29, 49)], fill=255)), '#fff8e0' if raro else '#fff0a8'); o['mel' + z] = q
    q = cel(); q.put(q.mask(lambda d: d.polygon([(32, 38), (38, 48), (32, 60), (26, 48)], fill=255)), '#bfe8ff'); q.put(q.mask(lambda d: d.polygon([(32, 38), (35, 48), (32, 60)], fill=255)), '#ffffff'); o['lembranca'] = q
    r = random.Random(4)
    for nome, w, h in (('racha_alta', 32, 96), ('racha_baixa', 48, 16)):
        q = Quadro(w, h); q.a[:] = 1; q.c = q.grad([(0, '#a08a86'), (1, '#4a4458')], q.y / h * .6 + (q.noise(3, 4, 5) - .5) * 1.2 + .2, 7)
        for _ in range(h // 9 + 3): x, y = r.randint(0, w), r.randint(0, h); q.put(q.mask(lambda d: d.line([(x, y), (x + r.randint(-14, 14), y + r.randint(-14, 14)), (x + r.randint(-20, 20), y + r.randint(-20, 20))], fill=255, width=2)), '#241f30')
        q.put(q.borda(np.pad(np.ones((h - 2, w - 2)), 1), -1, 1), '#e0b090', .8); o[nome] = q
    q = Quadro(32, 320); q.a[:] = 1; q.c = q.grad([(0, '#3a3450'), (1, '#6a5560')], q.y / 320 + (q.noise(5, 5, 4) - .5) * .8, 8)
    for k in range(9): q.put(q.mask(lambda d: d.line(spline([(k * 4, 0), (k * 4 + r.randint(-6, 6), 110), (k * 4 + r.randint(-6, 6), 220), (k * 4, 320)]), fill=255, width=2)), r.choice(('#8f6a50', '#4b3a48', '#a5805c')))
    for k, y in enumerate((262, 278, 294)): q.put(q_el(q, 16, y, 5, 5), '#1a1626')
    o['porta'] = q
    for i in range(3):  # as três máscaras de madeira e o rosto de Pimenta
        q = Quadro(20, 20)
        f = [lambda d: (d.ellipse([3, 6, 16, 18], fill=255), d.polygon([(4, 9), (2, 1), (9, 7)], fill=255), d.polygon([(11, 7), (17, 1), (16, 9)], fill=255)), lambda d: (d.rounded_rectangle([2, 4, 17, 18], 5, fill=255), d.line([(6, 5), (4, 0)], fill=255, width=2), d.line([(13, 5), (15, 0)], fill=255, width=2)), lambda d: (d.ellipse([4, 5, 15, 18], fill=255), d.ellipse([0, 5, 8, 13], fill=255), d.ellipse([11, 5, 19, 13], fill=255))][i]
        m = q.mask(f); q.put(m, q.grad([(0, ('#e0a06a', '#8fb07c', '#e8a0b4')[i]), (1, ('#8a5444', '#40544e', '#7a4a78')[i])], q.y / 20, 5)); q.put(q.borda(m, -1, 1), '#fff0cc', .8)
        q.put(q.mask(lambda d: [d.ellipse([x - 2, 9, x + 1, 13], fill=255) for x in (7, 13)]), '#1c1626'); q.put(q.mask(lambda d: d.line([(8, 16), (12, 16)], fill=255)), '#1c1626'); o['mascara%d' % i] = q
    q = Quadro(20, 20); q.put(q.mask(lambda d: (d.ellipse([2, 2, 17, 18], fill=255), d.polygon([(3, 8), (0, 18), (7, 17)], fill=255))), '#a03a30'); q.put(q.mask(lambda d: d.ellipse([5, 6, 16, 18], fill=255)), '#f0b78c'); q.put(q.mask(lambda d: d.polygon([(4, 9), (16, 5), (15, 9), (9, 10)], fill=255)), '#c04a38'); q.put(q.mask(lambda d: (d.line([(8, 12), (8, 14)], fill=255), d.line([(13, 12), (13, 14)], fill=255))), '#2a1a28'); o['rosto'] = q
    q = Quadro(452, 56); m = q.mask(lambda d: (d.rectangle([4, 14, 447, 20], fill=255), d.rectangle([26, 20, 32, 55], fill=255), d.rectangle([419, 20, 425, 55], fill=255))); q.put(m, q.grad([(0, '#a0684a'), (1, '#4a3038')], (q.y - 14) / 40 + (q.noise(3, 4, 20) - .5) * .4, 6)); q.put(q.borda(m, 0, 1), '#ffc890')
    q.put(q.mask(lambda d: d.polygon([(130, 14), (322, 14), (314, 34), (290, 30), (258, 37), (226, 31), (190, 37), (160, 30), (138, 35)], fill=255)), '#c9b8a0'); q.put(q.mask(lambda d: (d.pieslice([210, -8, 242, 16], 0, 180, fill=255), d.rectangle([208, 1, 244, 4], fill=255))), '#3a3446'); q.put(q.mask(lambda d: d.line([(208, 1), (244, 1)], fill=255)), '#ffc890'); o['mesa'] = q
    for n, ch in (('prato', 0), ('prato_cheio', 1)):
        q = Quadro(20, 14); 
        if ch: q.put(q_el(q, 10, 7, 6, 5), '#e88a4a'); q.put(q_el(q, 8, 5, 2, 1.6), '#ffd98a'); q.put(q_el(q, 12, 6, 2, 1.6), '#c0503a')
        q.put(q.mask(lambda d: d.pieslice([1, 1, 18, 13], 0, 180, fill=255)), '#e6dccb' if ch else '#8d8494'); q.put(q.mask(lambda d: d.line([(1, 7), (18, 7)], fill=255)), '#ffffff' if ch else '#b5aab8'); o[n] = q
    for n, ab in (('olho_fechado', 0), ('olho_aberto', 1)):
        q = Quadro(176, 100); r2 = q.noise(9, 4, 14); m = q_el(q, 88, 52, 86, 46); q.put(m, q.grad([(0, '#8d7480'), (1, '#40385a')], q.y / 100 + (r2 - .5) * .6, 8)); q.put(q.borda(m, -1, 1), '#e0a890')
        if ab:
            q.put(q_el(q, 88, 54, 66, 30), '#1a1428'); q.put(q_el(q, 88, 54, 62, 27), '#ffe2a0'); ir = q_el(q, 88, 54, 27, 26); q.put(ir, q.grad([(0, '#ffb84a'), (1, '#a8482a')], np.hypot(q.x - 88, q.y - 54) / 27, 7)); q.put(q_el(q, 88, 54, 13, 18), '#140e1e')
            q.put(q.mask(lambda d: (d.rectangle([82, 62, 94, 63], fill=255), d.line([(84, 63), (84, 67)], fill=255), d.line([(92, 63), (92, 67)], fill=255))), '#c08a5c'); q.put(q.mask(lambda d: (d.rectangle([87, 57, 88, 61], fill=255))), '#d1403a')
        else:
            for k in range(3): q.put(q.mask(lambda d: d.arc([22, 14 + k * 5, 154, 74 + k * 5], 20, 160, fill=255, width=2)), ('#2a2140', '#5b4a62', '#2a2140')[k])
        o[n] = q
    return o
def figuras():
    o = {}
    for nome, fn, poses in (('pimenta', pimenta, ('para', 'corre', 'pula')), ('grumo', grumo, ('para', 'corre', 'acao')), ('traca', traca, ('para', 'corre', 'acao')), ('ossinho', ossinho, ('para', 'corre'))):
        for p in poses:
            for f in range(6): o[f'{nome}_{p}{f}'] = fn(f, p)
        if nome != 'pimenta':
            for f in range(6): o[f'{nome}_fera{f}'] = fera(fn(f, 'corre'))
    o.update(coisas()); lx = ly = lh = 0; pos = {}; folha = Image.new('RGBA', (1024, 1200))
    for n, q in o.items():
        if lx + q.w > 1024: lx = 0; ly += lh; lh = 0
        folha.paste(Image.fromarray(np.dstack([np.clip(q.c, 0, 255), np.where(q.a > .4, 255, 0)]).astype('uint8'), 'RGBA'), (lx, ly)); pos[n] = [lx, ly, q.w, q.h]; lx += q.w; lh = max(lh, q.h)
    folha.crop((0, 0, 1024, ly + lh)).quantize(200, method=Image.FASTOCTREE, dither=0).save(S / 'figuras.png', optimize=True); (S / 'figuras.json').write_text(json.dumps(pos))
if __name__ == '__main__':
    alvo = sys.argv[1:] or ['ceus', 'gigante', 'colinas', 'terreno', 'figuras']
    for a in alvo: globals()[a]()
