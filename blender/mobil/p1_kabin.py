"""Interior P1: bak karbon telanjang, jam bertudung, tiang karbon berlayar tegak, setir alcantara tiga palang bertombol IPAS/DRS, pintu karbon."""
import numpy as np, bodi; from bagian import *; from bagian import _keluar; from collections import defaultdict
from mobil.gt3rs_kabin import quad, atl, cakram, jahitan, cincin; from mobil.senna_kabin import turbin, halus_, lembar as _lembar; from mobil import p1_bodi as SB
X = .37; SETIR, MATA = (X, .735, .285, .34), (X, .995, -.315)
SABUK = lambda z: np.interp(z, [-.70, -.30, 0, .40, .70, .95], [.868, .826, .784, .751, .738, .742])      # tepi bawah kaca samping
def lembar(P, ke=None): return _lembar(P, MATA if ke is None else ke)
def sudut(z):
    y = np.full(np.shape(z), 1.)
    for _ in range(40): y = .5 * y + .5 * (SB._atap(np.maximum(SB.kabin_lebar(z, y) - .02, 0), z) - .036)
    return SB.kabin_lebar(z, y) - .032, y
def lapis(z, y0, x1, n=9, d=.014):
    """n titik di sisi dalam kulit kabin pada irisan z, dari tepi kaca samping (y0) sampai tepi kaca depan (x1)"""
    a = np.linspace(-.35, 1.57, 160); r = np.linspace(.02, .75, 500)[:, None]; c = (.30, .74); X_, Y_ = c[0] + r * np.cos(a), c[1] + r * np.sin(a); F = SB.kabin(X_, Y_, np.full(X_.shape, z)); i = np.argmax(F > 0, 0); R = r[i, 0] - d; P = np.stack([c[0] + R * np.cos(a), c[1] + R * np.sin(a)], 1); k0 = np.argmax(P[:, 1] >= min(y0, P[:, 1].max() - .01)); k1 = max(k0 + 2, int(np.argmin(np.abs(P[:, 0] - x1) + 9 * (np.arange(160) < k0))))
    q = np.linspace(k0, k1, n); return np.stack([np.interp(q, np.arange(160), P[:, j]) for j in (0, 1)], 1)
def rakit_kabin():
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); L = np.linspace(-.69, .69, 49); ax = np.abs(L)
    # ---- dasbor atas ----
    naik = .026 * np.exp(-((L - X) / .190) ** 4); bibir = np.stack([L, .792 + naik - .014 * (ax / .7) ** 4, .505 - .020 * (ax / .7) ** 2], 1)
    zf = np.interp(ax, [0, .2, .4, .55, .62, .69], [1.315, 1.29, 1.18, 1.07, .98, .88]); R = []
    for t in np.linspace(0, 1, 9): z = bibir[:, 2] + (zf - bibir[:, 2]) * t; y = bibir[:, 1] * (1 - t) + .772 * t + .008 * np.sin(np.pi * t); R.append(np.stack([L, np.minimum(y, np.maximum(SB._atap(ax * .96, z) - .012, .74)), z], 1))
    add('alkantara', lembar(R, (X, 2.5, -.3))); add('alkantara', sapu(bibir, [(-.10, .006), (-.03, .003), (-.008, .0005), (.0045, -.007), (.006, -.018), (.002, -.027), (-.02, -.030), (-.10, -.026)], tajam=.35)); add('jahit', jahitan(bibir + [0, .0022, .012], (0, 1, 0), .0095, .0012)); add('gelap', sapu(R[-1] + [0, .003, -.045], kotak(.016, .003, .4)))
    # ---- muka dasbor: karbon penuh, bantalan kulit penumpang ----
    m = bibir * [1, 0, 1] + [0, .786, 0]; add('karbon', sapu(m + [0, -.062, .030], [(0, -.05), (-.004, .04), (-.05, .05), (-.08, .05), (-.08, -.05)], tajam=.4)); pn = L < -.18; P_ = m[pn]
    add('kulit', sapu(P_ + [0, -.066, .020], [(.004, -.046), (.014, -.036), (.016, .024), (.006, .036), (-.03, .038), (-.03, -.046)], tajam=.35)); add('jahit', jahitan(P_ + [0, -.036, .0065], (0, .4, -1), .0095, .0012)); add('karbon', sapu(P_ + [0, -.150, .028], [(.006, -.036), (.020, -.018), (.018, .022), (.004, .034), (-.03, .036), (-.03, -.036)], tajam=.4)); add('gelap', sapu(P_ + [0, -.1135, .020], kotak(.012, .0022, .4)))
    kr = L > -.20; add('karbon', sapu(m[kr] + [0, -.146, .036], [(0, -.050), (.016, -.028), (.018, .020), (.006, .040), (-.05, .044), (-.05, -.050)], tajam=.4)); add('hitam', sapu(m + [0, -.250, .085], [(0, -.10), (.024, -.05), (.026, .02), (0, .055), (-.09, .06), (-.09, -.10)], tajam=.45)); add('layar', quad((-.44, .718, .4640), .056, .0205, .10, uv=atl(536, 6, 1024, 174)))
    # ---- jam: rumah bertudung lebar ----
    c = np.array([X, .812, .440]); rx = -.12; Q = lambda q: pindah(q, c, rx); hx = halus_([(-.150, -.052), (-.162, -.010), (-.150, .042), (-.100, .066), (0, .076), (.100, .064), (.150, .042), (.162, -.010), (.150, -.052)], 2)
    add('gelap', Q(pelat(hx, .012, 2, .012, .003, 2))); hz = np.array([(a, b, 0) for a, b in hx]); add('hitam', Q(sapu(hz, [(-.002, -.020), (.0050, -.018), (.006, .06), (-.006, .06), (-.007, -.016)], up=(0, 0, 1), loop=True, tajam=.35))); add('gauge', quad(c + [0, .002, .0020], .276, .1035, rx))
    tp = hz[hz[:, 1] > .020]; tp = tp[np.argsort(tp[:, 0])]; add('alkantara', Q(sapu(tp + [0, .020, 0], [(-.036, -.006), (-.040, .002), (-.030, .010), (.05, .012), (.11, .004), (.11, -.006)], tajam=.3))); add('jahit', Q(jahitan(tp + [0, .0315, -.018], (0, 1, 0), .0095, .0012))); add('hitam', balok((.10, .06, .12), (X, .715, .49), (.15, 0, 0), .01, 2))
    # ---- ventilasi bundar ----
    for x, ry in ((.598, -.10), (.146, .10), (-.606, .10)): turbin(add, (x, .762, .468), .036, .02, ry)
    # ---- tiang karbon tengah: layar tegak, kenop suhu, dua kenop aktif ----
    pt = lengkung([(-.030, .800, .470), (-.030, .742, .425), (-.030, .655, .385), (-.030, .560, .335), (-.030, .480, .262), (-.030, .425, .160), (-.030, .395, .020), (-.030, .388, -.16), (-.030, .392, -.42)], 34); g = np.gradient(pt, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); up = np.stack([0 * g[:, 0], g[:, 2] * -1, g[:, 1]], 1) * np.where((g[:, 2] * -1)[:, None] < 0, -1, 1); up = np.where((up @ np.array([0, .5, -1.]))[:, None] < 0, -up, up); lb = np.interp(np.linspace(0, 1, 34), [0, .12, .30, .48, .62, .80, 1], [.108, .094, .082, .070, .062, .060, .066])
    add('karbon', sapu(pt, [(-1, -.055), (-1.0, .000), (-.93, .010), (-.84, .006), (.84, .006), (.93, .010), (1.0, .000), (1, -.055)], up=up, skala=[(a, 1) for a in lb], tajam=.35))
    def di(i, u=0., naik_=.0): return pt[i] + np.array([u, 0, 0]) + up[i] * (.006 + naik_)
    def sb(i): from mathutils import Vector; return float(np.arctan2(up[i][1], -up[i][2]))
    i = 6; a = sb(i); add('gelap', pindah(pelat(halus_([(-.070, .118), (.070, .118), (.076, .104), (.064, -.108), (.054, -.122), (-.054, -.122), (-.064, -.108), (-.076, .104)], 2), .010, 2, 0, .003, 2), di(i, 0, .000), a)); add('layar', quad(di(i, 0, .0062), .112, .196, a, uv=atl(0, 0, 512, 896)))
    def kenop(p, a, r, bahan, uv=None):
        M = lambda q: pindah(q, p, a); add(bahan, M(putar([(.004, r * 1.18), (-.004, r * 1.16), (-.006, r * 1.04)], 32, 2, tajam=.4))); add('hitam', M(putar([(-.002, r), (-.016, r * .96), (-.019, r * .86), (-.019, .0001)], 32, 2, tajam=.4))); add('krom', M(putar([(-.0188, r * .60), (-.0205, r * .56), (-.0188, r * .50)], 28, 2)))
        if uv: q = cakram((0, 0, 0), r * .52, uv, 0, 22); add('layar', pindah((q[0] + [0, 0, -.0208], *q[1:]), p, a))
    kenop(di(13, 0), sb(13), .0195, 'oranye2'); [kenop(di(17, s * .030), sb(17), .0165, 'krom') for s in (1, -1)]; [add('hitam', pindah(balok((.018, .010, .008), (s * .046, 0, 0), b=.002), di(13, 0, .002), sb(13))) for s in (1, -1)]
    for k, uv in enumerate(((540, 340, 644, 444), (668, 340, 772, 444), (792, 340, 896, 444))): j = 21; p = di(j, (k - 1) * .034, .0016); add('krom', pindah(cincin(.0135, .0016, (0, 0, 0), 0, 24, .002), p, sb(j))); q = cakram((0, 0, 0), .0125, atl(*uv), 0, 22); add('layar', pindah(q, p, sb(j)))
    p = di(24, 0, .001); q = cakram((0, 0, 0), .0180, atl(908, 340, 1012, 444), 0, 26); add('oranye2', pindah(cincin(.0195, .0024, (0, 0, 0), 0, 28, .003), p, sb(24))); add('layar', pindah((q[0] + [0, 0, -.002], *q[1:]), p, sb(24))); add('kulit', sapu(pt[27:] + up[27:] * .024, kotak(.050, .016, .7), up=up[27:], tajam=.35)); [add('jahit', jahitan(pt[27:] + up[27:] * .0405 + [s * .036, 0, 0], (0, 1, 0))) for s in (1, -1)]
    # ---- bak karbon ----
    zz = np.linspace(1.10, -.95, 18); yl = np.interp(zz, [-.95, .30, .62, .85, 1.10], [.185, .185, .215, .36, .62]); add('karbon', lembar([[(x, y, z) for x in np.linspace(-.80, .80, 9)] for y, z in zip(yl, zz)], (0, 1.5, -.2)))
    xs = np.linspace(-1, 1, 13); lw = lambda z, y: float(SB.kabin_lebar(z, y)) - .02; add('karbon', lembar([[(x * w, y, z) for x in xs] for y, z, w in ((.18, -.68, .70), (.45, -.70, .68), (.68, -.72, .50), (.78, -.735, lw(-.735, .79)), (.845, -.75, lw(-.75, .85)))]))
    for s in (1, -1): add('alkantara', lembar([[(s * x, y, z) for x in np.linspace(.30, 1, 6) * lw(z, y)] for y, z in ((.82, -.735), (.90, -.70), (.965, -.64), (1.02, -.56))]))
    rl = np.linspace(-.42, .42, 11); add('hitam', sapu(np.stack([rl, .852 + 0 * rl, -.752 + 0 * rl], 1), kotak(.024, .012, .5)))
    for s in (1, -1):
        add('karbon', sapu(lengkung([(s * .690, .330, .74), (s * .695, .305, .40), (s * .695, .300, 0), (s * .690, .315, -.40), (s * .68, .40, -.70)], 18), [(-.055, -.13), (-.050, .030), (-.028, .048), (.030, .050), (.10, .02), (.10, -.13)] if s < 0 else [(.055, -.13), (.050, .030), (.028, .048), (-.030, .050), (-.10, .02), (-.10, -.13)][::-1], tajam=.35)); add('karbon', lembar([[(s * .700, y, z) for y in np.linspace(.18, .75, 6)] for z in np.linspace(.52, 1.12, 6)], (s * .30, .5, .3)))
        # ---- pintu: ambang karbon di garis sabuk, panel cekung, sapuan sandaran alcantara ----
        z = np.linspace(.64, -.52, 26); xd = np.minimum(SB.CABZ(z), .722) - .012; g = lambda dy, dx: np.stack([s * (xd - dx), SABUK(z) - .026 + dy, z], 1)
        add('karbon', sapu(g(0, 0), [(-a * s, b) for a, b in ((.004, .012), (.018, .024), (.042, .016), (.052, -.004), (.052, -.034), (.036, -.052), (.004, -.052))][::int(s)], tajam=.35)); add('jahit', jahitan(g(.0205, .038), (-s * .4, 1, 0)))
        xi = lambda zq, d=0.: s * (np.minimum(SB.CABZ(zq), .722) - .026 - d); ek = np.linspace(0, 1, 11); zt = np.linspace(.66, -.70, 28); add('karbon', lembar([[(xi(zq, .030 * np.sin(np.pi * t) ** 2 * 0 + .020 - .036 * np.sin(np.pi * np.clip(t * 1.15, 0, 1))), .30 + (SABUK(zq) - .07 - .30) * t, zq) for t in ek] for zq in zt], (s * .2, .6, .0)))
        A = lengkung([(xi(.56, .010), .640, .56), (xi(.40, .030), .622, .40), (xi(.18, .046), .590, .18), (xi(-.08, .054), .560, -.08), (xi(-.32, .046), .548, -.32), (xi(-.56, .020), .575, -.56)], 24); add('alkantara', sapu(A, [(-.030, -.030), (-.034, .004), (-.022, .018), (.022, .018), (.034, .004), (.030, -.030)], skala=np.interp(np.linspace(0, 1, 24), [0, .2, .8, 1], [.35, 1, 1, .5]), tajam=.35)); [add('jahit', jahitan(A[4:-3] + [s * d, .0185, 0], (0, 1, 0))) for d in (-.012, .014)]
        add('gelap', sapu(lengkung([(xi(.36, .012), .690, .36), (xi(.26, .020), .672, .26), (xi(.14, .024), .662, .14)], 9), kotak(.016, .012, .7), up=(1, 0, 0))); add('krom', sapu(lengkung([(xi(.34, .028), .698, .34), (xi(.26, .034), .684, .26), (xi(.16, .036), .674, .16)], 9), kotak(.0035, .006, .6), up=(1, 0, 0)))
        sk = (xi(.40, .030), .430, .40); add('gelap', pindah(putar([(.012, .062), (.0, .060), (.004, .0001)], 32, 0), sk) if s < 0 else pindah(putar([(-.012, .062), (.0, .060), (-.004, .0001)], 32, 0), sk)); add('krom', pindah(putar([(-.003, .0635), (.003, .0635), (.003, .0600), (-.003, .0600)], 36, 0, tutup=True), sk))
        # ---- pilar A, rangka atap: lapisan dalam menutup kulit bodi di antara dua kaca ----
        zp = np.linspace(1.10, -.14, 22); ds = np.interp(zp, [-.14, .12, .36, .57, .77, .935, 1.10], [1.036, 1.046, 1.020, .953, .848, .752, .735]); xg = np.interp(zp, [-.15, .10, .35, .55, .75, .95, 1.10], [.430, .462, .492, .525, .565, .612, .635]) - .030; add('alkantara', lembar([[(s * p[0], p[1], zq) for p in lapis(zq, yd - .012, xx)] for zq, yd, xx in zip(zp, ds, xg)]))
        zp = np.array([1.02, .85, .66, .48, .30, .10, -.10, -.35, -.55, -.72]); xp, yp = sudut(zp); add('alkantara', sapu(lengkung(np.stack([s * xp, yp, zp], 1), 30), kotak(.026, .021, .6), tajam=.4)); add('karbon', sapu(lengkung(np.stack([s * (xp[:5] - .020), yp[:5] - .010, zp[:5]], 1), 14), kotak(.012, .012, .6), tajam=.4))
        add('hitam', lembar([[(s * SB.kabin_lebar(a, b) - s * .018, b, a) for b in np.linspace(float(SABUK(a)) - .02, float(sudut(np.array([a]))[1][0]) + .012, 5)] for a in (-.16, -.28, -.45, -.62, -.76)])); add('alkantara', sapu(lengkung([(s * (SB.kabin_lebar(-.18, y) - .024), y, -.18 - .02 * (y - .8)) for y in (.80, .90, .98, 1.06)], 8), kotak(.030, .018, .6), up=(0, 0, 1), tajam=.4))
    zr = np.linspace(.45, -.345, 13); hw = np.interp(zr, [-.40, -.2, .1, .36], [.44, .48, .52, .57]); add('alkantara', lembar([[(w * t, SB._atap(np.array([abs(w * t)]), np.array([q]))[0] - .024, q) for t in np.linspace(-1, 1, 11)] for q, w in zip(zr, hw)], (0, .7, -.2))); hd = np.linspace(-.58, .58, 17); add('alkantara', sapu(np.stack([hd, [float(SB._atap(np.array([abs(a)]), np.array([.44]))[0]) - .032 for a in hd], np.full(17, .435)], 1), kotak(.030, .013, .6), tajam=.4))
    zs = np.linspace(-.345, -.74, 7); [add('alkantara', lembar([[(s * w, SB._atap(np.array([w]), np.array([q]))[0] - .024, q) for w in np.linspace(.32 - (q + .345) * -.25, lw(q, .95), 4)] for q in zs], (0, .7, -.2))) for s in (1, -1)]
    add('gelap', balok((.15, .014, .10), (0, 1.108, .26), (.03, 0, 0), .005)); add('abu', *[balok((.022, .005, .016), (x, 1.1005, .26), b=.001, s=1) for x in (-.050, -.018, .018, .050)]); add('spion', quad((0, 1.050, .4105), .196, .049)); add('gelap', bola(1, (0, 1.050, .430), (.116, .034, .018), 5.5, 28), sapu([(0, 1.115, .44), (0, 1.055, .445)], bulat(.009, 10)), balok((.045, .012, .02), (0, 1.015, .432), b=.004))
    # ---- pedal logam ----
    for x, w, h, y in ((X - .080, .060, .110, .355), (X + .070, .056, .180, .335)): M = lambda k: pindah(k, (x, y, .640), -.42); add('krom', M(balok((w, h, .010), b=.003))); add('gelap', *[M(balok((w * .78, .006, .004), (0, d, -.005), b=.001, s=1)) for d in np.linspace(-h * .38, h * .38, 7)], sapu([(x, y, .65), (x, y + .13, .78)], kotak(.010, .014, .5), up=(0, 0, 1)))
    add('karbon', balok((.09, .19, .012), (X + .215, .33, .665), (-.45, 0, 0), .004))
    for s in (1, -1): add('alkantara', balok((.40, .008, .46), (s * .36, .192, .30), b=.003)); add('jahit', jahitan([(s * .18, .1975, .09), (s * .18, .1975, .51), (s * .54, .1975, .51), (s * .54, .1975, .09), (s * .18, .1975, .09)], (0, 1, 0), .018, .0018))
    # ---- jok ember karbon tipis + bantalan ----
    import bmesh
    for s in (1, -1):
        c = s * X; P = lengkung([(c, .345, .14), (c, .305, -.06), (c, .325, -.25), (c, .44, -.40), (c, .66, -.490), (c, .82, -.545), (c, .93, -.580), (c, .985, -.590)], 22); t = np.linspace(0, 1, 22); w = np.interp(t, [0, .3, .5, .70, .82, .92, 1], [.225, .24, .245, .25, .185, .140, .095]); G = np.gradient(P, axis=0); N = np.cross(G, [1, 0, 0]); N /= -np.linalg.norm(N, axis=1, keepdims=True); N = N * np.where((N @ np.array([0, .7, .7]))[:, None] < 0, -1, 1); bol = np.interp(t, [0, .22, .5, .72, .86, 1], [.055, .115, .125, .10, .035, .018]); U = np.array([1., 0, 0])
        def kulit_(bm_):
            q = bmesh.new(); R = [[q.verts.new(P[i] + U * a * w[i] + N[i] * (b * bol[i])) for a, b in bm_] for i in range(22)]; k = len(bm_)
            for i in range(21):
                for j in range(k): q.faces.new([R[i][j], R[i][(j + 1) % k], R[i + 1][(j + 1) % k], R[i + 1][j]])
            q.faces.new(R[0]); q.faces.new(R[-1]); bmesh.ops.recalc_face_normals(q, faces=q.faces); return _keluar(q, .35)
        add('karbon', kulit_([(-1, .98), (-1.05, 1.08), (-1.08, .9), (-1.04, -.2), (-.6, -.45), (.6, -.45), (1.04, -.2), (1.08, .9), (1.05, 1.08), (1, .98), (.6, .02), (-.6, .02)])); add('alkantara', kulit_([(-.99, .98), (-.90, 1.06), (-.78, .86), (-.60, .30), (-.5, .22), (0, .16), (.5, .22), (.60, .30), (.78, .86), (.90, 1.06), (.99, .98), (.6, .04), (-.6, .04)]))
        for i in (4, 6, 9, 11, 13, 15): add('gelap', sapu([P[i] + U * a * w[i] + N[i] * (.165 + .05 * abs(a)) * bol[i] for a in np.linspace(-.52, .52, 7)], bulat(.0028, 6), up=N[i]))
        for sg in (1, -1): add('jahit', jahitan(np.array([P[i] + U * sg * .885 * w[i] + N[i] * (1.055 * bol[i] + .002) for i in range(1, 20)]), N[1:20], .014, .0017))
        q = quad((0, 0, 0), .11, .040, uv=atl(536, 6, 1024, 174)); p0 = P[19] + N[19] * (.012 + .20 * bol[19]); nn = N[19]; up_ = np.cross(nn, U); up_ = up_ if up_[1] > 0 else -up_; add('layar', (p0 + np.outer(-q[0][:, 0], U) + np.outer(q[0][:, 1], up_), q[1], np.tile(nn, (4, 1)), q[3]))
    # semua isi kabin dipaksa tinggal di balik kulit bodi (rel atap, ambang pintu, sekat belakang)
    for k in B:
        for i, q in enumerate(B[k]):
            v = np.array(q[0], float); g = np.sign(v[:, 0]) + (v[:, 0] == 0); w = v * np.stack([g, 0 * g + 1, 0 * g + 1], 1); hati = w[:, 1] > .60
            for _ in range(3): nn, d = bodi.normal(w); lewat = hati & (d > -.009); w = np.where(lewat[:, None], w - nn * np.clip(d + .009, 0, .05)[:, None], w)
            v = w * np.stack([g, 0 * g + 1, 0 * g + 1], 1); B[k][i] = (v, *q[1:])
    for q in B.values():                                    # jok/dinding belakang jangan sampai menembus pundak bodi yang menyempit
        for j, m in enumerate(q):
            v = np.array(m[0], float); a = v[:, 2] < -.22; w = np.interp(v[:, 2], [-.42, -.34], [.515, .75]); w = np.where(v[:, 1] > .60, w, 9.); v[:, 0] = np.clip(v[:, 0], -w, w)
            for _ in range(40): d = np.clip(SB.field(np.abs(v[a, 0]), v[a, 1], v[a, 2]) + .016, 0, .05); v[a, 0] -= np.sign(v[a, 0]) * d * .9
            q[j] = (v, *m[1:])
    return B
def setir():
    """Setir di titik nol, sumbu putar = z, muka ke -z: lingkar alcantara nyaris bundar beralas sedikit rata, palang samping karbon lebar, palang bawah ganda, tombol biru/merah."""
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); n = 104; t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; R = .178; sd = np.abs((t + np.pi) % (2 * np.pi) - np.pi)
    C = np.stack([R * np.sin(t), np.maximum(R * np.cos(t), -.930 * R - .20 * np.maximum(-R * np.cos(t) - .930 * R, 0)), 0 * t], 1); C = .25 * np.roll(C, 1, 0) + .5 * C + .25 * np.roll(C, -1, 0); r = .0158 + .0036 * np.exp(-((sd - 1.18) / .24) ** 2)
    add('alkantara', sapu(C, bulat(1, 16), up=(0, 0, 1), skala=[(q, q * 1.12) for q in r], loop=True, tajam=.2)); it = lambda q: np.stack([np.interp(q, np.r_[t, 2 * np.pi], np.r_[C[:, i], C[0, i]]) for i in range(3)], 1)
    for a0, a1 in ((.03, 1.38), (2 * np.pi - 1.38, 2 * np.pi - .03), (1.95, 2.80), (2 * np.pi - 2.80, 2 * np.pi - 1.95)): tt = np.linspace(a0, a1, 60); q = it(tt); u = -q / np.linalg.norm(q, axis=1, keepdims=True); add('jahit', jahitan(q + u * np.interp(tt, t, r)[:, None] * .97 + [0, 0, -.005], u, .0068, .0010))
    a = np.linspace(-.030, .030, 5); add('oranye2', sapu(it(a % (2 * np.pi)), bulat(.0164, 16), up=(0, 0, 1), skala=[(1, 1.12)] * 5))
    # bos: bantalan kulit bersudut membulat, cincin, lambang
    bs = halus_([(-.058, .046), (.058, .046), (.068, .010), (.052, -.044), (.020, -.062), (-.020, -.062), (-.052, -.044), (-.068, .010)], 2); add('kulit', pelat(bs, .040, 2, -.008, .012, 4)); add('krom', putar([(-.0275, .0300), (-.0300, .0292), (-.0300, .0280), (-.0275, .0274)], 44, 2, tajam=.5)); add('gelap', putar([(-.0270, .0276), (-.0292, .0255), (-.0298, .0001)], 40, 2, tajam=.3)); add('stiker', quad((0, .001, -.0305), .038, .019, uv=(0, .25, .75, 1)))
    for s in (1, -1):
        O = lambda P: [(s * x, y, z) for x, y, z in P]
        add('karbon', sapu(lengkung(O([(.050, .012, -.006), (.085, .010, -.006), (.125, .012, -.003), (.170, .020, 0)]), 12), [(-1, -.8), (-.92, .5), (-.6, 1), (.6, 1), (.92, .5), (1, -.8)], up=(0, 0, -1), skala=[(q, .009) for q in np.interp(np.linspace(0, 1, 12), [0, .4, .75, 1], [.034, .024, .026, .036])], tajam=.35))
        add('gelap', sapu(lengkung(O([(.074, .018, -.0155), (.098, .018, -.0150), (.120, .020, -.0135)]), 7), kotak(.010, .0016, .5), up=(0, 0, -1)))
        add('karbon', sapu(lengkung(O([(.030, -.050, -.008), (.036, -.090, -.007), (.040, -.130, -.003), (.044, -.162, 0)]), 11), [(-1, -.8), (-.8, .7), (.8, .7), (1, -.8)], up=(0, 0, -1), skala=[(q, .008) for q in np.linspace(.0170, .0130, 11)], tajam=.35))
        # tombol DRS biru (kiri pengemudi) dan IPAS merah
        kn = 1 if s > 0 else 0; add('hitam', pindah(putar([(.004, .0150), (-.012, .0145), (-.014, .0125)], 28, 2, tajam=.4), (s * .083, .046, -.008))); add('layar', cakram((s * .083, .046, -.0224), .0118, atl(672, 212, 752, 292) if kn else atl(544, 212, 624, 292), 0, 22))
        add('karbon', pindah(pelat([(s * a, b) for a, b in ((.090, .040), (.104, .074), (.118, .080), (.128, .070), (.128, .020), (.120, -.030), (.112, -.062), (.100, -.060), (.092, -.020))][::s], .0055, 2, 0, .0018, 2), (0, 0, .034)))
    add('gelap', putar([(.012, .046), (.13, .045), (.15, .045)], 28, 2)); return B
