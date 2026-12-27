"""Memotong permukaan mulus menjadi panel tajam (kaca, lampu, ventilasi) dengan jarak bertanda 2D."""
import numpy as np, bodi
def halus(p, n=3, tutup=True):
    p = np.array(p, float)
    for _ in range(n):
        q = np.roll(p, -1, 0) if tutup else p[1:]; a = p if tutup else p[:-1]
        r = np.stack([a * .75 + q * .25, a * .25 + q * .75], 1).reshape(-1, 2); p = r if tutup else np.vstack([p[:1], r, p[-1:]])
    return p
def sdf(P, poly):
    a = np.array(poly, float); b = np.roll(a, -1, 0); d = np.full(len(P), 1e9); s = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(a, b):
        ex, ey = bx - ax, by - ay; wx, wy = P[:, 0] - ax, P[:, 1] - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(wx - t * ex, wy - t * ey)); c = (ay > P[:, 1]) != (by > P[:, 1])
        with np.errstate(all='ignore'): s ^= c & (P[:, 0] < (bx - ax) * (P[:, 1] - ay) / (by - ay + 1e-15) + ax)
    return np.where(s, -d, d)
def lingkar(P, c, r): return np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]) - r
def elips(P, c, rx, ry): return (np.hypot((P[:, 0] - c[0]) / rx, (P[:, 1] - c[1]) / ry) - 1) * min(rx, ry)
SISI, ATAS, DEPAN = [2, 1], [2, 0], [0, 1]          # proyeksi (z,y) (z,x) (x,y)

class Kulit:
    def __init__(k, v, f, n): k.v, k.f, k.n = v, f, n; k.l = np.array(['cat'] * len(f), dtype='U14')
    def potong(k, label, fn, syarat=None, dari=('cat',)):
        """fn(v)->jarak (negatif = dalam). Wajah di dalam diberi label baru."""
        s = fn(k.v); s = np.where(np.abs(s) < 2e-4, -2e-4, s); ok = np.isin(k.l, dari)
        if syarat is not None: ok &= syarat(k.v[k.f].mean(1), k.n[k.f].mean(1))
        S = s[k.f] < 0; c = S.sum(1); mix = ok & (c > 0) & (c < 3); F = k.f[mix]; L = k.l[mix]
        if len(F):
            e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u = np.unique(e[(s[e[:, 0]] < 0) != (s[e[:, 1]] < 0)], axis=0)
            t = (s[u[:, 0]] / (s[u[:, 0]] - s[u[:, 1]]))[:, None]; p = k.v[u[:, 0]] * (1 - t) + k.v[u[:, 1]] * t
            for _ in range(2): n, d = bodi.normal(p); p = p - n * np.clip(d, -.01, .01)[:, None]
            base = len(k.v); idx = {(a, b): base + i for i, (a, b) in enumerate(u.tolist())}; k.v = np.vstack([k.v, p]); k.n = np.vstack([k.n, bodi.normal(p)[0]])
            nf, nl = [], []
            for tri, lab in zip(F.tolist(), L):
                g = [s[i] < 0 for i in tri]; one = g.index(True) if sum(g) == 1 else g.index(False); a, b, d = tri[one], tri[(one + 1) % 3], tri[(one + 2) % 3]
                ab, ad = idx[tuple(sorted((a, b)))], idx[tuple(sorted((a, d)))]; inn = sum(g) == 1
                nf += [[a, ab, ad], [ab, b, d], [ab, d, ad]]; nl += [label if inn else lab] + [lab if inn else label] * 2
            full = ok & (c == 3); k.l[full] = label; keep = ~mix; k.f = np.vstack([k.f[keep], np.array(nf)]); k.l = np.concatenate([k.l[keep], np.array(nl, dtype='U14')])
        else: k.l[ok & (c == 3)] = label
    def rapat(k, pilih, kali=1):
        """rapatkan jaring di daerah pilih(titik pusat, normal) supaya celah yang lebih tipis dari sel tetap terpotong rapi"""
        for _ in range(kali):
            m = pilih(k.v[k.f].mean(1), k.n[k.f].mean(1)); E = lambda F: np.sort(np.stack([F, np.roll(F, -1, 1)], 2), 2); u = np.unique(E(k.f[m]).reshape(-1, 2), axis=0); N = len(k.v) + 1
            p = (k.v[u[:, 0]] + k.v[u[:, 1]]) / 2; tengah = np.abs(k.v[u]).max(1)[:, 0] < 1.5e-3
            for _ in range(2): n, d = bodi.normal(p); p = p - n * np.clip(d, -.01, .01)[:, None]
            p[tengah, 0] = 0; key = u[:, 0] * N + u[:, 1]; e = E(k.f); q = e[..., 0] * N + e[..., 1]; j = np.clip(np.searchsorted(key, q), 0, len(key) - 1); ada = key[j] == q; b = len(k.v) + j; k.v = np.vstack([k.v, p]); k.n = np.vstack([k.n, bodi.normal(p)[0]]); c = ada.sum(1); nf, nl = [k.f[c == 0]], [k.l[c == 0]]
            for n_ in (1, 2, 3):
                i = np.where(c == n_)[0]; g = np.argmax(ada[i] if n_ < 2 else ~ada[i], 1) if n_ < 3 else np.zeros(len(i), int); P = lambda s: k.f[i, (g + s) % 3]; M = lambda s: b[i, (g + s) % 3]
                T = [(P(0), M(0), P(2)), (M(0), P(1), P(2))] if n_ == 1 else [(M(1), P(2), M(2)), (P(0), P(1), M(1)), (P(0), M(1), M(2))] if n_ == 2 else [(P(0), M(0), M(2)), (M(0), P(1), M(1)), (M(2), M(1), P(2)), (M(0), M(1), M(2))]
                for t in T: nf.append(np.stack(t, 1)); nl.append(k.l[i])
            k.f, k.l = np.vstack(nf), np.concatenate(nl)
    def ambil(k, label, geser=0., dinding=False, arah=None):
        """Sub-mesh; geser<0 = masuk ke dalam, dengan dinding di sekelilingnya."""
        f = k.f[np.isin(k.l, label if isinstance(label, (list, tuple)) else [label])]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); v, n = k.v[u], k.n[u]
        d = n if arah is None else np.broadcast_to(np.array(arah, float), n.shape); w = v + d * geser
        if not dinding: return w, f, n
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = np.sort(e, 1); _, i, c = np.unique(key, axis=0, return_index=True, return_counts=True); b = e[i[c == 1]]
        b = b[~((np.abs(v[b[:, 0], 0]) < 1e-3) & (np.abs(v[b[:, 1], 0]) < 1e-3))]
        A, B, C, D = v[b[:, 0]], v[b[:, 1]], w[b[:, 1]], w[b[:, 0]]; m = len(b); W = np.vstack([A, B, C, D]); q = np.arange(m); wf = np.vstack([np.stack([q, q + m, q + 2 * m], 1), np.stack([q, q + 2 * m, q + 3 * m], 1)])
        wn = np.cross(B - A, C - A); wn /= np.linalg.norm(wn, axis=1, keepdims=True) + 1e-9; return np.vstack([w, W]), np.vstack([f, wf + len(w)]), np.vstack([n, np.tile(wn, (4, 1))])
def ke_permukaan(p2, sumbu, dari, ke, n=60):
    """Proyeksikan titik 2D ke permukaan: jalan dari luar ke dalam sepanjang sumbu."""
    P = np.zeros((len(p2), 3)); o = {0: [2, 1], 1: [2, 0], 2: [0, 1]}[sumbu]; P[:, o] = p2; lo = np.full(len(p2), float(dari)); hi = lo.copy(); done = np.zeros(len(p2), bool)
    for t in np.linspace(dari, ke, n):
        Q = P.copy(); Q[:, sumbu] = t; F = bodi.field(np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]); hit = (F < 0) & ~done; hi[hit] = t; done |= hit; lo[~done] = t
    for _ in range(18):
        m = (lo + hi) / 2; Q = P.copy(); Q[:, sumbu] = m; F = bodi.field(np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]); hi = np.where(F < 0, m, hi); lo = np.where(F < 0, lo, m)
    P[:, sumbu] = hi; ke_permukaan.kena = done; return P, bodi.normal(P)[0]
def pita(p2, sumbu, dari, ke, lebar=.004, naik=.0020, tutup=False, jarak=.03):
    p2 = np.array(p2, float)
    if tutup: p2 = np.vstack([p2, p2[:1]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p2, axis=0).T))]; m = max(6, int(d[-1] / jarak)); g = np.linspace(0, d[-1], m); p2 = np.stack([np.interp(g, d, p2[:, i]) for i in (0, 1)], 1)
    P, N = ke_permukaan(p2, sumbu, dari, ke); P, N = P[ke_permukaan.kena], N[ke_permukaan.kena]; m = len(P); T = np.gradient(P, axis=0); S = np.cross(N, T); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9
    v = np.vstack([P + S * lebar / 2 + N * naik, P - S * lebar / 2 + N * naik]); q = np.arange(m - 1); f = np.vstack([np.stack([q, q + 1, q + m], 1), np.stack([q + 1, q + m + 1, q + m], 1)]); a = v[f[0]]
    if np.dot(np.cross(a[1] - a[0], a[2] - a[0]), N[0]) < 0: f = f[:, ::-1]
    return v, f, np.vstack([N, N])

def tempel(r, sumbu, dari, ke, uv, nx=24, ny=4, naik=.0014, balik=False):
    """Stiker: kisi persegi mengikuti permukaan. r=(a0,a1,b0,b1) di proyeksi, uv=(u0,u1,v0,v1)"""
    a, b = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing='ij'); a, b = a.ravel(), b.ravel(); P, N = ke_permukaan(np.stack([r[0] + (r[1] - r[0]) * a, r[2] + (r[3] - r[2]) * b], 1), sumbu, dari, ke); u = 1 - a if balik else a
    UV = np.stack([uv[0] + (uv[1] - uv[0]) * u, uv[2] + (uv[3] - uv[2]) * b], 1); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); q = (i * ny + j).ravel(); f = np.vstack([np.stack([q, q + ny, q + ny + 1], 1), np.stack([q, q + ny + 1, q + 1], 1)]); t = P[f[0]]
    if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), N[0]) < 0: f = f[:, ::-1]
    return P + N * naik, f, N, UV
