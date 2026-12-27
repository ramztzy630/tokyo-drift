"""Mobil lalu lintas: model gratis berlisensi CC-BY (lihat model/LISENSI-NPC.md) dirapikan jadi model ringan tanpa merek.
python npc.py <folder glb asli> <keluaran npc.bin> [pratinjau.png] [jenis,...]
Tiap jenis = <nama> (dekat) dan <nama>_j (jauh). Sumbu: x kiri mobil, y atas, z depan. rgb titik = akar albedo * AO; alfa = kode bahan (KODE)."""
import bpy, bmesh, sys, json, math, zlib, numpy as np; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
from collections import defaultdict
SRC, OUT = sys.argv[1:3]; HANYA = sys.argv[4].split(',') if len(sys.argv) > 4 else None
KODE = dict(polos=0, roda=20, cat=50, kaca=90, krom=130, depan=170, rem=200, sein=225, tanda=250)
KARET, GELAP, ABU, PUTIH = (.018, .018, .02), (.028, .029, .032), (.42, .43, .44), (.80, .80, .79)
# berkas, panjang nyata (m), arah depan di sumbu Blender, lebar maks tanpa spion
JENIS = {
  'taksi': ('5c17c582', 4.62, '-x'), 'sedan': ('7fd6e157', 4.45, '-x'), 'hatch': ('055ff8a2', 3.95, '-x'), 'suv': ('2866efdf', 4.35, '-x'),
  'kei': ('6689ab2b', 3.55, '-y'), 'keitruk': ('0203f5e1', 3.40, '-x'), 'truk': ('3be03b6a', 5.90, '-x'), 'bus': ('dd99ebfc', 10.4, '+x', .81),
}
SASARAN = dict(taksi=5200, sedan=4800, hatch=5000, suv=5200, kei=3000, keitruk=3400, truk=4600, bus=4200)
def atur(t, ob, mt, c, p, dim):
    """-> (kode, warna) atau None (dibuang). c = warna tekstur di muka itu, p = titik tengah (game), dim = (lebar, tinggi, panjang)."""
    r, g, b = c; lum = .3 * r + .59 * g + .11 * b; jenuh = max(c) - min(c); merah = r > .16 and r > 2.2 * g and r > 2.2 * b; oranye = r > .3 and .25 * r < g < .75 * r and b < .35 * r; u = p[2] / dim[2]
    def lampu(): return ('rem', (.55, .02, .015)) if u < 0 else ('depan', (.80, .82, .84))
    def cat(k=1.): return 'cat', (k, k, k)
    if t == 'taksi':
        if 'BADGE' in mt or 'Material_26' in mt or 'INTERIOR' in mt or 'Suspension' in ob or 'Exhaust' in ob or 'Roof_window' in ob: return None
        if 'Numberplates' in mt: return 'polos', (.10, .30, .14)            # plat hijau taksi
        if mt == 'Bodycolor': return cat()
        if 'GLASS' in mt: return 'kaca', GELAP
        if 'Turnsignals' in ob: return 'sein', (.75, .28, .03)
        if 'headlights' in mt or 'Healights' in ob or 'Taillights' in ob: return lampu()
        if 'Bumper' in ob or 'bumper' in ob: return 'polos', (.05, .05, .055)
        return 'polos', GELAP
    if t in ('sedan', 'suv'):
        if '_body' in mt: return cat()
        if '_void' in mt: return 'polos', (.008, .008, .009)
        if 'stoplight' in ob: return 'rem', (.55, .02, .015)
        if 'headlight' in ob or 'light_dust' in ob:
            if '_headlights' in mt or '_glass' in mt: return ('sein', (.75, .28, .03)) if oranye else lampu()
            return 'krom', (.35, .36, .37)
        if '_glass' in mt: return ('kaca', GELAP) if abs(u) < .43 or p[1] / dim[1] > .66 else lampu()
        return 'polos', tuple(min(.5, max(.02, v * .8)) for v in c) if '_bottom' in mt else GELAP
    if t == 'hatch':
        if 'headlights' in ob: return lampu()
        if mt == 'GLASS': return 'kaca', GELAP
        if 'INTERIOR' in mt: return 'polos', (.012, .012, .013)
        if merah and u < -.3: return 'rem', (.55, .02, .015)
        if lum > .32 and jenuh < .14: return cat(min(1., lum * 1.35))
        return 'polos', tuple(max(.015, v) for v in c)
    if t == 'kei':
        if mt == 'glass': return 'kaca', GELAP
        if mt == 'headlamp': return lampu()
        if mt == 'taillight': return ('rem', (.55, .02, .015)) if not oranye else ('sein', (.75, .28, .03))
        if mt == 'interior': return 'polos', (.012, .012, .013)
        if mt in ('grille', 'frontgrille'): return ('krom', (.45, .46, .47)) if lum > .3 else ('polos', (.03, .03, .033))
        return cat() if lum > .22 else ('polos', tuple(max(.02, v) for v in c))
    if t == 'keitruk':
        if u > .30 and .52 < p[1] / dim[1] < .96 and lum < .5 and jenuh < .1 and abs(p[0]) < .43 * dim[0]: return 'kaca', GELAP
        if .02 < u < .36 and p[1] / dim[1] > .55 and lum < .45: return 'kaca', GELAP
        if merah: return ('rem', (.55, .02, .015)) if u < 0 else ('sein', (.75, .28, .03))
        if oranye: return 'sein', (.75, .28, .03)
        if u > .44 and .34 < p[1] / dim[1] < .50 and abs(p[0]) > .24 * dim[0]: return 'depan', (.80, .82, .84)
        return cat(min(1., lum * 1.3)) if lum > .35 else ('polos', tuple(max(.02, v) for v in c))
    if t == 'truk':
        if mt == 'BODY': return ('polos', PUTIH) if u < .17 else cat()
        if mt == 'METALL': return 'polos', (.32, .33, .34)
        if mt == 'GLASS': return 'kaca', GELAP
        if mt.startswith('LIGHT'): return ('sein', (.75, .28, .03)) if oranye else lampu()
        if mt == 'VOID': return 'polos', (.01, .01, .011)
        return 'polos', GELAP
    if t == 'bus':
        if 'GlassDark' in mt: return 'kaca', GELAP
        if mt == 'LightRed': return 'rem', (.55, .02, .015)
        if mt == 'LightOrange': return 'sein', (.75, .28, .03)
        if mt == 'LightYellow': return 'depan', (.80, .82, .84)
        if mt == 'LightYellowHalf': return 'tanda', (.9, .42, .06)
        if mt == 'LightYellowOff': return 'krom', (.4, .4, .4)
        if mt == 'Chrome': return 'krom', (.36, .37, .38)
        if mt == 'PlasticBlack' or 'Grey' in mt: return 'polos', GELAP
        if 'White' in mt: return 'polos', (.74, .73, .66)
        return ('cat', (1, 1, 1)) if p[1] / dim[1] > .80 or p[1] / dim[1] < .40 else ('polos', GELAP)
def piksel(mt):                                      # (gambar float linear, W, H) atau warna rata
    b = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); col = tuple(b.inputs['Base Color'].default_value)[:3] if b else (.5,) * 3; q = [b.inputs['Base Color']] if b else []; seen = 0
    while q and seen < 12:
        seen += 1; i = q.pop()
        for l in i.links:
            if l.from_node.type == 'TEX_IMAGE' and l.from_node.image: im = l.from_node.image; w, h = im.size; a = np.empty(w * h * im.channels, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[:, :, :3]; return np.where(a < .04, a / 12.92, ((a + .055) / 1.055) ** 2.4), w, h
            q += list(l.from_node.inputs)
    return col
def muat(t):
    f, L, arah, *lx = JENIS[t]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{f}.glb'); bpy.context.view_layer.update(); D = {'-x': Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))), '+x': Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), '-y': Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))}[arah].to_4x4(); tex = {m.name: piksel(m) for m in bpy.data.materials if m.node_tree}; tri = []
    for o in bpy.data.objects:
        if o.type != 'MESH' or not len(o.data.polygons): continue
        me = o.data; me.calc_loop_triangles(); M = D @ o.matrix_world; P = [M @ v.co for v in me.vertices]; balik = M.determinant() < 0; uv = me.uv_layers[0].data if me.uv_layers else None; ns = [M.to_3x3() @ v.normal for v in me.vertices]
        for l in me.loop_triangles:
            mt = me.materials[l.material_index].name if me.materials else ''; T = tex.get(mt, (.5, .5, .5))
            if len(T) == 3 and hasattr(T[0], 'shape') and uv:
                a = [uv[i].uv for i in l.loops]; s = []
                for w in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)): u = sum(k * q[0] for k, q in zip(w, a)); v = sum(k * q[1] for k, q in zip(w, a)); s.append(T[0][int(v % 1 * T[2]) % T[2], int(u % 1 * T[1]) % T[1]])
                c = tuple(np.median(s, 0))
            else: c = T if not hasattr(T[0], 'shape') else (.5, .5, .5)
            ix = l.vertices if not balik else l.vertices[::-1]; tri.append(([P[i] for i in ix], o.name, mt.split('.')[0], c))
    A = np.array([p for q in tri for p in q[0]]); lo, hi = A.min(0), A.max(0); s = L / (hi[2] - lo[2]); g = Vector(((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2)); sx = s * (lx[0] if lx else 1); return [([Vector(((p.x - g.x) * sx, (p.y - g.y) * s, (p.z - g.z) * s)) for p in q], o, m, c) for q, o, m, c in tri]
def bongkar(t, tri):
    """Cari empat roda (bagian lepas yang bundar), buang segitiganya, kembalikan ukuran roda."""
    bm = bmesh.new(); idx = bm.faces.layers.int.new('i')
    for i, (q, *_) in enumerate(tri):
        f = bm.faces.new([bm.verts.new(p) for p in q]); f[idx] = i
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0015); lihat, kand, semua = set(), [], []
    for f in bm.faces:
        if f in lihat: continue
        st, grp = [f], []; lihat.add(f)
        while st:
            a = st.pop(); grp.append(a)
            for v in a.verts:
                for b in v.link_faces:
                    if b not in lihat: lihat.add(b); st.append(b)
        P = np.array([v.co for a in grp for v in a.verts]); lo, hi = P.min(0), P.max(0); d = hi - lo; semua.append((lo.round(2).tolist(), hi.round(2).tolist())) if lo[1] < .1 else None
        if -.08 * d[2] < d[1] - d[2] < .5 * d[2] and .40 < d[2] < 1.15 and lo[1] < .08 and d[0] < .75: kand.append((lo, hi, d))
    R = []
    for sx in (1, -1):
        for dz in (1, -1):
            k = [q for q in kand if (q[0][0] + q[1][0]) * sx > 0 and (q[0][2] + q[1][2]) * dz > 0]; assert k, (t, 'roda', sx, dz, [q[2] for q in kand], semua)
            lo, hi, d = max(k, key=lambda q: q[2][2]); R.append((float(hi[0]) if sx > 0 else float(-lo[0]), float(d[2] / 2), float((lo[2] + hi[2]) / 2), sx))
    bm.free(); r = float(np.mean([q[1] for q in R])); zf, zr = float(np.mean([q[2] for q in R if q[2] > 0])), float(np.mean([q[2] for q in R if q[2] < 0])); xf, xr = max(q[0] for q in R if q[2] > 0), max(q[0] for q in R if q[2] < 0)
    def diroda(q):
        for zc, x1 in ((zf, xf), (zr, xr)):
            if all(math.hypot(p.y - r, p.z - zc) < r * 1.03 and abs(p.x) > x1 - .34 for p in q): return True
    return [f for f in tri if not diroda(f[0])], dict(r=r, zf=zf, zr=zr, xf=xf, xr=xr)
def roda(k, x, r, z, sx, n=16, jauh=False, lebar=.19, dop=False):
    """Ban + velg: x = muka luar, sx = sisi (+1 kiri)."""
    P = lambda a, q, d: Vector((sx * (x - d), r + math.sin(a) * q, z + math.cos(a) * q)); A = [2 * math.pi * i / n for i in range(n)]
    def cincin(q0, d0, q1, d1, c, kd='roda'):
        for i in range(n): a, b = A[i], A[(i + 1) % n]; v = [P(a, q0, d0), P(b, q0, d0), P(b, q1, d1), P(a, q1, d1)]; k(v if sx < 0 else v[::-1], kd, c)
    def cakram(q, d, c): k([P(a, q, d) for a in (A if sx < 0 else A[::-1])], 'roda', c)
    if jauh: cincin(r, lebar, r, .015, KARET); cincin(r, .015, r * .64, 0, KARET); cakram(r * .64, 0, (.26, .27, .28)); return
    cincin(r, lebar, r, .03, KARET); cincin(r, .03, r * .93, .008, (.022, .022, .024)); cincin(r * .93, .008, r * .68, .004, (.03, .03, .032)); cincin(r * .68, .004, r * .64, .012, (.50, .51, .53)); cincin(r * .64, .012, r * .60, .05, (.20, .205, .21)); cakram(r * .60, .05, (.035, .036, .038) if not dop else (.30, .305, .31)); m = 5 if not dop else 8
    for i in range(m):
        a = 2 * math.pi * i / m; w = .30 if not dop else .14; q = [P(a - w * 1.5, r * .14, .016), P(a - w * .55, r * .63, .014), P(a + w * .55, r * .63, .014), P(a + w * 1.5, r * .14, .016)]; k(q if sx < 0 else q[::-1], 'roda', (.52, .53, .55))
    cincin(r * .17, .016, r * .12, .004, (.45, .46, .47)); cakram(r * .12, .004, (.30, .30, .31))
def kotak(k, a, b, kd, c, sisi='xXyYzZ'):
    x0, y0, z0 = a; x1, y1, z1 = b; F = {'X': [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], 'x': [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], 'Y': [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 'y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'Z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'z': [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]}; [k([Vector(p) for p in F[s]], kd, c) for s in sisi]
def arah(n): i = np.arange(n) + .5; th = np.arccos(1 - 2 * i / n); ph = i * 2.399963; return [Vector((math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b))) for a, b in zip(th, ph)]
def tampak(F, L):
    """Hanya muka yang terlihat dari luar (di atas tanah) yang disimpan."""
    v = [p for q, *_ in F for p in q]; n = 0; ff = []
    for q, *_ in F: ff.append(tuple(range(n, n + len(q)))); n += len(q)
    B = BVHTree.FromPolygons(v, ff); lihat = np.zeros(len(F), int); D = [d for d in arah(150) if d.y > -.12]
    for i, (q, *_) in enumerate(F):
        N = (q[1] - q[0]).cross(q[2] - q[0]); 
        if N.length < 1e-9: continue
        N.normalize(); c = sum(q, Vector()) / len(q); T = [c] + [c.lerp(p, .8) for p in q]
        for d in D:
            if abs(N.dot(d)) < .05: continue
            for o in T:
                if B.ray_cast(o + d * .004, d, 30)[0] is None: lihat[i] += 1 if N.dot(d) > 0 else -1; break
            if abs(lihat[i]) > 5: break
    return [(q if s > 0 else q[::-1], k, c) for (q, k, c), s in zip(F, lihat) if s != 0]
def ringkas(F, target, las=.004):
    bm = bmesh.new(); L = bm.faces.layers.int.new('i')
    for i, (q, *_) in enumerate(F):
        try: f = bm.faces.new([bm.verts.new(p) for p in q]); f[L] = i
        except ValueError: pass
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=las); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=.0005); n = len(bm.faces)
    if n <= target: O = [([v.co.copy() for v in f.verts], *F[f[L]][1:]) for f in bm.faces]; bm.free(); return O
    # tiap bahan dapat indeks supaya batas warna ikut dijaga: tepi antar bahan dibekukan lewat grup titik
    KEY = {}; [KEY.setdefault((k, tuple(np.round(c, 2))), len(KEY)) for _, k, c in F]
    for f in bm.faces: q = F[f[L]]; f.material_index = KEY[(q[1], tuple(np.round(q[2], 2)))] % 32000
    bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts[:], edges=bm.edges[:], delimit={'MATERIAL'}); bmesh.ops.triangulate(bm, faces=bm.faces[:]); n = len(bm.faces)
    me = bpy.data.meshes.new('r'); bm.verts.index_update(); batas = [v.index for v in bm.verts if len({f.material_index for f in v.link_faces}) > 1]; bm.to_mesh(me); bm.free()
    for i in range(len(KEY)): me.materials.append(None)
    o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); g = o.vertex_groups.new(name='b'); g.add(range(len(me.vertices)), .35, 'REPLACE'); g.add(batas, 1., 'REPLACE'); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / n); m.vertex_group = 'b'; m.vertex_group_factor = 3.; m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); inv = {v: k for k, v in KEY.items()}; O = [([e.vertices[i].co.copy() for i in p.vertices], *inv[p.material_index]) for p in e.polygons]; bpy.data.objects.remove(o)
    return O
P, INFO = {}, {}
def kemas(nama, F, ao=.9, tajam=.62, pudar=False):
    v, ff = [], []
    for q, *_ in F: ff.append(tuple(range(len(v), len(v) + len(q)))); v += q
    B = BVHTree.FromPolygons(v, ff); D = [d for d in arah(56) if d.y > 0]; N = []; tetangga = defaultdict(list)
    for i, (q, *_) in enumerate(F): n = sum(((q[j] - q[0]).cross(q[j + 1] - q[0]) for j in range(1, len(q) - 1)), Vector()); N.append((n.normalized() if n.length > 1e-12 else Vector((0, 1, 0)), n.length)); [tetangga[tuple(round(a, 3) for a in p)].append(i) for p in q]
    V, ix, T, cache = [], {}, [], {}
    for i, (q, kd, c) in enumerate(F):
        w = []
        for p in q:
            kp = tuple(round(a, 3) for a in p); n = Vector()
            for j in tetangga[kp]:
                if N[j][0].dot(N[i][0]) > 1 - tajam * .55: n += N[j][0] * N[j][1]
            n = n.normalized() if n.length > 1e-9 else N[i][0]; key = (kp, tuple(round(a, 1) for a in n), kd, tuple(round(a, 2) for a in c))
            if key not in ix:
                ka = (kp, key[1])
                if ka not in cache:
                    m = n.to_track_quat('Z', 'Y').to_matrix(); o = p + n * .012; h = 0
                    for d in D: r = m @ Vector((d.x, d.z, d.y)); h += 1 if B.ray_cast(o, r, ao)[0] is not None else .8 if r.y < -.05 and o.y / -r.y < ao else 0
                    cache[ka] = 1 - .82 * h / len(D)
                a = cache[ka] if kd not in ('depan', 'tanda', 'rem', 'sein') else 1; ix[key] = len(V); V.append((*p, *n, *np.sqrt(np.clip(np.array(c) * a, 0, 1)), KODE[kd] / 255))
            w.append(ix[key])
        T += [(w[0], w[j], w[j + 1]) for j in range(1, len(w) - 1)]
    P[nama] = (np.array(V), np.array(T)); print(nama, len(V), 'titik', len(T), 'segitiga', flush=True)
for t in JENIS:
    if HANYA and t not in HANYA: continue
    tri, W = bongkar(t, muat(t)); A = np.array([p for q in tri for p in q[0]]); badan = np.array([p for q, o, m, c in tri for p in q if not any(s in o.lower() + m.lower() for s in ('mirror', 'plastic'))]) if t != 'keitruk' else A; h = float(A[:, 1].max()); lb = float(np.percentile(np.abs(badan[:, 0]), 99.3)); dim = (2 * lb, h, JENIS[t][1]); F = []
    for q, o, m, c in tri:
        p = sum(q, Vector()) / 3; r = atur(t, o, m, c, p, dim)
        if r: F.append((q, *r))
    F = tampak(F, dim[2]); n0 = len(F); X = []; k = lambda q, kd, c: X.append((q, kd, c))
    # rongga roda gelap + plat nomor + lampu atap taksi
    if t == 'taksi': y = max(p.y for q, *_ in F for p in q if abs(p.z) < .4); kotak(k, (-.17, y - .02, -.20), (.17, y + .13, -.02), 'tanda', (1., .86, .52)); kotak(k, (-.20, y - .03, -.23), (.20, y, .01), 'polos', GELAP, 'xXYzZ')
    if t in ('sedan', 'suv', 'hatch', 'kei', 'keitruk', 'truk', 'bus'):
        B = BVHTree.FromPolygons([p for q, *_ in F for p in q], [tuple(range(i * 3, i * 3 + 3)) for i in range(len(F))]); yp = dict(truk=.42, bus=.55).get(t, .46); cp = (.12, .32, .15) if t in ('truk', 'bus') else (.78, .66, .10) if t in ('kei', 'keitruk') else (.80, .80, .78)
        for s in (1, -1):
            hit = B.ray_cast(Vector((0, yp, s * 9)), Vector((0, 0, -s))); z = (hit[0].z if hit[0] else s * dim[2] / 2) + s * .012; q = [Vector((-.165, yp - .08, z)), Vector((.165, yp - .08, z)), Vector((.165, yp + .08, z)), Vector((-.165, yp + .08, z))]; k(q if s > 0 else [Vector((-p.x, p.y, p.z)) for p in q], 'polos', cp)
    RD = [(W['xf'], W['zf']), (W['xr'], W['zr'])]; dekat = ringkas(F, SASARAN[t]) + X; jauh = ringkas([(q, 'polos' if kd == 'krom' else kd, (.02, .022, .025) if kd == 'kaca' else tuple(np.round(np.array(c) * 5) / 5 + .02)) for q, kd, c in dekat], 1250, .02) + X      # versi jauh: warna disederhanakan dulu supaya batas bahannya sedikit
    for x, z in RD:
        for s in (1, -1): roda(lambda q, kd, c: dekat.append((q, kd, c)), x, W['r'], z, s, dop=t in ('truk', 'bus', 'keitruk')); roda(lambda q, kd, c: jauh.append((q, kd, c)), x, W['r'], z, s, 8, True)
    print(t, 'ukuran', [round(v, 2) for v in dim], 'roda', {k_: round(v, 2) for k_, v in W.items()}, 'asli', len(tri), 'tampak', n0, flush=True); kemas(t, dekat, tajam=.15 if t == 'truk' else .62); kemas(t + '_j', jauh); INFO[t] = dict(l=round(dim[0] / 2, 3), h=round(h, 3), p=round(dim[2] / 2, 3), r=round(W['r'], 3), zf=round(W['zf'], 3), zr=round(W['zr'], 3))
hdr, raw, off = {'info': INFO}, [], 0
for n, (v, f) in P.items():
    sc = 32000 / np.abs(v[:, :3]).max(); b = [np.round(v[:, :3] * sc).astype('<i2'), np.round(v[:, 3:6] * 127).astype('i1'), np.round(v[:, 6:10] * 255).astype('u1'), f.astype('<u2').reshape(-1)]; e = []
    for a in b: q = a.tobytes(); q += b'\0' * (-len(q) % 4); e.append([off, a.size]); raw.append(q); off += len(q)
    hdr[n] = dict(b=e, s=float(1 / sc), nv=len(v), nt=len(f))
j = json.dumps(hdr, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); z = zlib.compress(len(j).to_bytes(4, 'little') + j + b''.join(raw), 9); open(OUT, 'wb').write(z); print(len(z) // 1024, 'KB')
if len(sys.argv) > 3 and sys.argv[3] != '-':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; mt = bpy.data.materials.new('v'); mt.use_nodes = True; nt = mt.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'c'; b = nt.nodes['Principled BSDF']; nt.links.new(vc.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .35; CT = [(.75, .75, .74), (.02, .03, .08), (.45, .03, .03), (.09, .10, .11), (.55, .55, .52), (.75, .75, .74), (.03, .10, .30), (.10, .42, .16)]
    for i, (n, (v, f)) in enumerate(P.items()):
        me = bpy.data.meshes.new(n); me.from_pydata(v[:, [0, 2, 1]].tolist(), [], f[:, ::-1].tolist()); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c = v[:, 6:10].copy(); c[:, :3] **= 2; m = np.abs(c[:, 3] * 255 - 50) < 2; c[m, :3] *= CT[i // 2 % 8]; a.data.foreach_set('color', c.astype('f4').ravel()); me.materials.append(mt); me.normals_split_custom_set_from_vertices(v[:, [3, 5, 4]].tolist()); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); j = i // 2; big = n.startswith(('bus', 'truk')); o.rotation_euler[2] = math.pi + (.7 if j % 2 == 0 else 2.6); o.location = ((j % 4) * 7.5, -(j // 4) * 13 - (6 if i % 2 else 0), 0)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; nj = (len(P) // 2 + 3) // 4; c.location = (11 if len(P) > 6 else 3 * (len(P) // 2 - 1), -24 - nj * 7, 15 if nj > 1 else 8); tgt = Vector((c.location.x, -4.5 * nj + 2, .3)); c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 36 if len(P) > 6 else 50; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .65, 1); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2.5; l.rotation_euler = (.7, .4, 0); s.collection.objects.link(l); s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1700, 1000; s.render.filepath = sys.argv[3]; bpy.ops.render.render(write_still=True)
