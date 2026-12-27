"""911 GT3 RS: potongan panel + komponen. rakit_mobil() -> dict bahan -> [(v,f,n,uv|None)]"""
import numpy as np, bodi
from potong import *; from bagian import *
from collections import defaultdict
FC, RC, FR, RR = (1.2285, .350), (-1.2285, .367), .372, .397
def kaca_spion(a=.098, b=.052, z=-.0835, n=40):
    """Kaca spion rata (superelips), menghadap belakang."""
    t = np.arange(n) / n * 2 * np.pi; c, s = np.cos(t), np.sin(t); x, y = a * np.sign(c) * np.abs(c) ** .77, b * np.sign(s) * np.abs(s) ** .77; y = y * (1 - .22 * x / .118) + .004
    v = np.vstack([[0, .004, z], np.stack([x, y, np.full(n, z)], 1)]); q = np.arange(n); return v, np.stack([np.zeros(n, int), (q + 1) % n + 1, q + 1], 1), np.tile([0, 0, -1.], (n + 1, 1)), np.stack([.5 - v[:, 0] / a * .36, .5 + v[:, 1] / b * .5], 1)
def rakit_mobil(h=.013):
    bodi.pakai(bodi.field_gt3rs, (1.02, .08, 1.38, -2.36, 2.34))
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    v, f, n = bodi.mesh(h); keep = v[f].mean(1)[:, 0] > -h * .6; f = f[keep]; K = Kulit(v, f, n)
    K.potong('buang', lambda p: p[:, 0] - 1e-3 * .5, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .52); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .50)
    kiri = lambda c, m: (c[:, 0] > .45) & (m[:, 0] > .25); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.35) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.45) & (m[:, 2] < .25)
    def deckroof(p):
        x, z = np.abs(p[:, 0]), p[:, 2]; c = np.where(z > 0, .52 * bodi.ss(0, .45, z), 0); r = bodi.ROOF(z + c * x * x) - x * x * .13; d = bodi.HOOD(z) - .10 * x ** 2; return (d - r) * .75
    # ---- kaca & atap ----
    ws = [(.135, -.3), (.135, .20), (.115, .40), (.095, .525), (.13, .575), (.25, .618), (.45, .682), (.60, .722), (.70, .735), (1.2, .735), (1.2, -.3)]
    K.potong('bingkai', lambda p: np.maximum(sdf(p[:, ATAS], ws), deckroof(p)), atas); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], ws) + .032, deckroof(p) + .028), atas, ('bingkai',))
    K.potong('bingkai', lambda p: np.maximum(np.abs(deckroof(p) - .010) - .014, np.maximum(np.abs(p[:, 0]) - .70, .5 - p[:, 2])), atas)
    rg = halus([(-.915, -.6), (-.915, .3), (-.925, .515), (-1.05, .520), (-1.45, .518), (-1.70, .508), (-1.70, -.6)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, ATAS], rg), atas); K.potong('kaca', lambda p: sdf(p[:, ATAS], rg) + .045, atas, ('bingkai',))
    K.potong('mesin', lambda p: sdf(p[:, ATAS], [(-1.70, -.6), (-1.70, .508), (-1.80, .500), (-1.905, .47), (-1.93, .40), (-1.94, -.6)]), atas)
    K.potong('karbon', lambda p: sdf(p[:, ATAS], [(.135, -.6), (.135, .20), (.115, .40), (.085, .545), (-.30, .543), (-.60, .528), (-.90, .505), (-.915, .3), (-.915, -.6)]), atas)
    dlo = halus([(-1.225, .998), (-1.17, 1.045), (-1.0, 1.103), (-.8, 1.158), (-.6, 1.196), (-.4, 1.215), (-.2, 1.217), (0, 1.196), (.1, 1.165), (.2, 1.112), (.3, 1.047), (.4, .978), (.50, .905), (.515, .888), (.45, .886), (.1, .892), (-.4, .905), (-.8, .930), (-1.0, .948), (-1.15, .968)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, SISI], dlo), kiri); g = lambda p: sdf(p[:, SISI], dlo) + .020
    K.potong('kaca', lambda p: np.maximum(g(p), -(p[:, 2] + .515 + (p[:, 1] - .92) * .32)), kiri, ('bingkai',)); K.potong('kaca', lambda p: np.maximum(g(p) + .008, p[:, 2] + .645 + (p[:, 1] - .92) * -.10), kiri, ('bingkai',))
    # ---- kap ----
    hood = [(.70, -.3), (.70, .705), (.80, .690), (1.0, .640), (1.3, .555), (1.6, .474), (1.9, .403), (2.06, .365), (2.105, .345), (2.128, .30), (2.140, .15), (2.142, -.3)]
    vent = halus([(1.485, .150), (1.50, .385), (1.55, .392), (1.80, .352), (1.845, .330), (1.858, .125), (1.83, .112), (1.52, .135)], 1)
    K.potong('ventkap', lambda p: sdf(p[:, ATAS], vent), atas); K.potong('karbon', lambda p: np.maximum(sdf(p[:, ATAS], hood), -sdf(p[:, ATAS], [(.70, .158), (1.35, .140), (1.505, .134), (1.505, .420), (1.3, .468), (1.0, .545), (.70, .610)])), atas)
    # ---- lampu depan ----
    HL = (.664, .728); hl = lambda p: elips(p[:, DEPAN], HL, .119, .114); K.potong('lampu', hl, muka); K.potong('cincin', lambda p: hl(p) - .008, muka)
    # ---- bumper depan ----
    front = [(-.3, .398), (.30, .398), (.43, .404), (.455, .432), (.50, .462), (.64, .470), (.672, .452), (.695, .33), (.735, .165), (.74, .05), (-.3, .05)]
    K.potong('hitam', lambda p: sdf(p[:, DEPAN], front), muka); K.potong('grill', lambda p: sdf(p[:, DEPAN], halus([(-.6, .352), (.30, .352), (.40, .340), (.445, .30), (.468, .185), (.44, .165), (-.6, .165)], 2)), muka, ('hitam',))
    K.potong('drl', lambda p: sdf(p[:, DEPAN], [(.475, .432), (.505, .452), (.635, .458), (.650, .444), (.60, .436)]), muka, ('hitam',))
    # ---- samping ----
    K.potong('intake', lambda p: sdf(p[:, SISI], halus([(-.945, .825), (-.915, .848), (-.84, .842), (-.795, .800), (-.735, .660), (-.710, .590), (-.725, .566), (-.765, .572), (-.82, .645), (-.90, .745)], 2)), kiri)
    K.potong('kisi', lambda p: sdf(p[:, SISI], [(.975, .872), (1.20, .872), (1.275, .862), (1.33, .815), (1.40, .752), (1.385, .744), (1.25, .765), (1.12, .757), (1.02, .725), (.93, .665), (.89, .652), (.93, .700), (1.02, .760), (1.085, .800), (1.04, .845)]), lambda c, m: (c[:, 0] > .6) & (m[:, 0] > .02))
    K.potong('oranye', lambda p: sdf(p[:, SISI], [(1.765, .448), (1.925, .446), (1.97, .420), (1.95, .408), (1.80, .410)]), kiri)
    for nm, P in (('sirip', [(1.60, .515), (1.695, .512), (1.735, .42), (1.80, .135), (1.80, .05), (1.55, .05)]), ('sirip', [(.76, .545), (.92, .545), (.92, .05), (.62, .05), (.645, .20), (.695, .36)]), ('sirip', [(-1.79, .568), (-1.58, .568), (-1.58, .05), (-1.90, .05), (-1.875, .23), (-1.835, .38)])): K.potong(nm, lambda p, P=P: sdf(p[:, SISI], P), lambda c, m: (c[:, 0] > .6) & (m[:, 0] > .1), ('cat', 'hitam'))
    # ---- belakang ----
    tl = [(-.3, .735), (.44, .735), (.47, .718), (.70, .716), (.765, .728), (.80, .785), (.74, .808), (.45, .818), (-.3, .822)]
    K.potong('mika', lambda p: sdf(p[:, DEPAN], tl), buntut); K.potong('merah2', lambda p: sdf(p[:, DEPAN], [(.48, .728), (.70, .727), (.74, .745), (.50, .742)]), buntut, ('mika',))
    K.potong('merah2', lambda p: sdf(p[:, DEPAN], [(.565, .352), (.745, .352), (.755, .322), (.595, .322)]), buntut); K.potong('hitam', lambda p: sdf(p[:, DEPAN], halus([(.665, .520), (.715, .515), (.745, .455), (.768, .385), (.745, .372), (.715, .43)], 1)), buntut)
    K.potong('difuser', lambda p: np.maximum(p[:, 1] - .362, p[:, 2] + 1.62), None); K.potong('plat', lambda p: sdf(p[:, DEPAN], halus([(-.6, .552), (.25, .552), (.285, .53), (.325, .405), (-.6, .405)], 1)), buntut)
    K.potong('hitam', lambda p: p[:, 1] - .178, None)
    K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']
    # ---- keluarkan panel ----
    P = lambda *a, **k: dua(K.ambil(*a, **k)); add('cat', P('cat'), P('plat', geser=-.012, dinding=True, arah=(0, 0, -1)))
    add('kaca', P('kaca', geser=-.002)); add('hitam', P('bingkai', geser=-.001), P('hitam'), P('intake', geser=-.055, dinding=True), P('ventkap', geser=-.055, dinding=True), P('mesin', geser=-.030, dinding=True), P('kisi', geser=-.022, dinding=True), P('grill', geser=-.05, dinding=True, arah=(0, 0, 1)), P('mika', geser=-.005, dinding=True))
    add('karbon', P('karbon', geser=.0008), P('sirip', geser=.013, dinding=True), P('difuser', geser=-.004)); add('merah', pita([(x, .791) for x in np.linspace(-.70, .70, 50)], 2, -2.4, -1.3, lebar=.013, naik=.0015)); add('merah2', P('merah2', geser=.001)); add('oranye', P('oranye', geser=.003, dinding=True)); add('drl', P('drl', geser=.003, dinding=True))
    # lampu depan: mangkuk, cincin, 4 proyektor, kaca
    lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv + ln * .001, lf, ln))); add('abu', P('lampu', geser=-.045, dinding=True)); add('krom', P('cincin', geser=.002, dinding=True))
    c, cn = ke_permukaan([HL], 2, 2.3, 1.2); c, cn = c[0], cn[0]; from mathutils import Vector; q = Vector((1, 0, 0)).rotation_difference(Vector(cn)); R = np.array(q.to_matrix()); ori = lambda m, o=(0, 0, 0): (m[0] @ R.T + c + R @ np.array(o), m[1], m[2] @ R.T)
    add('krom', dua(ori(putar([(-.030, .040), (-.012, .046), (-.008, .040), (-.022, .030)], 28)))); add('drl', dua(ori(putar([(-.026, .0001), (-.018, .012), (-.016, .022), (-.022, .030)], 22, tajam=.2))))
    for t in (45, 135, 225, 315): a = np.radians(t); add('drl', dua(ori(pindah(balok((.012, .050, .022), b=.004, taper=(1, .55)), rx=a - np.pi / 2), (-.014, .070 * np.cos(a), .070 * np.sin(a)))))
    # ---- garis panel ----
    S = lambda p, **k: dua(pita(p, 0, 1.05, .5, **k)); A = lambda p, **k: dua(pita(p, 1, 1.4, .4, **k)); D = lambda p, **k: pita(p, 2, 2.4, 1.2, **k); Z = lambda p, **k: pita(p, 2, -2.4, -1.3, **k)
    door = halus([(.585, .884), (.64, .855), (.68, .78), (.702, .66), (.70, .50), (.682, .33), (.665, .262), (.62, .255), (.2, .262), (-.2, .272), (-.30, .295), (-.40, .36), (-.50, .49), (-.56, .62), (-.585, .75), (-.565, .84), (-.525, .905)], 2, False)
    add('gelap', S(door), S(halus([(2.02, .580), (1.85, .575), (1.70, .580), (1.60, .598)], 2, False)), S([(-1.70, .788), (-1.55, .768), (-1.45, .748), (-1.40, .735)]), A([(p[0], p[1] + .002) for p in hood[1:9]], lebar=.005), S([(-1.83, .925), (-1.835, .89), (-1.88, .845), (-1.95, .815)]))
    t = np.linspace(0, 2 * np.pi, 40); add('gelap', cermin(pita(np.stack([.887 + .098 * np.cos(t), .785 + .060 * np.sin(t)], 1), 0, 1.05, .5)))
    for x, y, r in ((.30, .47, .014), (.33, .60, .012), (.55, .44, .016)): add('gelap', dua((D if x == .30 else Z)(np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), lebar=.003, jarak=.007)))
    # ---- splitter, rok samping, diffuser ----
    xs = np.r_[np.linspace(-.90, -.05, 20), np.linspace(.05, .90, 20)]; xa = np.linspace(0, .80, 18); muka_, _ = ke_permukaan(np.stack([xa, np.full(18, .20)], 1), 2, 2.4, 1.2); kn = np.stack([xa, .166 + .01 * xa ** 2, muka_[:, 2] + .012], 1); kn = np.vstack([kn, [(.838, .172, kn[-1, 2] - .060), (.862, .172, kn[-1, 2] - .13), (.870, .172, 1.62)]]); path = lengkung(np.vstack([(kn * [-1, 1, 1])[:0:-1], kn]), 46); add('karbon', sapu(path, [(.0, .008), (.014, .016), (.20, .024), (.20, -.016), (.010, -.020), (.0, -.010)], tajam=.8))
    add('karbon', dua(sapu(lengkung([(.905, .150, .80), (.900, .148, .4), (.898, .148, 0), (.900, .148, -.45), (.925, .150, -.83)], 14), [(.028, .000), (.022, .008), (-.05, .034), (-.05, -.028), (.022, -.016)], skala=[(1, q) for q in np.r_[.45, .8, np.ones(10), .8, .45]], tajam=.8)))
    fin = lambda x, y0, y1: pelat([(-1.95, y1), (-2.200, y1), (-2.214, y1 - .02), (-2.206, y0 + .025), (-2.185, y0 + .004), (-2.15, y0), (-1.95, y0)], .009, 0, x, .003, 1)
    add('karbon', *[dua(fin(x, .150, .330)) for x in (.165, .33, .47)], balok((1.26, .014, .045), (0, .366, -2.205), b=.005), balok((1.10, .012, .32), (0, .172, -2.03), (.22, 0, 0), b=.004)); add('hitam', balok((.27, .125, .10), (0, .243, -2.165), b=.03, s=3))
    pipa = putar([(0, .038), (.10, .036), (.10, .0001)], 28, 2); add('gelap', *[pindah(pipa, (x, .240, -2.222)) for x in (.060, -.060)]); ring = putar([(.05, .046), (-.010, .049), (-.016, .046), (-.014, .040), (.04, .037)], 30, 2); add('krom', *[pindah(ring, (x, .240, -2.222)) for x in (.060, -.060)])
    # ---- sayap swan-neck ----
    def foil(c, t, cam, a): # penampang (z,y)
        u = np.linspace(0, 1, 9); y = 5 * t * (.2969 * np.sqrt(u) - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1015 * u ** 4); m = -cam * 4 * u * (1 - u); p = np.vstack([np.stack([u, m + y], 1), np.stack([u, m - y], 1)[::-1][1:-1]]) * c; ca, sa = np.cos(a), np.sin(a); return [(-(q[0] * ca + q[1] * sa), q[1] * ca - q[0] * sa * -1) for q in p]
    def bilah(z, y, c, t, cam, a, sp=.865): x = np.linspace(-sp, sp, 21); p = np.stack([x, y - .012 * (np.abs(x) / sp) ** 2, np.full(21, z) - .035 * (np.abs(x) / sp) ** 2], 1); pr = foil(c, t, cam, a); return sapu(p, [(q[0], q[1]) for q in pr], tajam=.5)
    add('karbon', bilah(-1.955, 1.235, .29, .11, .05, .10), bilah(-2.185, 1.300, .13, .12, .06, .30))
    ep = halus([(-2.335, 1.330), (-2.06, 1.326), (-1.975, 1.300), (-1.935, 1.225), (-1.90, 1.140), (-2.05, 1.142), (-2.17, 1.138), (-2.26, 1.175), (-2.325, 1.255)], 2); add('karbon', dua(pelat(ep, .016, 0, .872, .004)))
    neck = lengkung([(.365, .965, -1.66), (.365, 1.05, -1.70), (.365, 1.17, -1.755), (.365, 1.265, -1.815), (.365, 1.318, -1.90), (.365, 1.326, -2.0), (.365, 1.312, -2.07)], 20); add('karbon', dua(sapu(neck, kotak(.012, .027, .5), up=(1, 0, 0) if False else (0, .5, -1), skala=np.linspace(1.15, .8, 20)))); add('gelap', dua(balok((.040, .05, .05), (.365, 1.295, -2.06), b=.008)), dua(balok((.018, .17, .03), (.365, 1.215, -1.815), (.18, 0, 0), b=.006)))
    # ---- spion ----
    m = bola(1, (0, 0, 0), (.118, .070, .082), 2.5, 24); vv = m[0].copy(); vv[:, 1] *= 1 - .22 * (vv[:, 0] / .118); vv[:, 2] -= .02 * (vv[:, 0] / .118) ** 2; m = (vv, m[1], m[2]); cut = np.array([vv[t].mean(0)[1] > -.018 for t in m[1]]); at = lambda q, c=(.905, .950, .335): (q[0] + np.array(c), q[1], q[2])
    add('karbon', dua(at((m[0], m[1][cut], m[2])))); add('hitam', dua(at((m[0] * [.97, 1, .97], m[1], m[2])))); kc = kaca_spion(); kv = at(kc[:3]); add('spionluar', (*kv, kc[3]), (*cermin(kv), kc[3] * [-1, 1] + [1, 0]))
    add('hitam', dua(sapu(lengkung([(.90, .905, .345), (.855, .868, .36), (.80, .850, .385)], 6), kotak(.030, .017, .5))))
    # ---- gagang pintu, slat, wiper, sirip atap ----
    hp, hn = ke_permukaan(lengkung([(-.51, .728), (-.45, .737), (-.38, .739), (-.31, .733), (-.262, .712)], 12), 0, 1.05, .5); add('cat', dua(sapu(hp + hn * .014, kotak(.017, .009, .6), up=hn, skala=np.sin(np.linspace(.35, np.pi - .35, 12)) ** .4))); add('gelap', dua(pita(halus([(-.50, .722), (-.30, .716), (-.33, .702), (-.45, .702)], 1), 0, 1.05, .5, lebar=.010, tutup=True)))
    for i, z in enumerate((1.08, 1.165, 1.25)): a, an = ke_permukaan(np.array([(z - .02, .862), (z + .03, .815), (z + .055 + .02 * i, .768)]), 0, 1.05, .3); add('karbon', dua(sapu(lengkung(a + an * .002, 8), [(-.036, .0), (.028, .010), (.032, .004), (-.034, -.008)], up=np.repeat(an, 3, 0)[:8] if False else an.mean(0))))
    for x in (.175, .245, .315): a, an = ke_permukaan(np.array([(1.53, x + .01), (1.68, x), (1.83, x - .015)]), 1, 1.4, .4); add('hitam', dua(sapu(a - [0, .012, 0], [(-.024, .016), (.020, -.010), (.022, -.016), (-.022, .008)])))
    a, an = ke_permukaan(np.array([(1.50, .142), (1.62, .138), (1.75, .130), (1.845, .124)]), 1, 1.4, .4); add('hitam', dua(sapu(lengkung(a, 10), kotak(.022, .012, .4)))); a, an = ke_permukaan(np.array([(1.852, .13), (1.848, .22), (1.835, .33)]), 1, 1.4, .4); add('hitam', dua(sapu(lengkung(a, 8), kotak(.020, .012, .4))))
    for x in np.linspace(-.42, .42, 11): a, an = ke_permukaan(np.array([(-1.715, abs(x)), (-1.82, abs(x)), (-1.915, abs(x) * .97)]), 1, 1.4, .4); a[:, 0] *= np.sign(x) or 1; add('karbon', sapu(a - [0, .006, 0], kotak(.007, .010, .3)))
    a, an = ke_permukaan(np.array([(-1.715, x) for x in np.linspace(0, .49, 10)]), 1, 1.4, .4); add('karbon', dua(sapu(a, kotak(.020, .008, .4))))
    a, an = ke_permukaan(np.array([(-.46, .500), (-.60, .492), (-.75, .482), (-.86, .472)]), 1, 1.4, .4); add('karbon', dua(sapu(lengkung(a + [0, .010, 0], 10), kotak(.026, .015, .5), skala=np.r_[.35, .7, np.ones(7), .8])))
    for s in (1, -1): a, an = ke_permukaan(np.array([(.985, .02), (.93, .22), (.83, .42), (.74, .58)]), 1, 1.4, .4); a[:, 0] = a[:, 0] * s - (.05 if s > 0 else -.02); add('gelap', sapu(lengkung(a + [0, .012, 0], 14), kotak(.009, .006, .4)))
    # ---- stiker ----
    add('stiker', tempel((-.775, .665, .280, .460), 0, 1.05, .5, (0, 1, .5, .75), 60, 6, balik=True)); m = tempel((-.775, .665, .280, .460), 0, 1.05, .5, (0, 1, .5, .75), 60, 6); add('stiker', cermin(m[:3]) + (m[3],))
    add('stiker', tempel((-.31, .31, .738, .776), 2, -2.4, -1.3, (0, .62, .25, .375), 24, 2, naik=.0025, balik=True), tempel((-.150, .150, .664, .705), 2, -2.4, -1.3, (.65, 1, .25, .375), 18, 4, naik=.003, balik=True)); add('stiker', tempel((-.030, .030, .628, .700), 2, 2.4, 1.2, (0, .105, .0, .25), 5, 5))
    # ---- ruang roda & lantai ----
    for c_, R_, x0 in ((FC, FR, .50), (RC, RR, .46)): w = putar([(x0, .0001), (x0, R_ + .012), (.885, R_ + .012)], 40); w = pindah(w, (0, c_[1], c_[0])); tri = w[0][w[1]].mean(1); ok = tri[:, 1] > .16; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    # ---- grill tengah ----
    add('krom', *[pindah(balok((.004, .175, .01), b=.001, s=1), (x, .258, 2.232)) for x in (-.165, .165)])
    return B, K

def roda(depan):
    """Roda di titik nol, muka luar ke +x. dict bahan -> bagian"""
    B = defaultdict(list); R, w, rim = (.350, .275, .262) if depan else (.367, .325, .276); o = w / 2
    pr = [(-o + .012, rim - .004), (-o, rim + .012), (-o - .004, (R + rim) / 2 + .008), (-o + .010, R - .018), (-o + .030, R - .003)]
    for x in np.linspace(-o + .062, o - .062, 4): pr += [(x - .006, R), (x - .005, R - .008), (x + .005, R - .008), (x + .006, R)]
    pr += [(o - .030, R - .003), (o - .010, R - .018), (o + .004, (R + rim) / 2 + .008), (o, rim + .012), (o - .012, rim - .004)]; B['ban'].append(putar(pr, 56, tajam=.8))
    B['velg'].append(putar([(o - .012, rim - .002), (o - .001, rim + .004), (o + .002, rim - .003), (o - .006, rim - .014), (o - .035, rim - .022), (-o + .02, rim - .030)], 56, tajam=.8))
    for k in range(5):
        a0 = k * 2 * np.pi / 5
        for s in (-1, 1):
            r = np.array([.038, .075, .115, .165, .215, rim - .012]); a = a0 + s * np.array([.10, .10, .13, .215, .275, .314]); x = o - np.array([.060, .056, .050, .040, .026, .012]); P_ = lengkung(np.stack([x, r * np.cos(a), r * np.sin(a)], 1), 11)
            B['velg'].append(sapu(P_, [(.0135, .006), (.008, .014), (-.008, .014), (-.0135, .006), (-.0125, -.014), (.0125, -.014)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, 11), [0, .3, .6, 1], [1.35, 1.0, .85, 1.25])], tajam=.75))
    B['velg'].append(putar([(o - .072, .062), (o - .050, .058), (o - .044, .046), (o - .044, .034)], 30)); B['gelap'].append(putar([(o - .046, .037), (o - .026, .035), (o - .022, .030), (o - .026, .024), (o - .026, .0001)], 24))
    B['stiker'].append((np.array([(o - .0215, a * .022, b * .025) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])[:, [0, 2, 1]], np.array([(0, 2, 1), (0, 3, 2)]), np.tile([1., 0, 0], (4, 1)), np.array([(.105, 0), (0, 0), (0, .25), (.105, .25)])))
    d = o - .125 if depan else o - .15; B['cakram'].append(putar([(d + .016, .085), (d + .016, .204 if depan else .195), (d - .016, .204 if depan else .195), (d - .016, .085)], 48)); B['gelap'].append(putar([(d + .02, .085), (d + .040, .080), (d + .046, .055)], 24)); B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 30))
    return B
def kaliper(depan):
    o = .1375 if depan else .1625; d = o - .125 if depan else o - .15; r = .172; a = np.linspace(-.62, .62, 10); return sapu(np.stack([np.full(10, d + .012), r * np.sin(a), -r * np.cos(a)], 1), kotak(.040, .042, .35), up=(1, 0, 0), tajam=.7)
