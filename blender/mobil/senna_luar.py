"""McLaren Senna: panel + komponen luar + roda."""
import numpy as np, bodi; from collections import defaultdict
from potong import *; from bagian import *; from mobil import senna_bodi as SB
FC, RC, FR, RR = (1.335, .327), (-1.335, .349), .375, .397
S_ = lambda: None
def st(x0, y0, x1, y1): return x0 / 2048, x1 / 2048, 1 - y1 / 1024, 1 - y0 / 1024      # piksel atlas stiker -> uv
SWOOSH, SENNA, MIKRO = st(0, 0, 512, 256), st(512, 0, 1536, 256), st(0, 256, 512, 512)
KNALPOT = ((0, .780), (.0545, .690), (-.0545, .690))
def foil(c, t, cam, a, n=11):
    u = np.linspace(0, 1, n) ** 1.3; y = 5 * t * (.2969 * np.sqrt(u) - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1015 * u ** 4); m = -cam * 4 * u * (1 - u); p = np.vstack([np.stack([u, m + y], 1), np.stack([u, m - y], 1)[::-1][1:-1]]) * c; ca, sa = np.cos(a), np.sin(a); return [(q[0] * ca - q[1] * sa, q[1] * ca + q[0] * sa) for q in p]
def pers(poly, naik=0., sumbu=2, dari=2.45, ke=1.4): a, n = ke_permukaan(np.array(poly, float), sumbu, dari, ke); return a + n * naik, n
def rakit_mobil(h=.013):
    bodi.pakai(SB.field, SB.KOTAK); B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    v, f, n = bodi.mesh(h); f = f[v[f].mean(1)[:, 0] > -h * .6]; K = Kulit(v, f, n)
    K.potong('buang', lambda p: p[:, 0] - .0005, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .52); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .50)
    kiri = lambda c, m: (c[:, 0] > .40) & (m[:, 0] > .15); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.45) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.60) & (m[:, 2] < .15)
    # ---- kabin: semua karbon, lalu kaca ----
    kb = lambda p: .010 - SB.badan(np.abs(p[:, 0]), p[:, 1], p[:, 2]); K.potong('kabin', kb, lambda c, m: (c[:, 2] > -1.30) & (c[:, 2] < 1.45) & (c[:, 1] > .74))
    ws = halus([(.175, -.5), (.175, .20), (.205, .36), (.262, .500), (.36, .545), (.50, .583), (.70, .625), (.90, .655), (1.05, .662), (1.17, .635), (1.27, .53), (1.345, .30), (1.365, -.5)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, ATAS], ws), atas, ('kabin',)); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], ws) + .018, .022 - SB.badan(np.abs(p[:, 0]), p[:, 1], p[:, 2])), atas, ('bingkai',))
    K.potong('kaca', lambda p: sdf(p[:, ATAS], halus([(-.64, -.4), (-.64, .235), (-.70, .245), (-1.00, .185), (-1.03, .15), (-1.03, -.4)], 1)), atas, ('kabin',))
    dlo = halus([(-.232, .872), (-.246, 1.095), (-.10, 1.118), (.10, 1.120), (.33, 1.098), (.55, 1.036), (.72, .952), (.88, .852), (.90, .822), (.80, .815), (.45, .828), (0, .856)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, SISI], dlo), kiri, ('kabin',)); K.potong('kaca', lambda p: sdf(p[:, SISI], dlo) + .015, kiri, ('bingkai',))
    K.potong('kaca2', lambda p: sdf(p[:, SISI], halus([(-.500, .945), (-.492, 1.000), (-.355, 1.050), (-.335, 1.035), (-.345, .935), (-.49, .930)], 2)), kiri, ('kabin',))
    # ---- kap karbon + lubang + tulang tengah ----
    kap = halus([(.95, -.7), (.95, .70), (1.10, .70), (1.20, .655), (1.32, .612), (1.45, .530), (1.60, .430), (1.75, .312), (1.86, .195), (1.925, .088), (1.93, -.7)], 1); tulang = [(1.38, -.3), (1.38, .200), (1.44, .205), (2.165, .040), (2.180, .020), (2.180, -.3)]
    lub = halus([(1.425, .245), (1.420, .470), (1.445, .500), (1.52, .455), (1.66, .350), (1.80, .220), (1.868, .128), (1.850, .112), (1.65, .172), (1.47, .222)], 1)
    K.potong('lubkap', lambda p: sdf(p[:, ATAS], lub), atas); K.potong('karbon', lambda p: np.minimum(sdf(p[:, ATAS], kap), sdf(p[:, ATAS], tulang)), atas)
    # ---- lampu depan ----
    HL = halus([(.448, .440), (.446, .418), (.480, .404), (.60, .412), (.770, .428), (.822, .452), (.852, .540), (.858, .610), (.838, .648), (.800, .655), (.700, .632), (.590, .575), (.510, .500)], 2)
    LP = halus([(.600, .545), (.625, .528), (.770, .548), (.832, .575), (.836, .628), (.800, .640), (.710, .618), (.640, .582)], 2)
    K.potong('soket', lambda p: sdf(p[:, DEPAN], HL), muka); K.potong('lampu', lambda p: sdf(p[:, DEPAN], LP), muka, ('soket',)); K.potong('lubdlm', lambda p: SB.lorong(*p.T) - .007, lambda c, m: (c[:, 0] > .42) & (c[:, 2] > 1.55))
    # ---- mulut depan ----
    K.potong('mulut', lambda p: sdf(p[:, DEPAN], halus([(-.6, .360), (.330, .360), (.385, .345), (.425, .250), (.462, .150), (.46, .05), (-.6, .05)], 1)), muka)
    # ---- samping ----
    kp = halus([(-.120, .706), (-.060, .716), (.30, .706), (.845, .694), (.862, .682), (.845, .640), (.780, .490), (.700, .370), (.648, .322), (.600, .322), (.40, .350), (.18, .400), (.06, .450), (-.02, .520), (-.09, .630)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, SISI], kp), kiri); K.potong('kaca', lambda p: sdf(p[:, SISI], kp) + .014, kiri, ('bingkai',))
    K.potong('jala', lambda p: np.maximum.reduce([np.abs(p[:, 2] - SB.BIBIR(p[:, 1]) - .012) - .052, .415 - p[:, 1], p[:, 1] - .862, SB.lipat(p)]), lambda c, m: c[:, 0] > .5)
    K.potong('jala2', lambda p: sdf(p[:, SISI], halus([(-.62, .835), (-.455, .838), (-.440, .800), (-.425, .660), (-.400, .520), (-.350, .435), (-.40, .43), (-.62, .60)], 2)), lambda c, m: (c[:, 0] > .5) & (c[:, 2] > SB.BIBIR(c[:, 1]) - .01) & (m[:, 0] > -.3))
    K.potong('kanal', lambda p: sdf(p[:, SISI], halus([(-.535, .215), (-.50, .275), (-.41, .325), (-.30, .350), (-.19, .352), (-.170, .335), (-.21, .285), (-.29, .230), (-.38, .195), (-.50, .195)], 2)), kiri)
    K.potong('karbon', lambda p: p[:, 1] - np.where(p[:, 2] < -.5, .215 , .188) , lambda c, m: (c[:, 2] < 1.25) & (c[:, 2] > -1.25)); K.potong('karbon', lambda p: p[:, 1] - .30, lambda c, m: (m[:, 1] < -.6) & (c[:, 1] < .24))
    K.potong('karbon', lambda p: np.maximum(p[:, 1] - .168, 1.6 - p[:, 2]), None); K.potong('karbon', lambda p: np.maximum(sdf(p[:, SISI], [(1.55, .05), (1.55, .60), (1.705, .505), (1.735, .43), (1.790, .22), (1.80, .05)]), .5 - p[:, 0]), lambda c, m: m[:, 0] > -.2)
    # ---- dek belakang: sumur berkisi, tengah karbon ----
    sumur = halus([(-.760, .500), (-.90, .610), (-1.00, .690), (-1.08, .706), (-1.40, .690), (-1.72, .655), (-1.80, .630), (-1.80, .330), (-1.60, .270), (-1.44, .280), (-1.20, .365), (-.95, .445)], 1)
    K.potong('sumur', lambda p: sdf(p[:, ATAS], sumur), atas); teng = halus([(-.95, -.5), (-.95, .38), (-1.08, .275), (-1.25, .185), (-1.45, .128), (-1.65, .130), (-1.85, .170), (-2.1, .23), (-2.1, -.5)], 1); K.potong('karbon', lambda p: sdf(p[:, ATAS], teng), atas, ('cat', 'kabin'))
    # ---- buntut ----
    bk = [(-.3, .735), (.16, .735), (.22, .748), (.40, .752), (.66, .748), (.76, .730), (.815, .690), (.845, .600), (.870, .500), (.886, .440), (.895, .30), (1.1, .30), (1.1, .05), (-.3, .05)]
    K.potong('karbon', lambda p: np.maximum.reduce([-.016 - SB.ekor(np.abs(p[:, 0]), p[:, 1], p[:, 2]), .56 - p[:, 1], np.abs(p[:, 0]) - .80 - (.76 - p[:, 1]) * .30]), lambda c, m: c[:, 2] < -1.6)      # bibir karbon mengikuti tepi atas buntut
    K.potong('karbon', lambda p: sdf(p[:, DEPAN], bk), buntut); K.potong('karbon', lambda p: p[:, 1] - (.43 + (p[:, 2] + 1.72) * -.28), lambda c, m: c[:, 2] < -1.66)
    K.potong('celah', lambda p: sdf(p[:, DEPAN], halus([(.13, .705), (.30, .728), (.62, .728), (.74, .705), (.76, .690), (.60, .690), (.15, .682)], 1)), buntut, ('karbon',))
    K.potong('sarang', lambda p: sdf(p[:, DEPAN], halus([(-.6, .600), (.10, .600), (.16, .632), (.76, .630), (.796, .612), (.826, .500), (.818, .484), (-.6, .484)], 1)), buntut, ('karbon',))
    K.potong('merah2', lambda p: sdf(p[:, DEPAN], [(.31, .652), (.765, .656), (.775, .672), (.755, .678), (.325, .672)]), buntut, ('karbon',))
    K.potong('rongga', lambda p: sdf(p[:, DEPAN], halus([(-.5, .405), (.33, .405), (.40, .392), (.70, .386), (.765, .365), (.80, .27), (.80, .10), (-.5, .10)], 1)), buntut, ('karbon',))
    K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']
    P = lambda *a, **k: dua(K.ambil(*a, **k)); add('cat', P('cat')); add('kaca', P('kaca', geser=-.002)); add('piano', P('bingkai', geser=-.001), P('kaca2', geser=-.003, dinding=True)); add('karbon', P(['kabin', 'karbon'], geser=.0004))
    add('gelap', P('lubkap', geser=-.055, dinding=True), P('jala', geser=-.030, dinding=True, arah=(.3, 0, 1)), P('jala2', geser=-.020, dinding=True, arah=(1, 0, 0)), P('kanal', geser=-.085, dinding=True, arah=(1, 0, 0)), P('sumur', geser=-.105, dinding=True, arah=(0, 1, 0)), P('celah', geser=-.05, dinding=True, arah=(0, 0, -1)), P('sarang', geser=-.05, dinding=True, arah=(0, 0, -1)), P('rongga', geser=-.09, dinding=True, arah=(0, 0, -1)), P('mulut', geser=-.10, dinding=True, arah=(0, 0, 1)), P('lubdlm', geser=-.002)); add('hitam', P('soket', geser=-.050, dinding=True))
    # ---- lampu: rumah, 5 blok LED, punggung karbon, batang DRL ----
    lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv - ln * .004, lf, ln))); add('piano', P('lampu', geser=-.040, dinding=True))
    T = lambda p, q: (lambda a, m: (a + m * q, m))(*pers(p))
    for i, x in enumerate(np.linspace(.662, .806, 4)):
        c, m = T([(x, .566 + (x - .655) * .24)], -.026); from mathutils import Vector; R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(m[0])).to_matrix()); w = .036; ori = lambda q, o=(0, 0, 0): (q[0] @ R.T + c[0] + R @ np.array(o), q[1], q[2] @ R.T)
        add('krom', dua(ori(balok((w, .046, .012), b=.006)))); add('drl', dua(ori(balok((w * .66, .020, .008), (0, .007, .004), b=.004)))); add('gelap', dua(ori(balok((w * .74, .013, .006), (0, -.012, .004), b=.003))))
    q, m = T(np.stack([np.linspace(.480, .826, 14), .452 + .042 * np.linspace(0, 1, 14) + .016 * np.sin(np.linspace(0, np.pi, 14))], 1), -.020); add('karbon', dua(sapu(q, [(-.040, -.012), (-.020, .012), (.004, .018), (.020, .006), (.022, -.020), (-.036, -.024)], up=m.mean(0), skala=[(a, a) for a in np.r_[.35, .7, np.linspace(.9, 1.1, 10), 1., .7]], tajam=.5)))
    q, m = T(np.stack([np.linspace(.500, .800, 14), .428 + .030 * np.linspace(0, 1, 14)], 1), -.010); add('hitam', dua(sapu(q - m * .004, kotak(.013, .008, .5), up=m.mean(0), tajam=.5))); add('drl', dua(sapu(q[1:-1] + m[1:-1] * .003, kotak(.0052, .0036, .5), up=m.mean(0), tajam=.4)))
    # ---- bilah aero oranye bertumpuk + aktuator ----
    for i, (y, z0, z1, x0, x1) in enumerate(((.338, 2.075, 1.835, .515, .775), (.232, 2.150, 1.895, .535, .765))):
        X = np.linspace(x0, x1, 7); p = np.stack([X, y + .020 * (X - x0) / (x1 - x0), z0 - (X - x0) * .52], 1); add('oranye2', dua(sapu(p, [(0, -.004), (-.005, .002), (.05, .026), (.13, .064), (.20, .072), (.205, .062), (.13, .046), (.05, .010)], up=(0, 1, 0), tajam=.45)))
        for k in (0, 1): add('oranye2', dua(balok((.006, .055, .15), (p[-1][0] if k else p[0][0], p[-1][1] + .028 if k else p[0][1] + .024, p[-1][2] - .10 if k else p[0][2] - .10), (.25, 0, 0), .002, 1)))
        add('krom', dua(pindah(putar([(-.018, .0001), (-.018, .008), (.010, .008), (.010, .013), (.018, .013), (.018, .0001)], 14), (x1 + .012, y + .035, p[-1][2] - .03))))
    add('karbon', dua(sapu([(.640, .150, 1.96), (.640, .28, 1.92), (.640, .40, 1.88)], kotak(.006, .05, .4), up=(0, 0, 1))))
    # ---- splitter besar ----
    sx = np.array([0, .15, .30, .42, .53, .64, .74, .82, .88, .925, .945, .950]); sz = np.array([2.452, 2.450, 2.438, 2.412, 2.370, 2.310, 2.225, 2.130, 2.030, 1.900, 1.760, 1.665]); sy = np.interp(sx, [0, .40, .55, .80, .95], [.133, .133, .128, .130, .140]); q = lengkung(np.stack([sx, sy, sz], 1), 26); full = np.vstack([(q * [-1, 1, 1])[:0:-1], q]); add('karbon', sapu(full, [(0, .010), (.010, .020), (.050, .017), (.20, .012), (.42, .010), (.42, -.012), (.03, -.018), (.006, -.012)], tajam=.6))
    for x, w, z, zl in ((.505, .035, 2.17, .26), (.865, .040, 1.90, .26)): add('karbon', dua(sapu(lengkung([(x, .137, z + zl * .62), (x, .152, z + zl * .30), (x, .178, z), (x, .185, z - .12)], 8), [(-w * 1.6, -.02), (-w, .004), (-w * .4, .010), (w * .4, .010), (w, .004), (w * 1.6, -.02)], tajam=.3)))
    ey = lengkung([(.952, .150, 1.67), (.956, .158, 1.80), (.945, .166, 1.92), (.905, .166, 2.04)], 10); add('karbon', dua(sapu(ey, kotak(.006, .020, .4))))
    # ---- mulut: bilah tegak & jaring ----
    add('karbon', dua(pelat([(2.26, .355), (2.16, .355), (2.12, .150), (2.30, .150)], .014, 0, .355, .004, 1))); add('stiker', sarang((-.40, .40, .150, .345), 2.215, 1)); add('hitam', balok((.90, .012, .20), (0, .146, 2.18), b=.003))
    # ---- kisi kap: bilah melintang ----
    for t in np.linspace(.12, .88, 5):
        a = np.array([1.43 + t * .36, 0]); xa, xb = np.interp(a[0], [1.42, 1.65, 1.86], [.235, .170, .115]), np.interp(a[0], [1.42, 1.45, 1.52, 1.66, 1.80, 1.87], [.48, .50, .455, .35, .22, .125]); w, m = ke_permukaan(np.array([(a[0], x) for x in np.linspace(xa, xb, 5)]), 1, 1.2, .4); add('karbon', dua(sapu(w - [0, .024, 0], [(-.026, .014), (.016, -.010), (.018, -.015), (-.024, .008)], up=(0, 1, 0), tajam=.6)))
    # ---- atap: garis tutup, snorkel ----
    A = lambda p, **k: dua(pita(p, 1, 1.4, .4, **k)); S = lambda p, **k: dua(pita(p, 0, 1.05, .4, **k)); Df = lambda p, **k: pita(p, 2, 2.45, 1.2, **k); Z = lambda p, **k: pita(p, 2, -2.2, -1.3, **k)
    zz = np.linspace(-.02, -.68, 15); top = np.interp(-zz, [.02, .10, .20, .35, .50, .62, .68], [1.226, 1.232, 1.226, 1.198, 1.150, 1.100, 1.066]); dasar = SB.ROOF(zz) - .020; hb = np.interp(-zz, [.02, .2, .5, .68], [.150, .152, .132, .095]); import bmesh; from bagian import _keluar; bm = bmesh.new(); R = []
    for z, t, d, w in zip(zz, top, dasar, hb): u = np.linspace(-np.pi / 2, np.pi / 2, 17); R.append([bm.verts.new((w * np.sign(np.sin(k)) * abs(np.sin(k)) ** .45, d + max(t - d, .004) * np.cos(k) ** .42 if abs(k) < 1.57 else d, z - .045 * (np.sin(k)) ** 2 * (z > -.05))) for k in u])
    for i in range(14):
        for j in range(16): bm.faces.new([R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('karbon', _keluar(bm, .3)); mu = np.array([q for q in [(.150 * np.sign(np.sin(k)) * abs(np.sin(k)) ** .45, 1.172 + .054 * max(np.cos(k), 0) ** .42, -.02 - .045 * np.sin(k) ** 2) for k in np.linspace(-1.55, 1.55, 25)]]); add('karbon', sapu(mu, kotak(.006, .005, .5), up=(0, 0, 1), tajam=.3)); ml = len(mu); mv = np.vstack([mu * [.94, 1, 1] + [0, -.006, -.07], (mu * [.94, 0, 1]) + [0, 1.168, -.07]]); i_ = np.arange(ml - 1); add('gelap', (mv, np.vstack([np.stack([i_, i_ + ml, i_ + 1], 1), np.stack([i_ + 1, i_ + ml, i_ + ml + 1], 1)]), np.tile([0, 0, 1.], (2 * ml, 1))))
    add('gelap', A([(-.245, x) for x in np.linspace(.155, .44, 9)], lebar=.005), pita([(-.245, x) for x in np.linspace(-.1, .1, 3)], 1, 1.4, .4) if False else A([(z, x) for z, x in ((.25, .515), (0, .485), (-.25, .430), (-.5, .372), (-.8, .310), (-.95, .275))], lebar=.004))
    for s in (1, -1): p = lengkung([(.30, .50 * s, 0), (.0, .478 * s, 0), (-.30, .418 * s, 0), (-.60, .350 * s, 0), (-.90, .285 * s, 0)], 24); w, m = ke_permukaan(np.abs(p[:, :2]) * [1, 1] * np.stack([np.sign(p[:, 0]), 0 * p[:, 0] + 1], 1), 1, 1.4, .4); w[:, 0] *= s; add('karbon', sapu(w + [0, .001, 0], [(-.010, -.004), (-.004, .006), (.004, .006), (.010, -.004)], tajam=.3))
    # ---- garis panel ----
    pintu = halus([(-.232, .872), (-.262, .82), (-.285, .74), (-.275, .62), (-.235, .50), (-.200, .40), (-.170, .32), (-.09, .20)], 2, False); fend = halus([(.93, .800), (.875, .720), (.862, .66), (.80, .53), (.72, .395), (.64, .305), (.52, .21), (.47, .19)], 2, False)
    add('gelap', S(pintu, lebar=.005), S(fend, lebar=.005), S(halus([(1.62, .585), (1.68, .572), (1.735, .562)], 1, False)), S([(-.95, .392), (-.80, .388), (-.60, .384), (-.42, .386)], lebar=.003), A([(1.12, .69), (1.14, .73), (1.17, .80)], lebar=.004)); add('gelap', S(halus([(-.500, .945), (-.492, 1.000), (-.355, 1.050), (-.335, 1.035), (-.345, .935), (-.49, .930)], 2), lebar=.004, tutup=True))
    t = np.linspace(0, 2 * np.pi, 30); add('gelap', dua(Df(np.stack([.25 + .012 * np.cos(t), .405 + .010 * np.sin(t)], 1), lebar=.0025, jarak=.006)), *[dua(Z(np.stack([x + .013 * np.cos(t), .435 + .012 * np.sin(t)], 1), lebar=.003, jarak=.006)) for x in (.42,)])
    add('karbon', dua(sapu(np.stack([np.linspace(-.12, .845, 14), np.zeros(14), np.linspace(-.12, .845, 14)], 1)[:0], kotak(.01, .01))) if False else dua(sapu(ke_permukaan(np.array([(-.10, .714), (.10, .712), (.40, .705), (.70, .698), (.85, .690)]), 0, 1.05, .4)[0] + [.002, .004, 0], kotak(.004, .003, .4), up=(1, 0, 0))))
    # gagang & engsel di kaca bawah
    # ---- ambang samping karbon ----
    r = lengkung([(.895, .150, .955), (.890, .140, .70), (.875, .136, .35), (.875, .136, 0), (.880, .138, -.40), (.900, .142, -.75), (.925, .146, -.925)], 22); add('karbon', dua(sapu(r, [(-.030, .002), (-.024, .012), (.03, .022), (.08, .056), (.08, -.026), (-.020, -.014)], skala=[(1, a) for a in np.r_[.4, .8, np.ones(18), .8, .5]], tajam=.6)), dua(sapu(r[2:-3] + [.022, .012, 0], kotak(.004, .010, .5), tajam=.4)))
    # sirip karbon di mulut kanal samping
    add('karbon', dua(sapu(lengkung([(.80, .350, -.17), (.845, .362, -.30), (.862, .335, -.43), (.868, .270, -.53)], 12), kotak(.014, .005, .5), up=(0, 1, 0), tajam=.4)))
    # ---- sumur dek: rumah kisi + jaring + bilah ----
    pod = [(-1.10, .640), (-1.02, .560), (-1.12, .470), (-1.36, .345), (-1.56, .345), (-1.66, .440), (-1.62, .600), (-1.45, .655)]; pp = halus(pod, 2); pm = halus([(a * .72 - .28 * 1.36, b * .72 + .28 * .505) for a, b in pod], 2); yy = lambda P, d: np.array([(b, SB._dek(np.array([b]), np.array([a]))[0] + d, a) for a, b in P])
    L0, L1, L2 = yy(pp, -.10), yy(halus([(a * .86 - .14 * 1.36, b * .86 + .14 * .505) for a, b in pod], 2), -.022), yy(pm, -.045); m_ = len(L0); i_ = np.arange(m_); j_ = (i_ + 1) % m_
    for a, b, k in ((L0, L1, 'karbon'), (L1, L2, 'karbon')):
        v_ = np.vstack([a, b]); ff = np.vstack([np.stack([i_, j_, i_ + m_], 1), np.stack([j_, j_ + m_, i_ + m_], 1)]); nn = np.cross(v_[j_] - v_[i_], v_[i_ + m_] - v_[i_]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        if nn[:, 1].mean() < 0: ff, nn = ff[:, ::-1], -nn
        add(k, dua((v_, ff, np.vstack([nn, nn]))))
    a, m = L2, L2.mean(0); uv_ = np.vstack([[m[0], m[2]], L2[:, [0, 2]]]); uv_ = np.stack([(uv_[:, 0] - .28) / .45 * .25, .5 + (uv_[:, 1] + 1.75) / .9 * .25], 1); vv = np.vstack([m, L2]); ff = np.stack([np.zeros(m_, int), i_ + 1, j_ + 1], 1); g = np.cross(vv[ff[0][1]] - vv[ff[0][0]], vv[ff[0][2]] - vv[ff[0][0]]); ff = ff[:, ::-1] if g[1] < 0 else ff; N1 = np.tile([0, 1., 0], (m_ + 1, 1)); add('gelap', dua((vv - [0, .02, 0], ff, N1))); add('stiker', (vv, ff, N1, uv_), (vv * [-1, 1, 1], ff[:, ::-1], N1, uv_))
    for z, x0, x1 in ((-.90, .43, .56), (-.97, .47, .63)): X = np.linspace(x0, x1, 5); add('karbon', dua(sapu([(x, SB._dek(np.array([x]), np.array([z]))[0] - .022, z - (x - x0) * .5) for x in X], [(-.030, .010), (.022, -.012), (.024, -.018), (-.028, .003)], tajam=.6)))
    # tulang tengah dek
    zc = np.linspace(-1.02, -1.78, 12); add('karbon', sapu(np.stack([0 * zc, SB.field and np.maximum(SB.HOOD(zc), SB.ROOF(zc)) + .010, zc], 1), [(-.022, -.01), (-.007, .014), (.007, .014), (.022, -.01)], tajam=.4))
    # ---- knalpot tiga dalam rumah segi enam ----
    hx = halus([(.058, .842), (.092, .812), (.150, .700), (.146, .668), (.088, .632), (-.088, .632), (-.146, .668), (-.150, .700), (-.092, .812), (-.058, .842)], 1); H3 = np.array([(x, y, -2.004 + (.80 - y) * -.05) for x, y in hx]); add('karbon', sapu(H3, [(-.012, -.13), (-.012, -.004), (-.004, .009), (.008, .008), (.020, -.006), (.022, -.06), (-.03, -.24)], up=(0, 0, -1), loop=True, tajam=.45)); add('gelap', pelat(hx, .01, 2, -1.955, 0))
    pi = putar([(.10, .0385), (-.040, .0385), (-.046, .0405), (-.050, .0435), (-.046, .0465), (-.030, .0465), (.10, .0465)], 32, 2); dl = putar([(.06, .0385), (.06, .0001)], 24, 2)
    for x, y in KNALPOT: add('titanium', pindah(pi, (x, y, -1.972))); add('gelap', pindah((dl[0], dl[1][:, ::-1], -dl[2]), (x, y, -1.985)))
    # ---- batang lampu rem, jaring sarang lebah, reflektor ----
    add('merah2', P('merah2', geser=.002, dinding=True)); lb = np.stack([np.linspace(.325, .757, 12), np.full(12, .666)], 1); w, m = ke_permukaan(lb, 2, -2.2, -1.3); add('merah', dua(sapu(w + m * .005, kotak(.0060, .0045, .5), up=(0, 0, -1))))
    sx_ = np.linspace(-.808, .808, 21); sz_ = -1.978 + SB.TAILP(np.abs(sx_)); sv = np.vstack([np.stack([sx_, 0 * sx_ + y, sz_], 1) for y in (.488, .634)]); si = np.arange(20); su = np.vstack([np.stack([(sx_ + .81) / 1.8, 0 * sx_ + v], 1) for v in (.25, .25 + .146 / .45 * .25)]); add('stiker', (sv, np.vstack([np.stack([si, si + 21, si + 1], 1), np.stack([si + 1, si + 21, si + 22], 1)]), np.tile([0, 0, -1.], (42, 1)), su)); add('oranye2', dua(pindah(balok((.155, .026, .03), b=.007), (.690, .352, -2.000), 0, .10, -.10)))
    add('karbon', dua(sapu(lengkung([(.60, .370, -2.00), (.70, .366, -1.99), (.79, .350, -1.955), (.845, .30, -1.90), (.880, .205, -1.86)], 14), kotak(.014, .012, .5), up=(0, 0, -1), tajam=.4)))
    # ---- difuser + sirip ----
    dx = np.linspace(-.60, .60, 15); add('karbon', sapu(np.stack([dx, np.full(15, .338) - .10 * (np.abs(dx) / .6) ** 6, np.full(15, -2.030) + .03 * (dx / .6) ** 2], 1), [(0, .006), (-.012, .010), (-.05, .006), (-.40, -.205), (-.40, -.218), (-.02, -.012), (.004, -.004)], tajam=.6))
    fin = lambda x, y0, z1, t=.012: pelat(halus([(-1.60, .30), (-1.95, .352), (z1 + .015, .365), (z1, .34), (z1 + .012, y0 + .05), (z1 + .05, y0), (-1.93, y0 - .004), (-1.60, .165)], 1), t, 0, x, .003, 1)
    add('karbon', *[dua(fin(x, y0, z, t)) for x, y0, z, t in ((.135, .150, -2.075, .012), (.325, .135, -2.095, .022), (.565, .150, -2.050, .013))]); add('hitam', balok((.17, .075, .06), (0, .378, -2.000), b=.016, s=3)); add('gelap', pindah(putar([(-.012, .0001), (-.012, .018), (0, .022)], 20, 2), (0, .378, -2.024))); add('krom', pindah(putar([(-.012, .0001), (-.010, .008), (-.004, .010)], 14, 2), (0, .378, -2.026)))
    add('karbon', dua(balok((.31, .014, .05), (.735, .195, -1.90), (0, .1, 0), .004)))
    # ---- sayap: bilah lebar, tiang leher angsa, pelat ujung mint ----
    sp = .935; X = np.linspace(-sp, sp, 27); b = np.abs(X) / sp; cp = np.stack([X, 1.108 + .012 * b ** 2, -1.735 - .035 * b ** 2], 1); add('karbon', sapu(cp, foil(.500, .115, .06, .17), skala=[(1 - .16 * q ** 3, 1) for q in b], tajam=.5))
    add('karbon', sapu(np.stack([X, 1.196 + .012 * b ** 2, -2.205 + .03 * b ** 2], 1), [(0, -.004), (.004, .008), (.058, .036), (.062, .032), (.014, -.006)], tajam=.6))
    ep = halus([(-2.205, 1.185), (-2.185, 1.216), (-2.12, 1.214), (-1.87, 1.160), (-1.79, 1.110), (-1.725, 1.020), (-1.728, .985), (-1.78, .974), (-2.07, .968), (-2.115, .985), (-2.155, 1.050)], 2); add('cat', dua(pelat(ep, .020, 0, .952, .007, 3))); add('krom', *[dua(pindah(putar([(0, .008), (.004, .0075), (.005, .0001)], 14), (.962, y, z))) for z, y in ((-2.14, 1.135), (-1.845, 1.105), (-2.07, 1.005))])
    nk = lengkung([(.352, .840, -1.470), (.352, .93, -1.492), (.352, 1.04, -1.522), (.352, 1.13, -1.552), (.352, 1.190, -1.600), (.352, 1.216, -1.680), (.352, 1.214, -1.780), (.352, 1.178, -1.885)], 24); g = np.gradient(nk, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); up = np.stack([0 * g[:, 0], -g[:, 2], g[:, 1]], 1) * -1
    add('karbon', dua(sapu(nk, [(-.6, -.75), (-.95, -.2), (-.95, .3), (-.5, 1), (.5, 1), (.95, .3), (.95, -.2), (.6, -.75)], up=up, skala=[(a, c) for a, c in zip(np.interp(np.linspace(0, 1, 24), [0, .3, .7, 1], [.034, .025, .023, .020]), np.interp(np.linspace(0, 1, 24), [0, .35, .58, .78, 1], [.070, .060, .038, .024, .014]))], tajam=.35))); add('karbon', dua(sapu([(.352, .800, -1.462), (.352, .852, -1.472)], kotak(.050, .085, .8), up=(0, 0, 1)))); add('krom', *[dua(pindah(putar([(0, .006), (.004, .0001)], 10, 1), (.352, 1.236, z))) for z in (-1.70, -1.75)])
    # ---- spion ----
    m = bola(1, (0, 0, 0), (.112, .060, .098), 2.4, 24); vv = m[0].copy(); vv[:, 1] *= 1 - .30 * (vv[:, 0] / .112); vv[:, 2] -= .035 * (vv[:, 0] / .112) ** 2; vv[:, 2] = np.maximum(vv[:, 2], -.075); at = lambda q, c=(.940, .888, .700): (q[0] + np.array(c), q[1], q[2]); cut = np.array([vv[t].mean(0)[1] > -.034 for t in m[1]]); add('karbon', dua(at((vv, m[1][cut], m[2])))); add('cat', dua(at((vv * [1.004, 1.02, 1.004], m[1][~cut], m[2]))))
    from mobil.gt3rs_luar import kaca_spion; kc = kaca_spion(.090, .044, -.0775); kv = at(kc[:3]); add('spionluar', (*kv, kc[3]), (*cermin(kv), kc[3] * [-1, 1] + [1, 0])); add('karbon', dua(sapu(lengkung([(.905, .842, .720), (.865, .822, .742), (.815, .800, .775)], 7), kotak(.034, .010, .5), skala=np.linspace(1, 1.2, 7))))
    # ---- wiper ----
    for x0, x1 in ((.10, .52), (-.42, .02)): w, m = ke_permukaan(np.array([(1.330 - .30 * abs((x0 + (x1 - x0) * t)) ** 2, abs(x0 + (x1 - x0) * t)) for t in np.linspace(0, 1, 8)]), 1, 1.4, .4); w[:, 0] = x0 + (x1 - x0) * np.linspace(0, 1, 8); add('gelap', sapu(w + [0, .012, 0], kotak(.008, .006, .4)))
    # ---- stiker: swoosh hidung, SENNA & swoosh buntut ----
    add('stiker', tempel((-.040, .040, .505, .548), 2, 2.45, 1.4, SWOOSH, 6, 5, naik=.002)); qd = lambda x, y, z, w, h, u: (np.array([(x + w / 2, y - h / 2, z), (x - w / 2, y - h / 2, z), (x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile([0, 0, -1.], (4, 1)), np.array([(u[0], u[2]), (u[1], u[2]), (u[1], u[3]), (u[0], u[3])]))
    add('hitam', balok((.19, .036, .006), (0, .584, -1.992), b=.004)); add('stiker', qd(0, .584, -1.9965, .13, .034, SENNA), qd(-.615, .585, -1.990, .115, .029, SENNA))
    # ---- ruang roda, kolong ----
    for c_, R_, x0 in ((FC, FR, .52), (RC, RR, .50)): w = putar([(x0, .0001), (x0, R_ + .012), (.90, R_ + .012)], 40); w = pindah(w, (0, c_[1], c_[0])); tri = w[0][w[1]].mean(1); ok = tri[:, 1] > .20; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    return B, K
def sarang(r, z, arah):
    """Panel jaring sarang lebah bertekstur (alfa) menghadap depan/belakang."""
    x0, x1, y0, y1 = r; v = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); f = np.array([(0, 1, 2), (0, 2, 3)]) if arah > 0 else np.array([(0, 2, 1), (0, 3, 2)]); s = .45; w, h = min((x1 - x0) / s, 4) / 4, (y1 - y0) / s
    return v, f, np.tile([0, 0, float(arah)], (4, 1)), np.array([(0, .25), (w, .25), (w, .25 + min(h, 1) * .25), (0, .25 + min(h, 1) * .25)])
def roda(depan):
    B = defaultdict(list); R, w, rim = (.327, .245, .252) if depan else (.349, .310, .266); o = w / 2
    pr = [(-o + .012, rim - .004), (-o, rim + .012), (-o - .004, (R + rim) / 2 + .006), (-o + .010, R - .016), (-o + .028, R - .003)]
    for x in np.linspace(-o + .055, o - .055, 4): pr += [(x - .005, R), (x - .004, R - .007), (x + .004, R - .007), (x + .005, R)]
    pr += [(o - .028, R - .003), (o - .010, R - .016), (o + .004, (R + rim) / 2 + .006), (o, rim + .012), (o - .012, rim - .004)]; B['ban'].append(putar(pr, 56, tajam=.8))
    B['velg'].append(putar([(o - .012, rim - .002), (o - .001, rim + .004), (o + .002, rim - .003), (o - .005, rim - .012), (o - .040, rim - .020), (-o + .02, rim - .028)], 60, tajam=.8))
    for k in range(10):                                     # 10 palang ramping, sedikit bercabang di ujung
        a0 = (k + .5) * 2 * np.pi / 10; r = np.array([.055, .085, .125, .175, .215, rim - .010]); x = o - np.array([.056, .050, .042, .030, .020, .010])
        B['velg'].append(sapu(lengkung(np.stack([x, r * np.cos(a0), r * np.sin(a0)], 1), 9), [(.0095, .004), (.0045, .011), (-.0045, .011), (-.0095, .004), (-.0085, -.014), (.0085, -.014)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, 9), [0, .35, .7, 1], [1.45, .95, 1.0, 2.0])], tajam=.7))
        B['krom'].append(pindah(putar([(0, .0045), (.004, .0042), (.004, .0001)], 8), (o - .046, .050 * np.cos(a0 + .314), .050 * np.sin(a0 + .314))))
    B['velg'].append(putar([(o - .075, .072), (o - .052, .066), (o - .046, .056), (o - .046, .036)], 40)); B['gelap'].append(putar([(o - .046, .040), (o - .030, .038), (o - .027, .034), (o - .029, .031), (o - .029, .0001)], 30)); B['krom'].append(putar([(o - .030, .0335), (o - .0262, .0325), (o - .030, .0310)], 30))
    u = SWOOSH; B['stiker'].append((np.array([(o - .0285, b * .012, -a * .024) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), np.array([(0, 1, 2), (0, 2, 3)]), np.tile([1., 0, 0], (4, 1)), np.array([(u[0], u[2]), (u[1], u[2]), (u[1], u[3]), (u[0], u[3])])))
    d = o - .115 if depan else o - .145; B['cakram'].append(putar([(d + .016, .085), (d + .016, .195), (d - .016, .195), (d - .016, .085)], 48)); B['gelap'].append(putar([(d + .02, .085), (d + .040, .080), (d + .046, .055)], 24)); B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 30)); return B
def kaliper(depan):
    o = .1225 if depan else .155; d = o - .115 if depan else o - .145; r = .165; a = np.linspace(-.60, .60, 10); return sapu(np.stack([np.full(10, d + .012), r * np.sin(a), -r * np.cos(a)], 1), kotak(.038, .042, .35), up=(1, 0, 0), tajam=.7)
