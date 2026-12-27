"""Interior mengikuti foto cockpit: setir alcantara, tiga jam, layar tengah, konsol, pintu, jok ember."""
import numpy as np; from bagian import *; from collections import defaultdict
X = .36                                             # sumbu pengemudi (setir kiri)
def quad(c, w, h, rx=0., ry=0., uv=(0, 1, 0, 1)):   # menghadap ke belakang (-z)
    v = np.array([(w / 2, -h / 2, 0), (-w / 2, -h / 2, 0), (-w / 2, h / 2, 0), (w / 2, h / 2, 0)]); m = (v, np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 0, -1.], (4, 1)), np.array([(uv[0], uv[2]), (uv[1], uv[2]), (uv[1], uv[3]), (uv[0], uv[3])])); return pindah(m, c, rx, ry)
def rakit_kabin():
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    lebar = np.linspace(-.71, .71, 25); ax = np.abs(lebar)
    # dasbor atas: bantalan melengkung, menonjol di depan pengemudi
    dep = .455 - .050 * np.exp(-((lebar - X) / .20) ** 2) + .02 * (ax / .76) ** 4; p = np.stack([lebar, np.full(25, .868) + .022 * np.exp(-((lebar - X) / .21) ** 2), dep], 1)
    add('alkantara', sapu(p, [(.0, -.028), (.012, -.014), (.004, .004), (-.06, .018), (-.27, .004), (-.27, -.03)], tajam=.45)); add('jahit', sapu(p + [0, .0075, .016], bulat(.0016, 4)))
    # sambungan dasbor sampai tepi bawah kaca
    from potong import ke_permukaan
    zk = np.interp(ax, [0, .3, .6, .71], [1.03, .95, .78, .66]); K_, _ = ke_permukaan(np.stack([zk, ax], 1), 1, 1.4, .4); K_[:, 0] = lebar; K_[:, 1] -= .014; a = p + [0, .004, .23]; v = np.vstack([a, K_]); q = np.arange(24); add('alkantara', (v, np.vstack([np.stack([q, q + 25, q + 1], 1), np.stack([q + 1, q + 25, q + 26], 1)]), np.tile([0, 1., 0], (50, 1))))
    # muka dasbor
    add('kulit', sapu(p + [0, -.105, .045], [(0, -.075), (.012, -.05), (.012, .06), (0, .078), (-.1, .078), (-.1, -.075)], tajam=.5)); add('karbon', sapu(p[2:-2] + [0, -.158, .028], kotak(.006, .015, .4))); add('krom', sapu(p[2:-2] + [0, -.141, .026], kotak(.004, .003, .4)))
    add('kulit', sapu(p + [0, -.27, .10], [(0, -.11), (.02, -.06), (.01, .09), (-.05, .1), (-.05, -.1)], tajam=.5))
    # kluster jam + tudung
    add('gelap', balok((.385, .145, .04), (X, .866, .410), (-.18, 0, 0), .012)); add('gauge', quad((X, .866, .3875), .345, .1294, -.18))
    for x, r in ((X, .060), (X + .118, .050), (X - .118, .050)): add('krom', pindah(putar([(0, r), (-.006, r - .001), (-.006, r - .005), (0, r - .006)], 36, 2), (x, .866, .385), -.18))
    a = np.linspace(-.215, .215, 15); add('alkantara', sapu(np.stack([X + a, .932 + .020 * (1 - (a / .215) ** 2), np.full(15, .400)], 1), kotak(.045, .007, .6)))
    # layar tengah, ventilasi, tombol
    add('gelap', balok((.315, .118, .016), (-.045, .822, .428), (-.12, .05, 0), .006)); add('layar', quad((-.045, .822, .4185), .295, .1106, -.12, .05))
    for x, w in ((X + .305, .10), (-.42, .11), (-.62, .11)): add('gelap', balok((w, .055, .02), (x, .800, .448), b=.008)); add('abu', *[balok((w - .014, .004, .022), (x, .800 + d, .444), (.25, 0, 0), .001, 1) for d in (-.016, -.005, .006, .017)], balok((.022, .006, .012), (x, .800, .430), b=.002))
    add('gelap', balok((.22, .055, .02), (-.045, .655, .440), b=.008)); add('abu', *[balok((.098, .004, .022), (-.045 + s * .055, .655 + d, .436), (.25, 0, 0), .001, 1) for s in (-1, 1) for d in (-.016, -.005, .006, .017)])
    add('krom', *[balok((.026, .013, .026), (-.045 + (i - 2) * .037, .713, .424), (.3, 0, 0), .003) for i in range(5) if i != 2]); add('merah2', balok((.026, .013, .026), (-.045, .713, .424), (.3, 0, 0), .003))
    add('gelap', bola(1, (-.02, .925, .57), (.046, .042, .05), 2.2, 20)); add('krom', pindah(putar([(0, .034), (-.005, .033), (-.005, .029), (0, .028)], 28, 2), (-.02, .930, .519), -.15)); add('gelap', *[balok((.10, .006, .05), (-.02 + s * .115, .912, .55), (.12, 0, 0), .003) for s in (-1, 1)])
    # konsol
    add('kulit', sapu(lengkung([(-.045, .60, .42), (-.045, .545, .28), (-.045, .515, .10), (-.045, .505, -.15), (-.045, .50, -.42)], 14), kotak(.115, .06, .35), tajam=.5)); add('karbon', sapu(lengkung([(-.045, .660, .41), (-.045, .606, .28), (-.045, .577, .10), (-.045, .567, -.10)], 12), kotak(.085, .003, .5)))
    for s in (-1, 1): add('jahit', sapu(lengkung([(-.045 + s * .10, .658, .41), (-.045 + s * .10, .605, .28), (-.045 + s * .10, .577, .10), (-.045 + s * .10, .566, -.15), (-.045 + s * .10, .561, -.40)], 16), bulat(.0016, 4)))
    add('gelap', balok((.075, .012, .14), (-.045, .592, .16), (.16, 0, 0), .005)); add('kulit', bola(1, (-.045, .672, .165), (.026, .038, .032), 3, 18), putar([(.59, .017), (.66, .014)], 16, 1) if False else pindah(putar([(0, .018), (.06, .012)], 16, 1), (-.045, .595, .165))); add('krom', bola(1, (-.045, .698, .160), (.020, .013, .026), 2.6, 16)); add('krom', pindah(putar([(0, .018), (.018, .016), (.018, .0001)], 20, 1), (.03, .605, .27), .2))
    # pintu: panel, sandaran, tali biru, lis karbon
    for s in (1, -1):
        z = np.linspace(.55, -.62, 16); dx = lambda y0: np.stack([s * (.750 - .015 * ((z + .05) / .6) ** 2), np.full(16, y0), z], 1)
        add('alkantara', sapu(dx(.80), [(-.03, -.09), (.022, -.075), (.022, .05), (.008, .066), (-.012, .070)] if s > 0 else [(.012, .070), (-.008, .066), (-.022, .05), (-.022, -.075), (.03, -.09)], tajam=.5)); add('kulit', sapu(dx(.52), [(-.03, -.2), (.0, -.19), (.0, .20), (-.03, .2)] if s > 0 else [(.03, .2), (0, .20), (0, -.19), (.03, -.2)], tajam=.5))
        add('jahit', sapu(dx(.866) + [-s * .012, 0, 0], bulat(.0016, 4))); add('karbon', sapu(dx(.715)[2:12] + [-s * .020, 0, 0], kotak(.004, .018, .4))); add('sabuk', sapu(lengkung([(s * .742, .715, .10), (s * .712, .665, .085), (s * .722, .60, .06), (s * .745, .625, .02)], 9), kotak(.003, .013, .4), up=(0, .3, 1)))
        add('alkantara', sapu(lengkung([(s * .735, .56, .30), (s * .705, .575, .05), (s * .70, .575, -.25), (s * .735, .56, -.42)], 12), kotak(.035, .028, .7), tajam=.4))
        # pilar A & plafon mengikuti rangka
        add('alkantara', sapu(lengkung([(s * .695, .885, .60), (s * .655, 1.005, .42), (s * .605, 1.110, .25), (s * .550, 1.195, .08), (s * .53, 1.225, -.15), (s * .52, 1.215, -.45), (s * .49, 1.155, -.75)], 22), kotak(.022, .020, .6), tajam=.4))
    xx = np.linspace(-.53, .53, 11); add('alkantara', sapu(np.stack([xx, 1.262 - .12 * xx ** 2, np.full(11, .055)], 1), kotak(.05, .012, .5)), sapu([(0, 1.268, .10), (0, 1.285, -.10), (0, 1.288, -.35), (0, 1.262, -.62), (0, 1.215, -.85)], [(-.50, -.045), (-.3, -.012), (0, 0), (.3, -.012), (.50, -.045), (.5, -.050), (0, -.006), (-.5, -.050)], tajam=.3))
    # spion tengah
    add('gelap', bola(1, (0, 1.150, .20), (.115, .033, .018), 3.2, 20), sapu([(0, 1.24, .20), (0, 1.17, .21)], bulat(.010, 8))); add('krom', quad((0, 1.150, .181), .172, .040))
    # pedal & lantai
    add('krom', *[balok((w, h, .008), (x, y, .60), (-.35, 0, 0), .003) for x, w, h, y in ((X - .10, .05, .15, .37), (X + .02, .075, .11, .40), (X + .15, .05, .13, .37))]); add('kulit', balok((1.5, .02, 1.9), (0, .20, -.1), b=0), balok((1.5, .55, .03), (0, .42, .72), (.25, 0, 0), b=0), balok((1.36, .45, .05), (0, .60, -.92), (.35, 0, 0), b=.02))
    # jok ember
    for s in (1, -1):
        c = s * X; P = lengkung([(c, .36, .16), (c, .335, -.05), (c, .36, -.26), (c, .48, -.42), (c, .72, -.505), (c, .93, -.565), (c, 1.06, -.605), (c, 1.125, -.625)], 22); t = np.linspace(0, 1, 22); w = np.interp(t, [0, .3, .5, .72, .85, .93, 1], [.235, .245, .25, .25, .175, .135, .095]); T = np.gradient(P, axis=0); N = np.cross(T, [1, 0, 0]); N /= -np.linalg.norm(N, axis=1, keepdims=True); N = N * np.where((N @ np.array([0, .7, .7]))[:, None] < 0, -1, 1)
        bol = np.interp(t, [0, .25, .55, .75, .9, 1], [.05, .10, .13, .09, .04, .02]); bm = [(-1, 1.0), (-.92, 1.12), (-.80, .95), (-.60, .28), (0, .12), (.60, .28), (.80, .95), (.92, 1.12), (1, 1.0), (1.0, -.3), (.5, -.55), (-.5, -.55), (-1.0, -.3)]
        import bmesh; from bagian import _keluar; q = bmesh.new(); R = [[q.verts.new(P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * b * bol[i]) for a, b in bm] for i in range(22)]
        for i in range(21):
            for j in range(13): q.faces.new([R[i][j], R[i][(j + 1) % 13], R[i + 1][(j + 1) % 13], R[i + 1][j]])
        q.faces.new(R[0]); q.faces.new(R[-1]); bmesh.ops.recalc_face_normals(q, faces=q.faces); add('alkantara', _keluar(q, .35)); k = 18; add('stiker', pindah(quad((0, 0, 0), .15, .034, uv=(.15, .47, .05, .2)), P[k] + N[k] * .020, 0, np.pi) if False else (lambda m: (m[0] * [-1, 1, -1], m[1], m[2] * [1, 1, -1], m[3]))(quad((-c, .985, .548), .16, .036, uv=(.15, .47, .06, .2))))
    # palang belakang biru gelap
    for s in (1, -1): add('sabuk', sapu(lengkung([(s * .56, .60, -.86), (s * .54, .95, -.84), (s * .44, 1.14, -.82), (0, 1.175, -.82)], 14), bulat(.019, 10)), sapu([(s * .50, 1.05, -.83), (s * .42, .75, -1.35)], bulat(.018, 10)))
    return B
def setir():
    """Setir di titik nol, sumbu putar = z, muka ke -z (pengemudi)."""
    B = defaultdict(list); t = np.linspace(0, 2 * np.pi, 49)[:-1]; R = .178; ring = np.stack([R * np.sin(t), R * np.cos(t), np.zeros(48)], 1); r = .0160 + .0022 * np.exp(-((np.abs(np.abs(t - np.pi) - np.pi * .62)) / .22) ** 2); B['alkantara'].append(sapu(ring, bulat(1, 12), up=(0, 0, 1), skala=[(q, q * 1.12) for q in r], loop=True, tajam=.2))
    a = np.linspace(-.055, .055, 5); B['kuning'].append(sapu(np.stack([R * np.sin(a), R * np.cos(a), a * 0], 1), bulat(.0172, 12), up=(0, 0, 1), skala=[(1, 1.12)] * 5)); tt = np.linspace(.09, 2 * np.pi - .09, 60); B['jahit'].append(sapu(np.stack([(R - .0165) * np.sin(tt), (R - .0165) * np.cos(tt), np.full(60, -.004)], 1), bulat(.0012, 4)))
    B['kulit'].append(putar([(.030, .075), (-.004, .073), (-.020, .064), (-.028, .045), (-.030, .0001)], 40, 2, tajam=.4)); B['stiker'].append(quad((0, 0, -.0312), .040, .048, uv=(0, .105, 0, .25)))
    for s in (1, -1):
        B['kulit'].append(sapu(lengkung([(s * .055, .024, -.004), (s * .11, .026, -.002), (s * .166, .034, 0)], 7), kotak(.010, .008, .5), up=(0, 0, -1))); B['kulit'].append(sapu(lengkung([(s * .055, -.020, -.004), (s * .11, -.016, -.002), (s * .170, -.018, 0)], 7), kotak(.013, .008, .5), up=(0, 0, -1))); B['karbon'].append(sapu(lengkung([(s * .018, -.060, -.006), (s * .016, -.11, -.004), (s * .010, -.166, 0)], 7), kotak(.010, .008, .4), up=(0, 0, -1)))
        B['karbon'].append(pelat([(s * .085, .055), (s * .125, .070), (s * .128, .035), (s * .100, -.040), (s * .080, -.045)][::s], .005, 2, .032, .0015, 1)); B['gelap'].append(balok((.040, .012, .012), (s * .10, .005, -.008), b=.003))
        for x, y in ((.093, -.052), (.060, -.092)): B['gelap'].append(pindah(putar([(.012, .0165), (-.010, .0160), (-.013, .0135), (-.013, .0001)], 24, 2), (s * x, y, 0))); B['kuning'].append(pindah(putar([(-.0132, .0140), (-.0140, .0135), (-.0132, .0122)], 24, 2), (s * x, y, 0)))
    B['karbon'].append(balok((.040, .020, .008), (0, -.160, -.006), b=.003)); B['gelap'].append(putar([(.03, .035), (.12, .04)], 20, 2)); return B
