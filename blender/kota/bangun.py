"""Membangun satu zona dari data Overture/OpenStreetMap: python bangun.py <shibuya|ginza|odaiba> <data.pkl> <papan.json> <keluaran.bin> [denah.png]
Sumbu game: x = kanan peta, z = bawah peta, y = atas, meter. Peta dipadatkan, jalan dilebarkan.
Warna titik gedung = warna bahan saja; cahaya malam & bayangan matahari senja ada di dua gambar (-cahaya, -senja)."""
import pickle, json, os, sys, zlib, math, numpy as np, shapely, shapely.ops; from shapely.geometry import *; from shapely.ops import unary_union, linemerge; from shapely import STRtree, affinity; from collections import defaultdict
from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
ZN = sys.argv[1]; PKL, PAPAN, OUT = sys.argv[2:5]; R = np.random.default_rng(8)
ZONA = {
  'shibuya': dict(sk=.85, wil=(-372, -398, 290, 335), lebar=dict(trunk=8.4, primary=6.6, tertiary=6.9), pilih={'夢二通り', '神宮通り'}, lurus=(), bulat=((-2, 0, 21), (-12, -6, 17)), pusat=(-2, 0), rp=32, zebra=21, matahari=(None, 15), layar=6, tegak=.8,
     gaya=([7, 2, 6, 0, 12, 14, 16, 18], [0, 2, 5, 7, 10, 6, 15], [4, 1, 13, 5, 10, 4, 11, 12, 1]), toko=([.10, .15, .11, .09, .08, .04, .11, .05, .03, .08, .07, .02, .01, .01, .02, .03])),
  # Ginza: kisi jalan diputar 49,6 derajat supaya Chuo-dori sejajar sumbu x; ujung kiri mengarah ke Tokyo Tower
  'ginza': dict(sk=.8, wil=(-345, -238, 345, 236), lebar=dict(trunk=8.6, primary=8.2, secondary=7.4), pilih={'並木通り', 'みゆき通り', '松屋通り', '銀座柳通り', '交詢社通り'}, lurus=(('x', -262), ('x', -138), ('x', 121), ('x', 383), ('y', 138)), bulat=((3, 0, 15),), pusat=(3, 0), rp=0, zebra=32, matahari=(math.pi - .06, 15), layar=3, tegak=.45,
     gaya=([2, 16, 17, 18, 15, 7, 0, 9], [15, 18, 16, 2, 17, 5, 0, 11], [10, 5, 17, 15, 4, 18, 11, 1, 16]), toko=([.05, .06, .10, .02, .01, .02, .08, .07, .02, .08, .06, .01, .14, .10, .08, .10])),
  # Odaiba: tepi laut, data dirapikan alat/susun_odaiba.py. Lapangan = parkiran luas untuk drift; hijau = taman; laut di utara
  'odaiba': dict(sk=.62, wil=(-420, -300, 420, 300), lebar=dict(trunk=12.5, primary=9., secondary=9.4, tertiary=7.2), pilih=(), lurus=(), bulat=((-14, -127, 14), (345, -35, 19), (-364, 251, 13), (345, 244, 13)), pusat=(-14, -127), rp=0, zebra=30, matahari=(None, 14), layar=2, tegak=.25,
     gaya=([2, 9, 16, 7, 18, 15, 17], [2, 5, 0, 15, 18, 16], [10, 5, 1, 13, 4, 11]), toko=([.06, .05, .10, .04, .02, .02, .08, .08, .03, .08, .06, .02, .12, .10, .08, .06]),
     lapangan=((96, 40, 304, 132),), petak=200, mono=[(-352, -122), (-231, -125), (-14, -127), (122, -127.5), (258, -128), (300, -131), (327, -142)],
     isi=((-345, 40, -215, 130), (-345, 262, -80, 300), (-30, 262, 420, 300), (372, -120, 420, -62), (372, 100, 420, 225), (20, -108, 90, -58)),
     pantai=[(-960, -36), (-640, -34), (-408, -58), (-398, -130), (-396, -188), (-372, -224), (-300, -236), (-150, -233), (0, -238), (150, -235), (226, -240), (244, -262), (250, -306), (320, -312), (900, -312)]),
}[ZN]; SBY, GNZ, ODB = (ZN == v for v in ('shibuya', 'ginza', 'odaiba')); PINTU = json.load(open(__file__.rsplit('/', 1)[0] + '/dunia.json' if '/' in __file__ else 'dunia.json'))['zona'][ZN]['pintu']; SK = ZONA['sk']; D = pickle.load(open(PKL, 'rb')); AT = json.load(open(PAPAN))
game = lambda g: affinity.affine_transform(g, [SK, 0, 0, -SK, 0, 0]); polys = lambda g: [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > .01]
WIL = box(*ZONA['wil']); PUSAT = Point(*ZONA['pusat'])                       # wilayah main (sudah berskala game: z = -utara)
# ---------- jalan ----------
seg = [dict(s, g=game(s['g'])) for s in D['segment']]; darat = [s for s in seg if s['s'] == 'road' and ('is_tunnel' not in s['fl'] or s['c'] == 'trunk')]
PILIH = ZONA['pilih']; jl = []
def sejajar(s):                                       # ruas jalan kecil yang berada di garis kisi pilihan
    if s['c'] not in ('unclassified', 'residential', 'tertiary'): return False
    b = s['g'].bounds; w, h = (b[2] - b[0]) / SK, (b[3] - b[1]) / SK; c = s['g'].centroid; return any((h > w * 2 and abs(c.x / SK - v) < 17) if a == 'x' else (w > h * 2 and abs(-c.y / SK - v) < 12) for a, v in ZONA['lurus'])
def lorong(P, a, b, w=None):                           # petak lurus di pintu, dari a m (dalam = negatif) sampai b m ke luar
    d, k = np.array([math.sin(P['yaw']), math.cos(P['yaw'])]), w or P['w']; n = np.array([-d[1], d[0]]); o = np.array([P['x'], P['z']]); return Polygon([o + d * a - n * k, o + d * b - n * k, o + d * b + n * k, o + d * a + n * k])
LUARP = unary_union([lorong(P, -20, 40) for P in PINTU.values()]).intersection(WIL.buffer(12, join_style='mitre')).difference(WIL); MULUT = unary_union([lorong(P, -20, 60, P['w'] + .6) for P in PINTU.values()]).difference(WIL.buffer(-2.2))
LAUT = Polygon([*ZONA['pantai'], (900, -860), (-960, -860)]) if ODB else Polygon(); PASIR = LAUT.buffer(15).difference(LAUT.buffer(-2.5)).intersection(box(-345, -262, 222, -190)) if ODB else Polygon()      # pantai landai
for s in darat:
    if not s['g'].intersects(WIL) or 'is_link' in s['fl'] and s['c'] != 'tertiary': continue
    w = ZONA['lebar'].get(s['c']) or (6. if s['n'] in PILIH or sejajar(s) else None)
    if w and s['g'].intersection(WIL).length > 4: jl.append((s['g'].intersection(WIL.buffer(6)), w, s))
sumbu = unary_union([g for g, w, s in jl]); jalan = unary_union([g.buffer(w) for g, w, s in jl] + [Point(x, z).buffer(q) for x, z, q in ZONA['bulat']] + [lorong(P, -26, 20) for P in PINTU.values()] + [box(*v).buffer(-6).buffer(6) for v in ZONA.get('lapangan', ())]); jalan = jalan.buffer(8).buffer(-8).buffer(-1.5).buffer(1.5)
jalan = unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 70]) for p in polys(jalan)]); jalan = max(polys(jalan), key=lambda p: p.area).simplify(.12); jalan = jalan.intersection(WIL); jalan = max(polys(jalan), key=lambda p: p.area); jalan = max(polys(unary_union([jalan, LUARP.buffer(.05)])), key=lambda p: p.area)
print('jalan', round(jalan.area), 'm2, sumbu', round(sumbu.length), 'm')
# ---------- jalan layang & rel ----------
tolL = [s['g'] for s in darat if s['c'] == 'motorway' and s['g'].intersects(WIL)] if SBY else [LineString(ZONA['mono'])] if ODB else [s['g'] for s in darat if s['n'] == '昭和通り' and s['g'].intersects(WIL)]      # Ginza: tol layang C1 dipindah ke atas Showa-dori
tol = unary_union([g.intersection(WIL.buffer(60)).buffer(4.6 if SBY else 3.4 if ODB else 5.2) for g in tolL]).buffer(4.2).buffer(-4.2)
relL = [s for s in seg if s['s'] == 'rail' and s['c'] != 'subway' and 'is_tunnel' not in s['fl'] and 'is_underground' not in s['fl'] and s['g'].intersects(box(20, -500, 200, 420)) and abs(s['g'].bounds[3] - s['g'].bounds[1]) > abs(s['g'].bounds[2] - s['g'].bounds[0]) * 1.2]
rel = unary_union([s['g'].intersection(WIL.buffer(50)).buffer(2.4) for s in relL]).buffer(2.5).buffer(-2.5); rel = unary_union([p for p in polys(rel) if p.area > 900]) if SBY else Polygon()
# ---------- gedung ----------
HALANG = unary_union([lorong(P, 8, 420 if ODB or n == 'tenggara' else 70, P['w'] + 9) for n, P in PINTU.items()])      # jalur keluar menuju tol: tanpa gedung
KORF = __file__.rsplit('/', 1)[0] + '/koridor.json'
if os.path.exists(KORF): HALANG = unary_union([HALANG, *(Polygon(c).buffer(0) for c in json.load(open(KORF)).get(ZN, []))]).difference(WIL.buffer(-3))      # jalur jalan penghubung (tol.py)
sisi = jalan.buffer(3.3, join_style='mitre', mitre_limit=1.5); G = []
for b in D['building']:
    g = game(b['g']).buffer(0)
    for p in polys(g):
        if p.distance(WIL) > 330 or p.intersects(LAUT) or p.intersects(HALANG) or GNZ and (p.bounds[0] > 400 or p.bounds[1] > 345): continue
        if p.intersects(rel.buffer(1)) and p.intersection(rel).area > .35 * p.area: continue
        dekat = p.distance(jalan) < 70 and p.intersects(WIL.buffer(40)); q = p.difference(sisi).difference(rel.buffer(1.2)) if dekat else p
        for r in polys(q.buffer(-.6, join_style='mitre').buffer(.6, join_style='mitre')):
            if r.area < 26: continue
            r = Polygon(r.exterior).simplify(.45 if dekat else 1.5); r = shapely.geometry.polygon.orient(r, 1.)
            c = r.centroid; d = c.distance(PUSAT); a = p.area / SK ** 2; h = b['h'] or (b['fl'] * 3.4 + 1.5 if b['fl'] else None); tahu = h is not None
            if h is None: f = 3 + min(6, a / 90) + (2.5 if d < 260 else 0) + R.normal(0, 1.2); f = f if p.distance(jalan) < 25 else f * .8; h = max(2, round(f)) * 3.4
            G.append(dict(g=r, h=max(7.6, h), n=b['n'] or '', a=a, d=d, dekat=dekat, tahu=tahu))
G = [b for b in G if b['dekat'] or b['h'] > 38]; T = STRtree([b['g'] for b in G])
# buang tumpang tindih: yang kecil di dalam yang besar
mati = set()
for i, b in enumerate(G):
    for j in T.query(b['g']):
        if j != i and j not in mati and i not in mati and G[j]['g'].intersection(b['g']).area > .6 * b['g'].area and (G[j]['a'], j) > (b['a'], i) and b['h'] <= G[j]['h'] + 3: mati.add(i)
G = [b for i, b in enumerate(G) if i not in mati]
# bawah rel jadi deretan toko; bagian di atas jalan tetap terbuka
for p in polys(rel.difference(sisi.buffer(1.5)).intersection(WIL.buffer(30))):
    if p.area > 120: G.append(dict(g=shapely.geometry.polygon.orient(Polygon(p.exterior).simplify(.4), 1.), h=5.3, n='rel', a=p.area, d=0, dekat=True, tahu=True))
# lahan kosong di data (stasiun, proyek) diisi gedung supaya jalan tidak bolong
ada = unary_union([b['g'].buffer(1.2) for b in G]); lahan = jalan.buffer(52).intersection(WIL.buffer(10)).difference(sisi.buffer(.4)).difference(ada).difference(rel.buffer(1.4)); lahan = lahan.buffer(-3.6, join_style='mitre').buffer(3.6, join_style='mitre'); ni = 0
lahan = lahan.difference(HALANG); lahan = lahan.intersection(unary_union([box(*v) for v in ZONA['isi']])) if ODB else lahan
for p in polys(lahan):
    if p.area < 90: continue
    m = p.minimum_rotated_rectangle; c = list(m.exterior.coords); a = math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]); o = p.centroid; q = affinity.rotate(p, -math.degrees(a), origin=o); x0, z0, x1, z1 = q.bounds; nx, nz = max(1, round((x1 - x0) / 23)), max(1, round((z1 - z0) / 21))
    for i in range(nx):
        for j in range(nz):
            k = q.intersection(box(x0 + (x1 - x0) * i / nx + .25, z0 + (z1 - z0) * j / nz + .25, x0 + (x1 - x0) * (i + 1) / nx - .25, z0 + (z1 - z0) * (j + 1) / nz - .25)).buffer(-1.8, join_style='mitre').buffer(1.8, join_style='mitre')
            for u in polys(affinity.rotate(k, math.degrees(a), origin=o)):
                if u.area > 40: G.append(dict(g=shapely.geometry.polygon.orient(Polygon(u.exterior).simplify(.4), 1.), h=3.4 * int(R.integers(5, 13)), n='isi', a=float(R.choice([400, 700, 1600])), d=200, dekat=True, tahu=False)); ni += 1
print('gedung pengisi', ni)
G = [b for b in G if max(abs(v) for v in b['g'].bounds) < 645]          # posisi disimpan int16 per 2 cm: lebih dari 655 m akan melipat
# tabung menara di ujung segitiga Dogenzaka/Bunkamura (posisi gedung silinder yang terkenal)
def tabung(x, z, r, h): return dict(g=shapely.geometry.polygon.orient(Point(x, z).buffer(r, quad_segs=5), 1.), h=h, n='tabung', a=2000, d=0, dekat=True, tahu=True)
ujung = min((b for b in G if b['dekat'] and '109' in b['n']), key=lambda b: b['g'].distance(Point(-85, 0)), default=None)
if GNZ:                                               # dua gedung sudut perempatan utama: menara jam batu dan silinder kaca
    s_ = min((b for b in G if b['dekat'] and b['g'].area < 160), key=lambda b: b['g'].centroid.distance(Point(-27 * SK, -25 * SK))); G.remove(s_); G.append(tabung(s_['g'].centroid.x, s_['g'].centroid.y, 7.2, 46)); JAMB = min((b for b in G if b['dekat'] and b['g'].area > 260), key=lambda b: b['g'].distance(Point(33 * SK, -28 * SK))); JAMB.update(h=30, st0=15)
if ujung is not None: e = min(ujung['g'].exterior.coords, key=lambda p: math.hypot(p[0] + 60, p[1])); c = ujung['g'].centroid; u = np.array([c.x - e[0], c.y - e[1]]); u /= np.linalg.norm(u); G.append(tabung(e[0] + u[0] * 5.5, e[1] + u[1] * 5.5, 5.8, 36)); ujung['g'] = max(polys(ujung['g'].difference(G[-1]['g'].buffer(-.5))), key=lambda p: p.area); ujung['h'] = max(ujung['h'], 30)
ged = unary_union([b['g'] for b in G if b['dekat']]); T = STRtree([b['g'] for b in G]); print('gedung', len(G), 'dekat', sum(b['dekat'] for b in G))
# ---------- daerah yang bisa dilewati mobil ----------
lapang = jalan.buffer(13).difference(ged.buffer(.25)).intersection(WIL.buffer(-1)); lapang = lapang.buffer(-1.7).buffer(1.7); lapang = unary_union([p for p in polys(lapang) if p.intersects(jalan)]); main = unary_union([unary_union([jalan.buffer(3.2).difference(ged.buffer(.02)), lapang]).intersection(WIL.buffer(-1)).difference(LAUT.buffer(3.5)).difference(PASIR.buffer(.7)), LUARP.buffer(.05), *(lorong(P, -20, 20).intersection(WIL.buffer(1)) for P in PINTU.values())]); main = max(polys(main), key=lambda p: p.area)
# tiang penyangga jalan tol di median
tiang = []; poros = LineString([(p.x, p.y) for p in [tol.intersection(LineString([(x, -500), (x, 500)])).centroid for x in np.arange(WIL.bounds[0] + 1, WIL.bounds[2] + 1, 6)] if not p.is_empty]); 
for d in np.arange(10, poros.length, 27.):
    p = poros.interpolate(d); q = poros.interpolate(d + .5); a = math.atan2(q.y - p.y, q.x - p.x)
    if WIL.contains(p) and p.distance(ged) > 1 and p.distance(MULUT) > 26 and not (ODB and (abs(p.x + 14) < 17 or abs(p.x - 122) < 15 or abs(p.x - 258) < 15 or abs(p.x + 231) < 15 or p.x > 318)): tiang.append((p.x, p.y, a))
main = main.difference(unary_union([affinity.rotate(box(x - 1.5, z - 1.1, x + 1.5, z + 1.1), math.degrees(a), origin=(x, z)) for x, z, a in tiang]))
# ---------- keluaran mesh ----------
V = defaultdict(list); I = defaultdict(list)          # per bahan
def quad(m, p, n, uv, lay, seed, col, grp):          # p: 4 titik berlawanan jarum jam dilihat dari luar
    b = len(V[m]); [V[m].append((*q, *t, *n, lay, *c, seed)) for q, t, c in zip(p, uv, col)]; I[m].append((grp, b))
PT = ZONA.get('petak', 75)
def petak(x, z): return int((x + 700) // PT) * 100 + int((z + 700) // PT)
def acak(*a): return (hash(tuple(round(v, 2) if isinstance(v, float) else v for v in a)) & 0xffff) / 65535
# ---------- papan & lampu ----------
sumber = []                                          # (x, z, warna, kuat, jangkau) untuk lightmap
W_ = lambda n: AT[n]; sg = lambda p, n, ur, c, g, an=0: quad('papan', p, n, ur, an, int(min(255, g * 80)), [c] * 4, petak(p[0][0], p[0][2]))
def uvr(n, m=2): x, y, w, h, g = AT[n]; a, b, c, d = (x + m) / 2048, (x + w - m) / 2048, (y + h - m) / 2048, (y + m) / 2048; return [(a, c), (b, c), (b, d), (a, d)], g
atl = np.asarray(Image.open(PAPAN.replace('.json', '.png')).convert('RGB'), 'f4') / 255; rata = {n: atl[y:y + h, x:x + w].reshape(-1, 3).mean(0) for n, (x, y, w, h, g) in AT.items()}
putih = (255, 255, 255)
def papanrata(cx, y0, cz, w, h, n, nama, an=0, gain=1.): # menghadap n
    t = (-n[1], n[0]); a, b = (cx + t[0] * w / 2, cz + t[1] * w / 2), (cx - t[0] * w / 2, cz - t[1] * w / 2); uv, g = uvr(nama); sg([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + h, b[1]), (a[0], y0 + h, a[1])], (n[0], 0, n[1]), uv, putih, g * gain, an)
def kotakpolos(cx, y0, cz, w, h, dpt, n, col, lay=14, grp=None, bawah=True, nemp=False):
    """Balok menempel dinding: muka, dua sisi, bawah."""
    t = (-n[1], n[0]); A = np.array([cx + t[0] * w / 2, cz + t[1] * w / 2]); Bq = np.array([cx - t[0] * w / 2, cz - t[1] * w / 2]); o = np.array(n) * dpt; g = grp or petak(cx, cz); c4 = [col] * 4; P = lambda q, y: (q[0], y, q[1]); y1 = y0 + h; uq = [(0, 0), (w / 3.2, 0), (w / 3.2, h / 3.4), (0, h / 3.4)]
    quad('kota', [P(A + o, y0), P(Bq + o, y0), P(Bq + o, y1), P(A + o, y1)], (n[0], 0, n[1]), uq, lay, 0, c4, g); quad('kota', [P(A, y0), P(A + o, y0), P(A + o, y1), P(A, y1)], (t[0], 0, t[1]), uq, lay, 0, c4, g); quad('kota', [P(Bq + o, y0), P(Bq, y0), P(Bq, y1), P(Bq + o, y1)], (-t[0], 0, -t[1]), uq, lay, 0, c4, g)
    if bawah: cb = [tuple(int(v * .8) for v in col)] * 4; quad('kota', [P(A, y0), P(Bq, y0), P(Bq + o, y0), P(A + o, y0)], (0, -1, 0), uq, lay, 0, cb, g)
# ---------- lightmap (dua tahap: kumpulkan sumber dulu) ----------
BX0, BZ0, BX1, BZ1 = (int(v) for v in WIL.buffer(12, join_style='mitre').bounds); LM = 2048; px = (BX1 - BX0) / LM; pz = (BZ1 - BZ0) / LM
props = defaultdict(list); PR = lambda k, x, z, a=0., y=0., s=1.: props[k].append((round(x, 2), round(y, 2), round(z, 2), round(a, 3), round(s, 2)))
tinggi_awal = {}; dinding = []
hj = shapely.prepared.prep(main.buffer(1.2)); mj = main
for bi, b in enumerate(G):
    P = np.array(b['g'].exterior.coords)[:-1]; n = len(P); lt = max(1, round((b['h'] - 4.2) / 3.4)) if b['n'] != 'rel' else 0; b['lt'] = lt; b['top'] = 4.2 + lt * 3.4 if lt else 5.3; c = b['g'].centroid; h = b['top']; a = b['a']; r = R.random()
    st = (9 if r < .55 else 2) if h > 75 else (lambda Z: Z[int(r * len(Z))])(ZONA['gaya'][0 if a > 1500 else 1 if a > 480 else 2]) if b['dekat'] else [0, 9, 2, 3][int(r * 4)]
    if SBY and b['dekat'] and a < 700 and P[:, 0].mean() < -150 and P[:, 1].mean() > -40 and r < .5: st = 11 if r < .25 else 3
    if b['n'] == 'tabung': st = 7 if SBY else 17
    if b['n'].startswith('tv'): st = 0
    st = b.get('st0', st)
    if st == 6 and (b['d'] < 230 or R.random() < .4): st = [7, 0, 12, 2, 5][int(R.random() * 5)]
    b['st'] = st; b['warna'] = {7: (.95, .94, .92), 6: (.8, .8, .85), 12: (1, 1, 1), 13: (1, 1, 1), 15: (1.02, .97, .88), 16: (1, 1, 1), 17: (1, 1, 1), 18: (1, .98, .94)}.get(st) or tuple(np.clip(np.array([.92, .90, .87]) * (.75 + .4 * R.random()) + R.normal(0, .035, 3), .45, 1.1)); b['seed'] = int(R.integers(1, 255)); b['toko'] = None; b['warna'] = (.92, .97, 1.08) if b['n'].startswith('tv') else b['warna']
    for i in range(n):                                # searah: orient ccw di (x,z) -> normal luar = (dz,-dx)
        p, q = P[i], P[(i + 1) % n]; L = math.hypot(*(q - p))
        if L < .25: continue
        t = (q - p) / L; no = np.array([t[1], -t[0]]); mid = (p + q) / 2; y0 = 0.
        hs = []
        for f in (.12, .5, .88):
            o = p + (q - p) * f + no * .7; m = [G[j]['g'].contains(Point(*o)) and j != bi and G[j].get('h', 0) for j in T.query(Point(*o))]; hs.append(max([v for v in m if v], default=0))
        y0 = min(hs); depan = hj.contains(Point(*(mid + no * 1.6))) and y0 < 3; dj = Point(*mid).distance(jalan); dinding.append(dict(b=bi, p=p, q=q, L=L, t=t, n=no, y0=y0 if y0 > 4 else 0, depan=depan, dj=dj))
print('dinding', len(dinding))
# ---------- visibilitas: tembakkan sinar dari jalan ----------
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
vv, ff, own = [], [], []
for i, w in enumerate(dinding):
    h = G[w['b']]['top'] + 1; k = len(vv); p, q = w['p'], w['q']; vv += [(p[0], w['y0'], p[1]), (q[0], w['y0'], q[1]), (q[0], h, q[1]), (p[0], h, p[1])]; ff.append((k, k + 1, k + 2, k + 3)); own.append(i)
bvh = BVHTree.FromPolygons(vv, ff); titik = []; grd = 13.
for x in np.arange(BX0 + 6, BX1, grd):
    for z in np.arange(BZ0 + 6, BZ1, grd):
        p = Point(x, z); q = p if main.contains(p) else (shapely.ops.nearest_points(main.buffer(-1.5), p)[0] if main.distance(p) < grd * .6 else None)
        if q is not None: titik.append((q.x, q.y))
NR = 2600; ga = np.arange(NR); az = ga * 2.399963; el = np.concatenate([np.arcsin(np.linspace(-.01, .75, NR))]); arah = [Vector((math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))) for a, e in zip(az, el)]; lihat = [set() for _ in titik]
for k, (x, z) in enumerate(titik):
    o = Vector((x, 2.2, z))
    for d in arah:
        h = bvh.ray_cast(o, d, 900)
        if h[2] is not None: lihat[k].add(h[2])
tampak = set().union(*lihat); print('titik', len(titik), 'dinding tampak', len(tampak), '/', len(dinding))
# ---------- papan, etalase, tonjolan ----------
def cahaya(x, z, c, k, r): sumber.append((x, z, *(np.array(c) * k), r))
WT = [(1, .97, .92), (1, .62, .32), (1, .93, .82), (1, .96, .9), (.75, .4, 1), (.25, .25, .27), (1, .72, .42), (1, .88, .7), (.6, .58, .5), (.85, .93, 1), (1, .7, .45), (.7, .85, .85), (1, .80, .52), (.95, .97, 1), (1, .85, .62), (1, .74, .46)]; KT = [1.25, .8, 1., 1.4, 1.1, .12, .75, .8, .25, 1.1, .6, .4, 1., 1.05, 1.3, .8]
for i, w in enumerate(dinding):
    if i not in tampak: continue
    b = G[w['b']]; g = petak(*b['g'].centroid.coords[0]) if b['dekat'] else 0; w['g'] = g; p, q, L, no, t = w['p'], w['q'], w['L'], w['n'], w['t']
    if not (w['depan'] and L > 2.4): continue
    nt = max(1, round(L / 9.6)); w['toko'] = []
    for k in range(nt):
        r = R.random(); kelas = 7 if (b['a'] > 1500 or b['top'] > 60) and r < .35 else int(R.choice(16, p=ZONA['toko'])); w['toko'].append(kelas); m = p + (q - p) * (k + .5) / nt; cw = L / nt
        for f in np.arange(.15, 1, .24): s = p + (q - p) * (k + f) / nt + no * 1.; cahaya(*s, WT[kelas], KT[kelas] * cw / 9.6, 0)
        if kelas not in (5, 8, 11, 14) and cw > 3.5:
            nama = f'h{R.integers(24)}' if kelas not in (0, 3, 1) else {0: 'h6', 3: R.choice(['h2', 'h16']), 1: R.choice(['h0', 'h8', 'h11', 'h15'])}[kelas]; ww = min(cw * .8, 3.75); papanrata(m[0] + no[0] * .16, 3.3, m[1] + no[1] * .16, ww, ww * .225, no, nama)
        if kelas in (6, 15, 2, 9) and cw > 4 and R.random() < .75:
            nn = max(1, int(cw * .9 // 3.2)); [PR('tendahijau' if kelas in (15, 2) else 'tenda', *(p + (q - p) * (k + .5) / nt + t * (o - (nn - 1) / 2) * 3.2 + no * .14), math.atan2(no[0], no[1]), 2.62) for o in range(nn)]
        sisi_ = lambda f, d: p + (q - p) * (k + f) / nt + no * d; hd = math.atan2(no[0], no[1]); w['isi'] = w.get('isi', []); u = R.random()
        if cw > 5:
            if kelas in (0, 1, 3) and u < .7: w['isi'] += [('nobori', *sisi_(f, .5), hd) for f in ((.06, .94) if u < .35 else (.94,))]
            if kelas in (1, 6, 10, 15) and R.random() < .6: w['isi'].append(('papana', *sisi_(.62, .75), hd + R.normal(0, .25)))
            if kelas in (5, 8, 10, 7, 3) and R.random() < .5: w['isi'].append(('sepeda', *sisi_(.35, .85), hd + math.pi / 2))
            if kelas in (5, 8, 1, 11) and R.random() < .45: w['isi'].append(('sampah', *sisi_(.75, .42), hd))
            if kelas in (12, 13, 14, 15, 7) and R.random() < .7: w['isi'] += [('pot', *sisi_(f, .42), hd) for f in ((.12, .88) if cw > 7 else (.12,))]
        if kelas in (1, 10) and cw > 4: kotakpolos(m[0], 3.12, m[1], cw * .86, .14, 1.0, no, (96, 90, 84), 14, g)       # kanopi
    # papan tegak menonjol
    if b['lt'] >= 2 and b['a'] < 1500 and b['n'] != 'tabung':
        for e in ([0, 1] if L > 9 and R.random() < .6 else [int(R.random() < .5)]):
            if R.random() < 1 - ZONA['tegak']: continue
            s = (p + t * .5) if e == 0 else (q - t * .5); y = 4.7; 
            for _ in range(int(R.integers(1, 4)) if b['top'] > 16 else 1):
                hh = R.choice([2.6, 3.4, 4.2]); 
                if y + hh > b['top'] - .5: break
                nm = f'v{R.integers(24)}'; uv, gn = uvr(nm); wd = hh / 4; a = s + no * .25; c = s + no * (.25 + wd); th = t * .09; Y = lambda v, yy: (v[0], yy, v[1])
                sg([Y(a - th, y), Y(c - th, y), Y(c - th, y + hh), Y(a - th, y + hh)], (-t[0], 0, -t[1]), uv, putih, gn); sg([Y(c + th, y), Y(a + th, y), Y(a + th, y + hh), Y(c + th, y + hh)], (t[0], 0, t[1]), uv, putih, gn); cc = tuple(int(255 * v) for v in np.clip(rata[nm] * .6, 0, 1)); u1 = uvr('putih', 6)[0]; sg([Y(c - th, y), Y(c + th, y), Y(c + th, y + hh), Y(c - th, y + hh)], (no[0], 0, no[1]), u1, cc, .7); sg([Y(a - th, y), Y(a + th, y), Y(c + th, y), Y(c - th, y)], (0, -1, 0), u1, cc, .5)
                cahaya(*(s + no * 1.6), rata[nm], .55 * hh / 3 * max(.25, 1 - (y - 4) / 14), 1); y += hh + .35
    # papan reklame menempel / di atap
    if L > 9 and b['top'] > 14 and w['dj'] < 9 and R.random() < (.55 if b['d'] < 170 else .2):
        nm = f'r{R.integers(12)}'; ww = min(L * .75, R.choice([7, 9, 11.])); hh = ww * .5625; m = (p + q) / 2
        if R.random() < .45 or b['top'] < 20: y = b['top'] + 1.3; props['rangka'].append((*np.round((m[0] - no[0] * .8, y, m[1] - no[1] * .8), 2), round(math.atan2(no[0], no[1]), 3), round(ww / 8, 2))); papanrata(m[0] - no[0] * .5, y, m[1] - no[1] * .5, ww, hh, no, nm, 0, 1.1)
        else: y = 4.2 + 3.4 * R.integers(1, max(2, b['lt'] - 2)); kotakpolos(m[0], y - .2, m[1], ww + .4, hh + .4, .35, no, (40, 40, 44), 14, g); papanrata(m[0] + no[0] * .37, y, m[1] + no[1] * .37, ww, hh, no, nm, 0, 1.1)
        cahaya(*(m + no * 4), rata[nm], 1.1 * max(.15, 1 - y / 45), 2)
# layar raksasa di Scramble: dinding terbaik yang menghadap perempatan
pusat = np.array(ZONA['pusat'], float); kand = []
for i, w in enumerate(dinding):
    top = G[w['b']]['top']; m = (w['p'] + w['q']) / 2; v = pusat - m; dj = np.hypot(*v)
    if w['L'] < 7 or top < 16 or dj > 110 or G[w['b']]['n'] == 'tabung': continue
    k = v @ w['n'] / dj; a = Vector((m[0] + w['n'][0], 13, m[1] + w['n'][1])); c = Vector((pusat[0], 2, pusat[1])) - a
    if k > .30 and bvh.ray_cast(a, c.normalized(), c.length)[0] is None: kand.append((k * min(w['L'], 22) / (25 + dj), i, math.atan2(-v[1], -v[0])))
pakai = []; nl = 0
for _, i, sudut in sorted(kand, reverse=True):
    w = dinding[i]
    if nl >= ZONA['layar'] or any(abs(math.remainder(sudut - o, 2 * math.pi)) < .55 for o in pakai): continue
    pakai.append(sudut); w['g'] = petak(*G[w['b']]['g'].centroid.coords[0]); m = (w['p'] + w['q']) / 2; ww = min(w['L'] * .9, 20); hh = min(ww * .62, G[w['b']]['top'] - 7.5); y = 6.4; no = w['n']; kotakpolos(m[0], y - .4, m[1], ww + .8, hh + .8, .9, no, (22, 22, 25), 14, w['g']); papanrata(m[0] + no[0] * .93, y, m[1] + no[1] * .93, ww, hh, no, 'r0', 1 + nl, 1.25); nl += 1; print('  layar', m.round(), round(ww, 1), round(hh, 1))
    for f in (-.3, 0, .3): cahaya(*(m + w['t'] * ww * f + no * 9), (.75, .85, 1), 2.6, 3)
print('layar', nl)
# ---------- lampu jalan, lampu lalu lintas, pagar, pohon ----------
tepi = [LineString(r.coords) for p in polys(jalan) for r in (p.exterior, *p.interiors)]; lamp = []; akhir = WIL.exterior.difference(MULUT)
if ujung is not None:                                 # logo menara silinder menghadap Scramble
    tb = next(b for b in G if b['n'] == 'tabung')['g'].centroid; v = np.array([2 - tb.x, -tb.y]); v /= np.hypot(*v); papanrata(tb.x + v[0] * 6.1, 24, tb.y + v[1] * 6.1, 7.4, 7.4, tuple(v), 'menara', 0, 1.1)
def ujungwil(p, d=2.): return akhir.distance(Point(p)) < d
for ring in tepi:
    if ring.length < 30: continue
    for d in np.arange(6, ring.length, 21.):
        p = ring.interpolate(d); q = ring.interpolate(d + .3); t = np.array([q.x - p.x, q.y - p.y]); l = np.hypot(*t)
        if l < .1: continue
        t /= l; n = np.array([-t[1], t[0]]); a = np.array([p.x, p.y]) + n * .7
        if jalan.contains(Point(*a)): n = -n; a = np.array([p.x, p.y]) + n * .7
        if ujungwil(a, 5) or not main.contains(Point(*a)) or any(math.hypot(a[0] - x, a[1] - z) < 14 for x, z, *_ in lamp): continue
        lamp.append((a[0], a[1], math.atan2(-n[0], -n[1])))
teduh = shapely.prepared.prep(tol.buffer(1.) if not ODB else Point(9e3, 9e3).buffer(1)); teduh2 = shapely.prepared.prep(rel.buffer(1.5)); lamp = [l for l in lamp if not teduh2.contains(Point(l[0], l[1]))]
for x, z, a in lamp:
    k = 'lampu' if not teduh.contains(Point(x, z)) else 'lampurendah'; PR(k, x, z, a); s = 1.9 if k == 'lampu' else .7; cahaya(x + math.sin(a) * s, z + math.cos(a) * s, (1, .80, .56) if (x + z) % 90 < 55 else (.86, .93, 1), 5.2, 4)
for x, z, a in tiang: 
    for s in (-1, 1): cahaya(x + 7 * math.cos(a) * s, z + 7 * math.sin(a) * s, (.72, 1, .86), 2.6, 4)
# simpang: titik pertemuan sumbu
nod = defaultdict(set); garis = [l for l in (sumbu.geoms if hasattr(sumbu, 'geoms') else [sumbu]) if l.geom_type == 'LineString']
for i, l in enumerate(garis): c = l.coords; nod[(round(c[0][0], 1), round(c[0][1], 1))].add((i, 0)); nod[(round(c[-1][0], 1), round(c[-1][1], 1))].add((i, 1))
simp = [k for k, v in nod.items() if len(v) >= 3 and WIL.buffer(-12).contains(Point(k))]; klas = []
for s in simp:
    for k in klas:
        if min(math.hypot(s[0] - q[0], s[1] - q[1]) for q in k) < 24: k.append(s); break
    else: klas.append([s])
print('simpang', len(klas))
cat, kuning = [], []                                  # marka
def garis_cat(g, w, L=None, gap=0, ke=cat):
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        if l.geom_type != 'LineString' or l.length < .5: continue
        if L is None: ke.append(l.buffer(w / 2, cap_style='flat'))
        else: [ke.append(shapely.ops.substring(l, d, min(d + L, l.length)).buffer(w / 2, cap_style='flat')) for d in np.arange(0, l.length, L + gap)]
zona = unary_union([MultiPoint(k).convex_hull.buffer(15) for k in klas] + [PUSAT.buffer(27 if SBY else 16)] + [box(*v).buffer(1) for v in ZONA.get('lapangan', ())]); dalam = jalan.buffer(-.45)
garis_cat(jalan.buffer(-.5).exterior.difference(zona).difference(WIL.buffer(11.5, join_style='mitre').exterior.buffer(4)).difference(akhir.buffer(1.5)), .15); [garis_cat(LineString(r.coords).difference(zona), .15) for r in jalan.buffer(-.5).interiors]
for g, w, s in jl:
    g = g.difference(zona)
    if s['c'] in ('trunk', 'primary'): garis_cat(g, .13, 5, 5)
    else: garis_cat(g, .14, None, 0, kuning if s['c'] == 'tertiary' and hash(s['n']) % 2 else cat) if s['c'] == 'tertiary' else garis_cat(g, .13, 4, 4)
for P in PINTU.values():                              # marka diteruskan lurus sampai tepi luar
    d = np.array([math.sin(P['yaw']), math.cos(P['yaw'])]); o = np.array([P['x'], P['z']]); garis_cat(LineString([o + d * 6.5, o + d * 11.5]), .13)
for x0, z0, x1, z1 in ZONA.get('lapangan', ()):       # petak parkir di sekeliling lapangan
    for x in np.arange(x0 + 14, x1 - 13, 2.7):
        for z, s in ((z0 + 1.2, 1), (z1 - 1.2, -1)):
            if jalan.buffer(-1).contains(Point(x, z + s * .5)): cat.append(box(x - .06, min(z, z + s * 5.2), x + .06, max(z, z + s * 5.2)))
def zebra(p, d, lebar=3.6):                           # p titik, d arah laju
    n = np.array([-d[1], d[0]]); ln = LineString([p - n * 30, p + n * 30]).intersection(jalan.buffer(-.3)); ln = min((l for l in (ln.geoms if hasattr(ln, 'geoms') else [ln]) if l.length > 1), key=lambda l: l.distance(Point(*p)), default=None)
    if ln is None or ln.length > 34 or ln.distance(Point(*p)) > 2: return False
    for u in np.arange(.3, ln.length - .2, .95): c = np.array(ln.interpolate(u).coords[0]); cat.append(Polygon([c - d * lebar / 2 - n * .24, c + d * lebar / 2 - n * .24, c + d * lebar / 2 + n * .24, c - d * lebar / 2 + n * .24]))
    s = d * (lebar / 2 + 1.6); c = np.array(ln.interpolate(.5, normalized=True).coords[0]) + s; garis_cat(LineString([c - n * ln.length / 2, c + n * ln.length / 2]).intersection(dalam), .4); return ln
zb = []
for k in klas:
    H = MultiPoint(k); ct = np.array(H.centroid.coords[0])
    if np.hypot(*(ct - pusat)) < ZONA['rp']: continue
    lampu_i = 0
    for l in garis:
        inner = H.buffer(1.); 
        for ujung_, arah_ in ((0, 1), (-1, -1)):
            if not inner.contains(Point(l.coords[ujung_])) or l.length < 16: continue
            for d in np.arange(9, min(24, l.length - 4), 1.5):
                a, c = (np.array(l.interpolate(v if arah_ > 0 else l.length - v).coords[0]) for v in (d, d + 1)); dd = (c - a) / np.hypot(*(c - a)); n = np.array([-dd[1], dd[0]]); w = LineString([a - n * 25, a + n * 25]).intersection(jalan); w = min((q for q in (w.geoms if hasattr(w, 'geoms') else [w])), key=lambda q: q.distance(Point(*a))).length
                if w < ZONA['zebra'] and all(math.hypot(*(a - q)) > 8 for q in zb):
                    ln = zebra(a, dd)
                    if ln: zb.append(a); e = np.array(ln.coords[0]); f = np.array(ln.coords[-1]); o = (e - f) / np.hypot(*(e - f)); e = e + o * 1.1 + dd * 2; PR('sinyal', *e, math.atan2(dd[0], dd[1])) if main.contains(Point(*e)) and len(klas) and lampu_i < 4 else None; lampu_i += 1
                    break
# Scramble: empat sisi + silang diagonal
Q = [np.array(q, float) for q in ((-21, -15), (15, -16), (17, 14), (-19, 16))]
def zlin(a, b, lebar=4.6):
    d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]])
    for u in np.arange(0, np.hypot(*(b - a)), .95): c = a + d * u; P_ = Polygon([c - n * lebar / 2 - d * .23, c + n * lebar / 2 - d * .23, c + n * lebar / 2 + d * .23, c - n * lebar / 2 + d * .23]); q = P_.intersection(dalam); cat.append(q) if q.area > .4 else None
if SBY:
  for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)): zlin(Q[a], Q[b])
  u = np.hypot(*(Q[3] - Q[1])); m = (Q[0] + Q[2]) / 2; dd = (Q[3] - Q[1]) / u; zlin(Q[1], m - dd * 4.2); zlin(m + dd * 4.2, Q[3])
if SBY:
  for q in Q: v = q - pusat; e = q + v / np.hypot(*v) * 3.2; PR('sinyal', *e, math.atan2(*(e - pusat)[[0, 1]])) if main.contains(Point(*e)) and not jalan.contains(Point(*e)) else None
# pagar di mulut gang & penghalang di ujung wilayah
bt = main.exterior; batas = bt.difference(ged.buffer(.9)); 
for l in (batas.geoms if hasattr(batas, 'geoms') else [batas]):
    if l.length < 1.2: continue
    k = max(1, round(l.length / 2)); 
    for i in range(k):
        p = np.array(l.interpolate((i + .5) / k, normalized=True).coords[0]); q = np.array(l.interpolate(min(1, (i + .6) / k), normalized=True).coords[0]); t = q - p; a = math.atan2(t[0], t[1]) - math.pi / 2
        if not WIL.buffer(9, join_style='mitre').contains(Point(*p)) and MULUT.buffer(1).contains(Point(*p)): continue
        if LAUT.distance(Point(*p)) < 5: PR('pagar', *p, a, .10) if i % 1 == 0 else None
        elif ujungwil(p, 1.8): PR('beton', *p, a) 
        else: PR('pagar', *p, a, .10)
for g, w, s in jl:                                    # panah belok di ujung jalan yang ditutup
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        for c in (l.coords[0], l.coords[-1]):
            if ujungwil(c, 7) and MULUT.distance(Point(*c)) > 8: v = np.array([-c[0], -c[1]]); e = min([(abs(c[0] - WIL.bounds[0]), (1, 0)), (abs(c[0] - WIL.bounds[2]), (-1, 0)), (abs(c[1] - WIL.bounds[1]), (0, 1)), (abs(c[1] - WIL.bounds[3]), (0, -1))])[1]; [papanrata(np.clip(c[0], *np.array(WIL.bounds)[[0, 2]]) + e[1] * o + e[0] * .5, .95, np.clip(c[1], *np.array(WIL.bounds)[[1, 3]]) + e[0] * o + e[1] * .5, 1.5, 1.5, e, 'panah', 0, 1.6) for o in (-4, 0, 4)]
# isi trotoar: mesin jual otomatis, pohon, tiang listrik, kotak, motor
for i, w in enumerate(dinding):
    if i in tampak and w['depan'] and w['L'] > 5 and R.random() < .22: s = w['p'] + w['t'] * (.9 + R.random()); PR('vending', *(s + w['n'] * .45), math.atan2(w['n'][0], w['n'][1]), .1); cahaya(*(s + w['n'] * 1.4), (.85, .95, 1), .7, 1)
UK = dict(nobori=(.2, .2), papana=(.32, .3), sepeda=(.75, 1.05), sampah=(1.2, .32), pot=(.95, .3)); isian = []
for i, w in enumerate(dinding):
    for k, x, z, a in w.get('isi', []):
        if i in tampak and main.contains(Point(x, z)) and all(math.hypot(x - u, z - v) > 1.5 for u, v in isian): PR(k, x, z, a, .1); isian.append((x, z))
lp = np.array([(x, z) for x, z, _ in lamp])
for ring in tepi:
    for d in np.arange(12, ring.length, 9.5):
        p = ring.interpolate(d); q = ring.interpolate(d + .3); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t) + 1e-9; n = np.array([-t[1], t[0]]); a = np.array([p.x, p.y]) + n * 1.; 
        if jalan.contains(Point(*a)): a = np.array([p.x, p.y]) - n * 1.
        if np.hypot(*(lp - a).T).min() < 4 or zona.contains(Point(*a)) or not main.contains(Point(*a)) or teduh.contains(Point(*a)) or teduh2.contains(Point(*a)) or ujungwil(a, 6): continue
        if ODB: PR('palem' if a[1] < -150 or abs(a[1] + 30) < 40 else 'pohon', *a, R.random() * 6.28, .1, .9 + .35 * R.random()) if R.random() < .55 else None; continue
        koen = (a[0] < 60 and a[1] < -150) or a[0] > 120 if SBY else True
        if koen and R.random() < .7: PR('pohon' if SBY or abs(a[1]) > 24 and R.random() < .6 else 'yanagi', *a, R.random() * 6.28, .1, .85 + .35 * R.random())
        elif not SBY and R.random() < .5: PR('pot', *a, math.atan2(n[0], n[1]), .1)
        elif R.random() < .16: PR('kotak', *a, math.atan2(n[0], n[1]), .1)
for g, w, s in jl:
    if s['c'] != 'tertiary' or g.length < 40 or ODB: continue
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        if l.centroid.x > -60: continue
        prev = None
        for d in np.arange(8, l.length - 4, 27.):
            a, c = (np.array(l.interpolate(v).coords[0]) for v in (d, d + 1)); dd = (c - a) / np.hypot(*(c - a)); n = np.array([-dd[1], dd[0]]); q = LineString([a, a + n * 25]).intersection(jalan); q = q if q.geom_type == 'LineString' else min(q.geoms, key=lambda v: v.distance(Point(*a))); e = a + n * (q.length + .55)
            if zona.contains(Point(*e)) or not main.contains(Point(*e)) or ujungwil(e, 4): prev = None; continue
            PR('tianglistrik', *e, math.atan2(-n[0], -n[1]))
            if prev is not None and np.hypot(*(e - prev)) < 34:
                for y, o in ((8.6, -.7), (8.6, 0), (8.6, .7), (7.3, .15), (6.7, .2), (6.5, .2)):
                    for k in range(5):
                        t0, t1 = k / 5, (k + 1) / 5; f = lambda t: (prev + (e - prev) * t - n * o, y - 4 * .55 * t * (1 - t)); (pa, ya), (pb, yb) = f(t0), f(t1); r_ = .022 if y > 8 else .035
                        for dx in ((0, r_), (n * r_, 0)):
                            v = dx[0] if not np.isscalar(dx[0]) else np.zeros(2); h_ = dx[1]
                            for sg_ in (1, -1): A, Bq = (pa, ya), (pb, yb); A, Bq = (A, Bq) if sg_ > 0 else (Bq, A); quad('kota', [(A[0][0] - v[0], A[1] - h_, A[0][1] - v[1]), (Bq[0][0] - v[0], Bq[1] - h_, Bq[0][1] - v[1]), (Bq[0][0] + v[0], Bq[1] + h_, Bq[0][1] + v[1]), (A[0][0] + v[0], A[1] + h_, A[0][1] + v[1])], (0, 1, 0), [(0, 0)] * 4, 14, 0, [(18, 18, 20)] * 4, petak(*pa))
            prev = e
# taksi & van parkir di tepi jalan lebar
par = []
for g, w, s in jl:
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        for d in np.arange(20, l.length - 15, 17):
            if R.random() > .20: continue
            a, c = (np.array(l.interpolate(v).coords[0]) for v in (d, d + 1)); dd = (c - a) / np.hypot(*(c - a)); n = np.array([dd[1], -dd[0]]); r = LineString([a, a + n * 25]).intersection(jalan); r = r if r.geom_type == 'LineString' else min(r.geoms, key=lambda q: q.distance(Point(*a)))
            e = a + n * (r.length - 1.25)
            if r.length > 5.6 and not zona.contains(Point(*e)) and not ujungwil(e, 14) and MULUT.distance(Point(*e)) > 14 and jalan.buffer(-1).contains(Point(*e)) and all(math.hypot(*(e - q)) > 7 for q in par) and (rel.is_empty or Point(*e).distance(rel) > 3): par.append(e); PR(str(R.choice(['taksi', 'van', 'taksi'])), *e, math.atan2(dd[0], dd[1]))
# lajur lalu lintas; mobil parkir yang menutup lajur dibuang
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'); import jalur as jalur_; JL = jalur_.bangun(jalan.difference(ged.buffer(.3)), PINTU, zb, tiang); gjl = unary_union([LineString([(JL['t'][2 * i] / 100, JL['t'][2 * i + 1] / 100) for i in range(o, o + n)]) for o, n, *_ in JL['l']]) if JL['l'] else Point(1e6, 1e6)
for k in ('taksi', 'van'): props[k][:] = [q for q in props[k] if affinity.rotate(box(q[0] - .95, q[2] - 2.3, q[0] + .95, q[2] + 2.3), -math.degrees(q[3]), origin=(q[0], q[2])).distance(gjl) > 1.3]
main = main.difference(unary_union([affinity.rotate(box(x - .95, z - 2.3, x + .95, z + 2.3), -math.degrees(a), origin=(x, z)) for k in ('taksi', 'van') for x, y, z, a, s in props[k]]))
for k, r in (('vending', .55), ('kotak', .45)): main = main.difference(unary_union([Point(x, z).buffer(r, quad_segs=2) for x, y, z, a, s in props[k]])) if props[k] else main
for k, (hx, hz) in UK.items():
    props[k][:] = [q for q in props[k] if Point(q[0], q[2]).distance(gjl) > 1.3 + max(hx, hz)]      # jangan di lajur
    if props[k]: main = main.difference(unary_union([affinity.rotate(box(x - hx, z - hz, x + hx, z + hz), -math.degrees(a), origin=(x, z)) for x, y, z, a, s in props[k]]))
pj_ = box(*WIL.buffer(12, join_style='mitre').bounds).difference(main); tipis = pj_.difference(pj_.buffer(-.8).buffer(.8)); main = main.difference(unary_union([p.buffer(.28, quad_segs=2) for p in polys(tipis) if p.area > .05]))      # sudut lancip & benda ramping ditebalkan supaya mobil tidak tersangkut
main = max(polys(main), key=lambda p: p.area)
# ---------- Odaiba: pantai, taman, bianglala, gedung TV ----------
if ODB:
    darat_ = box(BX0, BZ0, BX1, BZ1).difference(LAUT).difference(PASIR)
    for d in np.arange(4, 640, 11.):                  # palem & lampu rendah di tepi pasir, perahu di teluk
        o = LineString(ZONA['pantai'][5:11]).interpolate(d); a = np.array([o.x + R.normal(0, .8), o.y + 16.6 + R.normal(0, .5)])
        if main.distance(Point(*a)) > .6 and jalan.distance(Point(*a)) > 5: PR('palem', *a, R.random() * 6.28, .05, .95 + .4 * R.random())
    for x, z, a in ((-250, -272, 1.4), (-120, -285, 1.9), (40, -268, 1.2), (150, -292, 1.7), (-330, -262, 2.6), (205, -275, .4), (290, -345, 1.5), (420, -350, 1.2)): PR('perahu', x, z, a, -2.85)
    PR('bianglala', 262., 186., 0., 52.); PR('bianglalakaki', 262., 186., 0., .05); PR('bolatv', -112., -83., 0., 93.)
    kebun = darat_.difference(jalan.buffer(4.5)).difference(ged.buffer(3)).difference(LAUT.buffer(18)).difference(box(236, 172, 288, 200)).intersection(jalan.buffer(34)); nk = 0; tk = []
    for _ in range(4200):
        a = np.array([R.uniform(-420, 420), R.uniform(-230, 300)]); q = Point(*a)
        if nk < 330 and kebun.contains(q) and MULUT.distance(q) > 8 and HALANG.distance(q) > 2 and all(math.hypot(*(a - t)) > 7.5 for t in tk): tk.append(a); nk += 1; PR('palem' if a[1] < -150 and R.random() < .6 else 'pohon', *a, R.random() * 6.28, .05, .8 + .6 * R.random())
    for x in np.arange(130, 290, 34.): cahaya(x, 60, (1, .9, .75), 3.2, 4); cahaya(x, 112, (.86, .93, 1), 3.2, 4)
    tw = petak(-64, -83); PK = (176, 180, 188)
    for y0, h in ((30, 6.5), (47, 6.5), (77, 7.5)):    # jembatan & rangka antara dua menara
        for s_ in (1, -1): kotakpolos(-112, y0, -83 + s_ * 1., 48.4, h, 8, (0, s_), PK, 0, tw)
    for x in (-124, -100):
        for s_ in (1, -1): kotakpolos(x, 17, -83 + s_ * 7., 2.2, 69, 2.2, (0, s_), PK, 14, tw)
    mainx = [affinity.rotate(box(x - .3, z - .3, x + .3, z + .3), 0) for k in ('palem',) for x, y, z, a, s in props[k]]
# ---------- peta cahaya ----------
def raster(g, w, h, x0, z0, sx, sz):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); f = lambda r: [((x - x0) / sx, (z - z0) / sz) for x, z in r.coords]
    for p in polys(g):
        d.polygon(f(p.exterior), fill=255)
        for i in p.interiors: d.polygon(f(i), fill=0)
    return np.asarray(im) > 127
mk = raster(ged.intersection(box(BX0, BZ0, BX1, BZ1)), LM, LM, BX0, BZ0, px, pz); lm = np.zeros((LM, LM, 3), 'f4')
def fftk(k):
    from scipy.fft import rfft2, irfft2; X = np.minimum(np.arange(LM), LM - np.arange(LM)) * px; Z = np.minimum(np.arange(LM), LM - np.arange(LM)) * pz; d = np.hypot(X[None], Z[:, None]); return rfft2(k(d).astype('f4'))
from scipy.fft import rfft2, irfft2
KER = {0: lambda d: .55 / (1 + (d / 1.9) ** 2.4) * (d < 26), 1: lambda d: .5 / (1 + (d / 2.4) ** 2.6) * (d < 24), 2: lambda d: .4 / (1 + (d / 5.) ** 2.6) * (d < 40), 3: lambda d: .32 / (1 + (d / 11.) ** 2.6) * (d < 70), 4: lambda d: .30 / (1 + (d / 4.6) ** 2) ** 1.7 * (d < 44)}
SU = np.array(sumber); 
for k, f in KER.items():
    A = SU[SU[:, 5] == k]
    if not len(A): continue
    F = fftk(f); xi = ((A[:, 0] - BX0) / px).astype(int); zi = ((A[:, 1] - BZ0) / pz).astype(int); ok = (xi >= 0) & (xi < LM) & (zi >= 0) & (zi < LM)
    for c in range(3): s = np.zeros((LM, LM), 'f4'); np.add.at(s, (zi[ok], xi[ok]), A[ok, 2 + c]); lm[..., c] += np.maximum(0, irfft2(rfft2(s) * F, (LM, LM)))
ld = distance_transform_edt(~mk) * px; ao = .55 + .45 * np.clip(ld / 2.2, 0, 1); tl = raster(tol, LM, LM, BX0, BZ0, px, pz); amb = np.array([.040, .046, .062]) * (1 - .5 * gaussian_filter(tl.astype('f4'), 6))[..., None]; lm = (lm + amb) * ao[..., None]
# bayangan palsu: gelap di kaki benda (malam) + bayangan matahari senja, semuanya dipanggang ke gambar
def kotakp(k, hx, hz): return [affinity.rotate(box(x - hx, z - hz, x + hx, z + hz), -math.degrees(a), origin=(x, z)) for x, y, z, a, s in props[k]]
kaki = np.zeros((LM, LM), 'f4')
for g_, q_, sg_ in ((kotakp('taksi', .95, 2.25) + kotakp('van', .95, 2.35), .80, 1.3), (kotakp('vending', 1.2, .5) + kotakp('kotak', .5, .3) + kotakp('sampah', 1.3, .4) + kotakp('pot', 1., .35) + kotakp('sepeda', .9, 1.1) + kotakp('beton', 1., .35), .62, 1.1), ([Point(x, z).buffer(1.9 * s) for k in ('pohon', 'yanagi', 'palem') for x, y, z, a, s in props[k]], .34, 3.), ([Point(x, z).buffer(.32) for k in ('lampu', 'lampurendah', 'tianglistrik', 'sinyal') for x, y, z, *_ in props[k]], .5, .8)):
    if g_: kaki = np.maximum(kaki, np.clip(gaussian_filter(raster(unary_union(g_), LM, LM, BX0, BZ0, px, pz).astype('f4'), sg_) * 1.15, 0, 1) * q_)
lm *= (1 - kaki)[..., None]
def tinggi_(benda):
    H_ = np.zeros((LM, LM), 'f4')
    for b in sorted(G, key=lambda b: b['top']): m = raster(b['g'].intersection(box(BX0, BZ0, BX1, BZ1)), LM, LM, BX0, BZ0, px, pz) if b['g'].intersects(box(BX0, BZ0, BX1, BZ1)) else None; H_ = np.where(m, np.maximum(H_, b['top'] + 1), H_) if m is not None else H_
    H_ = np.where(raster(tol.intersection(WIL.buffer(45)), LM, LM, BX0, BZ0, px, pz), np.maximum(H_, 13.3), H_); H_ = np.where(raster(rel, LM, LM, BX0, BZ0, px, pz), np.maximum(H_, 7.5), H_) if not rel.is_empty else H_
    for g_, h in ((kotakp('taksi', .8, 2.1), 1.5), (kotakp('van', .82, 2.25), 1.9), (kotakp('vending', 1.2, .4), 1.9), (kotakp('sepeda', .6, .9), .8), (kotakp('pot', .9, .25), .8), (kotakp('beton', .95, .2), .8), (kotakp('pagar', .95, .12), .75), ([Point(x, z).buffer(1.55 * s) for k in ('pohon', 'yanagi', 'palem') for x, y, z, a, s in props[k]], 4.6), ([Point(x, z).buffer(.26) for k in ('lampu', 'tianglistrik') for x, y, z, *_ in props[k]], 7.4)):
        if benda and g_: H_ = np.where(raster(unary_union(g_), LM, LM, BX0, BZ0, px, pz), np.maximum(H_, h), H_)
    return H_
def geser_(A, dx, dz): B = np.zeros_like(A); sx, sz = int(round(dx)), int(round(dz)); B[max(0, -sz):LM - max(0, sz), max(0, -sx):LM - max(0, sx)] = A[max(0, sz):LM + min(0, sz), max(0, sx):LM + min(0, sx)] if abs(sx) < LM and abs(sz) < LM else 0; return B
def bayang_(H_, az, el, mulai=1.):                   # tinggi bayangan di tiap titik: maks(H(x + t*arah) - t*tan(el)), dengan langkah berlipat dua
    S_, t = H_.copy(), mulai; dx, dz, tn = math.cos(az) / px, math.sin(az) / pz, math.tan(el)
    while t * tn * px < 150: S_ = np.maximum(S_, geser_(S_, dx * t * px, dz * t * px) - t * px * tn); t *= 2
    return S_
HG, HB = tinggi_(False), tinggi_(True); jm = raster(jalan, LM, LM, BX0, BZ0, px, pz); el = math.radians(ZONA['matahari'][1]); az = ZONA['matahari'][0]
if az is None: az = max((math.pi + a for a in np.arange(-.7, .71, .14)), key=lambda a: (bayang_(HG, a, el)[jm] < .1).mean())
Hs = bayang_(HG, az, el); terang = np.mean([geser_(bayang_(HB, az + a, el + e), 0, 0) < .06 for a, e in ((0, 0), (.012, 0), (-.012, 0), (.02, .012), (-.02, -.008), (0, .014))], 0).astype('f4'); SUR = [round(v, 4) for v in (math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el))]; print('matahari', SUR, 'jalan kena sinar %.0f%%' % (terang[jm].mean() * 100))
q4 = HG[::4, ::4]; vis = np.zeros_like(q4); nq = LM // 4
for k in range(12):
    t_ = np.zeros_like(q4); a = k * math.pi / 6 + .1
    for d in (2.5, 5, 9, 16, 28, 46, 75): sx, sz = int(round(math.cos(a) * d / px / 4)), int(round(math.sin(a) * d / pz / 4)); t_ = np.maximum(t_, np.roll(q4, (-sz, -sx), (0, 1)) / d)
    vis += 1 / (1 + t_ * t_) / 12
vis = np.asarray(Image.fromarray(gaussian_filter(vis, 1.2)).resize((LM, LM), Image.BICUBIC)) * (1 - .8 * kaki) * (.7 + .3 * np.clip(ld / 2., 0, 1))
Image.fromarray((np.stack([np.sqrt(np.clip(gaussian_filter(Hs, 1) / 130, 0, 1)), gaussian_filter(terang, .6), np.clip(vis, 0, 1)], -1) * 255).astype('u1')).save(OUT.replace('.bin', '-senja.webp'), quality=90, method=6)
print('cahaya maks', lm.max((0, 1)).round(2), 'median jalan', np.median(lm[raster(jalan, LM, LM, BX0, BZ0, px, pz)], 0).round(3))
Image.fromarray((np.clip(np.sqrt(lm / 4.), 0, 1) * 255).astype('u1')).save(OUT.replace('.bin', '-cahaya.webp'), quality=88, method=6)
lw = lambda x, z, y: np.ones(3)                      # cahaya kini dihitung shader dari peta cahaya; warna titik = bahan
enc = lambda c, w=(1, 1, 1): tuple(int(v) for v in np.clip(np.sqrt(np.clip(np.array(c) * np.array(w) / 1.6, 0, 1)) * 255, 0, 255))
# ---------- dinding ----------
def tembok(w, y0, y1, v0, v1, u0, u1, lay, m='kota', tint=(1, 1, 1), geser=0., bagi=None, seed=0):
    p, q, no = w['p'] + w['n'] * geser, w['q'] + w['n'] * geser, w['n']; Y = [y0] + [y for y in (bagi or []) if y0 + .5 < y < y1 - .5] + [y1]; nx = max(1, int(w['L'] // 14)) if bagi else 1; f = lambda y: v0 + (v1 - v0) * (y - y0) / (y1 - y0)
    for i in range(nx):
        a, b = p + (q - p) * i / nx, p + (q - p) * (i + 1) / nx; ua, ub = u0 + (u1 - u0) * i / nx, u0 + (u1 - u0) * (i + 1) / nx; sa, sb = a + no * 1.4, b + no * 1.4
        for ya, yb in zip(Y, Y[1:]): quad(m, [(b[0], ya, b[1]), (a[0], ya, a[1]), (a[0], yb, a[1]), (b[0], yb, b[1])], (no[0], 0, no[1]), [(ub, f(ya)), (ua, f(ya)), (ua, f(yb)), (ub, f(yb))], lay, seed, [enc(lw(*sb, ya), tint), enc(lw(*sa, ya), tint), enc(lw(*sa, yb), tint), enc(lw(*sb, yb), tint)], w['g'])
jt = 0
for i, w in enumerate(dinding):
    if i not in tampak: continue
    b = G[w['b']]; L = w['L']; st = b['st']; tint = b['warna']; top = b['top']; lt = b['lt']; near = w['dj'] < 16 and b['dekat']; belakang = b['dekat'] and not w['depan'] and w['dj'] > 9 and st not in (9, 2, 3, 7) and b['a'] < 1500
    lay = 8 if belakang else st; n = max(1, round(L / 3.2)); u0 = int(acak(float(w['p'][0]), float(w['p'][1])) * 4); 
    if b['n'] == 'tabung': lay, u0, u1 = 9, 0, L / 3.2
    elif L < 1.9: lay, u0, u1 = 14, 0., L / 3.2
    else: u1 = u0 + n
    ys = max(4.2 if b['n'] != 'rel' else 5.3, w['y0'])
    if w['y0'] < 4:
        if w.get('toko'):
            for k, kl in enumerate(w['toko']): nt = len(w['toko']); c = dict(w, p=w['p'] + (w['q'] - w['p']) * k / nt, q=w['p'] + (w['q'] - w['p']) * (k + 1) / nt, L=L / nt); f = min(1, c['L'] / 9.6 if c['L'] < 7 else 1); s = 0 if f == 1 else [.0, 1 - f][int(R.random() < .5)]; s = .3 if kl == 10 and f < .4 else s; tembok(c, 0, min(4.2, top), 0, 1, s + f, s, kl, 'toko', (1, 1, 1), 0, None, b['seed'])
        elif L > 1.9: f = L / 9.6; tembok(w, 0, min(4.2, top), 0, 1, f, 0, 8, 'toko', tint, 0, None, b['seed'])
        else: tembok(w, 0, min(4.2, top), 0, 1, 0, L / 3.2, 14, 'kota', tint)
    if lt and top > ys + .3: tembok(w, ys, top, (ys - 4.2) / 3.4, lt, u1, u0, lay, 'kota', tint, 0, [9, 16, 28] if near else None, b['seed'])
    tembok(w, top, top + (1.0 if lt else .9), 0, .3, 0, L / 3.2, 14, 'kota', tuple(np.array(tint) * .8))          # parapet
    if near and L > 2.2:
        def tonjol(y, h, d, tn, tl=14):
            m = (w['p'] + w['q']) / 2; s = m + w['n'] * 1.6; c = enc(lw(*s, y), tn); p, q, no = w['p'], w['q'], w['n']; o = no * d; P = lambda v, yy: (v[0], yy, v[1]); uq = [(0, 0), (L / 3.2, 0), (L / 3.2, h / 3.4), (0, h / 3.4)]; vy = (y - 4.2) / 3.4; uf = uq if tl == 14 else [(u1, vy), (u0, vy), (u1 * 0 + u0, vy + h / 3.4), (u1, vy + h / 3.4)]; dk = tuple(int(v * .82) for v in c)
            quad('kota', [P(q + o, y), P(p + o, y), P(p + o, y + h), P(q + o, y + h)], (no[0], 0, no[1]), uf, tl, b['seed'] if tl != 14 else 0, [c] * 4, w['g']); quad('kota', [P(q, y), P(p, y), P(p + o, y), P(q + o, y)], (0, -1, 0), uq, 14, 0, [dk] * 4, w['g'])
            for e, sgn in ((p, 1), (q, -1)): a, bb = (e, e + o) if sgn > 0 else (e + o, e); quad('kota', [P(bb, y), P(a, y), P(a, y + h), P(bb, y + h)], (-w['t'][0] * sgn, 0, -w['t'][1] * sgn), [(0, 0), (.1, 0), (.1, .1), (0, .1)], 14, 0, [c] * 4, w['g'])
        if belakang and L > 5.4 and lt >= 4 and R.random() < .55: m = (w['p'] + w['q']) / 2; PR('tangga', m[0], m[1], math.atan2(w['n'][0], w['n'][1]), .9)
        tonjol(4.02, .32, .22, np.array(tint) * .85); tonjol(top + .7, .38, .30, np.array(tint) * .9)
        if not belakang and st in (1, 5, 10, 11):
            for f in range(1, min(lt, 9)): tonjol(4.2 + f * 3.4 - .10, .2, .14 if st != 4 else .2, np.array(tint) * .95)
        if not belakang and st in (0, 3, 4, 15):
            for f in range(min(lt, 11)): tonjol(4.2 + f * 3.4 + {0: -.38, 3: -.1, 4: -.1, 15: -.14}[st], {0: 1.42, 3: 1.36, 4: .8, 15: .26}[st], {0: .2, 3: .85, 4: .16, 15: .26}[st], np.array(tint), st if st != 15 else 14)
        if not belakang and st in (5, 9, 2, 7, 15, 18) and L > 6:
            for k in range(0, n + 1, 2 if st in (5, 15) else 4):
                m = w['p'] + (w['q'] - w['p']) * min(max(k / n, .3 / L), 1 - .3 / L); c = enc(lw(*(m + w['n'] * 1.5), 7), np.array(tint) * .9); kotakpolos(m[0], 4.3, m[1], .42, top - 4.3, .30, w['n'], c, 14, w['g'], False)
        if lt and st in (1, 4, 13, 10) and w["depan"]:        # AC & pipa sungguhan di dinding rendah
            for k in range(int(L // 5)):
                if R.random() < .5: m = w['p'] + w['t'] * (1.5 + k * 5 + R.random() * 2); PR('ac', m[0] + w['n'][0] * .02, m[1] + w['n'][1] * .02, math.atan2(w['n'][0], w['n'][1]), 4.2 + 3.4 * int(R.integers(0, min(3, lt))) + .5)
    jt += 1
for b in G:                                           # isi atap yang kelihatan dari jalan
    if b['dekat'] and b['lt'] and b['top'] < 60 and b['g'].distance(jalan) < 30 and b['n'] not in ('rel', 'tabung'):
        c = b['g'].representative_point(); r = R.random(); k = 'tandon' if r < .35 else 'antena' if r < .6 else 'ruangatap' if r < .85 else None
        if k: PR(k, c.x, c.y, float(R.integers(0, 4)) * 1.57, b['top'])
def terlihat(x, z, ys, jr=150):                       # ada titik jalan yang benar-benar bisa melihat benda ini?
    for t in TT[np.argsort(((TT - (x, z)) ** 2).sum(1))]:
        if math.hypot(t[0] - x, t[1] - z) > jr: return False
        for y in ys:
            a = Vector((t[0], 2., t[1])); v = Vector((x, y, z)) - a; h = bvh.ray_cast(a, v.normalized(), v.length)
            if h[0] is None or h[3] > v.length - 1.6: return True
    return False
TT = np.array(titik); nb = sum(len(props[k]) for k in ('tandon', 'antena', 'ruangatap', 'tangga', 'ac'))
for k, dy in (('tandon', (3.8,)), ('antena', (9., 5.)), ('ruangatap', (2.9,)), ('tangga', (4., 13.))): props[k] = [p for p in props[k] if terlihat(p[0], p[2], [p[1] + d for d in dy], 95 if k == 'tangga' else 170)]
print('perabot atap & tangga', nb, '->', sum(len(props[k]) for k in ('tandon', 'antena', 'ruangatap', 'tangga', 'ac')))
# ---------- jalan tol layang & jembatan rel ----------
def deck(poly, y0, y1, tint, lay_s, bawah=(1, 1, 1), m='kota', par=1.1):
    for p in polys(poly):
        p = shapely.geometry.polygon.orient(p.simplify(.35), 1.)
        for ring in (p.exterior, *p.interiors):
            C = np.array(ring.coords); acc = 0
            for a, b in zip(C, C[1:]):
                L = np.hypot(*(b - a)); 
                if L < .05: continue
                t = (b - a) / L; n = np.array([t[1], -t[0]]); k = max(1, int(L // 20))
                for i in range(k):
                    s, e = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; g = petak(*s); w = dict(p=s, q=e, n=n, t=t, L=L / k, g=g); u = acc / 3.2; tembok(w, y0, y1 + par, 0, .5, u, u + L / k / 3.2, lay_s, m, tint); acc += L / k
        for tr in shapely.constrained_delaunay_triangles(p.segmentize(24)).geoms:
            c = list(tr.exterior.coords)[:3]; c = c if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) > 0 else c[::-1]; segi3([(x, y0, z) for x, z in c], (0, -1, 0), 14, [enc(lw(x, z, 3.5) * 1.05, bawah) for x, z in c], petak(tr.centroid.x, tr.centroid.y))
def segi3(p, n, lay, col, g): q = [*p, p[2]]; quad('kota', q, n, [(x / 3.2, z / 3.4) for x, y, z in q], lay, 0, [*col, col[2]], g)
tolw = tol.intersection(WIL.buffer(45)); deck(tolw, 10.6, 12.2, (.72, .76, .74), 14, (.8, .95, .88)); deck(rel.intersection(WIL.buffer(40)), 5.3, 6.6, (.42, .52, .46), 14, (.6, .7, .62), par=.9) if SBY else None
for x, z, a in tiang:
    n = np.array([math.cos(a), math.sin(a)]); t = np.array([-n[1], n[0]]); hw = max(5, tolw.intersection(LineString([np.array([x, z]) - t * 20, np.array([x, z]) + t * 20])).length / 2 - 1)
    for s in (1, -1):
        for (c, wd, y, h, d) in (((x, z), 2.2, 0, 9.2, 1.5), ((x, z), 2 * hw, 9.2, 1.5, 1.2)):
            nn = n * s; e = enc(lw(x + nn[0] * 3, z + nn[1] * 3, 3), (.85, .88, .86)); kotakpolos(c[0], y, c[1], wd, h, d, tuple(nn), e, 14, petak(x, z))
# ---------- tanah: trotoar, kerb, marka ----------
def segitiga(g, y):
    v, f = [], []
    for p in polys(g):
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(t.exterior.coords)[:3]; k = len(v); c = c if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0 else c[::-1]; v += [(x, y, z) for x, z in c]; f.append((k, k + 1, k + 2))
    return np.array(v, 'f4').reshape(-1, 3), np.array(f, 'u4').reshape(-1, 3)
def lasv(v, f): u, i = np.unique(np.round(v, 3), axis=0, return_inverse=True); return u.astype('f4'), i.reshape(-1)[f].astype('u4')
dekatj = box(BX0 + 1, BZ0 + 1, BX1 - 1, BZ1 - 1).intersection(jalan.buffer(46)); trot = (dekatj if not ODB else dekatj.intersection(unary_union([jalan.buffer(9), ged.buffer(9)])).difference(LAUT)).difference(jalan.buffer(.22)).difference(ged.buffer(-.4)); TR = lasv(*segitiga(trot.simplify(.05), .10)); kerb = jalan.buffer(.22).difference(jalan); kv, kf = segitiga(kerb, .10); sv, sf = [], []
for r in tepi:
    C = np.array(r.coords)
    for a, b in zip(C, C[1:]): k = len(sv); sv += [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], .10, b[1]), (a[0], .10, a[1])]; sf += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
KB = lasv(np.vstack([kv, np.array(sv, 'f4')]), np.vstack([kf, np.array(sf, 'u4') + len(kv)])); ubin = unary_union([jalan.buffer(1.9).difference(jalan.buffer(1.6))]).difference(ged).intersection(box(BX0 + 1, BZ0 + 1, BX1 - 1, BZ1 - 1)); UB = lasv(*segitiga(ubin.simplify(.05), .112))
CT = lasv(*segitiga(unary_union(cat).intersection(jalan).simplify(.01), .012)); KN = lasv(*segitiga(unary_union(kuning).intersection(jalan).simplify(.01), .012)); print('marka', len(CT[1]), 'trotoar', len(TR[1]))
GR = {}
if ODB:                                               # tanah tidak satu bidang: darat (aspal dasar) minus laut, taman, pantai landai, tembok laut. Muka air y = -2.6
    tr_ = trot.simplify(.05); hijau = darat_.difference(jalan.buffer(.3)).difference(tr_).difference(ged.buffer(-.4)); pv, pf = segitiga(PASIR.segmentize(12), 0.); pv[:, 1] = [min(.05, .05 - 2.95 * (1 - (LAUT.distance(Point(x, z)) if not LAUT.contains(Point(x, z)) else -LAUT.exterior.distance(Point(x, z))) / 15)) for x, _, z in pv]
    GR = {'darat': lasv(*segitiga(darat_.simplify(.03), 0.)), 'rumput': lasv(*segitiga(hijau.buffer(.05).simplify(.08), .085)), 'pasir': lasv(pv, pf)}; sv, sf = [], []
    TB = darat_.boundary.difference(box(BX0, BZ0, BX1, BZ1).exterior.buffer(.1)).segmentize(8)
    for l in (TB.geoms if hasattr(TB, 'geoms') else [TB]):
        C = np.array(l.coords)
        for a, b in zip(C, C[1:]):
            if LAUT.distance(Point(*((a + b) / 2))) > 14.8: continue
            k = len(sv); sv += [(a[0], .09, a[1]), (b[0], .09, b[1]), (b[0], -3.2, b[1]), (a[0], -3.2, a[1])]; sf += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k, k + 2, k + 1), (k, k + 3, k + 2)]
    GR['tembok'] = lasv(np.array(sv, 'f4'), np.array(sf, 'u4')); print({k: len(v[1]) for k, v in GR.items()})
# ---------- peta jarak untuk tabrakan ----------
RS = .5; gw, gh = int((BX1 - BX0) / RS), int((BZ1 - BZ0) / RS); q = 2
def sdf(g): m = raster(g, gw * q, gh * q, BX0, BZ0, RS / q, RS / q); d = (distance_transform_edt(m) - distance_transform_edt(~m)) * RS / q; d = d.reshape(gh, q, gw, q).mean((1, 3)); return np.clip(np.round(128 + d * 16), 0, 255).astype('u1')      # 1/16 m, positif = di dalam
SDM, SDJ = sdf(main), sdf(jalan)
# ---------- kereta ----------
kereta = []
if SBY: rl = max((s['g'] for s in relL), key=lambda g: g.intersection(WIL).length); rl = rl.intersection(WIL.buffer(200)); rl = max(rl.geoms, key=lambda g: g.length) if hasattr(rl, 'geoms') else rl; kereta = [[round(p.x, 1), round(p.y, 1)] for p in (rl.interpolate(d) for d in np.arange(0, rl.length, 8))]
if ODB: rl = LineString([(-560, -240), (-440, -165), *ZONA['mono'], (338, -170), (345, -310), (345, -420)]); kereta = [[round(p.x, 1), round(p.y, 1)] for p in (rl.interpolate(d) for d in np.arange(0, rl.length, 8))]
# ---------- kemas ----------
grp_id = {}; bufs, meta, raw, off = {}, {}, [], 0
def put(n, a):
    global off; b = a.tobytes(); b += b'\0' * (-len(b) % 4); meta[n] = [off, len(a.reshape(-1)), str(a.dtype)]; raw.append(b); off += len(b)
hdr = dict(batas=[BX0, BZ0, BX1, BZ1], grid=[gw, gh, RS], m={}); hdr['jalur'] = JL
for m in ('kota', 'toko', 'papan'):
    A = np.array(V[m], 'f8'); n = len(A); g4 = np.array([g for g, b in I[m]]); b0 = np.array([b for g, b in I[m]]); o = np.argsort(g4, kind='stable'); A = A[(b0[o][:, None] + np.arange(4)).reshape(-1)]; g4 = g4[o]; assert np.abs(A[:, :3]).max() < 655, m; put(m + '_p', np.round(A[:, :3] * 50).astype('<i2')); put(m + '_u', (np.round(A[:, 3:5] * (128 if m != 'papan' else 32767)) if m != 'papan' else np.round(A[:, 3:5] * 65535)).astype('<i2' if m != 'papan' else '<u2')); put(m + '_n', np.c_[np.round(A[:, 5:8] * 127), A[:, 8]].astype('i1')); put(m + '_c', A[:, 9:13].astype('u1')); u, s, c = np.unique(g4, return_index=True, return_counts=True); hdr['m'][m] = dict(nq=len(g4), grup=[[int(a), int(b), int(d)] for a, b, d in zip(u, s, c)])
for n, (v, f) in dict(trotoar=TR, kerb=KB, ubin=UB, cat=CT, kuning=KN, **GR).items(): put(n + '_p', np.round(v * [50, 1000, 50]).astype('<i2')); put(n + '_i', f.astype('<u4').reshape(-1))
put('sdm', SDM); put('sdj', SDJ)
gl = [sorted({dinding[i].get('g', 0) for i in s}) for s in lihat]; hdr['lihat'] = [[round(x, 1), round(z, 1), g] for (x, z), g in zip(titik, gl)]; hdr['props'] = props; hdr['kereta'] = kereta; hdr['tiang'] = [[round(v, 2) for v in t] for t in tiang]; hdr['buf'] = meta; hdr['rek'] = [[(x + 2) / 2048, (y + 2) / 2048, (w - 4) / 2048, (h - 4) / 2048] for x, y, w, h, g in (AT[f'r{i}'] for i in range(12))]
# titik mulai: di Dogenzaka menghadap Scramble
sp = np.array([-62., 1.] if SBY else [-180., -26.] if ODB else [96., 0.]); sp = np.array(shapely.ops.nearest_points(sumbu, Point(*sp))[0].coords[0]); hdr['mulai'] = [round(sp[0], 1), round(sp[1] + (3. if SBY else -5. if ODB else -2.), 1), 1.5708 if SBY or ODB else -1.5708]; hdr['matahari'] = SUR; hdr['pintu'] = PINTU
if ODB: hdr['laut'] = [[[round(x, 1), round(z, 1)] for x, z in LAUT.exterior.coords[:-1]]]; hdr['keretay'] = 12.2; hdr['kabut'] = .0030
if GNZ: c = min(JAMB['g'].exterior.coords, key=lambda c: math.hypot(c[0] - 3, c[1])); v = np.array(JAMB['g'].centroid.coords[0]) - np.array(c[:2]); v = np.array(c[:2]) + v / np.hypot(*v) * 4.6; hdr['props']['jamkota'] = [(round(v[0], 1), round(JAMB['top'] + .6, 1), round(v[1], 1), 0., 1.)]; hdr['props']['menara'] = [(-640., 0., -6., .55, .92)]
def js(o): return float(o) if isinstance(o, np.floating) else int(o) if isinstance(o, np.integer) else str(o)
j = json.dumps(hdr, separators=(',', ':'), default=js).encode(); j += b' ' * (-(len(j) + 4) % 4); z = zlib.compress(len(j).to_bytes(4, 'little') + j + b''.join(raw), 9); open(OUT, 'wb').write(z)
print({m: v['nq'] * 2 for m, v in hdr['m'].items()}, 'segitiga;', {k: len(v) for k, v in props.items()}, 'grup rata2 tampak', np.mean([len(g) for g in gl]).round(1), '/', len(hdr['m']['kota']['grup']), ';', len(z) // 1024, 'KB')
if len(sys.argv) > 5:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; fig, ax = plt.subplots(figsize=(15, 16)); ax.imshow(np.clip(np.sqrt(lm / 4.), 0, 1), extent=(BX0, BX1, BZ1, BZ0)); [ax.fill(*p.exterior.xy, color='#345', ec='#89a', lw=.3) for b in G for p in [b['g']] if b['dekat']]; [ax.plot(*r.xy, 'w', lw=.6) for r in tepi]
    for p in polys(main): [ax.plot(*r.xy, 'lime', lw=.5) for r in (p.exterior, *p.interiors)]
    for g in cat: [ax.fill(*p.exterior.xy, color='w') for p in polys(g)]
    for k, c in dict(taksi='y', van='c', pohon='g', beton='r', pagar='m', sinyal='orange').items(): ax.scatter([p[0] for p in props[k]], [p[2] for p in props[k]], s=5, c=c)
    [ax.plot(*p.exterior.xy, 'r', lw=.5) for p in polys(tolw)]; [ax.plot(*p.exterior.xy, 'orange', lw=.5) for p in polys(rel)]; ax.plot(*zip(*kereta), 'y--', lw=.5); ax.set_xlim(BX0, BX1); ax.set_ylim(BZ1, BZ0); plt.tight_layout(); plt.savefig(sys.argv[5], dpi=80)
