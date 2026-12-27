"""Jalan penghubung antar zona: terowongan Roppongi, jembatan pelangi, tol Wangan, jalan arena.
python blender/kota/tol.py [denah.png]  ->  model/tol.bin + blender/kota/koridor.json (tempat yang harus kosong dari gedung; dipakai bangun.py)
Koordinat dunia: x timur, z selatan, y atas, meter."""
import json, math, sys, zlib, os, numpy as np; from scipy.interpolate import CubicHermiteSpline, PchipInterpolator; from shapely.geometry import LineString, Polygon, box, Point; from shapely.ops import unary_union
AK = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(AK + '/dunia.json')); R = np.random.default_rng(3); HW = 8.6; STEP = 4.
def pintu(z, n): Z = D['zona'][z]; p = Z['pintu'][n]; return np.array([p['x'] + Z['geser'][0], p['z'] + Z['geser'][1]], float), np.array([math.sin(p['yaw']), math.cos(p['yaw'])]), p['w']
# titik antara [x, z] dan profil tinggi [jarak dari awal (m, negatif = dari akhir), tinggi]
JALUR = {
  'roppongi': dict(antara=[(430, 122), (560, 176), (690, 128), (800, 62)], tinggi=[(0, 0), (22, 0), (170, -6.8), (-170, -6.8), (-22, 0), (-1e-3, 0)], atap=[(34, -34)]),
  'pelangi': dict(antara=[(1700, 74), (1782, 138), (1810, 245), (1762, 400), (1668, 620), (1606, 790)], tinggi=[(0, 0), (30, 0), (310, 15), (-300, 15), (-25, 0), (-1e-3, 0)], atap=[], layang=(60, -60), jembatan=(300, -270)),
  'wangan': dict(antara=[(700, 1190), (570, 1110), (505, 960), (530, 780), (520, 620), (452, 450), (365, 306)], tinggi=[(0, 0), (30, 0), (200, 8.5), (560, 8.5), (830, -6.6), (-140, -6.6), (-22, 0), (-1e-3, 0)], atap=[(800, -34)], layang=(60, 640)),
  'arena': dict(antara=[], tinggi=[(0, 0), (-1e-3, 0)], atap=[]),
}
def garis(n):
    J = JALUR[n]; T = D['tol'][n]; a, ta, wa = pintu(*T['dari']); b, tb, wb = pintu(*T['ke']); P = [a, a + ta * 14, *map(np.array, J['antara']), b + tb * 14, b]; P = np.array(P, float)
    if len(P) == 4: P = np.array([a, a * 2 / 3 + b / 3, a / 3 + b * 2 / 3, b])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; m = np.gradient(P, d, axis=0); m[0] = m[1] = ta if len(J['antara']) else m[0]; m[-1] = m[-2] = -tb if len(J['antara']) else m[-1]
    for i in range(2, len(P) - 2): e = P[i + 1] - P[i - 1]; m[i] = e / np.hypot(*e)
    f = CubicHermiteSpline(d, P, m); u = np.linspace(0, d[-1], 6000); q = f(u); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = s[-1]; N = max(4, round(L / STEP)); ss = np.linspace(0, L, N + 1); q = np.c_[np.interp(ss, s, q[:, 0]), np.interp(ss, s, q[:, 1])]
    neg = lambda v: v if v >= 0 else L + v; H = np.array([[neg(v), h] for v, h in J['tinggi']]); y = PchipInterpolator(H[:, 0], H[:, 1])(np.clip(ss, 0, L)); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]
    w = np.full(N + 1, HW); k = np.clip(ss / 45, 0, 1); k = k * k * (3 - 2 * k); w = wa + (w - wa) * k; k = np.clip((L - ss) / 45, 0, 1); k = k * k * (3 - 2 * k); w = wb + (w - wb) * k
    cur = np.gradient(np.unwrap(np.arctan2(t[:, 0], t[:, 1])), ss); return dict(id=n, s=ss, q=q, y=y, t=t, w=w, L=L, neg=neg, J=J, cur=cur)
G = {n: garis(n) for n in JALUR}
for n, g in G.items(): print(n, round(g['L']), 'm, radius min', round(1 / max(1e-6, abs(g['cur'][4:-4]).max())), 'm, tanjakan maks %.1f%%' % (np.abs(np.gradient(g['y'], g['s'])).max() * 100))

# ---------- mesh: potongan 48 m, segi empat; warna = bahan, cahaya lampu dipanggang per titik ----------
P_, N_, C_, E_, UV_, GR = {m: [] for m in ('jalan', 'benda', 'rambu')}, {m: [] for m in ('jalan', 'benda', 'rambu')}, {m: [] for m in ('jalan', 'benda', 'rambu')}, {m: [] for m in ('jalan', 'benda', 'rambu')}, {m: [] for m in ('jalan', 'benda', 'rambu')}, {m: [] for m in ('jalan', 'benda', 'rambu')}
W_ = {m: [] for m in P_}   # sisi garis tipis (kawat): dilebarkan di shader supaya tidak putus-putus di kejauhan
LAMPU = []                                              # x, y, z, r, g, b, jangkau
def quad(m, p, col=(1, 1, 1), e=0., g=(0, 0), uv=None, n=None, ke=None, tipis=False):   # n: normal, ke: titik yang dihadapi; urutan titik dibalik kalau perlu supaya muka depannya benar
    p = np.asarray(p, float); ar = np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[3] - p[0]); h = ar @ (np.asarray(ke) - p.mean(0)) if ke is not None else ar @ np.asarray(n, float) if n is not None else 1.
    if h < 0: p = p[::-1]; uv = uv[::-1] if uv is not None else None; col = col if np.ndim(col[0]) == 0 else col[::-1]
    k = n if n is not None else np.cross(p[1] - p[0], p[2] - p[0]) if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9 else np.cross(p[2] - p[0], p[3] - p[0]); k = np.asarray(k, float); k = k / max(1e-9, np.linalg.norm(k)); tp = np.sign((p - p.mean(0)) @ np.array([k[2], 0, -k[0]])) if tipis else np.zeros(4); p = p - tp[:, None] * .05 * np.array([k[2], 0, -k[0]]); P_[m].append(p); N_[m].append(np.tile(k, (4, 1))); C_[m].append(np.tile(col, (4, 1)) if np.ndim(col[0]) == 0 else np.asarray(col, float)); E_[m].append(np.full(4, e)); UV_[m].append(uv if uv is not None else np.zeros((4, 2))); GR[m].append(g); W_[m].append(tp)
def balok(c, u, v, w, hu, hv, hw, col, e=0., g=(0, 0), muka='udvwUW'):   # pusat, sumbu (satuan), setengah ukuran
    c, u, v, w = (np.asarray(k, float) for k in (c, u, v, w)); U, V, W = u * hu, v * hv, w * hw
    for a, b, d in ((U, V, W), (-U, W, V), (V, W, U), (-V, U, W), (W, U, V), (-W, V, U)): quad('benda', [c + a - b - d, c + a + b - d, c + a + b + d, c + a - b + d], col, e, g, n=a)
KREM, BETON, GELAP, PUTIH, BAJA, ORANYE, HIJAU = (.80, .77, .68), (.52, .51, .50), (.10, .10, .11), (.92, .93, .95), (.60, .63, .66), (1., .52, .18), (.05, .75, .35)
LENGKUNG = [(.45, 3.3), (.42, 3.85), (.22, 4.45), (-.25, 5.02), (-1.05, 5.52), (-2.2, 5.92), (-3.8, 6.2), (-6., 6.36)]   # (dari tepi aspal, tinggi)
UP = np.array([0, 1., 0]); KOR = {z: [] for z in D['zona']}; META = []
for gi, (n, g) in enumerate(G.items()):
    J, s, q, y, t, w, L = (g[k] for k in ('J', 's', 'q', 'y', 't', 'w', 'L')); neg = g['neg']; T3 = np.c_[t[:, 0], np.gradient(y, s), t[:, 1]]; T3 /= np.linalg.norm(T3, axis=1)[:, None]; S3 = np.c_[t[:, 1], 0 * y, -t[:, 0]]          # S3 = kiri
    O = np.c_[q[:, 0], y, q[:, 1]]; at = lambda i, a, h: O[i] + S3[i] * a + UP * h; rg = lambda k: [(neg(a), neg(b)) for a, b in ([J[k]] if J.get(k) and not isinstance(J[k], list) else J.get(k, []))]; di = lambda v, k: any(a <= v <= b for a, b in rg(k)); grp = lambda i: (gi, int(s[i] // 48))
    warna = ORANYE if n == 'roppongi' else (.86, .95, 1.); kuat = 2.6
    for i in range(len(s) - 1):
        a, b, sm = i, i + 1, (s[i] + s[i + 1]) / 2; k = grp(i); lat = np.linspace(-1, 1, 7)
        for u0, u1 in zip(lat, lat[1:]): quad('jalan', [at(a, u0 * w[a], 0), at(b, u0 * w[b], 0), at(b, u1 * w[b], 0), at(a, u1 * w[a], 0)][::-1], (w[a] / 20, 0, 1. if di(sm, 'atap') else 0.), 0, k, np.array([[u0 * w[a], s[a]], [u0 * w[b], s[b]], [u1 * w[b], s[b]], [u1 * w[a], s[a]]])[::-1], n=T3[a], ke=at(a, 0, 50))       # n jalan = arah laju
        atap = di(sm, 'atap'); lay = di(sm, 'layang') or di(sm, 'jembatan')
        def strip(pr, col, e=0., sisi=(1, -1), pa=None):  # profil [(dari tepi, tinggi)...] diekstrusi, menghadap ke dalam jalan
            for sd in sisi:
                for j, ((x0, h0), (x1, h1)) in enumerate(zip(pr, pr[1:])):
                    v = [at(a, sd * (w[a] + x0), h0), at(b, sd * (w[b] + x0), h0), at(b, sd * (w[b] + x1), h1), at(a, sd * (w[a] + x1), h1)]; quad('benda', v, col[j] if isinstance(col, list) else col, e, k, ke=at(a, 0, 2.6))
        if atap:
            strip([(0, 0), (0, .28), (.45, .30), (.45, 1.02), (.45, 1.14), *LENGKUNG, (-8.6 if w[a] < 9 else -w[a], 6.4)], [(.62, .60, .55), (.5, .5, .48), KREM, (.95, .45, .08) if n == 'roppongi' else (.15, .5, .62), KREM, (.46, .45, .43), (.42, .41, .39), (.39, .38, .365), (.355, .345, .335), (.33, .32, .31), (.31, .30, .29), (.29, .28, .275), (.27, .26, .26)])
            if (y[a] + y[b]) / 2 > -7.6:   # punggung terowongan yang masih muncul di atas tanah: atap & sisi luar
                W2 = w[a] + 1.2; v = [at(a, -W2, 7.), at(b, -W2, 7.), at(b, W2, 7.), at(a, W2, 7.)]; quad('benda', v, (.34, .335, .33), 0, k, n=UP)
                for sd in (1, -1): quad('benda', [at(a, sd * W2, 7.), at(b, sd * W2, 7.), at(b, sd * W2, -.6), at(a, sd * W2, -.6)], (.46, .45, .43), 0, k, ke=at(a, sd * 60, 0))
            if w[a] > 8.7: strip([(-8.6, 6.4), (-w[a], 6.4)], (.27, .26, .26)) if w[a] > 8.65 else None
        else:
            strip([(0, 0), (.04, .55), (.16, .62), (.16, 1.05), (.42, 1.05)], [(.78, .77, .74), (.7, .69, .67), (.70, .69, .67), (.6, .6, .59)])
            v0 = -3.2; ta, tb = (max(1.05, -1.3 - y[j]) for j in (a, b))   # jalan turun di bawah muka laut (-2.6): tembok parit ikut meninggi
            if max(ta, tb) > 1.06:
                for sd in (1, -1): quad('benda', [at(a, sd * (w[a] + .42), 1.05), at(b, sd * (w[b] + .42), 1.05), at(b, sd * (w[b] + .47), tb), at(a, sd * (w[a] + .47), ta)], (.60, .59, .57), 0, k, ke=at(a, 0, 2.6)); quad('benda', [at(a, sd * (w[a] + .42), ta), at(b, sd * (w[b] + .42), tb), at(b, sd * (w[b] + .9), tb), at(a, sd * (w[a] + .9), ta)], (.68, .67, .64), 0, k, n=UP)
            for sd in (1, -1):
                v = [at(a, sd * (w[a] + .42 + .48 * (ta > 1.06)), ta), at(b, sd * (w[b] + .42 + .48 * (tb > 1.06)), tb), at(b, sd * (w[b] + .42), v0), at(a, sd * (w[a] + .42), v0)]; quad('benda', v, (.56, .57, .58) if n != 'pelangi' else (.80, .82, .84), 0, k, ke=at(a, sd * 60, 0))
                for h, r in ((.37, .05), (.19, .03)): ea, eb = (.28 + .3 * (q_ > 1.06) for q_ in (ta, tb)); v = [at(a, sd * (w[a] + ea), ta + h - r), at(b, sd * (w[b] + eb), tb + h - r), at(b, sd * (w[b] + eb), tb + h + r), at(a, sd * (w[a] + ea), ta + h + r)]; quad('benda', v if sd < 0 else v[::-1], (.62, .64, .66), 0, k); quad('benda', v[::-1] if sd < 0 else v, (.5, .52, .54), 0, k)
            if lay: v = [at(a, -w[a] - .42, -3.2), at(b, -w[b] - .42, -3.2), at(b, w[b] + .42, -3.2), at(a, w[a] + .42, -3.2)]; quad('benda', v, (.4, .4, .41), 0, k, n=(0, -1, 0))
            if i % 2 == 0:
                for sd in (1, -1): balok(at(i, sd * (w[i] + .28 + .3 * (ta > 1.06)), ta + .15), T3[i], UP, S3[i], .05, .24, .04, (.6, .62, .64), 0, k)
        # terowongan: lampu, kipas, pintu darurat, rambu dinding
        if atap and i % 3 == 0:
            for sd in (1, -1): c = at(i, sd * min(4.6, w[i] - 3), 5.62); balok(c, T3[i], UP, S3[i], 1.5, .07, .16, warna, 1., k); LAMPU.append((*c, *(np.array(warna) * kuat), 13))
        if atap and i % 22 == 11:
            for sd in (1, -1):
                c = at(i, sd * 1.55, 5.35)
                for j in range(8): a0, a1 = j / 8 * 2 * math.pi, (j + 1) / 8 * 2 * math.pi; f = lambda an, e: c + (S3[i] * math.cos(an) + UP * math.sin(an)) * .62 + T3[i] * e; quad('benda', [f(a0, -1.5), f(a1, -1.5), f(a1, 1.5), f(a0, 1.5)], (.55, .57, .58), 0, k, n=S3[i] * math.cos((a0 + a1) / 2) + UP * math.sin((a0 + a1) / 2)); quad('benda', [c + T3[i] * -1.45, f(a1, -1.5), f(a0, -1.5), c + T3[i] * -1.45], GELAP, 0, k, n=-T3[i]); quad('benda', [c + T3[i] * 1.45, f(a0, 1.5), f(a1, 1.5), c + T3[i] * 1.45], GELAP, 0, k, n=T3[i])
        if atap and i % 26 == 13 and w[i] < 9.2:
            sd = 1; c = at(i, sd * (w[i] + .40), 1.35); balok(c, T3[i], UP, S3[i], .75, 1.05, .05, (.12, .42, .26), 0, k); balok(at(i, sd * (w[i] + .34), 2.95), T3[i], UP, S3[i], .8, .22, .06, HIJAU, 1., k); LAMPU.append((*at(i, sd * (w[i] - .4), 2.8), .05, .9, .4, 4))
        if atap and i % 4 == 2:
            for sd in (1, -1): balok(at(i, sd * (w[i] + .02), .5), T3[i], UP, S3[i], .09, .05, .03, (1., .6, .15) if sd > 0 else (1., 1., 1.), .7, k)
        # tiang lampu jalan terbuka
        if not atap and i % 8 == 4 and 18 < s[i] < L - 18:
            sd = 1 if (i // 8) % 2 else -1; b0 = at(i, sd * (w[i] + .30), 1.0); balok(b0 + UP * 3.6, T3[i], UP, S3[i], .07, 3.7, .07, (.5, .52, .54), 0, k); e = b0 + UP * 7.35 - S3[i] * sd * 1.3; balok(e, T3[i], UP, S3[i], .05, .05, 1.35, (.5, .52, .54), 0, k); c = b0 + UP * 7.25 - S3[i] * sd * 2.4; wl = (1., .78, .52) if n != 'pelangi' else (.95, .96, 1.); balok(c, T3[i], UP, S3[i], .16, .05, .42, wl, 1., k); LAMPU.append((*c, *(np.array(wl) * 5.2), 17))
        # pilar
        if lay and i % 10 == 5 and y[i] > 3.6 and not di(s[i], 'jembatan'):
            h = y[i] - 3.2; dasar = -3.4; ym = (h - .9 + dasar) / 2; balok(np.array([O[i][0], h - .45, O[i][2]]), T3[i], UP, S3[i], 1.1, .5, w[i] - 1.4, BETON, 0, k)
            for sd in (1, -1): balok(np.array([O[i][0], ym, O[i][2]]) + S3[i] * sd * 4.6, T3[i], UP, S3[i], .95, (h - .9 - dasar) / 2, .95, BETON, 0, k)
    # gawang portal terowongan
    for a0, b0 in rg('atap'):
        for v, ar in ((a0, -1), (b0, 1)):
            i = int(np.argmin(abs(s - v))); W2 = w[i] + 7; k = grp(min(i, len(s) - 2)); c = O[i]; d = T3[i] * ar; f = lambda x, h, z=0.: at(i, x, h) + d * z; mk = lambda p: quad('benda', p, (.60, .585, .55), 0, k, n=d)
            mk([f(-W2, 6.4, .05), f(W2, 6.4, .05), f(W2, 10, .05), f(-W2, 10, .05)]); [mk([f(x0, -.5, .05), f(x1, -.5, .05), f(x1, 6.4, .05), f(x0, 6.4, .05)]) for x0, x1 in ((-W2, -w[i] - .45), (w[i] + .45, W2))]
            for sd in (1, -1):
                for (x0, h0), (x1, h1) in zip(LENGKUNG, LENGKUNG[1:] + [(-w[i], 6.4)]): quad('benda', [f(sd * (w[i] + x0 + .01), h0, .06), f(sd * (w[i] + x1 + .01), h1, .06), f(sd * (w[i] + x1 + .01), 6.41, .06), f(sd * (w[i] + x0 + .01), 6.41, .06)], (.60, .585, .55), 0, k, n=d)
            for sd in (1, -1): quad('benda', [f(sd * w[i], 0, .04), f(sd * (w[i] + .5), 0, .04), f(sd * (w[i] + .5), 1.06, .04), f(sd * (w[i] + .1), 1.06, .04)], (.60, .585, .55), 0, k, n=-d)   # ujung tembok parit, dilihat dari dalam
            balok(f(0, 10.1, .3), S3[i], UP, d, W2 + .3, .28, .5, (.75, .73, .69), 0, k)
            for j in range(int(w[i] * 2 / 1.2)): x = -w[i] + .6 + j * 1.2; quad('benda', [f(x - .6, 6.42, .09), f(x + .1, 6.42, .09), f(x + .6, 6.95, .09), f(x - .1, 6.95, .09)], (1., .72, .05) if j % 2 else (.06, .06, .06), 0, k, n=d)
            for x in (-w[i] * .6, w[i] * .6): balok(f(x, 9.2, .5), S3[i], UP, d, .5, .1, .25, (1., .9, .72), 1., k); LAMPU.append((*f(x, 8.8, 2.2), 2.6, 2.2, 1.7, 12))
    # jembatan gantung: dua menara, kabel, penggantung, lampu pelangi
    for a0, b0 in rg('jembatan'):
        LB = b0 - a0; ta, tb = a0 + LB * .23, b0 - LB * .23; HT = 40.; xk = lambda i: w[i] + 1.5
        for v in (ta, tb):
            i = int(np.argmin(abs(s - v))); k = grp(i); 
            for sd in (1, -1):
                bs = O[i] * [1, 0, 1] + S3[i] * sd * (xk(i) + .4); balok(bs + UP * (-4 + (y[i] + HT + 4) / 2), T3[i], UP, S3[i], 1.7, (y[i] + HT + 4) / 2, 1.15, PUTIH, 0, k)
                for h in (4., 18., 33.): LAMPU.append((*(bs + UP * (y[i] + h) + T3[i] * 4.5 - S3[i] * sd * 2), 5., 5.4, 6.2, 17)); LAMPU.append((*(bs + UP * (y[i] + h) - T3[i] * 4.5 - S3[i] * sd * 2), 5., 5.4, 6.2, 17))
                balok(bs + UP * (y[i] + HT + 1), T3[i], UP, S3[i], 1.9, .5, 1.35, (.8, .82, .85), 0, k); balok(bs + UP * (y[i] + HT + 2.), T3[i], UP, S3[i], .25, .5, .25, (1., .12, .08), 1., k)
            for h, th in ((9.2, 1.1), (24, .9), (HT - 1.2, 1.2)): balok(O[i] + UP * h, T3[i], UP, S3[i], 1.2, th, xk(i), PUTIH, 0, k)
            balok(O[i] - UP * 4.6, T3[i], UP, S3[i], 1.5, 1.2, xk(i), PUTIH, 0, k)
        yk = lambda v: 7. + (HT - 7.) * ((v - (ta + tb) / 2) / ((tb - ta) / 2)) ** 2 if ta <= v <= tb else HT + (1.4 - HT) * (((ta - v) / (ta - a0)) if v < ta else ((v - tb) / (b0 - tb))) ** .92
        ii = [i for i in range(len(s)) if a0 - 2 <= s[i] <= b0 + 2]
        for sd in (1, -1):
            for i, j in zip(ii, ii[1:]):
                k = grp(i); A, B = at(i, sd * xk(i), yk(s[i])), at(j, sd * xk(j), yk(s[j])); r = .20
                for o in (UP * r, S3[i] * r): quad('benda', [A - o, B - o, B + o, A + o], (.86, .88, .9), 0, k); quad('benda', [A + o, B + o, B - o, A - o], (.86, .88, .9), 0, k)
                h = (s[i] - a0) / LB; rb = np.clip(np.array([abs(h * 6 - 3) - 1, 2 - abs(h * 6 - 2), 2 - abs(h * 6 - 4)]), 0, 1) * .85 + .15; balok(A + UP * .34, T3[i], UP, S3[i], .16, .12, .12, tuple(rb), 1., k)
                if yk(s[i]) > 2: C = at(i, sd * xk(i), .6); o = T3[i] * .05; quad('benda', [C - o, C + o, A + o, A - o], (.7, .72, .75), 0, k, tipis=True)
                balok(at(i, sd * (w[i] + .95), -.35), T3[i], UP, S3[i], .35, .3, .75, (.66, .68, .7), 0, k) if i % 2 == 0 else None
    LB = LineString(q); buka = [LineString([q[i] for i in range(len(s)) if a <= s[i] <= b]) for a, b in ([(0, min([v for v, _ in rg('atap')] or [L]) + 26)] + ([(max(v for _, v in rg('atap')) - 26, L)] if rg('atap') else []))]
    for z in D['zona']: o = D['zona'][z]['geser']; KOR[z] += [[[round(x - o[0], 1), round(zz - o[1], 1)] for x, zz in b.buffer(HW + 10, cap_style='flat').exterior.coords] for b in buka]
    META.append(dict(id=n, dari=D['tol'][n]['dari'], ke=D['tol'][n]['ke'], L=round(L, 2), atap=[[round(a, 1), round(b, 1)] for a, b in rg('atap')], jembatan=[[round(a, 1), round(b, 1)] for a, b in rg('jembatan')], t=[[round(float(v), 3) for v in r] for r in np.c_[q[:, 0], y, q[:, 1], w]]))
# ---------- rambu hijau di gawang ----------
RAMBU = json.load(open(AK + '/rambu.json')) if os.path.exists(AK + '/rambu.json') else {}
def gawang(n, v, arah, kiri, kanan):                     # arah +1: dibaca kendaraan yang melaju searah s
    g = G[n]; gi = list(G).index(n); s, q, y, t, w = (g[k] for k in ('s', 'q', 'y', 't', 'w')); i = int(np.argmin(abs(s - g['neg'](v)))); k = (gi, int(s[i] // 48)); T3 = np.array([t[i, 0], 0, t[i, 1]]); S3 = np.array([t[i, 1], 0, -t[i, 0]]); O = np.array([q[i, 0], y[i], q[i, 1]])
    for sd in (1, -1): balok(O + S3 * sd * (w[i] + .3) + UP * 4.1, T3, UP, S3, .13, 4.1, .13, BAJA, 0, k)
    for h in (6.9, 7.7): balok(O + UP * h, T3, UP, S3, .09, .09, w[i] + .3, BAJA, 0, k)
    for nm, sd in ((kiri, 1), (kanan, -1)):
        if nm not in RAMBU: continue
        x, yy, ww, hh = RAMBU[nm]; r = ww / hh; c = O + S3 * arah * sd * 4.2 * (1 if kanan else 0) + UP * 7.35 - T3 * arah * .16; hw, hh2 = 1.25 * r, 1.25; kn = -S3 * arah                           # kanan pembaca
        u0, u1, v0, v1 = x / 1024, (x + ww) / 1024, yy / 1024, (yy + hh) / 1024; quad('rambu', [c - kn * hw - UP * hh2, c + kn * hw - UP * hh2, c + kn * hw + UP * hh2, c - kn * hw + UP * hh2], (1, 1, 1), 0, k, np.array([[u0, v1], [u1, v1], [u1, v0], [u0, v0]]), n=-T3 * arah); balok(c + T3 * arah * .1, T3, UP, S3, .05, hh2 + .06, hw + .06, (.5, .52, .54), 0, k)
        LAMPU.append((*(c - T3 * arah * 2 - UP * 1), 2.2, 2.3, 2.2, 6))
for a in [('roppongi', 26, 1, 'ginza', None), ('roppongi', -26, -1, 'shibuya', None), ('pelangi', 150, 1, 'odaiba', 'wangan'), ('pelangi', -150, -1, 'ginza', 'shibuya'), ('wangan', 110, 1, 'shibuya', None), ('wangan', 470, 1, 'shibuya', 'terowongan'), ('wangan', -26, -1, 'odaiba', None), ('wangan', 560, -1, 'odaiba', 'arena'), ('wangan', 260, -1, 'odaiba', None), ('arena', 40, 1, 'arena', None), ('arena', 72, -1, 'odaiba', None)]: gawang(*a)
# ---------- panggang lampu per titik ----------
from scipy.spatial import cKDTree
# langit terbuka per titik: 1 di luar, meredup 25 m setelah mulut terowongan
AS = np.vstack([np.c_[g['q'], g['s'], np.full(len(g['s']), i)] for i, g in enumerate(G.values())]); KS = cKDTree(AS[:, :2]); AT = {i: [(g['neg'](a), g['neg'](b)) for a, b in g['J']['atap']] for i, g in enumerate(G.values())}
def langit(p):
    _, i = KS.query(p[:, [0, 2]]); s, c = AS[i, 2], AS[i, 3].astype(int); o = np.ones(len(p))
    for ci, L in AT.items():
        for a, b in L: k = c == ci; o[k] = np.minimum(o[k], 1 - np.clip(np.minimum(s[k] - a - 1.5, b - 1.5 - s[k]) / 25, 0, 1))
    return o
LA = np.array(LAMPU); KD = cKDTree(LA[:, :3]); tot = {}; bufs, meta, raw, off = {}, {}, [], 0
def put(n, a):
    global off; b = a.tobytes(); b += b'\0' * (-len(b) % 4); meta[n] = [off, len(a.reshape(-1)), str(a.dtype)]; raw.append(b); off += len(b)
hdr = dict(tol=META, m={})
for m in P_:
    if not P_[m]: continue
    g = np.array([a * 1000 + b for a, b in GR[m]]); od = np.argsort(g, kind='stable'); g = g[od]; p, n, c, e, uv, wt = (np.array(v)[od].reshape(len(od) * 4, -1) for v in (P_[m], N_[m], C_[m], E_[m], UV_[m], W_[m])); L_ = np.zeros((len(p), 3)); D_, I_ = KD.query(p, k=14, distance_upper_bound=34)
    for j in range(14):
        ok = np.isfinite(D_[:, j]) & (I_[:, j] < len(LA)); l = LA[I_[ok, j]]; v = l[:, :3] - p[ok]; d = np.linalg.norm(v, axis=1) + .05; nd = (v * n[ok]).sum(1) / d if m != 'jalan' else v[:, 1] / d; nd = np.clip(nd * .75 + .25, 0, 1) if m != 'jalan' else np.clip(nd, 0, 1); L_[ok] += l[:, 3:6] * (nd * np.exp(-(d / l[:, 6:7].T[0]) ** 2 * 1.6) / (1 + (d / 6) ** 2))[:, None]
    lg = langit(p); L_ += (1 - lg)[:, None] * .10; L_ = np.clip(np.sqrt(L_ / 4), 0, 1)
    put(m + '_p', p.astype('<f4')); put(m + '_n', np.c_[np.round(n * 127), wt * 127].astype('i1')); put(m + '_c', np.c_[np.round(np.clip(c, 0, 1) * 255), np.round(e * 255)].astype('u1')); put(m + '_l', np.c_[np.round(L_ * 255), np.round(lg * 255)].astype('u1'))
    if m != 'benda': put(m + '_u', uv.astype('<f4'))
    ids, st, ct = np.unique(g, return_index=True, return_counts=True); hdr['m'][m] = dict(nq=len(g), grup=[[int(i), int(a), int(b)] for i, a, b in zip(ids, st, ct)]); tot[m] = len(g) * 2
# dataran gelap di bawah kota & muka laut (poligon, lubang di jalur tol yang turun)
gd = {z: v['geser'] for z, v in D['zona'].items()}; 
def ruas(atas, tepi):      # pita jalan di ruas yang tingginya < atas; tiap ruas terpisah (dulu disambung garis lurus: laut terpotong pita miring)
    L = []
    for g in G.values():
        for i in range(len(g['s']) - 1):
            if min(g['y'][i], g['y'][i + 1]) < atas: L.append(Polygon([(g['q'][j][0] + e * g['t'][j][1] * (g['w'][j] + tepi), g['q'][j][1] - e * g['t'][j][0] * (g['w'][j] + tepi)) for j, e in ((i, 1), (i + 1, 1), (i + 1, -1), (i, -1))]).buffer(.02, join_style='mitre'))
    return unary_union(L).simplify(.03)
tr = ruas(3.4, .55); bj = lambda p: [dict(l=[[round(x, 1), round(z, 1)] for x, z in q.exterior.coords[:-1]], h=[[[round(x, 1), round(z, 1)] for x, z in r.coords[:-1]] for r in q.interiors]) for q in (p.geoms if hasattr(p, 'geoms') else [p]) if q.area > 5]
kotak = lambda z, *b: box(b[0] + gd[z][0], b[1] + gd[z][1], b[2] + gd[z][0], b[3] + gd[z][1]); inti = unary_union([kotak('shibuya', -383, -409, 301, 346), kotak('ginza', -356, -249, 356, 247), kotak('odaiba', -431, -311, 431, 311)])
darat = unary_union([box(-760, -760, 622, 570), box(622, -640, 1655, 410), kotak('odaiba', -500, 300, 500, 760), kotak('odaiba', -500, -34, -418, 300), kotak('odaiba', 418, 20, 480, 300), kotak('arena', -122, -350, 438, 350).difference(kotak('arena', -121, -79, 121, 79))]).difference(inti).difference(tr); dalam = ruas(.45, .5)
# laut tidak boleh lewat di bawah aspal (aspal basah tembus pandang): potong dengan daratan Odaiba dan lantai arena
TUTUP = kotak('arena', -122, -350, 438, 350); fo = AK + '/../../model/odaiba.bin'
if os.path.exists(fo): bo = zlib.decompress(open(fo, 'rb').read()); ho = json.loads(bo[4:4 + int.from_bytes(bo[:4], 'little')]); x0, z0, x1, z1 = ho['batas']; ox, oz = gd['odaiba']; TUTUP = TUTUP.union(kotak('odaiba', x0, z0, x1, z1).difference(unary_union([Polygon([(x + ox, z + oz) for x, z in P]).buffer(1.2) for P in ho['laut']])))
# tembok pantai di tepi peta Odaiba (di dalam peta sudah ada dari bangun.py)
if os.path.exists(fo):
    tp = kotak('odaiba', x0 + .1, z0 + .1, x1 - .1, z1 - .1).exterior.difference(unary_union([Polygon([(x + ox, z + oz) for x, z in P]) for P in ho['laut']])).difference(tr); hdr['tepi'] = [[[round(x, 1), round(z, 1)] for x, z in l.coords] for l in (tp.geoms if hasattr(tp, 'geoms') else [tp])]
hdr['darat'] = bj(darat); hdr['laut'] = bj(box(-900, 380, 3000, 2100).union(box(1600, -900, 3000, 2100)).difference(unary_union([box(-900, 380, 622, 560), box(-900, 380, 1650, 400)])).difference(dalam).difference(TUTUP))
hdr['buf'] = meta; j = json.dumps(hdr, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); z = zlib.compress(len(j).to_bytes(4, 'little') + j + b''.join(raw), 9); open(AK + '/../../model/tol.bin', 'wb').write(z); json.dump(KOR, open(AK + '/koridor.json', 'w'), separators=(',', ':')); print(tot, len(LA), 'lampu', len(z) // 1024, 'KB')

json.dump({**D, 'ada': [z for z in ('shibuya', 'ginza', 'odaiba') if os.path.exists(f'{AK}/../../model/{z}.bin')]}, open(AK + '/../../model/dunia.json', 'w'), separators=(',', ':'))
