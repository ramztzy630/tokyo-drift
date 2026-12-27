"""Graf lajur lalu lintas dari bentuk jalan: garis tengah (Voronoi) -> lajur kiri Jepang -> lengkung di persimpangan.
bangun(jalan, pintu, zebra, tiang, bebas) -> dict sesuai kontrak: t (cm), l [[mulai, jumlah, v, [lajur berikut], simpang, fase]], keluar, masuk"""
import math, numpy as np, shapely, shapely.ops; from shapely.geometry import LineString, Point, Polygon; from scipy.spatial import Voronoi; from collections import defaultdict
LB = 3.25                                             # jarak antar lajur
def halus(P, k):                                      # ratakan garis, ujung tetap
    P = np.array(P, float)
    for _ in range(k): Q = P.copy(); Q[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; P = Q
    return P
def rapat(P, d=2.):
    l = LineString(P); n = max(1, round(l.length / d)); return np.array([l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)])
def kerangka(jalan):
    """Garis tengah: simpul {id: (x, z, jarak ke tepi)}, ruas [(a, b, titik)]"""
    B = []
    for r in (jalan.exterior, *jalan.interiors): B += [r.interpolate(d).coords[0] for d in np.arange(0, r.length, 1.4)]
    B = np.array(B); V = Voronoi(B); tepi = jalan.boundary; dl = shapely.contains_xy(jalan, V.vertices[:, 0], V.vertices[:, 1]); jr = shapely.distance(shapely.points(V.vertices), tepi); ok = dl & (jr > 3.2); G = defaultdict(set)
    for a, b in V.ridge_vertices:
        if a >= 0 and b >= 0 and ok[a] and ok[b] and a != b: G[a].add(b); G[b].add(a)
    T = V.vertices; kom, lihat = [], set()
    for s in list(G):
        if s in lihat: continue
        st, k = [s], []; lihat.add(s)
        while st: a = st.pop(); k.append(a); [(lihat.add(b), st.append(b)) for b in G[a] if b not in lihat]
        kom.append(k)
    kom = set(max(kom, key=len)); G = {a: set(b) for a, b in G.items() if a in kom}; R = []; simpul = [a for a in G if len(G[a]) != 2]
    done = set()
    for a in simpul:
        for b in G[a]:
            if (a, b) in done: continue
            p = [a, b]
            while len(G[p[-1]]) == 2: n = next(iter(G[p[-1]] - {p[-2]})); p.append(n)
            done.add((a, b)); done.add((p[-1], p[-2])); R.append([p[0], p[-1], T[p]])
    pj = lambda r: LineString(r[2]).length
    while True:                                       # pangkas duri menuju sudut
        der = defaultdict(int); [(der.__setitem__(r[0], der[r[0]] + 1), der.__setitem__(r[1], der[r[1]] + 1)) for r in R]; buang = [r for r in R if (der[r[0]] == 1) != (der[r[1]] == 1) and pj(r) < 1.35 * jr[r[1] if der[r[0]] == 1 else r[0]] + 1.5]
        if not buang: break
        x = min(buang, key=pj); R = [r for r in R if r is not x]; s = x[1] if der[x[0]] == 1 else x[0]; g = [r for r in R if s in r[:2]]
        if len(g) == 2 and g[0] is not g[1]: a, b = g; A = a[2] if a[1] == s else a[2][::-1]; C = b[2] if b[0] == s else b[2][::-1]; R = [r for r in R if r is not a and r is not b] + [[a[0] if a[1] == s else a[1], b[1] if b[0] == s else b[0], np.vstack([A, C[1:]])]]
    return T, jr, R
def bangun(jalan, pintu, zebra=(), tiang=(), bebas=None, log=print):
    jalan = max(jalan.geoms, key=lambda p: p.area) if hasattr(jalan, 'geoms') else jalan; tepi = jalan.boundary; T, jr, R = kerangka(jalan); W = lambda p: tepi.distance(Point(*p)); ZB = [np.array(z[:2], float) for z in zebra]; TG = [Point(t[0], t[1]) for t in tiang]
    # gabungkan simpul yang berdekatan jadi satu persimpangan
    ind = {}; cari = lambda a: a if ind.setdefault(a, a) == a else cari(ind[a]); der = defaultdict(int)
    for a, b, p in R: der[a] += 1; der[b] += 1
    for a, b, p in R:
        if der[a] > 1 and der[b] > 1 and a != b and LineString(p).length < 1.05 * max(jr[a], jr[b]) + 4: ind[cari(a)] = cari(b)
    grup = defaultdict(list)
    for a, b, p in R:
        for s in (a, b): grup[cari(s)].append(T[s])
    pusat = {k: np.mean(v, 0) for k, v in grup.items()}; E = [(cari(a), cari(b), p) for a, b, p in R if not (cari(a) == cari(b) and LineString(p).length < 60)]; der = defaultdict(int)
    for a, b, p in E: der[a] += 1; der[b] += 1
    # pintu: ujung buntu terdekat disambung lurus ke mulut
    pin = {}
    for n, P in pintu.items():
        o = np.array([P['x'], P['z']]); c = [(np.hypot(*(p[0 if der[a] == 1 else -1] - o)), i, der[a] == 1) for i, (a, b, p) in enumerate(E) for _ in (0,) if der[a] == 1 or der[b] == 1]; c += [(np.hypot(*(p[-1] - o)), i, False) for i, (a, b, p) in enumerate(E) if der[b] == 1]; d, i, awal = min(c)
        if d > 45: log('  pintu', n, 'jauh dari jalan', round(d)); continue
        a, b, p = E[i]; q = p[::-1] if awal else p; u = np.array([math.sin(P['yaw']), math.cos(P['yaw'])]); s = np.dot(q - o, u); mundur = 34; keep = q[s < -mundur] if (s < -mundur).any() else q[:1]; q = np.vstack([keep, [o - u * m for m in (18, 12, 6, 0)]]); E[i] = (b, a, q) if awal else (a, b, q); pin[i] = n
    L = []; masukS, keluarS = defaultdict(list), defaultdict(list); KELUAR, MASUK = {}, {}   # L: dict(p, v, next, simpang, fase)
    for i, (a, b, p) in enumerate(E):
        ls = LineString(p); q = halus(rapat(p, 2.), 14); 
        if i in pin: q[-7:] = rapat(p, 2.)[-7:]
        ls = LineString(q); pj = ls.length; wd = [W(ls.interpolate(d).coords[0]) for d in np.arange(0, pj + .01, 3.)]; w = float(np.percentile(wd, 25)); ada = any(ls.distance(t) < 2.5 for t in TG); dasar = 3.7 if ada else 1.85; n = 2 if w > dasar + LB + 2.5 else 1; dasar = min(dasar, max(1.55, w - 2.6)) if n == 1 else dasar
        def pangkas(s, ujung):
            if der[s] == 1: return 0. if i in pin and ujung == 1 else min(1.5 * w, pj * .3)      # ujung buntu: jauhi sudut penghalang
            lain = [W(pp[min(len(pp) - 1, 12)]) for aa, bb, pp in E if s in (aa, bb) and pp is not p]; c = pusat[s]; base = 0; minim = max([min(16, x) for x in lain], default=5) + 5
            for d in np.arange(0, min(pj * .45, 40), 1.):
                x = np.array(ls.interpolate(d if ujung == 0 else pj - d).coords[0]); 
                if any(np.hypot(*(x - z)) < 1.6 for z in ZB) and d < 34: base = d + 4.6
            return min(max(base, minim - np.hypot(*(np.array(ls.interpolate(0 if ujung == 0 else pj).coords[0]) - c))), pj * .42)
        t0, t1 = pangkas(a, 0), pangkas(b, 1); g = shapely.ops.substring(ls, t0, pj - t1)
        if g.length < 4: continue
        P0 = rapat(g.coords, 3.)
        if len(P0) < 2: continue
        for arah in (1, -1):
            Q = P0 if arah > 0 else P0[::-1]; s0, s1 = (a, b) if arah > 0 else (b, a); ini, itu = der[s0] == 1 and not (i in pin and s0 == b), der[s1] == 1 and not (i in pin and s1 == b)
            if itu: continue                          # jangan masuk jalan buntu
            for k in range(n):
                D = np.gradient(Q, axis=0); D /= np.hypot(*D.T)[:, None]; dp = np.hypot(*(Q - q[-1]).T); ds = np.full(len(Q), dasar) if i not in pin else 1.85 + (dasar - 1.85) * np.clip((dp - 4) / 34, 0, 1)      # di pintu selalu 1,85 & 5,10 m dari sumbu
                O = halus(Q + np.stack([D[:, 1], -D[:, 0]], 1) * (ds + LB * k)[:, None], 2); NL = np.stack([D[:, 1], -D[:, 0]], 1)
                for _ in range(4):                    # menjauh dari tiang
                    g_ = np.zeros(len(O))
                    for t in TG:
                        r_ = O - np.array([t.x, t.y]); m_ = np.hypot(*r_.T); sg = np.where((r_ * NL).sum(1) >= 0, 1, -1); g_ += np.where(m_ < 3., (3. - m_) * sg, 0)
                    if not g_.any(): break
                    O = O + NL * halus(np.stack([g_, g_], 1), 1)[:, :1]
                O = halus(O, 1); id = len(L); L.append(dict(p=O, v=min(13.9, 8.3 + max(0, w - 6) * 1.1), next=[], simpang=-1, fase=0, k=k, n=n, w=w, e=i))
                (KELUAR if arah > 0 else MASUK).setdefault(pin[i], []).append(id) if i in pin else None
                if not (i in pin and s1 == b): keluarS[s1].append(id)       # lajur yang berakhir di simpul s1
                if not (i in pin and s0 == b): masukS[s0].append(id)
    # ---------- persimpangan ----------
    nomor = {}; SUDUT = lambda v: math.atan2(v[1], v[0]); dalam = shapely.prepared.prep(jalan.buffer(-.95)); hilang = 0
    for s in list(keluarS):
        I, U = keluarS[s], masukS[s]
        if not U: continue
        arahE = {}; ruas = {L[i]['e'] for i in I} | {L[j]['e'] for j in U}
        for i in I: arahE[L[i]['e']] = SUDUT(L[i]['p'][-1] - L[i]['p'][-2])
        for j in U: arahE.setdefault(L[j]['e'], SUDUT(L[j]['p'][0] - L[j]['p'][1]))
        utama = max(arahE, key=lambda e: max(L[i]['w'] for i in (*I, *U) if L[i]['e'] == e)); fase = {e: 0 if abs(math.sin(a - arahE[utama])) < .64 else 1 for e, a in arahE.items()}
        if len(ruas) > 2: nomor[s] = len(nomor)
        for i in I:
            A = L[i]; da = A['p'][-1] - A['p'][-2]; da /= np.hypot(*da); opsi = defaultdict(list)
            for j in U:
                if L[j]['e'] == A['e'] and len(ruas) > 1: continue
                db = L[j]['p'][1] - L[j]['p'][0]; db /= np.hypot(*db); opsi[L[j]['e']].append((j, db, math.atan2(da[0] * db[1] - da[1] * db[0], da @ db)))      # + = belok kanan
            tersedia = []
            for e, C in opsi.items():
                C.sort(key=lambda c: L[c[0]]['k']); sd = C[0][2]; m = len(C)
                if abs(sd) < .75: tersedia.append((abs(sd), [C[min(A['k'], m - 1)]]))
                elif sd < 0 and A['k'] == A['n'] - 1: tersedia.append((abs(sd), [C[-1]]))
                elif sd > 0 and A['k'] == 0: tersedia.append((abs(sd), [C[0]]))
            if not tersedia and opsi: e, C = min(opsi.items(), key=lambda q: abs(q[1][0][2])); tersedia = [(0, [min(C, key=lambda c: abs(L[c[0]]['k'] - A['k']))])]
            for _, C in tersedia:
                for j, db, sd in C:
                    p, q = A['p'][-1], L[j]['p'][0]; ch = np.hypot(*(q - p)); jadi = None
                    for h in (.40, .5, .3, .6, .22, .72):
                        u = np.linspace(0, 1, max(4, int(ch / 1.6) + 2))[:, None]; c1, c2 = p + da * ch * h, q - db * ch * h; X = (1 - u) ** 3 * p + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u ** 2 * c2 + u ** 3 * q
                        if dalam.covers(LineString(X)) and all(LineString(X).distance(t) > 2.8 for t in TG): jadi = X; break
                    if jadi is None: hilang += 1; continue
                    X = rapat(jadi, 1.6); d1 = np.diff(X, axis=0); a1 = np.unwrap(np.arctan2(d1[:, 1], d1[:, 0])); r = min(1e3, 1.6 / max(1e-3, np.abs(np.diff(a1)).max())) if len(a1) > 1 else 1e3; id = len(L); L.append(dict(p=X, v=min(A['v'], L[j]['v'], max(3.6, math.sqrt(2.4 * r))), next=[j], simpang=nomor.get(s, -1), fase=fase[A['e']], k=0, n=1, w=0, e=-1)); A['next'].append(id)
    # buang lajur yang buntu (tanpa lanjutan dan bukan pintu), berulang sampai bersih
    akhir = {i for v in KELUAR.values() for i in v}; hidup = set(range(len(L)))
    while True:
        m = {i for i in hidup if i not in akhir and not any(j in hidup for j in L[i]['next'])}
        if not m: break
        hidup -= m
    # yang tidak pernah dimasuki tetap boleh jadi tempat muncul, kecuali potongan persimpangan
    while True:
        dituju = {j for i in hidup for j in L[i]['next']}; m = {i for i in hidup if L[i]['e'] == -1 and i not in dituju}
        if not m: break
        hidup -= m
    baru = {i: k for k, i in enumerate(sorted(hidup))}; t, l = [], []
    for i in sorted(hidup): q = L[i]; P = np.round(q['p'] * 100).astype(int); l.append([len(t) // 2, len(P), round(float(q['v']), 1), [baru[j] for j in q['next'] if j in baru], q['simpang'], q['fase']]); t += P.reshape(-1).tolist()
    peta = lambda D: {n: [baru[i] for i in v if i in baru] for n, v in D.items()}; pj = sum(LineString(L[i]['p']).length for i in hidup); log('jalur', len(l), 'lajur', round(pj), 'm; simpang', len(nomor), '; lengkung gagal', hilang, '; pintu', {k: len(v) for k, v in peta(KELUAR).items()}, {k: len(v) for k, v in peta(MASUK).items()}); return dict(t=t, l=l, keluar=peta(KELUAR), masuk=peta(MASUK))
