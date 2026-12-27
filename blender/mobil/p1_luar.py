"""McLaren P1: panel + komponen luar + roda."""
import numpy as np, bodi; from collections import defaultdict
from potong import *; from bagian import *; from mobil import p1_bodi as SB
FC, RC, FR, RR = (1.335, .327), (-1.335, .3485), .375, .397
def st(x0, y0, x1, y1): return x0 / 2048, x1 / 2048, 1 - y1 / 1024, 1 - y0 / 1024      # piksel atlas stiker -> uv
SWOOSH, NAMA, PSATU = st(0, 0, 512, 256), st(512, 0, 1536, 256), st(1536, 0, 2048, 256)
def foil(c, t, cam, a, n=11):
    u = np.linspace(0, 1, n) ** 1.3; y = 5 * t * (.2969 * np.sqrt(u) - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1015 * u ** 4); m = -cam * 4 * u * (1 - u); p = np.vstack([np.stack([u, m + y], 1), np.stack([u, m - y], 1)[::-1][1:-1]]) * c; ca, sa = np.cos(a), np.sin(a); return [(q[0] * ca - q[1] * sa, q[1] * ca + q[0] * sa) for q in p]
def pers(poly, naik=0., sumbu=2, dari=2.45, ke=1.4): a, n = ke_permukaan(np.array(poly, float), sumbu, dari, ke); return a + n * naik, n
def sarang(r, z, arah):
    """Panel jaring sarang lebah bertekstur (alfa) menghadap depan/belakang."""
    x0, x1, y0, y1 = r; v = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); f = np.array([(0, 1, 2), (0, 2, 3)]) if arah > 0 else np.array([(0, 2, 1), (0, 3, 2)]); s = .45; w, h = min((x1 - x0) / s, 8) / 8, (y1 - y0) / s
    return v, f, np.tile([0, 0, float(arah)], (4, 1)), np.array([(0, .25), (w, .25), (w, .25 + min(h, 1) * .25), (0, .25 + min(h, 1) * .25)])
def jaring(m, geser, k=.45, y0=.10):
    """lembar sarang lebah yang mengikuti potongan kulit (v,f,n) lalu digeser masuk; uv dari x,y"""
    v, f, n = m; return v + np.array(geser), f, n, np.stack([(v[:, 0] % 3.6) / 3.6, .255 + np.clip((v[:, 1] - y0) / k, 0, .97) * .25], 1)
def panel_pintu(K):
    """panel hitam cekung: kulit luar didorong masuk sedalam SB.dalam(z, y), dengan dinding tegak di tepinya"""
    v, f, n = K.ambil('pintu', geser=-5., dinding=True, arah=(1, 0, 0)); v, n = v.copy(), n.copy(); a = v[:, 0] < 0; z, y = v[a, 2], v[a, 1]; g = lambda z, y: SB.luar(z, y) - SB.dalam(z, y); e = 4e-3
    v[a, 0] += 5. - SB.dalam(z, y); m = n[:, 0] > .3; m &= a; z, y = v[m, 2], v[m, 1]; q = np.stack([np.ones(m.sum()), -(g(z, y + e) - g(z, y - e)) / 2 / e, -(g(z + e, y) - g(z - e, y)) / 2 / e], 1); n[m] = q / np.linalg.norm(q, axis=1, keepdims=True); return v, f, n
# garis lampu belakang = tepi bawah dek; dipakai juga sebagai batas atas kisi
GARIS = halus([(.215, .628), (.33, .632), (.45, .650), (.55, .684), (.635, .718), (.715, .738), (.785, .730), (.828, .698), (.842, .655), (.826, .605), (.785, .545), (.742, .495), (.722, .462)], 2, False)
GARIS[:, 1] = np.minimum(GARIS[:, 1], SB.tepi_dek(GARIS[:, 0], -1.985 + SB.TAILP(GARIS[:, 0])) - .024); GARIS = np.vstack([GARIS[:1], GARIS[:-2] * .25 + GARIS[1:-1] * .5 + GARIS[2:] * .25, GARIS[-1:]])
def rakit_mobil(h=.013):
    bodi.pakai(SB.field, SB.KOTAK); B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    v, f, n = bodi.mesh(h); f = f[v[f].mean(1)[:, 0] > -h * .6]; K = Kulit(v, f, n)
    K.rapat(lambda c, m: (m[:, 1] > .1) & (((c[:, 0] < .40) & (c[:, 2] < -.56) & (c[:, 2] > -1.07) & (c[:, 1] > .86)) | ((c[:, 0] > .53) & (c[:, 0] < .64) & (c[:, 2] < -.80) & (c[:, 2] > -1.16))), 2)
    K.potong('buang', lambda p: p[:, 0] - .0005, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .52); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .50)
    kiri = lambda c, m: (c[:, 0] > .40) & (m[:, 0] > .15); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.50) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.62) & (m[:, 2] < .22)
    # ---- kabin: gelembung hitam di antara dua rel sewarna bodi ----
    gb = halus([(1.412, -.5), (1.412, .05), (1.388, .25), (1.345, .40), (1.265, .535), (1.165, .625), (1.085, .640), (.95, .612), (.75, .565), (.55, .525), (.35, .492), (.10, .462), (-.15, .430), (-.40, .392), (-.62, .348), (-.76, .315), (-.84, .245), (-.94, .165), (-1.02, .135), (-1.045, .10), (-1.05, -.5)], 2)
    ka = lambda p: .006 - SB.badan(np.abs(p[:, 0]), p[:, 1], p[:, 2]); dk = lambda c, m: (m[:, 1] > .05) & (c[:, 1] > .72); K.potong('atap', lambda p: sdf(p[:, ATAS], gb), dk)
    K.potong('kaca', lambda p: np.maximum.reduce([sdf(p[:, ATAS], gb) + .022, .455 + .10 * np.abs(p[:, 0]) - p[:, 2] - .20 * p[:, 0] ** 2]), atas, ('atap',))
    K.potong('kacaatap', lambda p: sdf(p[:, ATAS], halus([(.36, .175), (.335, .420), (.08, .405), (.06, .175)], 2)), atas, ('atap',))
    K.potong('kaca', lambda p: sdf(p[:, ATAS], halus([(-.36, -.4), (-.36, .30), (-.46, .335), (-.62, .285), (-.69, .200), (-.76, .150), (-.76, -.4)], 1)), atas, ('atap',))
    prk = halus([(-.600, .345), (-.755, .305), (-.850, .232), (-.945, .152), (-1.022, .118), (-1.034, .06), (-1.034, -.4), (-.905, -.4), (-.905, .03), (-.872, .088), (-.800, .150), (-.715, .215), (-.612, .262)], 2); K.potong('perak', lambda p: sdf(p[:, ATAS], prk), atas, ('atap', 'kaca'))
    alur = lambda a, w: np.stack([np.r_[a[:, 0] + w, a[::-1, 0] - w], np.r_[a[:, 1] - w * .8, a[::-1, 1] + w * .8]], 1); rel = lambda k: halus(np.array([(-.650, .290), (-.765, .245), (-.850, .165), (-.915, .095), (-.935, .04), (-.935, -.3)]) + np.array([-k, k * .62]), 2, False)
    for k, w in ((-.012, .007), (.030, .008), (.068, .007)): K.potong('kisi', lambda p, k=k, w=w: np.maximum(sdf(p[:, ATAS], alur(rel(k), w)), p[:, 0] * 0 + .100 - np.abs(p[:, 0]) if k < 0 else -1. + 0 * p[:, 0]), atas, ('perak',))
    dlo = halus([(.935, .752), (.77, .850), (.57, .955), (.36, 1.022), (.12, 1.048), (-.09, 1.043), (-.30, 1.003), (-.50, .945), (-.655, .900), (-.690, .888), (-.655, .872), (-.30, .832), (0, .790), (.40, .757), (.70, .745)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, SISI], dlo), kiri); K.potong('kaca', lambda p: np.maximum(sdf(p[:, SISI], dlo) + .014, -.150 - p[:, 2] + (p[:, 1] - .9) * .12), kiri, ('bingkai',)); K.potong('kaca2', lambda p: np.maximum(sdf(p[:, SISI], dlo) + .014, p[:, 2] + .262 - (p[:, 1] - .9) * .30), kiri, ('bingkai',))
    # ---- lubang kap ----
    K.potong('cekap', lambda p: sdf(p[:, ATAS], halus([(-.835, .566), (-.93, .572), (-1.03, .584), (-1.125, .596), (-1.125, .602), (-1.03, .612), (-.93, .602), (-.84, .574)], 2)), atas)
    K.potong('cekap', lambda p: np.maximum(sdf(p[:, ATAS], halus([(1.965, .112), (1.978, .135), (1.955, .175), (1.905, .222), (1.900, .205), (1.930, .150), (1.945, .115)], 1)), 0 * p[:, 0] - 1), atas)
    # ---- lampu depan: swoosh, kait turun di ujung luar ----
    HL = halus([(.785, .392), (.822, .440), (.852, .510), (.866, .575), (.848, .618), (.795, .626), (.725, .603), (.650, .566), (.575, .526), (.520, .487), (.575, .486), (.655, .500), (.735, .513), (.785, .502), (.800, .465), (.790, .425)], 2)
    K.potong('soket', lambda p: sdf(p[:, DEPAN], HL), muka); K.potong('lampu', lambda p: sdf(p[:, DEPAN], HL) + .007, muka, ('soket',))
    # ---- topeng hitam depan ----
    hit = halus([(-.6, .402), (0, .402), (.20, .404), (.38, .412), (.50, .422), (.60, .436), (.70, .462), (.760, .494), (.800, .504), (.812, .462), (.796, .405), (.768, .345), (.735, .270), (.700, .195), (.690, .150), (.690, .05), (-.6, .05)], 1)
    K.potong('karbon', lambda p: sdf(p[:, DEPAN], hit), muka); K.potong('salur', lambda p: sdf(p[:, DEPAN], halus([(.500, .160), (.525, .235), (.600, .330), (.690, .420), (.762, .478), (.776, .462), (.765, .400), (.745, .335), (.715, .260), (.680, .190), (.672, .155)], 1)), muka, ('karbon',))
    K.potong('mulut', lambda p: sdf(p[:, DEPAN], halus([(-.6, .238), (.285, .238), (.325, .222), (.385, .160), (.385, .145), (-.6, .145)], 1)), muka, ('karbon',))
    # ---- samping: panel hitam pintu, sirip di depan roda depan, sela sabuk ----
    K.potong('pintu', lambda p: SB.cekung(p[:, 2], p[:, 1]), lambda c, m: (c[:, 0] > .5) & (c[:, 2] < .985))
    K.potong('sirip', lambda p: sdf(p[:, SISI], halus([(1.60, .54), (1.700, .500), (1.755, .470), (1.810, .385), (1.858, .270), (1.862, .235), (1.835, .195), (1.785, .130), (1.76, .05), (1.55, .05)], 1)), lambda c, m: (c[:, 0] > .6) & (m[:, 0] > -.2))
    K.potong('hitam', lambda p: p[:, 1] - np.interp(p[:, 2], [-1., .9, 1.0], [.150, .150, .165]), lambda c, m: (c[:, 2] < 1.25) & (c[:, 2] > -1.25)); K.potong('hitam', lambda p: p[:, 1] - .30, lambda c, m: (m[:, 1] < -.6) & (c[:, 1] < .24)); K.potong('hitam', lambda p: np.maximum(p[:, 1] - .150, 1.6 - p[:, 2]), None)
    # ---- buntut ----
    BK = np.vstack([[(-.3, .628)], GARIS, [(.738, .420), (.772, .320), (.800, .215), (.805, .05), (-.3, .05)]]); K.potong('karbon', lambda p: sdf(p[:, DEPAN], BK), buntut); K.potong('karbon', lambda p: p[:, 1] - (.215 + (p[:, 2] + 1.72) * -.72), lambda c, m: c[:, 2] < -1.60)
    dalam = np.vstack([[(.215, .612)], [(a - .013 * (a > .7) - .004, b - .014 * (b > .55)) for a, b in GARIS[2:-3]], [(.700, .488), (.62, .496), (.245, .496)]]); K.potong('sarang', lambda p: sdf(p[:, DEPAN], dalam), buntut, ('karbon',))
    K.potong('rumah', lambda p: sdf(p[:, DEPAN], [(-.3, .618), (.235, .618), (.215, .560), (.150, .470), (-.3, .470)]), buntut, ('karbon',))
    K.potong('merah2', lambda p: sdf(p[:, DEPAN], halus([(.470, .432), (.565, .432), (.602, .418), (.625, .370), (.664, .215), (.648, .212), (.605, .360), (.585, .400), (.560, .412), (.475, .416)], 1)), buntut, ('karbon',))
    K.potong('rongga', lambda p: sdf(p[:, DEPAN], halus([(.285, .345), (.330, .385), (.540, .388), (.585, .350), (.625, .200), (.625, .08), (.285, .08)], 1)), buntut, ('karbon',)); K.potong('rongga', lambda p: sdf(p[:, DEPAN], halus([(.700, .455), (.722, .440), (.785, .215), (.785, .165), (.690, .165)], 1)), buntut, ('karbon',))
    K.potong('rongga', lambda p: sdf(p[:, DEPAN], [(-.3, .185), (.27, .185), (.27, .05), (-.3, .05)]), buntut, ('karbon',)); K.potong('rongga', lambda p: p[:, 1] - .172, lambda c, m: c[:, 2] < -1.86, ('karbon', 'hitam'))
    K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']
    P = lambda *a, **k: dua(K.ambil(*a, **k)); add('cat', P('cat')); add('kaca', P('kaca', geser=-.002)); add('piano', P(['atap', 'kacaatap'], geser=.0004), P('bingkai', geser=-.001), P('kaca2', geser=-.003, dinding=True), dua(panel_pintu(K))); add('perak', P('perak', geser=.0006)); add('karbon', P('karbon', geser=.0004)); add('hitam', P('hitam'), P('sirip', geser=-.050, dinding=True, arah=(1, 0, 0)))
    add('gelap', P('cekap', geser=-.035, dinding=True), P('kisi', geser=-.022, dinding=True), P('salur', geser=-.095, dinding=True, arah=(.15, 0, 1)), P('mulut', geser=-.10, dinding=True, arah=(0, 0, 1)), P('sarang', geser=-.075, dinding=True, arah=(0, 0, -1)), P('rumah', geser=-.05, dinding=True, arah=(0, 0, -1)), P('rongga', geser=-.13, dinding=True, arah=(0, 0, -1))); add('hitam', P('soket', geser=-.010))
    m = K.ambil('salur'); j = jaring(m, (-.008, 0, -.055)); add('stiker', j, (j[0] * [-1, 1, 1], j[1][:, ::-1], j[2] * [-1, 1, 1], j[3])); m = K.ambil('sarang'); j = jaring(m, (0, 0, .020), .45, .40); add('stiker', j, (j[0] * [-1, 1, 1], j[1][:, ::-1], j[2] * [-1, 1, 1], j[3]))
    # ---- lampu: rumah gelap, tiga proyektor, DRL sepanjang tepi atas-luar sampai kait ----
    lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv - ln * .002, lf, ln))); add('piano', P('lampu', geser=-.045, dinding=True)); from mathutils import Vector
    for i, (x, y, w) in enumerate(((.655, .533, .036), (.715, .553, .040), (.780, .565, .042))):
        c, m = pers([(x, y)], -.026); R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(m[0] * [.6, .5, 1])).to_matrix()); ori = lambda q, o=(0, 0, 0): (q[0] @ R.T + c[0] + R @ np.array(o), q[1], q[2] @ R.T)
        add('krom', dua(ori(balok((w, .030, .012), b=.007)))); add('drl', dua(ori(balok((w * .62, .016, .008), (0, 0, .005), b=.005))))
    dr = halus([(.600, .528), (.660, .562), (.728, .593), (.795, .612), (.842, .606), (.856, .575), (.842, .512), (.816, .450)], 2, False); w, m = pers(dr, -.007); add('drl', dua(sapu(w, kotak(.0055, .0040, .5), up=m, tajam=.4))); w, m = pers(dr * [.985, 1] - [0, .012], -.018); add('krom', dua(sapu(w, kotak(.006, .003, .5), up=m, tajam=.4)))
    # ---- splitter karbon selebar mobil, ujung naik ----
    sx = np.array([0, .15, .30, .42, .53, .64, .74, .82, .88, .925, .950, .958]); sz = 2.462 - np.interp(sx, [0, .15, .30, .42, .53, .64, .74, .82, .88, .925, .950, .958], [0, .008, .035, .080, .140, .225, .330, .440, .545, .660, .745, .790]); sy = np.interp(sx, [0, .40, .60, .80, .95], [.128, .128, .126, .130, .146]); q = lengkung(np.stack([sx, sy, sz], 1), 28); full = np.vstack([(q * [-1, 1, 1])[:0:-1], q])
    add('karbon', sapu(full, [(0, .008), (.010, .016), (.050, .014), (.20, .012), (.42, .010), (.42, -.012), (.03, -.016), (.006, -.010)], tajam=.6)); q2 = lengkung([(.725, .140, 2.075), (.815, .158, 1.975), (.895, .176, 1.850), (.945, .186, 1.735), (.955, .188, 1.690)], 16); add('karbon', dua(sapu(q2, [(-.006, -.030), (-.004, .006), (.004, .008), (.050, -.006), (.050, -.012), (.006, -.030)], tajam=.5)))
    # ---- mulut: jaring, bibir karbon, dua bilah tegak ----
    add('stiker', sarang((-.33, .33, .145, .235), 2.335, 1)); add('karbon', sapu(np.stack([np.linspace(-.36, .36, 15), np.full(15, .150), 2.44 - 1.0 * np.linspace(-.36, .36, 15) ** 2 * .45], 1), kotak(.03, .006, .4), up=(0, 1, 0), tajam=.5)); add('karbon', *[dua(balok((.012, .10, .10), (x, .19, 2.31), (0, 0, 0), .003, 1)) for x in (.395,)])
    # ---- sirip hitam di depan roda depan: dua bilah ----
    def bilah(p, w, t=.010): add('piano', dua(sapu(lengkung(p, 14), kotak(w, t, .5), up=(1, 0, 0), tajam=.5)))
    bilah([(.905, .485, 1.722), (.915, .40, 1.745), (.918, .30, 1.752), (.915, .19, 1.738)], .013); bilah([(.900, .238, 1.850), (.915, .243, 1.80), (.925, .248, 1.735)], .012, .020)
    # ---- atap: garis tutup, snorkel ----
    A = lambda p, **k: dua(pita(p, 1, 1.4, .4, **k)); S = lambda p, **k: dua(pita(p, 0, 1.05, .4, **k)); Z = lambda p, **k: pita(p, 2, -2.25, -1.3, **k)
    zz = np.linspace(.085, -.50, 15); top = np.interp(-zz, [-.085, -.03, .05, .15, .28, .40, .50], [1.170, 1.186, 1.188, 1.181, 1.155, 1.122, 1.090]); dasar = SB.ROOF(zz) - .020; hb = np.interp(-zz, [-.085, .1, .35, .50], [.092, .112, .110, .080]); import bmesh; from bagian import _keluar; bm = bmesh.new(); R = []
    for z, t, d, w in zip(zz, top, dasar, hb): u = np.linspace(-np.pi / 2, np.pi / 2, 17); R.append([bm.verts.new((w * np.sign(np.sin(k)) * abs(np.sin(k)) ** .6, d + max(t - d, .004) * np.cos(k) ** .6 if abs(k) < 1.57 else d, z - .045 * (np.sin(k)) ** 2 * (z > .05))) for k in u])
    for i in range(14):
        for j in range(16): bm.faces.new([R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('karbon', _keluar(bm, .3)); kk = np.linspace(-1.55, 1.55, 25); mu = np.array([(.086 * np.sign(np.sin(k)) * abs(np.sin(k)) ** .6, 1.140 + .030 * max(np.cos(k), 0) ** .6, .087 - .045 * np.sin(k) ** 2) for k in kk]); add('karbon', sapu(mu, kotak(.005, .004, .5), up=(0, 0, 1), tajam=.3)); ml = len(mu); mv = np.vstack([mu * [.94, 1, 1] + [0, -.004, .001], mu * [.94, 0, 1] + [0, 1.140, .001]]); i_ = np.arange(ml - 1); add('gelap', (mv, np.vstack([np.stack([i_, i_ + ml, i_ + 1], 1), np.stack([i_ + 1, i_ + ml, i_ + ml + 1], 1)]), np.tile([0, 0, 1.], (2 * ml, 1))))
    ex = np.linspace(-.072, .072, 7); add('gelap', *[sapu(np.stack([ex, np.full(7, y) - 1.2 * ex ** 2, np.full(7, z)], 1), kotak(.007, .004, .5), up=(0, 1, 0)) for y, z in ((1.116, -.43), (1.106, -.455), (1.097, -.480))])
    add('gelap', A(halus([(.36, .175), (.335, .420), (.08, .405), (.06, .175)], 2), lebar=.004, tutup=True), A([(-.215, x) for x in np.linspace(.115, .418, 8)], lebar=.005), A(gb[(np.abs(gb[:, 1]) < .7) & (gb[:, 1] > 0)], lebar=.006))
    # ---- garis panel ----
    pintu = halus([(.965, .715), (.945, .60), (.930, .50), (.925, .44)], 2, False); blk = halus([(-.235, 1.015), (-.262, .92), (-.290, .845), (-.318, .800)], 1, False); add('gelap', S(pintu, lebar=.005), S(blk, lebar=.005), S(halus([(-.430, .795), (-.445, .76), (-.438, .72), (-.425, .690)], 1, False), lebar=.005), S(halus([(-.095, .262), (-.105, .21), (-.075, .16)], 1, False), lebar=.005))
    add('gelap', S(halus([(-.66, .682), (-.80, .668), (-.93, .630), (-1.05, .585)], 2, False), lebar=.005), A(halus([(1.275, .56), (1.60, .452), (1.95, .345), (2.27, .268), (2.36, .262)], 1, False), lebar=.005), S(halus([(1.255, .745), (1.225, .68), (1.205, .63)], 1, False), lebar=.005), S(halus([(.10, .748), (-.06, .757), (-.25, .787)], 2, False), lebar=.013))
    ck = SB.CERUK[(SB.CERUK[:, 1] >= 0) & (SB.CERUK[:, 0] < -1.62)]; ck = np.vstack([ck[ck[:, 1] > .001], [(-1.835, 0)]]); add('gelap', A(ck, lebar=.005, jarak=.02)); t = np.linspace(0, 2 * np.pi, 24); add('gelap', (lambda q: cermin(q))(pita(np.stack([-.70 + .062 * np.cos(t), .735 + .055 * np.sin(t)], 1), 0, 1.05, .4, lebar=.0025)))
    # ---- ambang samping + sirip kecil di belakang roda depan ----
    r = lengkung([(.900, .118, .985), (.880, .112, .75), (.868, .110, .35), (.868, .110, 0), (.880, .112, -.40), (.905, .116, -.75), (.925, .120, -.945)], 22); add('karbon', dua(sapu(r, [(-.034, .000), (-.030, .010), (.02, .018), (.06, .040), (.06, -.016), (-.020, -.012)], skala=[(1, a) for a in np.r_[.4, .8, np.ones(18), .8, .5]], tajam=.6)), dua(sapu(r[2:-3] + [.006, .020, 0], kotak(.004, .008, .5), tajam=.4)))
    add('karbon', dua(pindah(pelat(halus([(.985, .115), (.965, .165), (.90, .182), (.845, .184), (.80, .160), (.755, .124), (.70, .112)], 1), .008, 0, 0, .003, 1), (.918, 0, 0), 0, .06, 0)))
    # ---- buntut: garis LED tipis di tepi dek, kisi, knalpot tengah, reflektor ----
    G = np.vstack([GARIS[:-1]]) + [0, 0]; g2 = np.gradient(G, axis=0); g2 /= np.linalg.norm(g2, axis=1, keepdims=True); G = G + np.stack([g2[:, 1], -g2[:, 0]], 1) * .009; w, m = ke_permukaan(G, 2, -2.25, -1.3); add('merah', dua(sapu(w + m * .001, kotak(.0052, .0045, .5), up=m, tajam=.4))); G2 = G + np.stack([g2[:, 1], -g2[:, 0]], 1) * .009; w, m = ke_permukaan(G2, 2, -2.25, -1.3); add('merah2', dua(sapu(w - m * .002, kotak(.0045, .0045, .5), up=m, tajam=.4)))
    add('merah2', P('merah2', geser=.002, dinding=True)); T4 = lambda e, z: np.array([(x * e[0], .548 + y * e[1], z) for x, y in halus([(-.200, .066), (.200, .066), (.190, .030), (.150, -.052), (.130, -.066), (-.130, -.066), (-.150, -.052), (-.190, .030)], 2)])
    add('titanium', sapu(T4((1, 1), -2.070), [(-.014, -.12), (-.014, .004), (-.008, .011), (.006, .010), (.014, .002), (.016, -.12)], up=(0, 0, -1), loop=True, tajam=.4)); add('gelap', pelat(T4((.95, .92), 0)[:, :2], .006, 2, -1.985, 0)); add('titanium', sapu([(0, .480, -2.075), (0, .462, -2.120), (0, .440, -2.128)], kotak(.140, .006, .4), up=(0, .3, -1), skala=[(.95, 1), (1, 1), (1.03, 1)], tajam=.6)); add('titanium', pelat([(-.155, .500), (.155, .500), (.145, .468), (-.145, .468)], .08, 2, -2.050, .004))
    add('karbon', sapu(np.stack([np.linspace(-.70, .70, 21), np.full(21, .470), -2.118 + SB.TAILP(np.abs(np.linspace(-.70, .70, 21)))], 1), [(.02, .012), (-.004, .006), (-.012, -.004), (-.004, -.012), (.06, -.012), (.06, .020)], up=(0, 1, 0), tajam=.5)) if False else None
    # ---- difuser: dua terowongan bersirip + bibir bergelombang ----
    dx = np.linspace(-.27, .27, 15); add('karbon', sapu(np.stack([dx, .176 - .022 * np.cos(dx / .27 * np.pi), np.full(15, -2.085) + .02 * (dx / .27) ** 2], 1), [(0, .005), (-.010, .008), (-.06, .012), (-.36, -.050), (-.36, -.062), (-.02, -.008), (.004, -.004)], tajam=.6))
    for s in (1,):
        tr = lengkung([(.285, .105, -2.095), (.292, .20, -2.120), (.318, .305, -2.125), (.365, .345, -2.120), (.455, .350, -2.108), (.520, .335, -2.090), (.560, .270, -2.065), (.595, .160, -2.035), (.628, .118, -2.015), (.675, .110, -1.995)], 34); add('karbon', dua(sapu(tr, [(-.007, -.24), (-.007, .004), (0, .010), (.007, .004), (.007, -.24)], up=(0, 0, -1), tajam=.5)))
    fin = lambda x, y0, y1, z1, t=.010: pelat(halus([(-1.70, y1 - .03), (z1 + .02, y1), (z1, y1 - .03), (z1 + .025, y0 + .04), (z1 + .06, y0), (-1.75, y0)], 1), t, 0, x, .003, 1); add('karbon', *[dua(fin(*a)) for a in ((.410, .105, .335, -2.09, .012), (.500, .110, .330, -2.07, .010), (.095, .100, .165, -2.05, .008))])
    add('hitam', balok((.30, .030, .010), (0, .262, -2.090), (-.35, 0, 0), .004)); add('gelap', balok((.27, .012, .012), (0, .262, -2.092), (-.35, 0, 0), .003))
    # ---- sayap: elemen utama + sirip, bertemu di ujung melengkung; dua tiang hidrolik ----
    sp = .660; X = np.linspace(-sp, sp, 29); b = np.abs(X) / sp; bow = .044 * (1 - b ** 2.4)
    add('cat', sapu(np.stack([X, .912 + bow + .040 * b ** 6, -1.720 - .020 * b ** 4], 1), foil(.245, .13, .10, .20), skala=[(1, 1 - .15 * q ** 6) for q in b], tajam=.4), sapu(np.stack([X, .966 + bow + .020 * b ** 6, -1.895 + .035 * b ** 4], 1), foil(.195, .11, .13, .58), skala=[(1 + .10 * q ** 4, 1) for q in b], tajam=.4))
    ue = halus([(-1.715, .938), (-1.76, .908), (-1.88, .906), (-1.955, .945), (-2.045, 1.050), (-2.040, 1.082), (-1.990, 1.088), (-1.84, 1.046), (-1.745, .985)], 2); add('cat', dua(pelat(ue, .020, 0, .668, .009, 3)))
    for x in (.455,):
        add('hitam', dua(balok((.060, .026, .13), (x, .915, -1.835), (-.20, 0, 0), .008))); yb = float(SB._dek(np.array([x]), np.array([-1.72]))[0]); a, c = np.array([x, yb - .03, -1.735]), np.array([x, .885, -1.845])
        add('gelap', dua(sapu([a, a * .45 + c * .55], [(p * 1.0, q * 1.0) for p, q in kotak(.030, .042, .4)], up=(0, .4, 1)))); add('krom', *[dua(sapu([a * .5 + c * .5 + [o, 0, 0], c + [o, .012, 0]], bulat(.0095, 10), up=(0, .3, 1))) for o in (-.014, .014)], dua(sapu([(x, yb - .02, -1.80), (x, .80, -1.885), (x, .845, -1.872)], bulat(.013, 10), up=(1, 0, 0)))); add('hitam', dua(pindah(putar([(-.030, .0001), (-.030, .016), (.030, .016), (.030, .0001)], 14), (x, .838, -1.868))))
    # ---- lubang udara di pundak belakang ----
    # ---- spion karbon di tangkai sewarna bodi ----
    m = bola(1, (0, 0, 0), (.098, .056, .095), 2.4, 24); vv = m[0].copy(); vv[:, 1] *= 1 - .25 * (vv[:, 0] / .098); vv[:, 2] -= .035 * (vv[:, 0] / .098) ** 2; vv[:, 2] = np.maximum(vv[:, 2], -.070); at = lambda q, c=(.945, .822, .725): (q[0] + np.array(c), q[1], q[2]); add('piano', dua(at((vv, m[1], m[2]))))
    from mobil.gt3rs_luar import kaca_spion; kc = kaca_spion(.080, .041, -.0725); kv = at(kc[:3]); add('spionluar', (*kv, kc[3]), (*cermin(kv), kc[3] * [-1, 1] + [1, 0])); add('cat', dua(sapu(lengkung([(.815, .652, .640), (.850, .690, .665), (.885, .735, .695), (.915, .778, .722)], 8), kotak(.030, .009, .5), up=(-.6, .8, 0), skala=np.linspace(1.25, .8, 8))))
    # ---- wiper ----
    w = np.array([(1.335, .02), (1.30, .16), (1.23, .32), (1.12, .47)]); w, m = ke_permukaan(lengkung(np.c_[w, w[:, 0] * 0], 10)[:, :2], 1, 1.4, .4); add('gelap', sapu(w + [0, .012, 0], kotak(.009, .006, .4)))
    # ---- stiker: lambang hidung, tulisan buntut, P1 di pintu ----
    add('stiker', tempel((-.036, .036, .462, .498), 2, 2.5, 1.4, SWOOSH, 6, 5, naik=.002)); qd = lambda x, y, z, w, h, u: (np.array([(x + w / 2, y - h / 2, z), (x - w / 2, y - h / 2, z), (x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 0, -1.], (4, 1)), np.array([(u[0], u[2]), (u[1], u[2]), (u[1], u[3]), (u[0], u[3])]))
    add('stiker', tempel((-.11, .11, .375, .430), 2, -2.25, -1.3, NAMA, 14, 4, naik=.0015, balik=True), tempel((-.435, -.365, .395, .430), 2, -2.25, -1.3, PSATU, 6, 4, naik=.0015, balik=True))
    # ---- ruang roda ----
    for c_, R_, x0 in ((FC, FR, .52), (RC, RR, .50)): w = putar([(x0, .0001), (x0, R_ + .012), (.88, R_ + .012), (.930, R_ + .002)], 40); w = pindah(w, (0, c_[1], c_[0])); F_ = bodi.field(np.abs(w[0][:, 0]), w[0][:, 1], w[0][:, 2]); w[0][:, 1] -= np.clip(F_ + .012, 0, .08) * (w[0][:, 1] > .55) * (w[0][:, 0] < .86); tri = w[0][w[1]].mean(1); ok = tri[:, 1] > .20; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    return B, K
def roda(depan):
    B = defaultdict(list); R, w, rim = (.327, .245, .250) if depan else (.3485, .310, .264); o = w / 2
    pr = [(-o + .012, rim - .004), (-o, rim + .012), (-o - .004, (R + rim) / 2 + .006), (-o + .010, R - .016), (-o + .028, R - .003)]
    for x in np.linspace(-o + .055, o - .055, 4): pr += [(x - .005, R), (x - .004, R - .007), (x + .004, R - .007), (x + .005, R)]
    pr += [(o - .028, R - .003), (o - .010, R - .016), (o + .004, (R + rim) / 2 + .006), (o, rim + .012), (o - .012, rim - .004)]; B['ban'].append(putar(pr, 56, tajam=.8))
    B['velg'].append(putar([(o - .012, rim - .002), (o - .001, rim + .004), (o + .002, rim - .003), (o - .005, rim - .012), (o - .022, rim - .016), (o - .026, rim - .024), (o - .060, rim - .028), (-o + .02, rim - .030)], 60, tajam=.8)); m = 9
    for k in range(10):                                     # sepuluh palang ramping, berpasangan di pangkal
        s = 1 if k % 2 else -1; a0 = (k + .5) * 2 * np.pi / 10; a1 = a0 - s * .055; r = np.array([.052, .085, .125, .170, .212, rim - .008]); x = o - np.array([.050, .046, .038, .026, .016, .007]); a = np.interp(r, [.05, .15, rim], [a1, a0 - s * .012, a0])
        B['velg'].append(sapu(lengkung(np.stack([x, r * np.cos(a), r * np.sin(a)], 1), m), [(.0100, .002), (.0055, .010), (-.0055, .010), (-.0100, .002), (-.0080, -.016), (.0080, -.016)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, m), [0, .35, .7, 1], [1.5, .92, .85, 1.15])], tajam=.7))
    for k in range(5): a = k * 2 * np.pi / 5; B['krom'].append(pindah(putar([(0, .0055), (.005, .005), (.005, .0001)], 8), (o - .042, .046 * np.cos(a), .046 * np.sin(a))))
    B['velg'].append(putar([(o - .075, .070), (o - .050, .066), (o - .042, .056), (o - .042, .030)], 40)); B['gelap'].append(putar([(o - .046, .031), (o - .034, .029), (o - .030, .026), (o - .030, .0001)], 30)); u = SWOOSH; B['stiker'].append((np.array([(o - .0294, b * .010, -a * .020) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile([1., 0, 0], (4, 1)), np.array([(u[0], u[2]), (u[1], u[2]), (u[1], u[3]), (u[0], u[3])])))
    d = o - .115 if depan else o - .145; B['cakram'].append(putar([(d + .016, .085), (d + .016, .195), (d - .016, .195), (d - .016, .085)], 48)); B['gelap'].append(putar([(d + .02, .085), (d + .040, .080), (d + .046, .055)], 24)); B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 30)); return B
def kaliper(depan):
    o = .1225 if depan else .155; d = o - .115 if depan else o - .145; r = .165; a = np.linspace(-.55, .55, 10); return sapu(np.stack([np.full(10, d + .012), r * np.sin(a), -r * np.cos(a)], 1), kotak(.038, .042, .35), up=(1, 0, 0), tajam=.7)
