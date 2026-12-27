"""Pembuat bentuk: balok bevel, sapuan, putaran, pelat. Semua keluar sebagai (v,f,n) sumbu y-atas."""
import numpy as np, bpy, bmesh
def _keluar(bm, tajam=.6):
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); v, f, n = [], [], []
    for fc in bm.faces:
        b = len(v)
        for l in fc.loops:
            m = fc.normal.copy() * 0
            for g in l.vert.link_faces:
                if g.normal.dot(fc.normal) > tajam: m += g.normal * g.calc_area()
            v.append(l.vert.co[:]); n.append((m.normalized() if m.length > 0 else fc.normal)[:])
        f.append((b, b + 1, b + 2))
    bm.free(); v, n, f = np.array(v), np.array(n), np.array(f); k = np.round(np.hstack([v, n * .05]), 4); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return v[i], inv.reshape(-1)[f], n[i]
def _bevel(bm, w, s=2, sudut=.5):
    if w > 0: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > sudut], offset=w, segments=s, affect='EDGES', profile=.5)
def balok(size, c=(0, 0, 0), rot=(0, 0, 0), b=.004, s=2, taper=None):
    from mathutils import Matrix, Euler
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        if taper and v.co.y > 0: v.co.x *= taper[0]; v.co.z *= taper[1]
        v.co = [v.co[i] * size[i] for i in range(3)]
    _bevel(bm, b, s); bm.transform(Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4()); return _keluar(bm)
def pelat(poly, tebal, sumbu=0, pos=0., b=.003, s=2):
    """Poligon 2D ditebalkan sepanjang sumbu. poly: (z,y) utk sumbu 0, (z,x) utk 1, (x,y) utk 2"""
    bm = bmesh.new(); o = {0: (2, 1), 1: (2, 0), 2: (0, 1)}[sumbu]; vs = []
    for p in poly: c = [0, 0, 0]; c[o[0]], c[o[1]], c[sumbu] = p[0], p[1], pos - tebal / 2; vs.append(bm.verts.new(c))
    fc = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[fc]); d = [0, 0, 0]; d[sumbu] = tebal; bmesh.ops.translate(bm, vec=d, verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); _bevel(bm, b, s, .9); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _keluar(bm)
def sapu(path, prof, up=(0, 1, 0), skala=None, tutup=True, loop=False, tajam=.6):
    """Sapu profil 2D (a: samping, b: atas) sepanjang path 3D."""
    P = np.array(path, float); m = len(P); T = np.gradient(P, axis=0) if not loop else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.broadcast_to(np.array(up, float), P.shape) if np.ndim(up) == 1 else np.array(up, float); S = np.cross(U, T); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(T, S); bm = bmesh.new(); R = []
    for i in range(m): sc = 1 if skala is None else skala[i]; sc = (sc, sc) if np.isscalar(sc) else sc; R.append([bm.verts.new(P[i] + S[i] * a * sc[0] + U[i] * b * sc[1]) for a, b in prof])
    k = len(prof)
    for i in range(m if loop else m - 1):
        for j in range(k): bm.faces.new([R[i][j], R[i][(j + 1) % k], R[(i + 1) % m][(j + 1) % k], R[(i + 1) % m][j]])
    if tutup and not loop: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _keluar(bm, tajam)
def putar(prof, seg=48, sumbu=0, tajam=.75, tutup=False):
    """Profil (posisi sumbu, jari-jari) diputar."""
    bm = bmesh.new(); R = []; o = [i for i in range(3) if i != sumbu]
    for t in np.arange(seg) / seg * 2 * np.pi:
        r = []
        for a, rr in prof: c = [0, 0, 0]; c[sumbu] = a; c[o[0]] = rr * np.cos(t); c[o[1]] = rr * np.sin(t); r.append(bm.verts.new(c))
        R.append(r)
    for i in range(seg):
        for j in range(len(prof) if tutup else len(prof) - 1): bm.faces.new([R[i][j], R[i][(j + 1) % len(prof)], R[(i + 1) % seg][(j + 1) % len(prof)], R[(i + 1) % seg][j]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); v, f, n = _keluar(bm, tajam); return v, f, n
def bola(r, c, e=(1, 1, 1), p=2.4, seg=20):
    """Superelipsoid"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in bm.verts:
        q = np.array(v.co); q = q / (np.sum(np.abs(q) ** p) ** (1 / p)); v.co = q * r * np.array(e) + np.array(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _keluar(bm, .2)
def rakit(*L): # gabung; uv ikut kalau semua punya
    v, f, n, t, b = [], [], [], [], 0
    for a in L: v.append(a[0]); f.append(np.asarray(a[1]) + b); n.append(a[2]); b += len(a[0]); t.append(a[3] if len(a) > 3 else None)
    o = (np.vstack(v), np.vstack(f), np.vstack(n)); return o if any(x is None for x in t) else o + (np.vstack(t),)
def cermin(m): return m[0] * [-1, 1, 1], np.asarray(m[1])[:, ::-1], m[2] * [-1, 1, 1]
def dua(m): return rakit(m, cermin(m))
def pindah(m, t=(0, 0, 0), rx=0., ry=0., rz=0.): # uv dipertahankan
    from mathutils import Euler
    R = np.array(Euler((rx, ry, rz)).to_matrix()); return (m[0] @ R.T + np.array(t), m[1], m[2] @ R.T) + tuple(m[3:])
def lengkung(p, n=16): # Catmull-Rom terbuka
    p = np.array(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []; m = len(p) - 1
    for t in np.linspace(0, m, n):
        i = min(int(t), m - 1); u = t - i; a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
def kotak(a, b, r=.3): # profil kotak membulat
    c = min(a, b) * r; return [(a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c)]
def bulat(r, n=10): return [(r * np.cos(t), r * np.sin(t)) for t in np.arange(n) / n * 2 * np.pi]
