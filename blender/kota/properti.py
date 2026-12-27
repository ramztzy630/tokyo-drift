"""Perabot jalan & kendaraan parkir, dimodelkan di Blender -> model/properti.bin
python properti.py <keluaran.bin> [pratinjau.png]      warna titik = albedo * AO (dipanggang), alfa = menyala sendiri"""
import bpy, bmesh, sys, json, math, zlib, colorsys, numpy as np; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
R = np.random.default_rng(4); P = {}
class K:
    def __init__(s): s.bm = bmesh.new(); s.c = s.bm.loops.layers.float_color.new('c')
    def _cat(s, fs, c, e=0): 
        for f in fs:
            for l in f.loops: l[s.c] = (*c, e)
    def _masuk(s, tmp, c, e, halus, M=None):
        if M is not None: tmp.transform(M)
        me = bpy.data.meshes.new('t'); tmp.to_mesh(me); tmp.free(); n = len(s.bm.faces); s.bm.from_mesh(me); s.bm.faces.ensure_lookup_table(); fs = s.bm.faces[n:]; s._cat(fs, c, e); [setattr(f, 'smooth', halus) for f in fs]; bpy.data.meshes.remove(me); return s
    def box(s, a, b, c, e=0, bev=0., M=None):        # sumbu: x kanan, y atas, z depan
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1); a, b = Vector(a), Vector(b); t.transform(Matrix.Translation((a + b) / 2) @ Matrix.Diagonal((*(b - a), 1)))
        if bev: bmesh.ops.bevel(t, geom=t.edges[:], offset=bev, segments=1, affect='EDGES')
        return s._masuk(t, c, e, False, M)
    def tab(s, a, b, r, c, n=8, r2=None, e=0, tutup=True):
        a, b = Vector(a), Vector(b); t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=tutup, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); return s._masuk(t, c, e, True, Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4())
    def bola(s, p, r, c, e=0, sk=(1, 1, 1), n=1, kasar=0):
        t = bmesh.new(); bmesh.ops.create_icosphere(t, subdivisions=n, radius=r); 
        if kasar:
            for v in t.verts: v.co *= 1 + R.normal(0, kasar)
        return s._masuk(t, c, e, not kasar, Matrix.Translation(p) @ Matrix.Diagonal((*sk, 1)))
    def loft(s, pen, c, e=0, tutup=True):            # daftar penampang (titik sama banyak)
        t = bmesh.new(); V = [[t.verts.new(p) for p in q] for q in pen]; n = len(pen[0])
        for a, b in zip(V, V[1:]):
            for i in range(n): t.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if tutup: t.faces.new(V[0][::-1]); t.faces.new(V[-1])
        bmesh.ops.recalc_face_normals(t, faces=t.faces); return s._masuk(t, c, e, True)
    def selesai(s, nama, ao=1.2, tanah=True):
        bm = s.bm; bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); T = BVHTree.FromBMesh(bm); g = np.arange(24); d = [Vector((math.cos(i * 2.4) * math.sqrt(1 - ((i + .5) / 24) ** 2), math.sin(i * 2.4) * math.sqrt(1 - ((i + .5) / 24) ** 2), (i + .5) / 24)) for i in g]; V, ix, F = [], {}, []
        for f in bm.faces:
            if f.calc_area() < 1e-7: continue
            q = []
            for l in f.loops:
                sudut = [g for g in l.vert.link_faces if g.normal.angle(f.normal, 0) < .75 and g.smooth] if f.smooth else [f]; n = sum((g.normal for g in sudut), Vector()); n = n.normalized() if n.length > 1e-5 else f.normal; k = (tuple(round(v, 3) for v in l.vert.co), tuple(round(v, 1) for v in n), tuple(round(v, 2) for v in l[s.c]))
                if k not in ix:
                    m = n.to_track_quat('Z', 'Y').to_matrix(); o = l.vert.co + n * .012; h = 0
                    for r in d: w = m @ r; h += 1 if T.ray_cast(o, w, ao)[0] is not None else .75 if tanah and w.y < -.05 and o.y / -w.y < ao else 0
                    a = 1 - .8 * h / 24; c = l[s.c]; ix[k] = len(V); V.append((*l.vert.co, *n, *(np.sqrt(np.clip(np.array(c[:3]) * (a if c[3] == 0 else 1), 0, 1))), c[3]))
                q.append(ix[k])
            F.append(q)
        P[nama] = (np.array(V), np.array(F)); bm.free(); print(nama, len(V), len(F), flush=True)
def daun(q, balik):
    t = bmesh.new(); v = [t.verts.new(p) for p in ((-q, 0, -q * .4), (q * .2, .02, -q), (q, 0, q * .5), (-q * .3, .02, q))]; t.faces.new(v[::-1] if balik else v); return t
hsv = lambda h, s, v: colorsys.hsv_to_rgb(h % 1, s, v); ABU, GELAP, PUTIH, KARET = (.30, .32, .33), (.03, .032, .036), (.75, .76, .76), (.018, .018, .02)
def lampu(nama, h, s_):
    k = K(); k.tab((0, 0, 0), (0, .9, 0), .11, ABU, 10, .095).tab((0, .9, 0), (0, h, 0), .08, ABU, 8, .05); k.box((-.13, 0, -.13), (.13, .05, .13), ABU)
    if s_: P0 = [(0, h, 0), (0, h + .35, .5), (0, h + .45, 1.2), (0, h + .42, 1.7)]; [k.tab(a, b, .045, ABU, 6) for a, b in zip(P0, P0[1:])]; k.box((-.17, h + .36, 1.45), (.17, h + .5, 2.35), (.2, .21, .22), 0, .03).box((-.13, h + .335, 1.55), (.13, h + .36, 2.25), (1, .96, .88), 1); k.box((-.3, h * .62, -.02), (.3, h * .62 + .9, .02), (.55, .10, .12)).box((-.3, h * .62 - .03, -.03), (.3, h * .62, .03), ABU).box((-.3, h * .62 + .9, -.03), (.3, h * .62 + .93, .03), ABU)
    else: k.box((-.14, h, -.14), (.14, h + .05, .14), GELAP).box((-.11, h + .05, -.11), (.11, h + .5, .11), (1, .92, .78), 1).box((-.16, h + .5, -.16), (.16, h + .56, .16), GELAP)
    k.selesai(nama)
lampu('lampu', 7.2, True); lampu('lampurendah', 3.2, False)
k = K(); k.tab((0, 0, 0), (0, 5.9, 0), .09, ABU, 8, .07).tab((0, 5.5, 0), (-3.6, 5.8, 0), .05, ABU, 6); k.box((-3.75, 5.45, -.2), (-2.45, 5.85, .0), (.62, .63, .62), 0, .02)      # lampu lalu lintas mendatar
for i, c in enumerate(((.05, .85, .55), (.10, .07, .01), (.12, .012, .01))): x = -3.52 + i * .42; k.tab((x, 5.65, -.2), (x, 5.65, -.225), .145, c, 12, e=1 if i == 0 else 0); k.box((x - .17, 5.8, -.4), (x + .17, 5.82, -.2), (.3, .3, .3))
k.box((-1.95, 5.42, -.03), (-.65, 5.78, .0), (.05, .14, .45)).box((-1.9, 5.56, -.04), (-.7, 5.64, -.03), (.8, .8, .8)); k.box((.08, 2.5, -.14), (.36, 3.15, .14), (.45, .46, .46), 0, .02).box((.12, 2.86, -.16), (.32, 3.1, -.14), (.18, .02, .02)).box((.12, 2.55, -.16), (.32, 2.8, -.14), (.05, .9, .6), 1).selesai('sinyal')
k = K(); pr = [(-.3, 0), (.3, 0), (.3, .12), (.13, .34), (.09, .85), (-.09, .85), (-.13, .34), (-.3, .12)]; k.loft([[(x, y, z) for y, z in [(b, a) for a, b in pr]] for x in (-.98, .98)], (.42, .41, .39)); [k.box((x - .12, .5, z - .01), (x + .12, .62, z + .01), (.9, .35, .05)) for x in (-.6, .6) for z in (-.12, .12)]; k.selesai('beton')
k = K(); k.tab((-.95, 0, 0), (-.95, .82, 0), .038, PUTIH, 8).tab((.95, 0, 0), (.95, .82, 0), .038, PUTIH, 8).tab((-1, .78, 0), (1, .78, 0), .032, PUTIH, 8).tab((-1, .46, 0), (1, .46, 0), .022, PUTIH, 6); [k.box((-.95 - .045, y, -.045), (-.95 + .045, y + .05, .045), (.85, .4, .03)) for y in (.6,)]; k.selesai('pagar')
k = K(); k.tab((0, 0, 0), (.06, 2.1, .03), .13, (.12, .085, .06), 8, .09); 
for i in range(5): a = i * 1.257; k.tab((.06, 2.0, .03), (.06 + math.cos(a) * .8, 3.1 + .3 * (i % 2), .03 + math.sin(a) * .8), .05, (.12, .085, .06), 5, .02)
for i in range(15): a = i * 2.4; q = math.sqrt(i / 15); y = 3.9 + 1.05 * (1 - q) + R.normal(0, .15); k.bola((math.cos(a) * q * 1.45, y, math.sin(a) * q * 1.45), .52 + .16 * R.random(), tuple(np.array(hsv(.24, .6, .07 + .04 * R.random()))), kasar=.13)
for i in range(300): a, b = R.random() * 6.28, R.random(); r = 1.25 + .85 * R.random(); p = Vector((math.cos(a) * r * math.sin(b * 2.6), 4.1 + math.cos(b * 2.6) * r * .75, math.sin(a) * r * math.sin(b * 2.6))); M = Matrix.Translation(p) @ Matrix.Rotation(R.random() * 6, 4, 'X') @ Matrix.Rotation(R.random() * 6, 4, 'Y'); c = hsv(.23 + R.normal(0, .02), .62, .16 + .16 * R.random()); q = .17 + .1 * R.random(); [k._masuk(daun(q, b), c, 0, False, M) for b in (0,)]          # satu sisi, bahan daun digambar dua sisi
k.box((-.6, 0, -.6), (.6, .06, .6), (.10, .07, .05)); [k.box(a, b, (.35, .35, .34)) for a, b in (((-.66, 0, -.66), (.66, .1, -.6)), ((-.66, 0, .6), (.66, .1, .66)), ((-.66, 0, -.6), (-.6, .1, .6)), ((.6, 0, -.6), (.66, .1, .6)))]; k.selesai('pohon', 1.8)
k = K()                                               # dua mesin jual otomatis
for q, c in ((-1, (.62, .03, .03)), (0, (.72, .74, .76))):
    x = q * 1.03 + .015; k.box((x, .04, -.36), (x + 1., 1.86, .36), c, 0, .025); k.box((x + .06, .86, .355), (x + .94, 1.78, .375), (.80, .85, .90), 1); k.box((x + .06, .84, .36), (x + .94, .87, .40), GELAP)
    for j in range(3):
        for i in range(8): k.tab((x + .125 + i * .107, .92 + j * .29, .39), (x + .125 + i * .107, 1.07 + j * .29, .39), .032, hsv(R.random(), .85, .75), 6, e=.55); k.box((x + .1 + i * .107, .88 + j * .29, .375), (x + .15 + i * .107, .905 + j * .29, .385), (.2, .5, 1), 1)
    k.box((x + .18, .22, .355), (x + .82, .44, .37), GELAP).box((x + .7, .55, .355), (x + .9, .78, .375), (.3, .3, .32)).box((x + .74, .7, .375), (x + .86, .73, .38), (.1, 1, .5), 1)
k.box((1.05, 0, -.25), (1.45, .85, .15), (.25, .33, .36), 0, .03); [k.tab((1.17 + i * .17, .84, -.05), (1.17 + i * .17, .87, -.05), .06, GELAP, 8) for i in range(2)]; k.selesai('vending')
k = K(); k.tab((0, 0, 0), (0, 9.4, 0), .15, (.34, .33, .31), 10, .10); [k.box((-.95, y, -.05), (.95, y + .09, .05), ABU) for y in (8.45, 7.9)]; [k.tab((x, 8.54, 0), (x, 8.68, 0), .04, (.6, .6, .58), 6) for x in (-.7, 0, .7)]; k.tab((.36, 6.9, 0), (.36, 7.75, 0), .24, (.42, .43, .42), 10); k.box((-.02, 7.2, -.04), (.36, 7.3, .04), ABU).box((-.17, 1.5, -.16), (.17, 3.0, .16), (.72, .66, .10)); [k.box((-.18, 1.6 + i * .4, -.17), (.18, 1.75 + i * .4, .17), GELAP) for i in range(4)]; [k.box((-.28, 3.6 + i * .5, -.015), (.28, 3.63 + i * .5, .015), ABU) for i in range(7)]; k.selesai('tianglistrik')
k = K(); k.box((-.42, 0, -.22), (.42, 1.25, .22), (.38, .42, .38), 0, .03).box((-.45, 1.25, -.25), (.45, 1.32, .25), (.3, .33, .3)).box((-.005, .1, .222), (.005, 1.2, .228), GELAP).box((.06, .6, .22), (.1, .75, .24), GELAP); [k.box((-.34, .16 + i * .05, .22), (-.06, .18 + i * .05, .23), GELAP) for i in range(5)]; k.selesai('kotak')
k = K(); k.box((-.40, 0, 0), (.40, .56, .29), (.62, .62, .58), 0, .02); k.tab((-.1, .28, .285), (-.1, .28, .305), .22, GELAP, 12); [k.tab((-.1, .28, .3), (-.1 + .2 * math.cos(a), .28 + .2 * math.sin(a), .31), .008, (.5, .5, .48), 4) for a in np.arange(0, 6.2, 1.047)]; k.box((-.42, -.06, 0), (.42, 0, .32), ABU).tab((.33, .1, .1), (.33, -.5, .04), .03, (.55, .53, .48), 6); k.selesai('ac', .8, False)
k = K(); [k.tab((x, 0, z), (x * .9, 1.9, z * .9), .05, ABU, 5) for x in (-.9, .9) for z in (-.9, .9)]; k.tab((0, 1.9, 0), (0, 4.0, 0), 1.15, (.52, .50, .44), 14).tab((0, 4.0, 0), (0, 4.35, 0), 1.18, (.46, .44, .4), 14, .25); [k.tab((0, y, 0), (0, y + .06, 0), 1.17, ABU, 14) for y in (2.3, 3.0, 3.7)]; k.tab((1.2, 0, 0), (1.2, 4.1, 0), .03, ABU, 4).tab((1.2, 0, .35), (1.2, 4.1, .35), .03, ABU, 4); k.selesai('tandon')
k = K()
for x in (-.35, .35): k.tab((x, 0, 0), (0, 7, 0), .05, (.6, .14, .1), 5)
k.tab((0, 0, .45), (0, 7, 0), .05, (.6, .14, .1), 5).tab((0, 7, 0), (0, 10, 0), .03, PUTIH, 5); [k.box((-.3 * (1 - y / 7), y, -.02), (.3 * (1 - y / 7), y + .05, .25 * (1 - y / 7)), (.6, .14, .1)) for y in (1.5, 3, 4.5)]; k.bola((0, 10, 0), .14, (1, .08, .05), 1).tab((.3, 4, 0), (.3, 4, .35), .45, PUTIH, 12, .5).selesai('antena')
k = K(); k.box((-2.2, 0, -1.8), (2.2, 2.9, 1.8), (.45, .44, .42), 0, .05).box((-2.35, 2.9, -1.95), (2.35, 3.05, 1.95), (.36, .36, .35)).box((-.5, .1, 1.8), (.45, 2.1, 1.84), (.3, .34, .36)); [k.box((x, 0, -3.4), (x + 1.1, 1.35, -2.1), (.55, .55, .52), 0, .03).tab((x + .55, 1.35, -2.75), (x + .55, 1.4, -2.75), .45, GELAP, 12) for x in (-2.2, -.9, .4)]; k.selesai('ruangatap')
k = K(); [k.tab((x, -1.3, 0), (x, 4.5, 0), .06, ABU, 4) for x in (-3.6, -1.2, 1.2, 3.6)]; [k.tab((x, -1.3, -1.6), (x, 3, 0), .05, ABU, 4) for x in (-3.6, -1.2, 1.2, 3.6)]; [k.tab((-3.9, y, 0), (3.9, y, 0), .05, ABU, 4) for y in (0, 1.5, 3, 4.4)]; [(k.tab((x, 4.5, 0), (x, 4.8, 1.1), .025, ABU, 4), k.box((x - .15, 4.74, 1.0), (x + .15, 4.84, 1.2), (1, .95, .85), 1)) for x in (-3, -1, 1, 3)]; k.selesai('rangka', 1.2, False)
def mobil(nama, L, W, sec, cat, kaca, roda, dalam):    # sec: (z, dasar, bahu, atap, lebar bahu, lebar atap)
    k = K(); pen = []
    for z, y0, yb, w in sec: pen.append([(x * w / 2, y, z) for x, y in ((-.90, y0), (-.985, y0 + .10), (-1, y0 + (yb - y0) * .55), (-.965, yb - .05), (-.86, yb), (.86, yb), (.965, yb - .05), (1, y0 + (yb - y0) * .55), (.985, y0 + .10), (.90, y0))])
    k.loft(pen, cat); G = kaca; k.loft([[(x * w / 2, y, z) for x, y in ((-.93, yb - .02), (-.80, yt - .07), (-.72, yt), (.72, yt), (.80, yt - .07), (.93, yb - .02))] for z, yb, yt, w in G], (.02, .025, .03)); z0, z1 = G[1][0], G[-2][0]; yt, w = G[1][2], G[1][3]; k.loft([[(x * g[3] / 2 * .77, y + .014, g[0]) for x, y in ((-1, g[2] - .06), (-.95, g[2]), (.95, g[2]), (1, g[2] - .06))] for g in G[1:-1]], cat)
    for s in (-1, 1):
        for z in dalam: k.loft([[(s * w / 2 * q, y, z + d) for q, y, d in ((.94, G[1][1], -.05), (.945, G[1][1], .05), (.80, yt - .03, .05), (.795, yt - .03, -.05))], [(s * w / 2 * (q + .012), y, z + d) for q, y, d in ((.94, G[1][1], -.05), (.945, G[1][1], .05), (.80, yt - .03, .05), (.795, yt - .03, -.05))]], cat)
        k.box((s * w * .5 - .09, G[1][1] + .02, z1 - .15), (s * w * .5 + .09, G[1][1] + .18, z1 - .02), cat, 0, .02)
        for z in roda: x = s * (W / 2 - .11); k.tab((x - .11, .32, z), (x + .11, .32, z), .32, KARET, 16); x2 = x + s * .112; k.tab((x2 - s * .01, .32, z), (x2, .32, z), .21, (.45, .46, .47), 10); [k.box((x2 - .004, .32 - .19, z - .02), (x2 + .008, .32 + .19, z + .02), (.12, .12, .13), M=Matrix.Translation((0, .32, z)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, -.32, -z))) for a in (0, 1.05, 2.1)]; k.tab((s * (W / 2 - .02), .33, z), (s * (W / 2 - .3), .33, z), .37, GELAP, 14)
        zd, zb = sec[-1][0], sec[0][0]; yl = sec[-1][2] - .16; k.box((s * W * .30 - .16, yl - .06, zd - .03), (s * W * .30 + .2, yl + .07, zd + .025), (.35, .37, .4), 0, .02); yb = sec[0][2] - .12; k.box((s * W * .34 - .13, yb - .16, zb - .02), (s * W * .34 + .13, yb + .04, zb + .03), (.5, .02, .02), .25, .015)
    k.box((-.4, sec[-1][2] - .26, sec[-1][0] - .02), (.4, sec[-1][2] - .12, sec[-1][0] + .02), GELAP).box((-.17, .42, sec[-1][0]), (.17, .5, sec[-1][0] + .03), (.05, .3, .12)).box((-.17, .6, sec[0][0] - .03), (.17, .72, sec[0][0]), (.05, .3, .12)); return k
T = (.10, .24, .05); k = mobil('taksi', 4.4, 1.7, [(-2.2, .30, .80, 1.46), (-2.12, .22, .93, 1.62), (-1.3, .20, .97, 1.70), (0, .20, .96, 1.70), (1.0, .20, .95, 1.69), (1.75, .20, .88, 1.64), (2.12, .22, .76, 1.54), (2.2, .32, .66, 1.40)], T, [(-1.98, .94, .96, 1.56), (-1.62, .95, 1.66, 1.60), (.05, .95, 1.70, 1.62), (.42, .94, 1.60, 1.60), (1.22, .93, .95, 1.60)], (-1.33, 1.36), (-.72, .3)); k.box((-.2, 1.70, -.35), (.2, 1.84, -.17), (1, .75, .25), 1, .03).box((-.12, 1.0, 1.02), (.12, 1.08, 1.05), (1, .1, .05), 1).selesai('taksi')
C = (.66, .67, .68); k = mobil('van', 4.7, 1.7, [(-2.35, .32, 1.02, 1.62), (-2.28, .24, 1.10, 1.69), (0, .22, 1.10, 1.70), (1.6, .22, 1.08, 1.69), (2.2, .24, .96, 1.62), (2.33, .34, .82, 1.5)], C, [(-2.30, 1.08, 1.12, 1.62), (-2.18, 1.09, 1.95, 1.64), (1.0, 1.09, 1.98, 1.65), (1.35, 1.08, 1.90, 1.63), (2.05, 1.0, 1.05, 1.58)], (-1.5, 1.5), (-1.2, -.1, .95)); k.box((-.84, 1.1, -2.1), (.84, 1.9, -.2), C, 0, .02).selesai('van')
k = K(); L = 19.6                                     # satu gerbong kereta
HJ = (.32, .55, .12); BJ = (.52, .54, .55); k.box((-1.42, .95, -L / 2), (1.42, 3.45, L / 2), BJ, 0, .10); k.box((-1.25, 3.4, -L / 2 + .1), (1.25, 3.65, L / 2 - .1), (.4, .41, .42), 0, .1); k.box((-1.2, .35, -L / 2 + .6), (1.2, .95, L / 2 - .6), GELAP); [k.box((-.9, 3.6, z - 1.6), (.9, 3.95, z + 1.6), (.45, .46, .47), 0, .06) for z in (-5, 0, 5)]
for s in (-1, 1):
    k.box((s * 1.425 - .01, 2.95, -L / 2 + .1), (s * 1.425 + .01, 3.2, L / 2 - .1), HJ).box((s * 1.425 - .01, 1.35, -L / 2 + .1), (s * 1.425 + .01, 1.47, L / 2 - .1), HJ)
    for i in range(4):
        z = -7.35 + i * 4.9; k.box((s * 1.43 - .012, 1.05, z - .66), (s * 1.43 + .012, 2.92, z + .66), (.42, .44, .45)); [k.box((s * 1.45 - .01, 1.85, z + o - .24), (s * 1.45 + .01, 2.75, z + o + .24), (1, .97, .88), .9) for o in (-.32, .32)]
        if i < 3: [k.box((s * 1.44 - .012, 1.80, z + 1.05 + j * 1.45), (s * 1.44 + .012, 2.78, z + 2.38 + j * 1.45), (1, .97, .88), .9) for j in range(2)]
for z in (-1, 1): k.box((-1.05, 1.9, z * L / 2 - .02), (1.05, 3.0, z * L / 2 + .02), (.03, .035, .04)); [k.box((s * .95 - .14, 1.2, z * L / 2 - .03), (s * .95 + .14, 1.36, z * L / 2 + .03), (1, .95, .9) if z > 0 else (1, .06, .04), 1) for s in (-1, 1)]
k.selesai('kereta', 1., False)
# ---------- isian trotoar & dinding ----------
k = K(); k.tab((0, 0, 0), (0, .10, 0), .22, GELAP, 10).tab((0, 0, 0), (0, 3.1, 0), .022, PUTIH, 6).tab((0, 3.0, 0), (.62, 3.0, 0), .014, PUTIH, 5)       # bendera nobori
k.loft([[(x, y, .05 * math.sin(y * 3.1) * x / .6 + o) for x, y in ((.03, y0), (.60, y0))] + [(.60, y0, .05 * math.sin(y0 * 3.1) + o + .008), (.03, y0, .008)] for y0, o in ((2.95, 0), (2.3, .01), (1.7, 0), (1.15, -.01))], (.78, .05, .04), .10); [k.box((.18, 1.4 + i * .36, .03), (.46, 1.62 + i * .36, .055), (.9, .88, .82), .12) for i in range(4)]; k.selesai('nobori')
k = K(); [k.box((-.3, .02, -.012), (.3, 1.0, .012), GELAP, 0, 0, Matrix.Translation((0, 0, s * .22)) @ Matrix.Rotation(-s * .21, 4, 'X')) for s in (-1, 1)]; [k.box((-.25, .12, s * .012 - .004), (.25, .94, s * .012 + .004), (1, .82, .5), .55, 0, Matrix.Translation((0, 0, s * .22)) @ Matrix.Rotation(-s * .21, 4, 'X')) for s in (-1, 1)]; [k.box((-.17, .3 + i * .15, s * .02 - .004), (.17, .36 + i * .15, s * .02 + .004), (.25, .05, .03), 0, 0, Matrix.Translation((0, 0, s * .22)) @ Matrix.Rotation(-s * .21, 4, 'X')) for s in (-1, 1) for i in range(4)]; k.selesai('papana')
def sepeda(k, dz, c):
    for x in (-.52, .52):
        P0 = [Vector((x + math.cos(a) * .31, .32 + math.sin(a) * .31, dz)) for a in np.linspace(0, 2 * math.pi, 13)]; [k.tab(a, b, .018, KARET, 4, tutup=False) for a, b in zip(P0, P0[1:])]; [k.tab((x, .32, dz), P0[i], .004, ABU, 3, tutup=False) for i in range(0, 12, 2)]
    for a, b, r in (((-.52, .32), (-.14, .30), .013), ((-.14, .30), (-.24, .78), .016), ((-.14, .30), (.36, .72), .018), ((-.21, .66), (.36, .80), .016), ((-.52, .32), (-.21, .66), .011), ((.52, .32), (.36, .92), .015)): k.tab((*a, dz), (*b, dz), r, c, 5)
    k.box((-.36, .78, dz - .07), (-.12, .84, dz + .07), GELAP, 0, .02).tab((.35, .95, dz - .25), (.35, .95, dz + .25), .013, ABU, 5).box((.42, .66, dz - .15), (.72, .9, dz + .15), (.25, .25, .25)).tab((-.14, .30, dz - .06), (-.14, .30, dz + .06), .07, ABU, 8)
k = K(); [sepeda(k, i * .52 - .78, c) for i, c in enumerate(((.55, .57, .58), (.05, .10, .28), (.45, .05, .05), (.72, .70, .62)))]; k.selesai('sepeda')
k = K(); k.box((-.95, 0, -.27), (.95, .52, .27), (.30, .29, .27), 0, .04).box((-.88, .5, -.2), (.88, .54, .2), (.05, .035, .02)); [k.bola((-.72 + i * .29, .68 + .05 * (i % 2), R.normal(0, .03)), .25, tuple(np.array(hsv(.27, .6, .10 + .05 * R.random()))), kasar=.10) for i in range(6)]; [k.bola((-.8 + i * .115, .86 + R.normal(0, .04), R.normal(0, .12)), .045, hsv(.94 + .1 * R.random(), .55, .85), n=1) for i in range(15)]; k.selesai('pot')
k = K(); [k.bola((x, .24, z), .27, (.10, .11, .13), 0, (1, .95, 1), 2, .06) for x, z in ((-.45, 0), (.02, .12), (.45, -.05))]; k.bola((-.2, .55, 0), .24, (.62, .64, .60), 0, (1, .9, 1), 2, .05); [k.box((.75, i * .29, -.2), (1.25, .27 + i * .29, .2), hsv(q, .75, .5), 0, .015) for i, q in enumerate((.0, .15, .58))]; k.box((-1.2, 0, -.25), (-.75, .4, .15), (.40, .26, .13)).box((-1.15, .4, -.2), (-.8, .72, .12), (.44, .29, .15)); k.selesai('sampah')
k = K()                                               # tangga darurat 4 lantai menempel dinding (dinding di z=0)
BR = (.30, .28, .26)
for f in range(4):
    y = f * 3.4; k.box((-2.1, y + 3.3, .05), (2.1, y + 3.38, 1.25), BR); [k.tab((x, y + 3.38, 1.22), (x, y + 4.4, 1.22), .022, BR, 4) for x in np.linspace(-2.05, 2.05, 9)]; [k.tab((-2.1, y + q, 1.22), (2.1, y + q, 1.22), .022, BR, 4) for q in (3.9, 4.4)]; [k.tab((x, y + 4.4, .05), (x, y + 4.4, 1.22), .022, BR, 4) for x in (-2.08, 2.08)]
    if f: d = 1 if f % 2 else -1; [k.box((d * (-1.35 + i * .27) - .13, y + .1 + i * .29, .15), (d * (-1.35 + i * .27) + .13, y + .13 + i * .29, 1.1), BR) for i in range(11)]; [k.tab((d * -1.45, y, z), (d * 1.5, y + 3.3, z), .045, BR, 4) for z in (.14, 1.12)]
    k.box((-.45, y + 3.40, .0), (.45, y + 5.4, .06), (.42, .44, .43)).box((-.12, y + 5.5, .02), (.12, y + 5.6, .12), (.5, 1, .65), .8) if f < 3 else None
[k.tab((x, 3.3, 1.2), (x, 13.7, 1.2), .05, BR, 5) for x in (-2.08, 2.08)]; k.selesai('tangga', .9, False)
for nm, ca, cb in (('tenda', (.62, .06, .05), (.86, .83, .76)), ('tendahijau', (.06, .24, .17), (.86, .83, .76))):      # tenda bergaris 3,2 m, dinding di z=0
    k = K()
    for i in range(8): x0, x1 = -1.6 + i * .4, -1.2 + i * .4; c = ca if i % 2 == 0 else cb; k.loft([[(x0, .62, 0), (x1, .62, 0), (x1, .60, 0), (x0, .60, 0)], [(x0, .40, .62), (x1, .40, .62), (x1, .38, .62), (x0, .38, .62)], [(x0, .06, 1.15), (x1, .06, 1.15), (x1, .04, 1.15), (x0, .04, 1.15)]], c, .06); k.loft([[(x0, .06, 1.15), (x1, .06, 1.15), (x1, .06, 1.165), (x0, .06, 1.165)], [(x0 + .03, -.16, 1.16), (x1 - .03, -.16, 1.16), (x1 - .03, -.16, 1.175), (x0 + .03, -.16, 1.175)]], c, .06)
    [k.tab((x, -.05, .02), (x, .05, 1.12), .015, ABU, 4) for x in (-1.55, 1.55)]; k.selesai(nm, .8, False)
k = K(); k.tab((0, 0, 0), (.10, 1.9, .05), .15, (.13, .10, .075), 8, .10); A0 = Vector((.10, 1.85, .05))          # pohon yanagi: dahan menjuntai
for i in range(9):
    a = i * .7 + R.normal(0, .15); u = Vector((math.cos(a), 0, math.sin(a))); p = A0 + u * (.7 + .5 * R.random()) + Vector((0, 1.5 + .7 * R.random(), 0)); k.tab(A0, p, .05, (.13, .10, .075), 5, .02)
    for j in range(8):
        b = a + R.normal(0, .55); v = Vector((math.cos(b), 0, math.sin(b))); q = p + v * (.15 + .65 * R.random()) + Vector((0, .35 * R.random(), 0)); n = 5; pj = 1.3 + 1.1 * R.random(); c = hsv(.235 + R.normal(0, .015), .60, .11 + .10 * R.random()); w = Vector((-v.z, 0, v.x)) * (.055 + .05 * R.random()); T0 = [q + v * (.32 * math.sin(t * 1.5)) - Vector((0, pj * t ** 1.25, 0)) for t in np.linspace(0, 1, n)]
        for h, (e, g) in enumerate(zip(T0, T0[1:])):
            t = bmesh.new(); z = [t.verts.new(o) for o in (e - w, e + w, g + w * (1 - .16 * h), g - w * (1 - .16 * h))]; t.faces.new(z); k._masuk(t, c, 0, False)
[k.bola((.10 + math.cos(i * 1.26) * .55, 3.55 + .2 * (i % 2), .05 + math.sin(i * 1.26) * .55), .62, tuple(np.array(hsv(.22, .6, .09))), kasar=.12) for i in range(6)]; k.box((-.6, 0, -.6), (.6, .06, .6), (.10, .07, .05)); k.selesai('yanagi', 1.8)
k = K(); BT = (.62, .57, .47); k.box((-2.6, 0, -2.6), (2.6, 1.2, 2.6), BT, 0, .1).box((-2.1, 1.2, -2.1), (2.1, 5.4, 2.1), BT, 0, .06).box((-2.5, 5.4, -2.5), (2.5, 5.8, 2.5), BT, 0, .08).box((-1.7, 5.8, -1.7), (1.7, 6.9, 1.7), BT, 0, .05)      # menara jam di atap
[k.box((sx * 1.95 - .22, 1.2, sz * 1.95 - .22), (sx * 1.95 + .22, 5.4, sz * 1.95 + .22), BT, 0, .04) for sx in (-1, 1) for sz in (-1, 1)]; k.tab((0, 6.9, 0), (0, 8.8, 0), 1.6, (.12, .20, .16), 8, .15).tab((0, 8.8, 0), (0, 11.4, 0), .06, (.7, .5, .2), 5)
for a in range(4):
    M = Matrix.Rotation(a * math.pi / 2, 4, 'Y'); T_ = lambda p: M @ Vector(p); k.tab(T_((0, 3.3, 2.1)), T_((0, 3.3, 2.2)), 1.45, (.5, .36, .14), 20).tab(T_((0, 3.3, 2.2)), T_((0, 3.3, 2.23)), 1.28, (1, .9, .68), 20, e=1)
    for i in range(12): b = i * math.pi / 6; k.tab(T_((math.sin(b) * 1.0, 3.3 + math.cos(b) * 1.0, 2.24)), T_((math.sin(b) * 1.18, 3.3 + math.cos(b) * 1.18, 2.24)), .035, GELAP, 3)
    k.tab(T_((0, 3.3, 2.26)), T_((-.52, 3.75, 2.26)), .06, GELAP, 4).tab(T_((0, 3.3, 2.26)), T_((.35, 4.22, 2.26)), .045, GELAP, 4)
k.selesai('jamkota', 2, False)
# ---------- menara merah-putih 333 m ----------
k = K(); ORA, PTH = (.80, .16, .035), (.86, .80, .70); hw = lambda y: 39 * math.exp(-y / 58) + 2.6 * (1 - y / 420); warna = lambda y: ORA if y < 100 or int((y - 100) / 26) % 2 else PTH; Yy = [0, 16, 32, 48, 64, 80, 96, 110, 124, 137, 150, 163, 176, 189, 202, 214, 226, 238, 250]
for a, b in zip(Yy, Yy[1:]):
    ha, hb, c = hw(a), hw(b), warna(a + 1); t = .95 - a / 400
    for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        P1, P2, Q1, Q2 = Vector((sx * ha, a, sz * ha)), Vector((sx * hb, b, sz * hb)), Vector((-sz * ha, a, sx * ha)), Vector((-sz * hb, b, sx * hb)); k.tab(P1, P2, t * 1.25, c, 4, e=.34, tutup=False); k.tab(P2, Q2, t * .55, c, 4, e=.34, tutup=False)
        if a >= 32: k.tab(P1, Q2, t * .42, c, 3, e=.30, tutup=False); k.tab(Q1, P2, t * .42, c, 3, e=.30, tutup=False)
        else: k.tab(P1, (P2 + Q2) / 2, t * .5, c, 3, e=.30, tutup=False); k.tab(Q1, (P2 + Q2) / 2, t * .5, c, 3, e=.30, tutup=False)
        if a < 80:                                    # kaki rangka: rusuk dalam
            P3, P4 = P1 * .80, P2 * .80; P3.y, P4.y = a, b; k.tab(P3, P4, t * .7, c, 4, e=.30, tutup=False); k.tab(P1, P4, t * .35, c, 3, e=.30, tutup=False); k.tab(P3, P2, t * .35, c, 3, e=.30, tutup=False)
for i in range(1, 10):                                # lengkung di antara kaki
    for u in ((1, 0), (0, 1)):
        for s in (-1, 1): f = lambda t: Vector(((-1 + 2 * t) * hw(34) * .86 if u[0] else s * hw(33 * math.sin(math.pi * t)), 33 * math.sin(math.pi * t), (-1 + 2 * t) * hw(34) * .86 if u[1] else s * hw(33 * math.sin(math.pi * t)))); k.tab(f((i - 1) / 9), f(i / 9), .5, ORA, 4, e=.3, tutup=False)
k.box((-9.5, 143, -9.5), (9.5, 145, 9.5), PTH, .4, .5).box((-10, 145, -10), (10, 148.6, 10), (1, .86, .62), .9, .4).box((-9.7, 148.6, -9.7), (9.7, 150, 9.7), PTH, .5, .4).box((-10, 150, -10), (10, 153.6, 10), (1, .86, .62), .9, .4).box((-9.4, 153.6, -9.4), (9.4, 156, 9.4), PTH, .5, .6); [k.box((s * 10.02 - .05 if u else -10, y, -10 if u else s * 10.02 - .05), (s * 10.02 + .05 if u else 10, y + .25, 10 if u else s * 10.02 + .05), PTH, .3) for s in (-1, 1) for u in (0, 1) for y in (146.6, 151.6)]
k.tab((0, 246, 0), (0, 249, 0), 4.2, PTH, 12, 5.2, e=.45).tab((0, 249, 0), (0, 252.4, 0), 5.2, (1, .86, .62), 12, e=.9).tab((0, 252.4, 0), (0, 254, 0), 5.2, PTH, 12, 3.6, e=.45); [k.tab((0, a, 0), (0, b, 0), r, c, 6, r2, e=.4) for a, b, r, r2, c in ((254, 270, 1.6, 1.5, ORA), (270, 286, 1.5, 1.3, PTH), (286, 302, 1.2, 1.0, ORA), (302, 318, .9, .7, PTH), (318, 333, .6, .3, ORA))]; k.bola((0, 333, 0), 1.0, (1, .05, .03), 1).box((-26, 0, -20), (26, 14, 20), (.5, .48, .45), 0, .4).box((-24, 2, 20), (24, 12, 20.2), (1, .85, .6), .7); k.selesai('menara', 6, False)
# ---------- Odaiba: palem, bianglala, bola gedung TV, perahu ----------
k = K(); BT_ = [Vector((.35 * math.sin(t * 1.2), t * 6.6, 0)) for t in np.linspace(0, 1, 7)]; [k.tab(p_, q_, .21 - .012 * i, (.23, .17, .115) if i % 2 else (.19, .14, .09), 7, .23 - .012 * (i + 1), tutup=False) for i, (p_, q_) in enumerate(zip(BT_, BT_[1:]))]; TP = BT_[-1]; k.bola(TP, .32, (.16, .12, .06), kasar=.05)
for i in range(17):
    a = i * 2.4 + R.normal(0, .12); u = Vector((math.cos(a), 0, math.sin(a))); w = Vector((-u.z, 0, u.x)); naik = (.75, .35, .05)[i % 3] + R.normal(0, .06); pj = 2.5 + .5 * R.random(); T0 = [TP + u * (pj * t) + Vector((0, naik * pj * t - 1.45 * pj * t * t * .62, 0)) for t in (0, .22, .48, .75, 1)]; c = hsv(.26 + R.normal(0, .012), .62, .11 + .08 * R.random())
    for h, (e, g) in enumerate(zip(T0, T0[1:])):
        la, lb = (.10, .36, .42, .30)[h], (.36, .42, .30, .03)[h]
        for sg_ in (-1, 1): t = bmesh.new(); z = [t.verts.new(o) for o in (e, e + w * sg_ * la - Vector((0, la * .55, 0)), g + w * sg_ * lb - Vector((0, lb * .55, 0)), g)]; t.faces.new(z if sg_ > 0 else z[::-1]); k._masuk(t, tuple(v * (1 if sg_ > 0 else .8) for v in c), 0, False)
k.box((-.6, 0, -.6), (.6, .08, .6), (.10, .07, .05)); k.selesai('palem', 1.8)
k = K(); RD, NG = 46., 32; LK = lambda a, r, z: Vector((math.sin(a) * r, math.cos(a) * r, z)); PTH = (.80, .82, .84)      # roda, pusat di (0,0,0)
for i in range(NG * 2):
    a, b = i * math.pi / NG, (i + 1) * math.pi / NG
    for z in (-1.6, 1.6): k.tab(LK(a, RD - 2, z), LK(b, RD - 2, z), .28, PTH, 4, tutup=False)
    if i % 2 == 0: k.tab(LK(a, RD - 2, -1.6), LK(a, RD - 2, 1.6), .16, PTH, 4, tutup=False); k.tab(LK(a, RD - 7, 0), LK(a + 2 * math.pi / NG, RD - 7, 0), .2, PTH, 4, tutup=False)
for i in range(NG):
    a = i * 2 * math.pi / NG; [k.tab(LK(a, 1.6, z * 1.6), LK(a, RD - 2, z), .11, PTH, 3, tutup=False) for z in (-1.6, 1.6)]
    if i % 2 == 0: [k.tab(LK(a, r0, 1.75), LK(a, r1, 1.75), .17, hsv(h_, .75, 1.), 3, e=1, tutup=False) for r0, r1, h_ in ((5, 16, .92), (17, 28, .58), (29, 42, .50))]
    [k.box((LK(a, RD + 1.1, 0) - Vector((.95, 1.15, .95)))[:], (LK(a, RD + 1.1, 0) + Vector((.95, .1, .95)))[:], hsv((i % 8) / 8, .72, .62), 0, .15), k.box((LK(a, RD + 1.1, 0) + Vector((-.88, .08, -.88)))[:], (LK(a, RD + 1.1, 0) + Vector((.88, 1.0, .88)))[:], (.9, .92, .95), .35, .12)]
for i in range(72): a = i * math.pi / 36; k.bola(LK(a, RD - 2, 1.95), .30, hsv(.90 + .25 * math.sin(a) ** 2 if i % 3 else .13, .6, 1.), 1, n=0) if i % 1 == 0 else None
k.tab((0, 0, -3.2), (0, 0, 3.2), 2.1, PTH, 12).tab((0, 0, 3.2), (0, 0, 3.4), 1.6, (1, .55, .8), 12, e=1).tab((0, 0, -3.4), (0, 0, -3.2), 1.6, (1, .55, .8), 12, e=1); k.selesai('bianglala', 2, False)
k = K()                                               # kaki & peron bianglala, tanah y=0, poros y=52
for z in (-1, 1):
    for x in (-1, 1): k.tab((x * 19, 0, z * 9), (0, 52, z * 3.6), 1.0, PTH, 8, .7); k.box((x * 19 - 2, 0, z * 9 - 2), (x * 19 + 2, 1.2, z * 9 + 2), (.4, .4, .4), 0, .1)
    k.tab((-10.3, 24, z * 6.5), (10.3, 24, z * 6.5), .5, PTH, 6)
k.box((-13, 0, -6.5), (13, 1.6, 6.5), (.36, .37, .39), 0, .15).box((-12, 1.6, 3.2), (12, 5.2, 6), (.55, .57, .6), 0, .1).box((-11.4, 2.1, 6), (11.4, 4.4, 6.06), (1, .84, .6), .8).box((-13, 5.2, 2.6), (13, 5.5, 7.4), (.75, .1, .25), 0, .05); [k.box((-12.8 + i * 3.2, 5.52, 7.2), (-10.4 + i * 3.2, 5.9, 7.4), hsv(i / 8, .7, 1.), 1) for i in range(8)]; k.selesai('bianglalakaki', 3)
k = K(); TI = (.56, .57, .60); t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=28, v_segments=18, radius=13.); k._masuk(t, TI, 0, True)      # bola titanium raksasa
for i in range(28): a = i * math.pi / 14; k.box((math.cos(a) * 13.06 - .5, -.75, math.sin(a) * 13.06 - .5), (math.cos(a) * 13.06 + .5, .75, math.sin(a) * 13.06 + .5), (1, .88, .66), .85, 0)
[k.tab((0, y, 0), (0, y + .18, 0), r, (.30, .31, .33), 28) for y, r in ((2.0, 13.0), (-2.2, 13.0), (7.2, 10.95), (-7.2, 10.95))]; k.selesai('bolatv', 4, False)
k = K(); HL = (.045, .035, .03)                       # perahu makan malam dengan lampion
k.loft([[(x * w, y, z) for x, y in ((-1, yb + .5), (-.72, .0), (.72, .0), (1, yb + .5))] for z, w, yb in ((-9, 1.4, .8), (-6, 2.1, .5), (4, 2.2, .5), (8, 1.4, .9), (10, .25, 1.6))], HL); k.box((-1.8, 1.0, -7), (1.8, 2.5, 5.5), (1, .80, .50), .75).box((-2.2, 2.5, -7.6), (2.2, 2.75, 6.2), (.10, .055, .04), 0, .08); [k.box((s_ * 1.8 - .04, 1.0, -7 + i * 1.56 - .06), (s_ * 1.8 + .04, 2.5, -7 + i * 1.56 + .06), HL) for s_ in (-1, 1) for i in range(9)]; [k.bola((s_ * 2.15, 2.2, -7 + i * 1.2), .24, (1, .16, .06), 1, (1, 1.2, 1)) for s_ in (-1, 1) for i in range(11)]; k.selesai('perahu', 1., False)
hdr, raw, off = {}, [], 0
for n, (v, f) in P.items():
    sc = 32000 / np.abs(v[:, :3]).max(); b = [np.round(v[:, :3] * sc).astype('<i2'), np.round(v[:, 3:6] * 127).astype('i1'), np.round(v[:, 6:10] * 255).astype('u1'), f.astype('<u2').reshape(-1)]; e = []
    for a in b: q = a.tobytes(); q += b'\0' * (-len(q) % 4); e.append([off, a.size]); raw.append(q); off += len(q)
    hdr[n] = dict(b=e, s=float(1 / sc), nv=len(v), nt=len(f))
j = json.dumps(hdr, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); z = zlib.compress(len(j).to_bytes(4, 'little') + j + b''.join(raw), 9); open(sys.argv[1], 'wb').write(z); print(len(z) // 1024, 'KB')
if len(sys.argv) > 2:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; x = 0; PILIH = sys.argv[3].split(',') if len(sys.argv) > 3 else list(P); P = {n: P[n] for n in PILIH}; mt = bpy.data.materials.new('v'); mt.use_nodes = True; t = mt.node_tree; vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'c'; g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2; t.links.new(vc.outputs[0], g.inputs[0]); b = t.nodes['Principled BSDF']; t.links.new(g.outputs[0], b.inputs['Base Color']); t.links.new(g.outputs[0], b.inputs['Emission Color']); t.links.new(vc.outputs[1], b.inputs['Emission Strength'])
    for i, (n, (v, f)) in enumerate(P.items()):
        me = bpy.data.meshes.new(n); w = np.ptp(v[:, 0]) + 1.2 if n != 'kereta' else 6; me.from_pydata(v[:, [0, 2, 1]].tolist(), [], f[:, ::-1].tolist()); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', v[:, 6:10].astype('f4').ravel()); me.materials.append(mt); o = bpy.data.objects.new(n, me); s.collection.objects.link(o); r = i // 8; o.rotation_euler[2] = math.pi + (.7 if n in ('taksi', 'van', 'kereta', 'vending') else .3); o.location = ((i % 8) * 5.5, -r * 9 + 9, 0)
        if n == 'kereta': o.location = (30, 22, 0)
        if n == 'menara': o.location = (-40, 260, 0)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = (19, -34, 14); c.rotation_euler = (math.radians(74), 0, 0); c.data.lens = 34; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .65, 1); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 2; l.rotation_euler = (.7, .4, 0); s.collection.objects.link(l); s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1500, 700; s.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)
