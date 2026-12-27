"""Interior Senna mengikuti foto: setir alcantara berpalang karbon, jam ramping, ventilasi turbin, layar tegak di tiang karbon, bak karbon telanjang."""
import numpy as np; from bagian import *; from bagian import _keluar; from collections import defaultdict
from mobil.gt3rs_kabin import quad, atl, cakram, jahitan, cincin; from mobil import senna_bodi as SB
X = .37; SETIR, MATA = (X, .745, .270, .34), (X, 1.010, -.330)
def kulit_dalam(z, y, d=.03): return SB.kabin_lebar(z, y) - d
def lembar(P, bahan_ke=None):
    """Permukaan dari kisi titik P[i][j]; dua sisi tidak perlu, normal dihitung menghadap arah bahan_ke (titik mata)."""
    P = np.array(P, float); m, k = P.shape[:2]; v = P.reshape(-1, 3); q = np.arange(m * k).reshape(m, k); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); f = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); e = np.array(MATA if bahan_ke is None else bahan_ke, float); bal = (g * (e - v[f].mean(1))).sum(1) < 0; f[bal] = f[bal][:, ::-1]; g[bal] *= -1
    n = np.zeros_like(v); [np.add.at(n, f[:, i], g) for i in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; return v, f, n
def sudut(z):
    """titik temu atap-sisi di dalam kabin pada z: (x, y) untuk pilar A & rel atap"""
    y = np.full(np.shape(z), 1.)
    for _ in range(40): y = .5 * y + .5 * (SB._atap(np.maximum(SB.kabin_lebar(z, y) - .02, 0), z) - .040)
    return SB.kabin_lebar(z, y) - .034, y
def turbin(add, c, r, rx=0., ry=0.):
    """Ventilasi bundar 8 bilah berbingkai perak di dalam corong karbon."""
    P = lambda m: pindah(m, c, rx, ry); add('karbon', P(putar([(.11, r * 1.12), (.050, r * 1.24), (.014, r * 1.25), (-.004, r * 1.20), (-.008, r * 1.13), (-.002, r * 1.07)], 40, 2, tajam=.35))); add('krom', P(putar([(.001, r * 1.075), (-.007, r * 1.06), (-.008, r * 1.02), (-.002, r * .985), (.010, r * .975)], 44, 2, tajam=.4))); add('gelap', P(putar([(.010, r * .975), (.045, r * .93), (.050, .0001)], 32, 2)))
    for k in range(8): a = k * np.pi / 4 + .39; add('hitam', P(pindah(balok((r * .80, .0045, .020), (r * .56, 0, 0), (.55, 0, 0), .0012, 1), (0, 0, .012), 0, 0, a)))
    add('gelap', P(putar([(.02, r * .22), (-.002, r * .21), (-.007, r * .17), (-.0085, .0001)], 24, 2))); add('krom', P(cincin(r * .20, .0016, (0, 0, -.0035), 0, 24, .002)), P(balok((r * .20, .0030, .004), (0, 0, -.0095), b=.001)))
def rakit_kabin():
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); L = np.linspace(-.70, .70, 49); ax = np.abs(L)
    # ---- dasbor atas: alcantara dari bibir sampai pangkal kaca depan, naik di atas jam ----
    naik = .030 * np.exp(-((L - X) / .170) ** 2); bibir = np.stack([L, .806 + naik - .012 * (ax / .7) ** 4, .500 - .015 * (ax / .7) ** 2 + .015 * np.exp(-((L - X) / .2) ** 4)], 1)
    zf = np.interp(ax, [0, .2, .4, .55, .64, .70], [1.30, 1.27, 1.16, 1.04, .95, .86]); R = []
    for t in np.linspace(0, 1, 9): z = bibir[:, 2] + (zf - bibir[:, 2]) * t; y = bibir[:, 1] * (1 - t) + .795 * t + .010 * np.sin(np.pi * t) - np.maximum(0, .006 * t); R.append(np.stack([L, np.minimum(y, np.maximum(SB._atap(ax * .96, z) - .012, .76)), z], 1))
    add('alkantara', lembar(R, (X, 2.5, -.3))); add('alkantara', sapu(bibir, [(-.10, .006), (-.03, .003), (-.008, .0005), (.0045, -.007), (.006, -.018), (.002, -.027), (-.02, -.030), (-.10, -.026)], tajam=.35)); add('jahit', jahitan(bibir + [0, .0022, .012], (0, 1, 0), .0095, .0012), jahitan(bibir + [0, .0035, .019], (0, 1, 0), .0095, .0012))
    add('gelap', sapu(R[-1] + [0, .003, -.045], kotak(.016, .003, .4)))
    # ---- muka dasbor: lis karbon, bantalan penumpang, bawah ----
    m = bibir * [1, 0, 1] + [0, .800, 0]; add('kulit', sapu(m + [0, -.060, .030], [(0, -.05), (-.004, .04), (-.05, .05), (-.08, .05), (-.08, -.05)], tajam=.4))
    pn = L < -.17; P_ = m[pn]; add('alkantara', sapu(P_ + [0, -.064, .022], [(.004, -.046), (.012, -.038), (.012, .030), (.004, .038), (-.03, .040), (-.03, -.046)], tajam=.35)); add('karbon', sapu(P_ + [0, -.134, .026], [(.008, -.022), (.016, -.012), (.014, .018), (.004, .024), (-.03, .024), (-.03, -.022)], tajam=.4)); [add('jahit', jahitan(P_ + [0, -.161 - d, .0125], (0, 0, -1))) for d in (0, .008)]
    add('alkantara', sapu(P_ + [0, -.196, .030], [(0, -.050), (.014, -.030), (.016, .020), (.010, .038), (-.05, .038), (-.05, -.050)], tajam=.35)); add('layar', quad((-.545, .742, .4785 - .010), .120, .0435, .04, uv=atl(536, 6, 1024, 174)))
    kr = (L > -.19); K_ = m[kr]; add('karbon', sapu(K_ + [0, -.140, .034], [(0, -.055), (.016, -.030), (.018, .020), (.006, .040), (-.05, .044), (-.05, -.055)], tajam=.4)); add('kulit', sapu(m + [0, -.255, .085], [(0, -.10), (.024, -.05), (.026, .02), (0, .055), (-.09, .06), (-.09, -.10)], tajam=.45))
    # ---- jam: rumah ramping, tudung, layar ----
    hx = halus_([(-.176, -.046), (-.186, -.010), (-.172, .040), (-.128, .066), (.128, .066), (.172, .040), (.186, -.010), (.176, -.046), (.150, -.060), (-.150, -.060)]); c = np.array([X, .824, .432]); rx = -.12; hx = [(a * .84, b * .84) for a, b in hx]; Q = lambda q: pindah(q, c, rx)
    add('gelap', Q(pelat([(a, b) for a, b in hx], .012, 2, .010, .003, 2))); hz = np.array([(a, b, 0) for a, b in hx]); add('hitam', Q(sapu(hz, [(-.002, -.012), (.0045, -.010), (.005, .06), (-.006, .06), (-.007, -.008)], up=(0, 0, 1), loop=True, tajam=.35)))
    add('gauge', quad(c + [0, .000, -.0005], 0.276, .1035, rx)); tp = hz[(hz[:, 1] > .035)]; tp = tp[np.argsort(tp[:, 0])]; add('alkantara', Q(sapu(np.array([(a, b + .012, 0) for a, b, _ in tp]), [(-.020, -.006), (-.022, .003), (-.012, .010), (.05, .010), (.10, .004), (.10, -.006)][::1], tajam=.3))); add('gelap', *[Q(balok((.020, .008, .02), (s * .066, .055, -.010), b=.003)) for s in (1, -1)])
    add('hitam', balok((.10, .06, .12), (X, .725, .49), (.15, 0, 0), .01, 2))
    # ---- ventilasi turbin: mengapit jam + sisi penumpang ----
    for x, ry in ((.602, -.10), (.150, .10), (-.622, .10)): turbin(add, (x, .772, .466 if x > 0 else .462), .0425, .02, ry)
    # ---- layar tegak di tiang karbon ----
    sx, sy, sz, ry, rx = -.030, .742, .388, .16, -.12; T = lambda q: pindah(q, (sx, sy, sz), rx, ry); kb = halus_([(-.0655, .148), (.0655, .148), (.073, .136), (.080, -.115), (.066, -.146), (-.066, -.146), (-.080, -.115), (-.073, .136)], 2); add('gelap', T(pelat(kb, .014, 2, .008, .004, 3))); add('karbon', T(sapu(np.array([(a, b, .010) for a, b in kb]), [(-.002, -.007), (.0015, -.006), (.002, .008), (-.008, .012), (-.010, 0)], up=(0, 0, 1), loop=True, tajam=.4))); add('layar', T(quad((0, .004, .0005), .1275, .223, uv=atl(0, 0, 512, 896))))
    st_ = lengkung([(sx + .004, sy - .120, sz + .020), (sx + .004, sy - .165, sz + .022), (sx + .002, sy - .215, sz + .006), (sx - .012, sy - .285, sz - .050), (sx - .028, sy - .345, sz - .150)], 16); add('karbon', sapu(st_, [(-1, -.5), (-.75, .6), (0, 1), (.75, .6), (1, -.5), (0, -.9)], up=(0, .35, -1), skala=[(a, b) for a, b in zip(np.interp(np.linspace(0, 1, 16), [0, .25, .55, 1], [.074, .040, .022, .024]), np.full(16, .013))], tajam=.35))
    # ---- konsol geser D/N/R di antara jok ----
    kz = lengkung([(-.030, .378, .26), (-.030, .392, .12), (-.030, .398, -.10), (-.030, .400, -.42)], 14); add('karbon', sapu(kz, [(-.075, -.10), (-.060, .010), (-.040, .022), (.040, .022), (.060, .010), (.075, -.10)], tajam=.35)); ck = lambda z: float(np.interp(z, kz[::-1, 2], kz[::-1, 1])) + .0225
    add('gelap', balok((.064, .008, .215), (-.030, ck(.02), .02), (.03, 0, 0), .006, 3))
    for i, z in enumerate((.090, .038, -.014)): add('krom', pindah(cincin(.0185, .0022, (0, 0, 0), 0, 28, .003), (-.030, ck(z) + .0055, z), np.pi / 2)); add('layar', cakram((-.030, ck(z) + .0052, z), .0168, atl(540 + i * 128, 340, 644 + i * 128, 444), np.pi / 2, 24))
    add('oranye2', pindah(putar([(0, .0225), (.005, .0220), (.007, .0195)], 32, 1), (-.030, ck(-.064) + .003, -.064))); add('layar', cakram((-.030, ck(-.064) + .0102, -.064), .0195, atl(908, 340, 1012, 444), np.pi / 2, 26)); add('alkantara', sapu(kz[7:] + [0, .030, 0], kotak(.050, .014, .7), tajam=.35)); [add('jahit', jahitan(kz[7:] + [s * .036, .0425, 0], (0, 1, 0))) for s in (1, -1)]
    # ---- bak karbon: lantai, sekat, ambang, terowongan ----
    zz = np.linspace(1.10, -.95, 18); yl = np.interp(zz, [-.95, .30, .62, .85, 1.10], [.185, .185, .215, .36, .62]); add('karbon', lembar([[(x, y, z) for x in np.linspace(-.80, .80, 9)] for y, z in zip(yl, zz)], (0, 1.5, -.2)))
    xs = np.linspace(-1, 1, 13); add('alkantara', lembar([[(x * w, y, z) for x in xs] for y, z, w in ((.18, -.70, .70), (.45, -.74, .69), (.70, -.77, .60), (.82, -.80, float(SB.CABZ(-.80)) - .015), (.895, -.84, float(SB.CABZ(-.84)) - .02))])); [add('karbon', sapu([(x, .30, -.705), (x, .60, -.755), (x, .87, -.835)], kotak(.012, .012, .4), up=(0, .2, 1))) for x in (-.62, 0, .62)]
    # sekat belakang atas menutup sampai plafon di luar kaca belakang
    for s in (1, -1): add('alkantara', lembar([[(s * x, y, z) for x in np.linspace(.30, 1, 6) * (float(SB.kabin_lebar(z, y)) - .02)] for y, z in ((.86, -.83), (.93, -.80), (.985, -.74))]))
    rl = np.linspace(-.40, .40, 11); add('hitam', sapu(np.stack([rl, .900 + 0 * rl, -.84 + 0 * rl], 1), kotak(.030, .012, .5)))
    for s in (1, -1):
        add('karbon', sapu(lengkung([(s * .690, .330, .74), (s * .695, .305, .40), (s * .695, .300, 0), (s * .690, .315, -.40), (s * .68, .40, -.74)], 18), [(-.055, -.13), (-.050, .030), (-.028, .048), (.030, .050), (.10, .02), (.10, -.13)] if s < 0 else [(.055, -.13), (.050, .030), (.028, .048), (-.030, .050), (-.10, .02), (-.10, -.13)][::-1], tajam=.35)); add('karbon', lembar([[(s * .700, y, z) for y in np.linspace(.18, .80, 6)] for z in np.linspace(.52, 1.12, 6)], (s * .30, .5, .3)))
        # ---- pintu: ambang karbon miring + jahitan, kaca bawah berbingkai, sandaran tali ----
        z = np.linspace(.60, -.66, 24); xd = np.array([SB.CABZ(q) for q in z]); xd = np.minimum(xd, .728) - .012; g = lambda y0, dx: np.stack([s * (xd - dx), np.full(24, y0) + .012 * ss_(z), z], 1); F = lambda q: [(a * -s, b) for a, b in q][::int(-s)]
        add('karbon', sapu(g(.800, .0), [(-a * s, b) for a, b in ((-.06, .020), (.018, .032), (.046, .024), (.058, .004), (.060, -.030), (.044, -.052), (-.06, -.052))][::int(s)], tajam=.35)); add('jahit', jahitan(g(.8292, .036), (-s * .3, 1, 0)), jahitan(g(.8265, .042), (-s * .4, .9, 0)))
        kp = [(-.105, .700), (.30, .702), (.62, .696), (.60, .630), (.520, .500), (.420, .395), (.30, .385), (.18, .405), (.06, .450), (-.02, .520), (-.09, .630)]; kh = np.array(halus_(kp, 2)); cc = kh.mean(0); n_ = len(kh)
        xi = lambda zz_, d=0.: s * (np.minimum(SB.CABZ(zz_), .728) - .030 - d); a_ = np.arctan2(kh[:, 1] - cc[1], kh[:, 0] - cc[0]); lu = []                        # panel pintu mengelilingi lubang kaca
        for (zq, yq), t in zip(kh, a_): d = np.array([np.cos(t), np.sin(t)]); k = min([(b - cc[i]) / d[i] for i, b in ((0, .66 if d[0] > 0 else -.70), (1, .770 if d[1] > 0 else .32)) if abs(d[i]) > 1e-6]); lu.append(cc + d * k)
        lu = np.array(lu); W = [[(xi(q[0], 0), q[1], q[0]) for q in np.vstack([o, o[:1]])] for o in (lu, lu * .5 + (kh * .7 + cc * .3 - cc) / .7 * .5 + cc * 0 if False else lu * .35 + ((kh - cc) * 1.10 + cc) * .65, (kh - cc) * 1.02 + cc)]; add('karbon', lembar(W, (s * .2, .6, .0))); br = np.array([(xi(q[0], .004), q[1], q[0]) for q in kh]); add('karbon', sapu(br, kotak(.013, .012, .5), up=(1, 0, 0), loop=True, tajam=.4)); lo = np.array([(s * (abs(xi(q[0])) + .085), q[1], q[0]) for q in (kh - cc) * 1.06 + cc]); add('hitam', lembar([np.vstack([br, br[:1]]), np.vstack([lo, lo[:1]])], (s * .73, cc[1], cc[0])))
        for (za, ya), (zb, yb) in (((.61, .775), (.54, .33)),): add('karbon', sapu(lengkung([(xi(za, .012), ya, za), (xi(.60, .030), .62, .60), (xi(.55, .034), .47, .555), (xi(zb, .02), yb, zb)], 12), kotak(.030, .022, .6), up=(1, 0, 0), tajam=.35))
        A = lengkung([(xi(.42, .030), .625, .42), (xi(.28, .046), .612, .28), (xi(.0, .052), .575, .0), (xi(-.25, .046), .540, -.25), (xi(-.45, .020), .515, -.45)], 18); add('alkantara', sapu(A, [(-.026, -.022), (-.030, .006), (-.020, .017), (.020, .017), (.030, .006), (.026, -.022)], tajam=.35)); [add('jahit', jahitan(A + [s * d, .0180, 0], (0, 1, 0))) for d in (-.012, -.018, .016)]
        # ---- pilar A, rangka atap, plafon ----
        zp = np.array([.98, .80, .62, .44, .28, .10, -.10, -.35, -.60, -.82]); xp, yp = sudut(zp); add('alkantara', sapu(lengkung(np.stack([s * xp, yp, zp], 1), 30), kotak(.024, .021, .6), tajam=.4)); add('gelap', sapu(lengkung(np.stack([s * (xp[:5] - .018), yp[:5] + .018, zp[:5]], 1), 14), kotak(.004, .004, .4)))
        add('hitam', lembar([[(s * SB.kabin_lebar(a, b) - s * .018, b, a) for b in np.linspace(.80, float(sudut(np.array([a]))[1][0]) + .012, 5)] for a in (-.225, -.34, -.50, -.70, -.84)])); add('alkantara', sapu(lengkung([(s * (SB.kabin_lebar(-.24, y) - .024), y, -.24 - .02 * (y - .8)) for y in (.80, .90, 1.0, 1.10)], 8), kotak(.030, .018, .6), up=(0, 0, 1), tajam=.4))
    zr = np.linspace(.46, -.74, 15); hw = np.interp(zr, [-.74, -.3, .1, .36], [.40, .50, .545, .60]); add('alkantara', lembar([[(w * t, SB._atap(np.array([abs(w * t)]), np.array([q]))[0] - .026, q) for t in np.linspace(-1, 1, 11)] for q, w in zip(zr, hw)], (0, .7, -.2))); hd = np.linspace(-.60, .60, 17); add('alkantara', sapu(np.stack([hd, [float(SB._atap(np.array([abs(a)]), np.array([.45]))[0]) - .034 for a in hd], np.full(17, .445)], 1), kotak(.030, .013, .6), tajam=.4))
    add('gelap', balok((.13, .014, .09), (0, 1.146, .27), (.02, 0, 0), .005)); add('abu', *[balok((.022, .005, .016), (x, 1.1385, .27), b=.001, s=1) for x in (-.044, -.015, .015, .044)]); add('oranye2', balok((.030, .004, .018), (0, 1.1375, .245), b=.001, s=1))
    # ---- spion tengah ----
    add('gelap', bola(1, (0, 1.085, .430), (.116, .034, .018), 5.5, 28), sapu([(0, 1.140, .44), (0, 1.09, .445)], bulat(.009, 10)), balok((.045, .012, .02), (0, 1.050, .432), b=.004)); add('spion', quad((0, 1.085, .4105), .196, .049))
    # ---- pedal karbon/logam ----
    for x, w, h, y in ((X - .080, .060, .150, .345), (X + .070, .072, .150, .345)): M = lambda k: pindah(k, (x, y, .640), -.42); add('karbon', M(balok((w, h, .010), b=.003))); add('krom', *[M(balok((w * .8, .004, .004), (0, d, -.006), b=.001, s=1)) for d in np.linspace(-h * .38, h * .38, 7)]); add('gelap', sapu([(x, y, .65), (x, y + .13, .78)], kotak(.010, .014, .5), up=(0, 0, 1)))
    add('karbon', balok((.09, .19, .012), (X + .215, .33, .665), (-.45, 0, 0), .004))
    for s in (1, -1): add('alkantara', balok((.40, .008, .46), (s * .36, .192, .30), b=.003)); add('jahit', jahitan([(s * .18, .1975, .09), (s * .18, .1975, .51), (s * .54, .1975, .51), (s * .54, .1975, .09), (s * .18, .1975, .09)], (0, 1, 0), .018, .0018))
    # ---- jok ember karbon + bantalan alcantara ----
    import bmesh
    for s in (1, -1):
        c = s * X; P = lengkung([(c, .345, .14), (c, .305, -.06), (c, .325, -.26), (c, .44, -.42), (c, .66, -.515), (c, .84, -.575), (c, .97, -.615), (c, 1.035, -.625)], 22); t = np.linspace(0, 1, 22); w = np.interp(t, [0, .3, .5, .70, .82, .92, 1], [.225, .24, .245, .25, .175, .130, .085]); G = np.gradient(P, axis=0); N = np.cross(G, [1, 0, 0]); N /= -np.linalg.norm(N, axis=1, keepdims=True); N = N * np.where((N @ np.array([0, .7, .7]))[:, None] < 0, -1, 1); bol = np.interp(t, [0, .22, .5, .72, .86, 1], [.055, .115, .125, .10, .035, .018]); U = np.array([1., 0, 0])
        def kulit_(bm_, geser=0.):
            q = bmesh.new(); R = [[q.verts.new(P[i] + U * a * w[i] + N[i] * (b * bol[i] + geser)) for a, b in bm_] for i in range(22)]; k = len(bm_)
            for i in range(21):
                for j in range(k): q.faces.new([R[i][j], R[i][(j + 1) % k], R[i + 1][(j + 1) % k], R[i + 1][j]])
            q.faces.new(R[0]); q.faces.new(R[-1]); bmesh.ops.recalc_face_normals(q, faces=q.faces); return _keluar(q, .35)
        add('karbon', kulit_([(-1, .98), (-1.05, 1.08), (-1.08, .9), (-1.04, -.2), (-.6, -.45), (.6, -.45), (1.04, -.2), (1.08, .9), (1.05, 1.08), (1, .98), (.6, .02), (-.6, .02)])); add('alkantara', kulit_([(-.99, .98), (-.90, 1.06), (-.78, .86), (-.60, .30), (-.5, .22), (0, .16), (.5, .22), (.60, .30), (.78, .86), (.90, 1.06), (.99, .98), (.6, .04), (-.6, .04)]))
        for i in (5, 8, 12, 15): add('gelap', sapu([P[i] + U * a * w[i] + N[i] * (.165 + .05 * abs(a)) * bol[i] for a in np.linspace(-.52, .52, 7)], bulat(.003, 6), up=N[i]))
        for sg in (1, -1): add('jahit', jahitan(np.array([P[i] + U * sg * .885 * w[i] + N[i] * (1.055 * bol[i] + .002) for i in range(1, 20)]), N[1:20], .014, .0017))
        q = quad((0, 0, 0), .13, .0475, uv=atl(536, 6, 1024, 174)); p0 = P[19] + N[19] * (.012 + .20 * bol[19]); nn = N[19]; up_ = np.cross(nn, U); up_ = up_ if up_[1] > 0 else -up_; add('layar', (p0 + np.outer(-q[0][:, 0], U) + np.outer(q[0][:, 1], up_), q[1], np.tile(nn, (4, 1)), q[3]))
    return B
def halus_(p, n=1):
    from potong import halus; return [tuple(q) for q in halus(p, n)]
def ss_(z): return np.clip((z + .1) / .7, 0, 1) ** 2 * 0 + np.clip((-z - .1) / .56, 0, 1) * .8
def setir():
    """Setir di titik nol, sumbu putar = z, muka ke -z: lingkar alcantara dasar rata, palang V & sayap karbon, bos bundar."""
    B = defaultdict(list); add = lambda k, *m: B[k].extend(m); n = 104; t = np.linspace(0, 2 * np.pi, n + 1)[:-1]; R = .177
    def pos(k, a, z=0.): a = np.asarray(a, float); c = np.cos(a); rr = k * (1 + .020 * np.exp(-((np.abs((a + np.pi) % (2 * np.pi) - np.pi) - 2.30) / .34) ** 2)); y = np.where(c < 0, np.maximum(rr * c, -.905 * k - .06 * (rr * c + .905 * k + 1e-9) * -1 * (rr * c < -.905 * k)), rr * c); return np.stack([rr * np.sin(a), y, np.zeros_like(a) + z], -1)
    sd = np.abs((t + np.pi) % (2 * np.pi) - np.pi); r = .0160 + .0042 * np.exp(-((sd - 1.22) / .22) ** 2) - .0010 * (sd > 2.6); C = pos(R, t); C = .25 * np.roll(C, 1, 0) + .5 * C + .25 * np.roll(C, -1, 0)
    add('alkantara', sapu(C, bulat(1, 16), up=(0, 0, 1), skala=[(q, q * 1.12) for q in r], loop=True, tajam=.2)); a = np.linspace(-.034, .034, 5); add('hitam', sapu(pos(R, a), bulat(.0166, 16), up=(0, 0, 1), skala=[(1, 1.12)] * 5)); it = lambda q: np.stack([np.interp(q, np.r_[t, 2 * np.pi], np.r_[C[:, i], C[0, i]]) for i in range(3)], 1)
    for a0, a1 in ((.06, 1.42), (2 * np.pi - 1.42, 2 * np.pi - .06), (1.90, 2.86), (2 * np.pi - 2.86, 2 * np.pi - 1.90)): tt = np.linspace(a0, a1, 60); q = it(tt); u = -q / np.linalg.norm(q, axis=1, keepdims=True); add('jahit', jahitan(q + u * np.interp(tt, t, r)[:, None] * .97 + [0, 0, -.005], u, .0068, .0010))
    for k in (.62, 2 * np.pi - .62): q = it(np.array([k - .003, k + .003])); w = float(np.interp(k, t, r)) + .0003; add('gelap', sapu(q, bulat(w, 16), up=(0, 0, 1), skala=[(1, 1.12)] * 2, tutup=False))
    # bos bundar: alcantara, cincin tipis, tutup gelap berlogo
    add('alkantara', putar([(.045, .058), (.010, .0655), (-.012, .0640), (-.024, .0570), (-.0290, .0480), (-.0295, .0425)], 56, 2, tajam=.35)); add('krom', putar([(-.0290, .0427), (-.0318, .0420), (-.0318, .0408), (-.0295, .0402)], 56, 2, tajam=.5)); add('gelap', putar([(-.0295, .0403), (-.0306, .0380), (-.0318, .0200), (-.0322, .0001)], 48, 2, tajam=.3)); add('stiker', quad((0, .001, -.0328), .052, .026, uv=(0, .25, .75, 1)))
    for s in (1, -1):
        O = lambda P: [(s * x, y, z) for x, y, z in P]
        # palang samping: sayap alcantara/karbon melebar lalu melingkar turun mengikuti lingkar
        add('alkantara', sapu(lengkung(O([(.050, .024, -.012), (.085, .020, -.012), (.125, .022, -.006), (.168, .036, 0)]), 10), kotak(.014, .008, .6), up=(0, 0, -1), skala=[(q, 1) for q in np.linspace(1.15, .95, 10)], tajam=.35))
        add('karbon', sapu(lengkung(O([(.046, .004, -.013), (.082, -.002, -.0135), (.120, -.004, -.009), (.146, -.014, -.005), (.1535, -.042, -.003), (.146, -.078, -.002), (.128, -.108, -.001)]), 20), [(-1, -.6), (-.7, .5), (0, 1), (.7, .5), (1, -.6), (0, -1)], up=(0, 0, -1), skala=[(q, .0085) for q in np.interp(np.linspace(0, 1, 20), [0, .25, .5, .7, 1], [.019, .014, .0145, .010, .004])], tajam=.35))
        # palang bawah V
        add('karbon', sapu(lengkung(O([(.036, -.044, -.012), (.030, -.078, -.011), (.021, -.112, -.007), (.013, -.140, -.003), (.010, -.156, 0)]), 11), [(-1, -.6), (-.7, .6), (.7, .6), (1, -.6), (0, -1)], up=(0, 0, -1), skala=[(q, .0085) for q in np.linspace(.0135, .0095, 11)], tajam=.35))
        add('karbon', pindah(pelat([(s * a, b) for a, b in ((.090, .040), (.104, .078), (.116, .086), (.126, .080), (.124, .040), (.112, .010), (.108, -.040), (.114, -.076), (.104, -.082), (.092, -.060), (.086, -.010))][::s], .0055, 2, 0, .0018, 2), (0, 0, .034))); add('layar', quad((s * .1125, .066, .0305), .014, .014, uv=atl(656, 196, 768, 308) if s < 0 else atl(528, 196, 640, 308)))
    add('karbon', pelat([(.030, -.142), (-.030, -.142), (-.036, -.166), (.036, -.166)][::-1], .016, 2, -.003, .005, 3)); add('gelap', putar([(.03, .040), (.13, .045), (.15, .045)], 28, 2)); return B
