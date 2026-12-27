"""Interior SF90 mengikuti foto: setir rata bawah karbon + LED, jam lengkung, pod udara sayap berbingkai krom, layar penumpang, gerbang gigi logam, jahitan merah."""
import numpy as np; from bagian import *; from bagian import _keluar; from collections import defaultdict
from mobil.gt3rs_kabin import quad, atl, cakram, jahitan, cincin
from mobil.sf90_luar import CABY, CABZ, atap, field
X = .37
def _loft(cincin_, tutup=(True, True), tajam=.4):
    """Cincin titik (jumlah sama) -> permukaan tertutup mulus."""
    import bmesh; q = bmesh.new(); R = [[q.verts.new(p) for p in r] for r in cincin_]; n = len(R[0])
    for a, b in zip(R[:-1], R[1:]):
        for j in range(n): q.faces.new([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    if tutup[0]: q.faces.new(R[0])
    if tutup[1]: q.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(q, faces=q.faces); return _keluar(q, tajam)
def _lembar(G, arah):
    """Kisi titik (a,b,3) -> lembar dua-arah normalnya mendekati 'arah'."""
    G = np.array(G, float); a, b = G.shape[:2]; du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; s = np.sign((n * np.array(arah)).sum(2, keepdims=True)); s[s == 0] = 1; n = n * s; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); q = (i * b + j).ravel(); f = np.vstack([np.stack([q, q + b, q + b + 1], 1), np.stack([q, q + b + 1, q + 1], 1)]); v, N = G.reshape(-1, 3), n.reshape(-1, 3); g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); k = (g * N[f[:, 0]]).sum(1) < 0; f[k] = f[k][:, ::-1]; return v, f, N
def _supel(a, b, e=2.6, n=36, bawah=1.):
    t = np.arange(n) / n * 2 * np.pi; c, s = np.cos(t), np.sin(t); return np.stack([a * np.sign(c) * np.abs(c) ** (2 / e), b * np.sign(s) * np.abs(s) ** (2 / e) * np.where(s < 0, bawah, 1)], 1)
def tepi_atap(z):
    """Titik pertemuan atap & kaca samping (x,y) pada z."""
    x = np.full(np.shape(z), .55, float)
    for _ in range(40): y = atap(x, z); x = x * .5 + .5 * np.clip(CABY(y) + CABZ(z), .2, .95)
    return x, atap(x, z)
def rakit_kabin():
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); NL = 61; lebar = np.linspace(-.775, .775, NL); ax = np.abs(lebar)
    # ---- bantalan atas dasbor ----
    dep = .512 - .055 * (ax / .775) ** 4 - .020 * np.exp(-((lebar - X) / .25) ** 4); p = np.stack([lebar, .808 + .012 * np.exp(-((lebar - X) / .26) ** 4) - .010 * (ax / .775) ** 6, dep], 1)
    add('alkantara', sapu(p, [(-.004, -.032), (.010, -.027), (.0155, -.016), (.0145, -.003), (.007, .006), (-.010, .012), (-.06, .018), (-.14, .020), (-.25, .016), (-.25, -.02)], tajam=.45)); [add('jahit', jahitan(p + [0, y, -d], (0, .8, -.6), .0094, .00125)) for y, d in ((.0065, .0100), (.0118, .0010))]
    from potong import ke_permukaan
    zk = np.interp(ax, [0, .3, .6, .72, .775], [1.17, 1.13, .98, .90, .84]); K_, _ = ke_permukaan(np.stack([zk, ax], 1), 1, 1.4, .4); K_[:, 0] = lebar; K_[:, 1] = np.minimum(K_[:, 1] - .018, .828); a = p + [0, .015, .22]; add('alkantara', _lembar(np.stack([a, a * .5 + K_ * .5 + [0, .006, 0], K_ + [0, -.012, 0]], 0), (0, 1, 0))); add('gelap', sapu(K_ + [0, -.012, -.05], kotak(.020, .003, .4)))
    add('gelap', sapu(p + [0, -.034, .006], kotak(.005, .002, .4)))
    # ---- muka dasbor kiri-kanan ----
    add('kulit', sapu(p + [0, -.100, .052], [(0, -.075), (.012, -.05), (.012, .06), (0, .072), (-.1, .072), (-.1, -.075)], tajam=.5))
    pn = p[lebar < .06]; add('karbon', sapu(pn + [0, -.052, .024], [(.002, -.020), (.012, -.014), (.017, .000), (.010, .014), (-.02, .017), (-.02, -.022)], tajam=.5)); add('krom', sapu(pn + [0, -.0745, .0165], kotak(.0024, .0016, .4)))
    pl = p[lebar < .02]; add('piano', sapu(pl + [0, -.100, .034], [(0, -.024), (.005, -.020), (.006, .020), (0, .024), (-.02, .024), (-.02, -.024)], tajam=.5)); add('krom', sapu(pl + [0, -.1265, .028], kotak(.0024, .0016, .4)))
    add('layar', quad((-.27, .7085, .5030), .236, .0438, .0, uv=atl(0, 0, 1024, 190)))
    kb = p + [0, -.172, .050]; add('alkantara', sapu(kb, [(0, -.030), (.022, -.024), (.034, -.006), (.030, .016), (.010, .030), (-.05, .034), (-.05, -.030)], tajam=.4)); [add('jahit', jahitan(kb + [0, .018 - i * .009, -.0315 - i * .003], (0, .3, -1), .0094, .00125)) for i in (0, 1)]
    add('kulit', sapu(p + [0, -.29, .13], [(0, -.12), (.018, -.09), (.030, -.02), (.026, .05), (.004, .094), (-.05, .1), (-.05, -.12)], tajam=.5))
    # ---- kluster jam lengkung ----
    t = np.linspace(np.pi, 0, 33); W_, H_ = .222, .112; luar = [(X + W_ * np.sign(np.cos(k)) * abs(np.cos(k)) ** .80, .776 + H_ * np.sin(k) ** .62) for k in t]; add('gelap', pindah(pelat(luar + [(X + .216, .748), (X - .216, .748)], .012, 2, 0, .004, 2), (0, 0, .505)))
    R0 = np.array([(x, y, .474 - .022 * np.sin(k)) for (x, y), k in zip(luar, t)]); add('alkantara', sapu(R0, [(.0, -.011), (.0045, -.009), (.004, .075), (-.012, .075), (-.017, -.006), (-.010, -.012)], up=(0, 0, -1), tajam=.4)); add('gauge', quad((X, .8070, .4600), .352, .132, -.18)); add('gelap', pindah(balok((.44, .010, .075), b=.003), (X, .7475, .462), -.1))
    for s in (1, -1): add('gelap', balok((.030, .130, .008), (X + s * .190, .812, .470), (-.18, 0, 0), b=.003))
    # ---- pod udara berbentuk sayap ----
    def pod(cx, cy, cz, s, ry, k=1.):
        o = halus2([(-.080, -.006), (-.066, -.030), (-.02, -.036), (.055, -.036), (.090, -.026), (.092, -.012), (.060, .012), (.015, .030), (-.045, .034), (-.076, .020)]) * k; o[:, 0] *= s; m = len(o); T = lambda q: pindah(q, (cx, cy, cz), 0, ry); C = lambda e, z: [(x * e, y * (1 - (1 - e) * 2.0), z) for x, y in o]
        add('karbon', T(_loft([C(1.18, .035), C(1.17, .010), C(1.09, -.004), C(1.02, -.004), C(.98, .010)], (True, False)))); add('krom', T(sapu(np.array(C(1.045, -.0045)), kotak(.0032, .0024, .5), up=(0, 0, -1), loop=True, tajam=.5))); add('gelap', T(_loft([C(.985, -.001), C(.93, .030)], (False, True))), T((lambda q: (q[0], q[1][:, ::-1], -q[2]))(_loft([C(.985, -.001), C(.93, .030)], (False, True)))))
        for i in range(4):
            y = (-.022 + i * .0145) * k; xs = [q[0] for q in o if abs(q[1] - y) < .012]; x0, x1 = min(xs) * .93, max(xs) * .93; add('abu', T(balok((x1 - x0, .0030, .020), ((x0 + x1) / 2, y, .010), (.30, 0, 0), .0008, 1)))
        add('krom', T(balok((.026, .0050, .008), (-s * .012, -.0005, -.002), b=.002)))
    from potong import halus as _h; halus2 = lambda q: _h(q, 2)
    pod(.655, .752, .462, 1, .16); pod(.082, .752, .470, -1, -.14)
    # panel lampu di kiri bawah, tombol krom
    add('piano', pindah(balok((.150, .040, .014), b=.012, s=3), (.655, .684, .472), 0, .14)); add('krom', pindah(cincin(.0150, .0022, (0, 0, 0)), (.665, .684, .4635), 0, .14)); add('layar', pindah(cakram((0, 0, 0), .0125, atl(660 - 26, 484, 660 + 26, 540), n=20), (.665, .684, .4640), 0, .14), *[pindah(quad((0, 0, 0), .022, .018, uv=atl(622 + i * 92, 580, 698 + i * 92, 640)), (.665 + d, .684, .4640 - d * .14), 0, .14) for i, d in ((0, .042), (1, -.040), (3, -.062))])
    # ---- konsol tengah jembatan ----
    cx = -.012; L = lengkung([(cx, .640, .56), (cx, .588, .42), (cx, .535, .22), (cx, .505, .02), (cx, .495, -.22), (cx, .495, -.50)], 24); yL = lambda z: float(np.interp(-z, -L[:, 2], L[:, 1])); add('kulit', sapu(L + [0, -.010, 0], kotak(.108, .050, .30), tajam=.5))
    for s in (-1, 1): r = L + [s * .094, .046, 0]; add('alkantara', sapu(r, [(-.022, -.012), (-.021, .010), (-.010, .018), (.008, .018), (.019, .010), (.022, -.012)], tajam=.3)); [add('jahit', jahitan(r + [s * d, .0190, 0], (0, 1, 0), .0094, .00125)) for d in (-.002, .006)]; add('karbon', sapu((L + [s * .064, .050, 0])[1:], kotak(.012, .009, .5), tajam=.5))
    add('gelap', sapu((L + [0, .0375, 0]), kotak(.054, .004, .4))); add('karbon', pindah(balok((.104, .006, .110), b=.003), (cx, yL(.34) + .044, .34), .34))
    zs = .115; th = float(np.arctan2(yL(zs + .06) - yL(zs - .06), .12)); G = lambda m: pindah(m, (cx, yL(zs) + .052, zs), -th); add('logam', G(pelat([(.050, -.078), (.052, .060), (.038, .080), (-.038, .080), (-.052, .060), (-.050, -.078), (-.040, -.086), (.040, -.086)], .010, 1, 0, .003, 2)))
    for i in (-1, 0, 1): add('gelap', G(balok((.013, .002, .074), (i * .028, .0062, .004), b=0))); add('logam', G(sapu(lengkung([(i * .028, .004, .012 - .030 * (i == 0)), (i * .028, .020, .010 - .030 * (i == 0)), (i * .028, .026, -.008 - .030 * (i == 0)), (i * .028, .024, -.026 - .030 * (i == 0))], 8), kotak(.0085, .0040, .6), skala=np.linspace(.8, 1.15, 8), tajam=.5))); add('layar', G(pindah(quad((0, 0, 0), .015, .012, uv=atl(24 + (1 - i) * 64, 476, 68 + (1 - i) * 64, 508)), (i * .028, .0062, .055), np.pi / 2)))
    add('stiker', G(pindah(quad((0, 0, 0), .020, .023, uv=(.755, .855, .005, .245)), (0, .0066, -.062), np.pi / 2))); add('krom', *[G(pindah(putar([(0, .0040), (.0018, .0036), (.0022, .0001)], 10), (sx * .043, .005, sz))) for sx in (1, -1) for sz in (-.070, .058)])
    add('garis', G(balok((.030, .008, .022), (0, .006, .100), b=.003))); add('layar', G(pindah(quad((0, 0, 0), .028, .020, uv=atl(916, 206, 1012, 310)), (0, .0106, .100), np.pi / 2))); z2 = -.045; add('piano', pindah(balok((.088, .006, .062), b=.003), (cx, yL(z2) + .046, z2), -.05)); add('layar', *[pindah(quad((0, 0, 0), .018, .016, uv=atl(622 + i * 92, 462, 698 + i * 92, 560)), (cx + .030 - i * .020, yL(z2) + .0496, z2), np.pi / 2 - .05) for i in range(4)])
    add('alkantara', sapu(lengkung([(cx, .528, -.13), (cx, .556, -.18), (cx, .562, -.34), (cx, .556, -.50)], 10), kotak(.058, .022, .7), tajam=.4)); [add('jahit', jahitan(lengkung([(cx + s * .044, .5775, -.19), (cx + s * .044, .584, -.34), (cx + s * .044, .578, -.49)], 9), (0, 1, 0))) for s in (1, -1)]
    # ---- pintu ----
    for s in (1, -1):
        z = np.linspace(.70, -.70, 26); xd = .775 - .018 * ((z + .05) / .7) ** 2; g = lambda y0, dx=0., k=0.: np.stack([s * (xd - dx), np.full(26, y0) + k * np.interp(z, [-.7, 0, .7], [0, 0, 1]), z], 1); W = lambda P: P if s > 0 else [(-a, b) for a, b in P][::-1]
        add('alkantara', sapu(g(.735), W([(-.03, -.070), (.016, -.062), (.028, -.030), (.028, .030), (.014, .052), (-.010, .060), (-.045, .060)]), tajam=.35)); [add('jahit', jahitan(g(.735 + y, dx), (-s * .7, .7, 0), .0094, .00125)) for y, dx in ((.0375, .0245), (.0495, .0165))]
        add('gelap', sapu(g(.792, -.020), kotak(.040, .004, .4))); add('kulit', sapu(g(.44), W([(-.03, -.28), (.004, -.27), (.012, -.10), (.008, .16), (-.004, .235), (-.03, .235)]), tajam=.5)); add('gelap', sapu(g(.664, .012)[1:-1], kotak(.004, .003, .5)))
        r = lengkung([(s * .764, .632, .46), (s * .757, .612, .20), (s * .757, .580, -.10), (s * .766, .555, -.45)], 18); add('karbon', sapu(r, W([(-.004, -.040), (.009, -.034), (.012, .022), (.003, .032), (-.012, .030), (-.012, -.040)]), skala=[(1, a) for a in np.r_[np.linspace(.35, 1, 6), np.ones(8), np.linspace(1, .5, 4)]], tajam=.5))
        A = lengkung([(s * .772, .440, .46), (s * .742, .475, .34), (s * .716, .515, .18), (s * .706, .535, -.02), (s * .706, .535, -.26), (s * .748, .515, -.50)], 24); add('alkantara', sapu(A, kotak(.034, .026, .75), tajam=.3)); add('jahit', jahitan(A + [-s * .022, .0252, 0], (0, 1, 0)), jahitan(A + [-s * .029, .0215, 0], (-s * .5, .8, 0)))
        add('karbon', pindah(balok((.046, .008, .150), b=.004), (s * .712, .5595, .06), -.05, 0, 0)); add('layar', *[pindah(quad((0, 0, 0), .017, .024, uv=atl(622 + i * 92, 462, 698 + i * 92, 560)), (s * .712 + (.010 if i % 2 else -.010), .5645, .040 - .030 * (i // 2)), np.pi / 2 - .05) for i in range(4)]); add('krom', pindah(putar([(0, .0125), (.005, .0120), (.007, .0090), (.012, .0075), (.0125, .0001)], 24, 1), (s * .712, .5635, .100)))
        add('krom', sapu(lengkung([(s * .756, .668, .32), (s * .738, .660, .29), (s * .736, .650, .22), (s * .756, .642, .19)], 12), kotak(.0045, .0075, .6), up=(0, 1, 0))); th_ = np.linspace(0, 2 * np.pi, 3)
        add('gelap', pindah(putar([(0, .070), (-s * .006, .068), (-s * .007, .060), (-s * .002, .0001)], 30, 0), (s * .762, .37, .34))); add('kulit', sapu(lengkung([(s * .762, .300, .30), (s * .728, .295, .10), (s * .728, .295, -.25), (s * .762, .300, -.46)], 10), kotak(.012, .055, .5), tajam=.4))
        # pilar A sampai atap, dihitung dari medan bodi
        zp = np.linspace(.90, -.70, 34); xe, ye = tepi_atap(zp); pp = np.stack([s * (xe - .056), ye - .050, zp], 1); add('alkantara', sapu(pp, kotak(.030, .020, .6), skala=np.interp(zp, [-.7, -.5, .2, .6, 1.], [.6, 1, 1, .95, 1.05]), tajam=.4))
        ys = np.linspace(.76, 1.06, 9); zz = np.linspace(-.66, -.88, 5); add('alkantara', _lembar([[(s * (CABY(min(y, float(atap(.5, z_)) - .05)) + CABZ(z_) - .055), min(y, float(atap(.5, z_)) - .05), z_ - (y - .9) * .4) for z_ in zz] for y in ys], (-s, 0, 0))); add('gelap', balok((.10, .010, .20), (s * .775, .790, .74), (.05, 0, 0), b=0))
        add('kulit', balok((.02, .62, .36), (s * .765, .47, .72), b=0), balok((.02, .46, .30), (s * .705, .47, -.78), b=0))
    # ---- plafon & gelagar kaca depan ----
    zz = np.r_[np.linspace(.385, .20, 4), np.linspace(.05, -.84, 9)]; G_ = []
    for z_ in zz:
        xe, _ = tepi_atap(np.array(min(z_, .30))); q = np.linspace(-1, 1, 15) * (float(xe) - .062); G_.append(np.stack([q, atap(np.abs(q), z_) - .021, np.full(15, z_)], 1)); G_[-1][:, 2] -= .062 * (np.abs(q) / .5) ** 2 * (z_ > .1) * (z_ - .1) / .3
    add('alkantara', _lembar(G_, (0, -1, 0)), sapu(G_[0] + [0, -.002, -.004], kotak(.026, .008, .5), up=(0, 1, 0), tajam=.4))
    for s in (1, -1): h0 = np.array([s * .29, atap(.29, .24) - .058, .225]); add('kulit', pindah(balok((.30, .009, .120), b=.004), h0, -.32, 0, -s * .06)); add('gelap', pindah(balok((.09, .002, .045), (0, -.0058, 0), b=0), h0, -.32, 0, -s * .06))
    yt = float(atap(0., .26)); add('gelap', balok((.10, .014, .065), (0, yt - .032, .235), (-.25, 0, 0), .006)); add('abu', *[balok((.016, .004, .013), (x, yt - .040, .230), (-.25, 0, 0), .001, 1) for x in (-.032, -.011, .011, .032)])
    add('gelap', sapu([(0, yt - .025, .33), (0, yt - .070, .355)], bulat(.010, 10)), bola(1, (0, yt - .090, .352), (.118, .0335, .014), 3.6, 28)); add('spion', quad((0, yt - .090, .3372), .204, .048))
    # ---- lantai, sekat, pedal ----
    add('kulit', balok((1.56, .02, 1.80), (0, .175, .02), b=0), balok((1.54, .62, .03), (0, .47, .895), (.10, 0, 0), b=0)); add('alkantara', balok((1.50, .58, .04), (0, .45, -.85), (.12, 0, 0), b=.015), balok((1.12, .26, .04), (0, .83, -.895), (.12, 0, 0), b=.015)); add('kulit', balok((.84, .11, .02), (0, .965, -.865), b=0))
    for s in (1, -1): add('alkantara', balok((.52, .008, .66), (s * .42, .190, .50), b=.003)); add('jahit', jahitan([(s * .19, .1955, .20), (s * .19, .1955, .80), (s * .65, .1955, .80), (s * .65, .1955, .20), (s * .19, .1955, .20)], (0, 1, 0), .012, .0018))
    for x, w, h, y in ((X - .120, .054, .175, .335), (X + .010, .082, .110, .375), (X + .165, .064, .180, .330)):
        m = lambda k: pindah(k, (x, y, .745), -.40); add('logam', m(balok((w, h, .007), b=.0025))); nx = max(2, int(w / .017)); add('gelap', *[m(pindah(putar([(0, .0042), (.0004, .0001)], 7, 2), (a, b, -.0042), 0, np.pi)) for a in np.linspace(-w * .33, w * .33, nx) for b in np.linspace(-h * .40, h * .40, int(h / .021))]); add('gelap', sapu([(x, y + h * .3, .755), (x, y + h * .5 + .09, .84)], bulat(.009, 8)))
    # ---- jok ----
    for s in (1, -1):
        c = s * X; n = 26; P = lengkung([(c, .330, .20), (c, .318, .02), (c, .325, -.18), (c, .375, -.325), (c, .56, -.435), (c, .78, -.515), (c, .915, -.565), (c, 1.0, -.592), (c, 1.050, -.606)], n); t = np.linspace(0, 1, n); w = np.interp(t, [0, .3, .5, .70, .80, .87, .94, 1], [.225, .245, .25, .245, .185, .140, .125, .085]); T = np.gradient(P, axis=0); N = np.cross(T, [1, 0, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.where((N @ np.array([0, .7, .7]))[:, None] < 0, -1, 1); bol = np.interp(t, [0, .25, .55, .72, .84, .92, 1], [.045, .085, .115, .08, .030, .030, .02])
        bm = [(-1, .95), (-.92, 1.10), (-.80, .98), (-.66, .50), (-.56, .30), (-.30, .22), (0, .24), (.30, .22), (.56, .30), (.66, .50), (.80, .98), (.92, 1.10), (1, .95), (1.02, -.3), (.6, -.65), (-.6, -.65), (-1.02, -.3)]; add('alkantara', _loft([[P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * b * bol[i] for a, b in bm] for i in range(n)], tajam=.35))
        add('garis', sapu(P[1:20] + N[1:20] * (.24 * bol[1:20, None] + .0008), kotak(.0125, .0022, .5), up=N[1:20])); k = int(np.argmin(np.abs(P[:, 1] - .945))); o = P[k] + N[k] * (.24 * bol[k] + .006)
        ry = float(np.arctan2(N[k][1], N[k][2])); m = quad((0, 0, 0), .066, .076, uv=(.355, .465, .010, .240)); m = (m[0] * [-1, 1, -1], m[1], m[2] * [1, 1, -1], m[3]); add('stiker', pindah(m, o, -ry))
        for sg in (1, -1): [add('jahit', jahitan(np.array([P[i] + np.array([1, 0, 0]) * sg * q * w[i] + N[i] * (b * bol[i] + .002) for i in range(1, 21)]), N[1:21], .0100, .0014)) for q, b in ((.575, .335), (.925, 1.10))]
        add('sabuk', sapu(lengkung([(c + s * .235, .80, -.60), (c + s * .225, .62, -.47), (c + s * .235, .38, -.33), (c + s * .25, .26, -.25)], 12), kotak(.022, .0012, .4), up=(0, .5, 1)))
    return B
def setir():
    """Setir di titik nol, sumbu putar = z, muka ke -z (pengemudi)."""
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); R, F = .178, .143
    def jejari(a):
        c = np.maximum(-np.cos(a), 1e-3); d = F / c; k = .030; h = np.maximum(k - np.abs(R - d), 0) / k; return np.minimum(R, d) - h * h * k * .25
    pos = lambda a, off=0., z=0.: np.stack([(jejari(a) + off) * np.sin(a), (jejari(a) + off) * np.cos(a), np.zeros_like(a) + z], -1); lp = lambda a: np.abs((a + np.pi) % (2 * np.pi) - np.pi)
    tb = lambda a: .0152 + .0040 * np.exp(-((lp(a) - 1.12) / .20) ** 2) + .0030 * np.exp(-(lp(a) / .55) ** 4) + .0008 * (lp(a) > 2.3); ruas = lambda a0, a1, n, e=0.: sapu(pos(np.linspace(a0, a1, n)), bulat(1, 16), up=(0, 0, 1), skala=[(q + e, (q + e) * 1.12) for q in tb(np.linspace(a0, a1, n))], tajam=.2)
    A1, A2 = .66, 2.20; add('karbon', ruas(-A1, A1, 26), ruas(A2, 2 * np.pi - A2, 34)); add('alkantara', ruas(A1, A2, 28, -.0002), ruas(-A2, -A1, 28, -.0002)); [add('krom', ruas(a - .004, a + .004, 2, .0005)) for a in (A1, -A1, A2, -A2)]
    for s in (1, -1): a = np.linspace(A1 + .02, A2 - .02, 60) * s; add('jahit', jahitan(pos(a, -tb(a) * .97, -.0045), -pos(a), .0078, .0011))
    # LED perpindahan gigi
    a = np.linspace(-.30, .30, 13); zt = -.0205; add('gelap', sapu(pos(a, .001, zt + .003), kotak(.0070, .0030, .8), up=(0, 0, 1)))
    for i, b in enumerate(np.linspace(.25, -.25, 10)): add('led1' if i < 2 else 'led2' if i < 5 else 'led3', pindah(balok((.0072, .0030, .0014), b=.0005, s=1), pos(np.array([b]), .001, zt - .0004)[0], 0, 0, -b))
    # bantalan airbag lebar + lambang bulat kuning
    O = lambda k, z, dy=0.: [(x, y + dy, z) for x, y in _supel(.0775 * k, .0600 * k, 2.7, 40, 1.10)]; add('kulit', _loft([O(.90, .020), O(.985, .006), O(1, -.008), O(.985, -.020), O(.93, -.0285), O(.82, -.0340), O(.60, -.0375), O(.36, -.0385)], tajam=.35)); add('gelap', pindah(putar([(-.0380, .0300), (-.0402, .0292), (-.0405, .0262), (-.0390, .0252), (-.0390, .0001)], 40, 2), (0, .004, 0)))
    add('stiker', cakram((0, .004, -.0408), .0252, (.8755, .9845, .015, .235), n=36)); add('krom', pindah(cincin(.0268, .0016, (0, 0, 0), 0, 40, .0012), (0, .004, -.0403)))
    for s in (1, -1):
        M = lambda P: [(s * x, y) for x, y in P][::s]; pl = lambda P, t, z, k='piano': add(k, pelat(M(P), t, 2, z, .0022, 2))
        pl([(.060, .036), (.100, .034), (.164, .022), (.166, .006), (.150, -.019), (.060, -.019)], .013, -.010); add('karbon', sapu(lengkung([(s * .064, .037, -.0135), (s * .100, .0355, -.0135), (s * .140, .029, -.0105), (s * .164, .0225, -.006)], 10), kotak(.0042, .0040, .5), up=(0, 0, -1))); add('krom', sapu(lengkung([(s * .068, .0325, -.0175), (s * .100, .0312, -.0175), (s * .150, .0215, -.0172)], 8), kotak(.0009, .0009, .4), up=(0, 0, -1)))
        pl([(.030, -.050), (.060, -.021), (.150, -.021), (.140, -.044), (.112, -.066), (.072, -.078), (.026, -.075)], .011, -.008); i = 0 if s > 0 else 1; add('layar', quad((s * .1125, .0060, -.0168), .056, .042, uv=atl(20 + i * 256, 230, 236 + i * 256, 410)))
        for j, (x, y) in enumerate(((.128, -.031), (.112, -.049)) if s > 0 else ((.129, -.029),)): add('abu', pindah(balok((.021, .0125, .008), b=.0028, s=3), (s * x, y, -.0155), 0, 0, -s * .30)); add('layar', pindah(quad((0, 0, -.0042), .013, .0085, uv=atl(622 + j * 92, 580, 698 + j * 92, 640)), (s * x, y, -.0155), 0, 0, -s * .30))
        # tuas gigi karbon panjang
        add('karbon', pindah(pelat(M([(.098, .020), (.103, .050), (.116, .082), (.129, .098), (.143, .092), (.146, .074), (.136, .040), (.132, .010), (.138, -.020), (.132, -.052), (.116, -.050), (.104, -.020)]), .0050, 2, 0, .0016, 1), (0, 0, .034))); add('krom', pindah(balok((.0095, .0018, .001), b=0), (s * .128, .078, .0312)), *([pindah(balok((.0018, .0095, .001), b=0), (s * .128, .078, .0312))] if s < 0 else []))
        add('karbon', sapu(lengkung([(s * .0165, -.060, -.017), (s * .0160, -.085, -.0145), (s * .0175, -.112, -.009), (s * .026, -.136, -.003)], 10), kotak(.0072, .0075, .45), up=(0, 0, -1), skala=np.linspace(1.05, 1.25, 10), tajam=.35))
    add('gelap', pelat([(.013, -.062), (.013, -.128), (-.013, -.128), (-.013, -.062)][::-1], .006, 2, .000, 0)); add('garis', pindah(balok((.006, .004, .036), b=.001), (0, -.1585, 0)))
    # manettino merah
    c = (-.092, -.049, -.0140); add('layar', cakram(c, .0215, atl(520, 200, 760, 440), n=32)); add('gelap', pindah(putar([(0, .0118), (-.007, .0110), (-.009, .0095), (-.009, .0001)], 28, 2), c)); add('garis', pindah(balok((.026, .0085, .011), (-.002, 0, -.0125), b=.003, s=3, taper=(.95, .7)), c, 0, 0, .40)); add('hitam', pindah(balok((.009, .0012, .001), (-.008, 0, -.0185), b=0), c, 0, 0, .40))
    # panel sentuh eManettino kiri + kolom
    add('layar', quad((.078, -.049, -.0142), .011, .022, uv=atl(776, 200, 896, 440))); add('gelap', putar([(.012, .044), (.10, .050), (.15, .050)], 28, 2)); return B
