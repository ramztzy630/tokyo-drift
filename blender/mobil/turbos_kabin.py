"""Interior 911 Turbo S: turunan kabin GT3 RS. Kulit dua warna, jok sport tebal bergaris jahit, setir kulit bundar satu kenop, tanpa palang belakang."""
import numpy as np; from bagian import *; from bagian import _keluar; from collections import defaultdict
X = .36                                             # sumbu pengemudi (setir kiri)
def quad(c, w, h, rx=0., ry=0., uv=(0, 1, 0, 1)):   # menghadap ke belakang (-z)
    v = np.array([(w / 2, -h / 2, 0), (-w / 2, -h / 2, 0), (-w / 2, h / 2, 0), (w / 2, h / 2, 0)]); m = (v, np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 0, -1.], (4, 1)), np.array([(uv[0], uv[2]), (uv[1], uv[2]), (uv[1], uv[3]), (uv[0], uv[3])])); return pindah(m, c, rx, ry)
def atl(x0, y0, x1, y1): return x0 / 1024, x1 / 1024, 1 - y1 / 1024, 1 - y0 / 1024
def cakram(c, r, uv, rx=0., n=32, ry=0.):            # lingkaran bertekstur menghadap -z
    t = np.arange(n) / n * 2 * np.pi; v = np.vstack([[0, 0, 0], np.stack([r * np.cos(t), r * np.sin(t), 0 * t], 1)]); q = np.arange(n); u = np.array([(uv[0] + uv[1]) / 2, (uv[2] + uv[3]) / 2]) + np.stack([-v[:, 0] / r * (uv[1] - uv[0]) / 2, v[:, 1] / r * (uv[3] - uv[2]) / 2], 1); return pindah((v, np.stack([0 * q, (q + 1) % n + 1, q + 1], 1), np.tile([0, 0, -1.], (n + 1, 1)), u), c, rx, ry)
def jahitan(P, atas, langkah=.0075, w=.0011, isi=.62):
    """Benang jahit sungguhan: tiap tusukan satu atap kecil (4 segitiga). P: jalur, atas: arah menonjol"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, int(d[-1] / langkah)); at = lambda s: np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1); s = np.arange(n) * langkah; a, b = at(s), at(s + langkah * isi); A = np.broadcast_to(np.array(atas, float), P.shape); U = np.stack([np.interp(s, d, A[:, i]) for i in range(3)], 1); T = b - a; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(U, T); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    v = np.stack([a - S * w, b - S * w, b + U * w * .9, a + U * w * .9, a + S * w, b + S * w], 1).reshape(-1, 3); nn = np.stack([U - S, U - S, U, U, U + S, U + S], 1).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True); k = np.arange(n)[:, None] * 6; f = np.stack([np.hstack([k, k + 1, k + 2]), np.hstack([k, k + 2, k + 3]), np.hstack([k + 3, k + 2, k + 5]), np.hstack([k + 3, k + 5, k + 4])], 1).reshape(-1, 3)
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); balik = (g * nn[f[:, 0]]).sum(1) < 0; f[balik] = f[balik][:, ::-1]; return v, f, nn
def cincin(r, t, c, rx=0., n=40, d=.004): return pindah(putar([(0, r), (-d, r - t * .15), (-d, r - t * .85), (0, r - t)], n, 2), c, rx)
def kisi(add, c, w, h, rx=0., ry=0., bilah=5, sisi=1, dalam=.034):
    """Ventilasi: bingkai, lorong gelap, bilah miring, tuas krom."""
    from mathutils import Euler
    P = lambda m: pindah(m, c, rx, ry); b = .006; add('gelap', P(balok((w, h, .004), (0, 0, dalam), b=0))); add('kulit', *[P(balok((w + b * 2, b, dalam), (0, s * (h + b) / 2, dalam / 2 - .004), b=.002, s=1)) for s in (1, -1)], *[P(balok((b, h, dalam), (s * (w + b) / 2, 0, dalam / 2 - .004), b=.002, s=1)) for s in (1, -1)])
    for i in range(bilah): y = (i + .5) / bilah * h - h / 2; add('abu', P(balok((w, .0026, .022), (0, y, .012), (.30, 0, 0), .0008, 1)))
    add('abu', *[P(balok((.002, h, .012), (x, 0, .026), b=0)) for x in np.linspace(-w / 2, w / 2, 7)[1:-1]]); add('krom', P(balok((.030, .0065, .010), (0, 0, -.001), b=.002))); add('gelap', *[P(balok((.030, .0008, .0105), (0, d, -.0015), b=0)) for d in (-.0018, .0018)])
def rakit_kabin():
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); NL = 53
    lebar = np.linspace(-.71, .71, NL); ax = np.abs(lebar); bump = np.exp(-(np.abs(lebar - X) / .235) ** 4)
    # ---- dasbor atas: bantalan melengkung, naik di atas kluster jam ----
    dep = .455 - .050 * np.exp(-((lebar - X) / .20) ** 2) + .02 * (ax / .76) ** 4; p = np.stack([lebar, np.full(NL, .868) + .022 * np.exp(-((lebar - X) / .21) ** 2), dep], 1)
    add('kulit', sapu(p, [(-.004, -.034), (.010, -.030), (.0145, -.020), (.0145, -.006), (.009, .003), (-.004, .009), (-.03, .014), (-.06, .018), (-.15, .014), (-.27, .004), (-.27, -.03)], tajam=.45))
    for o in ((0, .0012, .0125), (0, .0062, .0035)): add('jahit', jahitan(p + [0, o[1] + .0012, -o[2]], (0, .8, -.6)))
    add('gelap', sapu(p + [0, -.0365, .004], kotak(.005, .0016, .4)))              # celah bayangan di bawah bantalan
    from potong import ke_permukaan
    zk = np.interp(ax, [0, .3, .6, .71], [1.03, .95, .78, .66]); K_, _ = ke_permukaan(np.stack([zk, ax], 1), 1, 1.4, .4); K_[:, 0] = lebar; K_[:, 1] -= .014; a = p + [0, .004, .23]; v = np.vstack([a, K_]); q = np.arange(NL - 1); add('alkantara', (v, np.vstack([np.stack([q, q + NL, q + 1], 1), np.stack([q + 1, q + NL, q + NL + 1], 1)]), np.tile([0, 1., 0], (2 * NL, 1))))
    add('abu', sapu(K_ * [1, 1, 1] + [0, .006, -.035], kotak(.018, .002, .4)))                                        # kisi penghilang embun
    # ---- muka dasbor: panel atas, lis karbon + strip krom, lis bawah ----
    add('kulit', sapu(p + [0, -.105, .048], [(0, -.075), (.012, -.05), (.012, .06), (0, .078), (-.1, .078), (-.1, -.075)], tajam=.5))
    kn = p[lebar < .128]; add('lis', sapu(kn + [0, -.163, .024], [(.004, -.020), (.010, -.012), (.011, .004), (.004, .016), (-.02, .018), (-.02, -.022)], tajam=.5)); add('krom', sapu(kn + [0, -.146, .018], kotak(.004, .0022, .4)), sapu(kn + [0, -.187, .022], kotak(.003, .0014, .4)))
    ki = p[lebar > .60]; add('lis', sapu(ki + [0, -.163, .024], [(.004, -.020), (.010, -.012), (.011, .004), (.004, .016), (-.02, .018), (-.02, -.022)], tajam=.5)); add('krom', sapu(ki + [0, -.146, .018], kotak(.004, .0022, .4)))
    add('krem', sapu(p + [0, -.27, .10], [(0, -.13), (.018, -.09), (.030, -.02), (.026, .05), (.004, .094), (-.05, .1), (-.05, -.12)], tajam=.5))
    pn = p[(lebar < -.24)]; add('krem', sapu(pn + [0, -.088, .032], [(0, -.044), (.006, -.040), (.007, .040), (0, .045), (-.02, .045), (-.02, -.044)], tajam=.5)); add('jahit', jahitan(pn + [0, -.125, .0235], (0, 0, -1)))
    # ---- kluster jam: rumah gelap, tudung, tiga cincin ----
    t = np.linspace(np.pi, 0, 25); luar = [(X + .232 * np.sign(np.cos(k)) * abs(np.cos(k)) ** .72, .818 + .122 * np.sin(k) ** .55) for k in t]; add('gelap', pindah(pelat(luar + [(X + .222, .792), (X - .222, .792)], .012, 2, 0, .004, 2), (0, 0, .432)))
    R0 = np.array([(x, y, .420 - .014 * np.sin(k)) for (x, y), k in zip(luar, t)]); add('alkantara', sapu(R0, [(.0, -.012), (.004, -.010), (.004, .060), (-.012, .060), (-.015, -.006), (-.010, -.012)], up=(0, 0, -1), tajam=.4)); add('gauge', quad((X, .860, .3900), .368, .138, -.18))
    for x, r, w in ((X, .0635, .0075), (X + .1262, .0535, .003), (X - .1262, .0535, .003)): add('krom' if r > .06 else 'gelap', cincin(r, w, (x, .860, .3885), -.18, 48, .006))
    add('gelap', cincin(.0560, .0035, (X, .860, .3880), -.18, 48, .004)); add('mika2', quad((X, .866, .384), .38, .146, -.18)) if False else None
    # ---- layar tengah 10,9 inci ----
    add('gelap', balok((.345, .128, .016), (-.045, .815, .434), (-.10, .05, 0), .008, 3)); add('layar', quad((-.045, .8155, .4248), .303, .1136, -.10, .05, uv=(0, 1, .625, 1)))
    # ---- deretan sakelar, ventilasi tengah ----
    add('gelap', balok((.222, .030, .020), (-.045, .688, .447), (.10, 0, 0), .009, 3))
    for i in range(5): x = -.045 - (i - 2) * .0395; add('abu' if i != 2 else 'abu', balok((.032, .017, .020), (x, .689, .434), (.35, 0, 0), .003)); add('layar', quad((x, .6925, .4215), .0255, .0125, .55, uv=atl(258 + i * 96, 514 + 22, 350 + i * 96, 606 - 14)))
    add('kulit', balok((.262, .072, .016), (-.045, .634, .456), (.10, 0, 0), .010, 3)); [kisi(add, (-.045 + s * .060, .634, .443), .104, .044, .10, 0, 5) for s in (1, -1)]; add('abu', *[pindah(putar([(-.004, .015), (.004, .015)], 20, 0), (-.045 + s * .122, .634, .452)) for s in (1, -1)]); add('kuning', *[balok((.0015, .010, .002), (-.045 + s * .122, .634, .4365), b=0) for s in (1, -1)])
    # ---- ventilasi samping + kenop lampu ----
    for s in (1, -1): kisi(add, (s * .652, .800, .452), .088, .058, 0, s * .16, 5); add('lis', sapu(lengkung([(s * .590, .845, .455), (s * .584, .800, .444), (s * .592, .757, .452), (s * .640, .742, .458), (s * .700, .745, .470)], 14), kotak(.006, .009, .5), up=(0, 0, -1), tajam=.4))
    add('abu', balok((.086, .044, .010), (.628, .668, .452), (.12, -.15, 0), .008, 3)); add('krom', cincin(.0225, .003, (.613, .668, .4455), .12, 32, .005)); add('gelap', pindah(putar([(0, .0195), (-.010, .0185), (-.012, .015), (-.012, .0001)], 28, 2), (.613, .668, .446), .12)); add('layar', cakram((.613, .6695, .4332), .0150, atl(902, 518, 1018, 634), .12, 24)); add('layar', quad((.653, .668, .4405), .020, .022, .12, -.15, uv=atl(4, 654, 60, 754)))
    # ---- jam sprint di atas dasbor, diapit dua kisi ----
    c = np.array([-.045, .925, .545]); add('alkantara', pindah(putar([(.075, .0001), (.070, .022), (.050, .037), (.018, .0455), (-.012, .0480), (-.020, .0465), (-.020, .0420), (.004, .0400)], 36, 2, tajam=.4), c, -.12)); add('krom', cincin(.0410, .0035, c + [0, .001, -.004], -.12, 40)); add('layar', cakram(c + [0, .0005, -.002], .0385, atl(4, 388, 252, 636), -.12, 36))
    for s in (1, -1):
        d = c + [s * .098, -.031, .012]; add('kulit', pindah(balok((.112, .008, .085), b=.003), d, -.10, -s * .06)); add('gelap', pindah(balok((.098, .002, .068), (0, .0045, 0), b=0), d, -.10, -s * .06)); add('abu', *[pindah(balok((.098, .0025, .007), (0, .0052, z), (.5, 0, 0), b=.0006, s=1), d, -.10, -s * .06) for z in np.linspace(-.028, .028, 6)])
    add('lis', pindah(balok((.105, .006, .05), b=.003), c + [0, -.036, -.012], -.10))
    # ---- konsol tengah ----
    J = [(-.045, .600, .43), (-.045, .548, .30), (-.045, .520, .12), (-.045, .508, -.15), (-.045, .503, -.42)]; L = lengkung(J, 18); add('kulit', sapu(L, kotak(.120, .055, .30), tajam=.5))
    for s in (-1, 1):
        r = L + [s * .098, .0555, 0]; add('alkantara', sapu(r, [(-.020, -.004), (-.018, .010), (-.008, .016), (.008, .016), (.018, .010), (.020, -.004)], tajam=.3)); add('jahit', jahitan(r + [s * .011, .0165, 0], (0, 1, 0)), jahitan(r + [s * .004, .0175, 0], (0, 1, 0))); add('lis', sapu((L + [s * .069, .0575, 0])[1:15], kotak(.009, .0035, .5))); add('krom', sapu((L + [s * .0575, .0585, 0])[1:15], kotak(.0014, .002, .4)))
    add('abu', sapu((L + [0, .0545, 0])[1:15], kotak(.057, .004, .5)))
    ca = lambda z: float(np.interp(-z, -L[:, 2], L[:, 1])) + .0595; rx = .15
    add('gelap', balok((.062, .004, .150), (-.045, ca(.17), .17), (rx, 0, 0), .002)); add('krom', *[balok((.0016, .004, .152), (-.045 + s * .032, ca(.17) + .001, .17), (rx, 0, 0), b=0) for s in (1, -1)])
    add('layar', pindah((lambda m: m)(quad((0, 0, 0), .019, .058, uv=atl(800, 512, 864, 740))), (-.072, ca(.165) + .0034, .165), np.pi / 2 + rx)); add('layar', quad((-.045, ca(.062) + .0045, .062), .072, .0175, np.pi / 2 + .09, uv=atl(258, 640, 640, 726)))
    add('gelap', pindah(putar([(0, .022), (.010, .019), (.018, .012), (.055, .0095)], 24, 1, tajam=.4), (-.038, ca(.175), .175), -.10)); add('kulit', pindah(bola(1, (0, .078, 0), (.0215, .034, .026), 3.4, 24), (-.038, ca(.175), .170), -.12)); add('krom', pindah(bola(1, (0, .104, .001), (.0165, .0115, .0225), 3, 24), (-.038, ca(.175), .170), -.12), pindah(balok((.044, .003, .046), (0, .064, 0), b=.0014), (-.038, ca(.175), .170), -.12))
    add('krom', pindah(putar([(0, .0185), (.012, .0180), (.016, .016)], 32, 1), (.004, ca(.285), .285), -.22)); add('gelap', pindah(putar([(.0145, .0160), (.0165, .0150), (.0165, .0001)], 32, 1), (.004, ca(.285), .285), -.22)); add('abu', *[balok((.020, .006, .014), (-.066 - i * .024, ca(.285) + .003, .285), (.2, 0, 0), .002) for i in range(2)])
    add('krem', sapu(lengkung([(-.045, .566, -.14), (-.045, .600, -.20), (-.045, .606, -.34), (-.045, .600, -.46)], 9), kotak(.066, .022, .7), tajam=.4)); [add('jahit', jahitan(lengkung([(-.045 + s * .050, .624, -.21), (-.045 + s * .050, .6285, -.34), (-.045 + s * .050, .622, -.46)], 9), (0, 1, 0))) for s in (1, -1)]
    # ---- pintu ----
    for s in (1, -1):
        z = np.linspace(.56, -.62, 22); g = lambda y0, dx=0.: np.stack([s * (.750 - .015 * ((z + .05) / .6) ** 2 - dx), np.full(22, y0), z], 1); W = lambda P: P if s > 0 else [(-a, b) for a, b in P][::-1]
        add('kulit', sapu(g(.80), W([(-.03, -.062), (.018, -.056), (.026, -.030), (.026, .040), (.016, .062), (-.004, .072), (-.03, .072)]), tajam=.35)); [add('jahit', jahitan(g(.80 + y, dx), (-s * .7, .7, 0))) for y, dx in ((.0505, .0255), (.0620, .0185))]
        add('krem', sapu(g(.56), W([(-.03, -.24), (.004, -.23), (.010, -.10), (.006, .16), (0, .185), (-.03, .185)]), tajam=.5)); add('gelap', sapu(g(.737, .010)[1:-1], kotak(.004, .003, .5)))
        r = lengkung([(s * .738, .712, .34), (s * .734, .700, .12), (s * .732, .672, -.12), (s * .738, .640, -.40)], 14); add('lis', sapu(r, W([(-.004, -.034), (.008, -.028), (.010, .022), (.002, .030), (-.012, .028), (-.012, -.034)]), tajam=.5)); add('krom', sapu(r + [-s * .006, .033, 0], kotak(.0022, .0018, .4)))
        add('gelap', balok((.012, .062, .10), (s * .738, .690, .235), b=.005)); add('layar', *[(lambda m: m if s > 0 else (m[0] * [1, 1, 1], m[1], m[2], m[3]))(quad((s * .7305, .690, .258 - i * .045), .036, .05, 0, -s * np.pi / 2, uv=atl(4 + i * 64, 654, 60 + i * 64, 754))) for i in range(2)])
        add('sabuk', sapu(lengkung([(s * .728, .700, .055), (s * .700, .690, .050), (s * .690, .645, .040), (s * .700, .612, .030), (s * .722, .622, .026), (s * .728, .660, .028)], 18), kotak(.0022, .0135, .4), up=(0, .1, 1)))
        A = lengkung([(s * .742, .520, .36), (s * .712, .560, .24), (s * .696, .578, .05), (s * .694, .580, -.22), (s * .735, .560, -.44)], 18); add('krem', sapu(A, kotak(.036, .024, .75), tajam=.3)); add('jahit', jahitan(A + [-s * .022, .0232, 0], (0, 1, 0)), jahitan(A + [-s * .029, .0195, 0], (-s * .5, .8, 0)))
        add('gelap', pindah(balok((.050, .008, .105), b=.004), (s * .700, .604, .09), -.06)); add('layar', *[pindah(quad((0, 0, 0), .020, .034, uv=atl(4 + i * 64, 654, 60 + i * 64, 754)), (s * .700 + (.012 if i % 2 else -.012), .6088, .075), np.pi / 2 - .06) for i in range(2)]); add('krom', pindah(cincin(.0125, .0025, (0, 0, 0)), (s * .700, .6085, .122), np.pi / 2))
        add('gelap', *[pindah(putar([(0, .062), (-.006, .060), (-.007, .054)], 30, 0), (s * .744, .440, .33)) if s < 0 else pindah(putar([(0, .062), (.006, .060), (.007, .054)][::1], 30, 0), (s * .728, .440, .33))]); add('kulit', sapu(lengkung([(s * .738, .395, .22), (s * .705, .390, .05), (s * .705, .390, -.25), (s * .738, .395, -.42)], 10), kotak(.012, .055, .5), tajam=.4))
        # pilar A & plafon mengikuti rangka
        add('alkantara', sapu(lengkung([(s * .695, .885, .60), (s * .655, 1.005, .42), (s * .605, 1.110, .25), (s * .550, 1.195, .08), (s * .53, 1.225, -.15), (s * .52, 1.215, -.45), (s * .49, 1.155, -.75)], 26), kotak(.022, .020, .6), tajam=.4)); add('gelap', balok((.02, .085, .05), (s * .728, .905, .50), (.45, 0, 0), .006))
    xx = np.linspace(-.53, .53, 13); add('alkantara', sapu(np.stack([xx, 1.262 - .12 * xx ** 2, np.full(13, .055)], 1), kotak(.05, .012, .5)), sapu([(0, 1.268, .10), (0, 1.285, -.10), (0, 1.288, -.35), (0, 1.262, -.62), (0, 1.215, -.85)], [(-.50, -.045), (-.3, -.012), (0, 0), (.3, -.012), (.50, -.045), (.5, -.050), (0, -.006), (-.5, -.050)], tajam=.3))
    for s in (1, -1): add('kulit', balok((.30, .010, .115), (s * .30, 1.236, .045), (-.12, 0, -s * .05), .005)); add('gelap', balok((.10, .002, .05), (s * .30, 1.2295, .045), (-.12, 0, -s * .05), b=0))
    add('gelap', balok((.11, .016, .07), (0, 1.243, .06), (-.10, 0, 0), .006)); add('abu', *[balok((.018, .004, .014), (x, 1.2345, .06), (-.10, 0, 0), .001, 1) for x in (-.034, -.011, .011, .034)])
    # ---- spion tengah: rumah, batang, kaca (diisi gambar hidup di game) ----
    add('gelap', bola(1, (0, 1.150, .205), (.122, .036, .020), 3.4, 28), sapu([(0, 1.24, .20), (0, 1.17, .215)], bulat(.010, 10)), bola(1, (0, 1.236, .195), (.028, .012, .03), 2.4, 16)); add('spion', quad((0, 1.150, .1838), .222, .056))
    # ---- pedal logam berlubang & lantai ----
    for x, w, h, y in ((X - .115, .052, .150, .365), (X + .012, .080, .108, .405), (X + .150, .060, .170, .355)): m = lambda k: pindah(k, (x, y, .600), -.38); add('krom', m(balok((w, h, .007), b=.0025))); add('gelap', *[m(balok((.0055, h * .74, .003), (d, 0, -.0035), b=0)) for d in np.linspace(-w * .30, w * .30, 4)]); add('gelap', sapu([(x, y + h * .3, .61), (x, y + h * .5 + .08, .68)], bulat(.009, 8)))
    add('kulit', balok((1.5, .02, 1.9), (0, .20, -.1), b=0), balok((1.5, .55, .03), (0, .42, .72), (.25, 0, 0), b=0), balok((1.36, .45, .05), (0, .60, -.92), (.35, 0, 0), b=.02))
    for s in (1, -1): add('alkantara', balok((.44, .008, .52), (s * .36, .216, .36), b=.003)); add('jahit', jahitan([(s * .15, .2215, .12), (s * .15, .2215, .60), (s * .57, .2215, .60), (s * .57, .2215, .12), (s * .15, .2215, .12)], (0, 1, 0), .012, .0018))
    add('kulit', *[balok((.03, .74, .40), (s * .715, .49, .66), b=0) for s in (1, -1)])             # penutup samping ruang kaki
    # ---- jok sport 18 arah: bantal samping tebal, tengah bergaris jahit, sandaran kepala menyatu ----
    import bmesh
    for s in (1, -1):
        c = s * X; P = lengkung([(c, .375, .175), (c, .350, .05), (c, .335, -.10), (c, .355, -.26), (c, .47, -.405), (c, .70, -.480), (c, .90, -.535), (c, 1.00, -.565), (c, 1.09, -.590), (c, 1.145, -.605)], 30); t = np.linspace(0, 1, 30); w = np.interp(t, [0, .3, .5, .70, .80, .87, .95, 1], [.235, .248, .255, .245, .205, .125, .120, .100]); T = np.gradient(P, axis=0); N = np.cross(T, [1, 0, 0]); N /= -np.linalg.norm(N, axis=1, keepdims=True); N = N * np.where((N @ np.array([0, .7, .7]))[:, None] < 0, -1, 1)
        bol = np.interp(t, [0, .25, .55, .75, .85, 1], [.075, .100, .125, .105, .055, .045]); bm = [(-1, .62), (-.95, 1.02), (-.82, 1.08), (-.66, .62), (-.60, .22), (-.3, .30), (0, .32), (.3, .30), (.60, .22), (.66, .62), (.82, 1.08), (.95, 1.02), (1, .62), (.98, -.4), (.5, -.75), (-.5, -.75), (-.98, -.4)]; m = len(bm); tengah = range(4, 8)
        for k, idx in (('kulit', [q for q in range(m) if q not in tengah]), ('krem', list(tengah))):
            q = bmesh.new(); R = [[q.verts.new(P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * b * bol[i]) for a, b in bm] for i in range(30)]
            for i in range(29):
                for j in idx: q.faces.new([R[i][j], R[i][(j + 1) % m], R[i + 1][(j + 1) % m], R[i + 1][j]])
            if k == 'kulit': q.faces.new(R[0]); q.faces.new(R[-1])
            bmesh.ops.recalc_face_normals(q, faces=q.faces); v, f, n = _keluar(q, .35)
            if k == 'krem' and (n @ np.array([0, .7, .7])).mean() < 0: f, n = f[:, ::-1], -n
            add(k, (v, f, n))
        for i in [3, 5, 7, 9, 14, 16, 18, 20, 22]: add('jahit', jahitan([P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * (b * bol[i] + .002) for a, b in bm[4:9]], N[i], .010, .0014)); add('gelap', sapu([P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * (b * bol[i] + .0008) for a, b in bm[4:9]], kotak(.0016, .0012, .4), up=N[i]))
        for sg in (1, -1): add('jahit', jahitan(np.array([P[i] + np.array([1, 0, 0]) * sg * .82 * w[i] + N[i] * (1.08 * bol[i] + .002) for i in range(1, 24)]), N[1:24], .011, .0014))
        add('gelap', balok((.40, .10, .42), (c, .27, -.06), b=.02))
    return B
def setir():
    """Setir di titik nol, sumbu putar = z, muka ke -z (pengemudi)."""
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); n = 96; t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; R = .178; pos = lambda r, a, z=0.: np.stack([r * np.sin(a), r * np.cos(a) * np.where(np.cos(a) < 0, .985, 1), np.zeros_like(a) + z], -1)
    jempol = np.exp(-((np.abs(np.abs((t + np.pi) % (2 * np.pi) - np.pi) - 1.02)) / .17) ** 2); r = .0158 + .0036 * jempol + .0012 * (np.cos(t) < -.75)
    add('kulit', sapu(pos(R, t), bulat(1, 16), up=(0, 0, 1), skala=[(q, q * 1.14) for q in r], loop=True, tajam=.2))
    tt = np.r_[np.linspace(.09, 2 * np.pi - .09, 140)]; ri = np.interp(tt, t, r); add('jahit', jahitan(pos(1, tt) * (R - ri[:, None] * .98) + [0, 0, -.0035], -pos(1, tt), .0068, .0010)); [add('gelap', sapu(pos(R, np.linspace(k - .003, k + .003, 2)), bulat(1, 16), up=(0, 0, 1), skala=[(np.interp(k % (2 * np.pi), t, r) + .0003, (np.interp(k % (2 * np.pi), t, r) + .0003) * 1.14)] * 2, tutup=False)) for k in (.75, 1.98, 2 * np.pi - .75, 2 * np.pi - 1.98)]
    # bantalan airbag
    add('kulit', putar([(.034, .0720), (.004, .0760), (-.014, .0735), (-.024, .0670), (-.0285, .0580), (-.0290, .0530)], 56, 2, tajam=.4)); add('gelap', putar([(-.0290, .0530), (-.0265, .0523), (-.0290, .0514)], 56, 2)); add('kulit', putar([(-.0290, .0514), (-.0325, .0470), (-.0345, .0330), (-.0352, .0160), (-.0354, .0001)], 56, 2, tajam=.2)); add('stiker', quad((0, .003, -.0362), .040, .050, uv=(0, .105, 0, .25))); add('layar2', quad((0, -.036, -.0352), .026, .006)) if False else None
    for s in (1, -1):
        O = lambda P: [(s * x, y, z) for x, y, z in P]; pr = kotak(.0125, .0075, .55)
        # palang ganda berbentuk bingkai: atas, bawah, penghubung di lingkar
        add('kulit', sapu(lengkung(O([(.058, .034, -.010), (.095, .036, -.008), (.132, .035, -.004), (.166, .031, .001)]), 9), pr, up=(0, 0, -1), tajam=.35), sapu(lengkung(O([(.060, -.022, -.010), (.095, -.026, -.008), (.132, -.025, -.004), (.166, -.018, .001)]), 9), pr, up=(0, 0, -1), tajam=.35), sapu(lengkung(O([(.150, .036, -.003), (.158, .008, -.003), (.152, -.026, -.003)]), 7), kotak(.0085, .0080, .5), up=(0, 0, -1), tajam=.35))
        add('gelap', balok((.034, .017, .012), (s * .100, .006, -.004), b=.004)); add('krom', balok((.022, .0035, .006), (s * .100, .006, -.0095), b=.0012)); add('abu', *[balok((.026, .0014, .004), (s * .100, .006 + d, -.0095), b=0) for d in (-.0055, .0055)])
        # palang bawah karbon berbentuk V
        add('lis', sapu(lengkung(O([(.030, -.066, -.012), (.0285, -.100, -.010), (.0265, -.136, -.006), (.0250, -.164, 0)]), 9), kotak(.0088, .0072, .45), up=(0, 0, -1), tajam=.35))
        # tuas perpindahan gigi + label
        add('lis', pindah(pelat([(s * a, b) for a, b in ((.086, .046), (.098, .066), (.120, .074), (.131, .068), (.129, .046), (.113, .018), (.108, -.020), (.094, -.048), (.082, -.046), (.090, -.010))][::s], .0055, 2, 0, .0016, 1), (0, 0, .036))); add('layar', quad((s * .1135, .054, .0325), .015, .015, uv=atl(772, 388, 892, 508) if s > 0 else atl(900, 388, 1020, 508)))
        for i, (x, y) in enumerate(((.0900, -.0700),) if s < 0 else ()):    # empat kenop
            c = (s * x, y, 0); add('gelap', pindah(putar([(.020, .0140), (.012, .0182), (-.006, .0182), (-.009, .0172)], 30, 2, tajam=.5), c)); add('abu', pindah(putar([(-.009, .0172), (-.0125, .0162), (-.0132, .0150), (-.0132, .0001)], 30, 2), c)); add('gelap', *[pindah(balok((.0016, .0014, .012), (.0184 * np.cos(k), .0184 * np.sin(k), .002), (0, 0, k), b=0), c) for k in np.arange(24) * .2618])
            j = (0, 1)[i] if s > 0 else (2, 3)[i]; add('layar', cakram((c[0], c[1], -.0135), .0148, atl(258 + j * 128, 386, 382 + j * 128, 510), n=28))
        add('kulit', sapu(O([(.060, -.044, -.002), (.090, -.054, 0)]), kotak(.010, .007, .5), up=(0, 0, -1)), sapu(O([(.050, -.060, -.002), (.062, -.084, 0)]), kotak(.010, .007, .5), up=(0, 0, -1)))
    add('gelap', pelat([(.0215, -.146), (-.0215, -.146), (-.0185, -.168), (.0185, -.168)][::-1], .012, 2, -.004, .003, 2)); add('layar', quad((0, -.1565, -.0108), .026, .0135, uv=atl(644, 640, 768, 712))); add('gelap', putar([(.03, .040), (.12, .046), (.14, .046)], 28, 2)); return B
