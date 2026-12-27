"""Kabin Zonda R mengikuti foto: bak karbon telanjang, pipa roll cage, layar balap, tiga turbin udara, panel sakelar logam."""
import numpy as np, bodi; from bagian import *; from bagian import _keluar; from potong import *; from collections import defaultdict
from mobil.gt3rs_kabin import quad, cakram, cincin, jahitan
from mobil import zonda_luar as L
X = .34; SETIR = (X, .722, .285, .30); MATA = (X, .935, -.20)
def hal(x0, y0, x1, y1): return x0 / 1024, x1 / 1024, 1 - y1 / 1024, 1 - y0 / 1024
def pipa(P, r=.017, n=12, m=None): return sapu(lengkung(P, m or len(P) * 5) if len(P) > 2 else P, bulat(r, n), tajam=.2)
def baut(p, n, r=.0065):
    p, n = np.array(p, float), np.array(n, float); n = n / np.linalg.norm(n); up = (0, 1, 0) if abs(n[1]) < .8 else (0, 0, 1); return [('krom', sapu([p - n * .002, p + n * .0028], bulat(r, 10), up=up, tajam=.7)), ('gelap', sapu([p + n * .002, p + n * .0031], bulat(r * .46, 6), up=up, tajam=.7))]
def cangkang(h=.034, t=.022):
    """Plafon, pilar, dan bingkai jendela diambil dari kulit luar yang digeser ke dalam: pas dengan lubang kaca, tanpa celah."""
    bodi.pakai(L.medan, (1.06, .06, 1.18, -2.36, 2.42)); v, f, n = bodi.mesh(h); c = v[f].mean(1); f = f[(c[:, 0] > -h * .6) & (c[:, 1] > .60) & (c[:, 2] > -.75) & (c[:, 2] < 1.25)]; K = Kulit(v, f, n); K.potong('buang', lambda p: p[:, 0] - 5e-4, lambda c, m: c[:, 0] < h * 2); K.v[np.abs(K.v[:, 0]) < 1.5e-3, 0] = 0
    dk = lambda p: L.geladak(np.abs(p[:, 0]), p[:, 2]) - p[:, 1]; atas = lambda c, m: m[:, 1] > .05; kiri = lambda c, m: (c[:, 0] > .30) & (m[:, 0] > .20)
    K.potong('buang', lambda p: np.maximum(sdf(p[:, ATAS], L.WS) + .012, dk(p) + .025), atas); K.potong('buang', lambda p: sdf(p[:, SISI], L.DLO) + .010, kiri); K.potong('buang', lambda p: -(dk(p) + .004), None); K.potong('buang', lambda p: p[:, 2] + .66, None); K.potong('buang', lambda p: p[:, 1] - .70, None)
    v, f, n = K.ambil('cat', geser=-t, dinding=True); return dua((v, f[:, ::-1], -n))
def rakit_kabin():
    B = defaultdict(list)
    def add(k, *m): B[k].extend(L.uvk(q) if k == 'karbon' and len(q) == 3 else q for q in m)
    def bt(p, n, r=.0065, d=False):
        for k, m in baut(p, n, r): add(k, m); add(k, cermin(m)) if d else None
    add('karbon', cangkang())
    # ---- dasbor: lengkung karbon tinggi di tengah, turun ke pintu ----
    x = np.linspace(-.685, .685, 41); ax = np.abs(x); y = .768 - .078 * (ax / .685) ** 3.2 + .012 * np.exp(-((x - X) / .17) ** 2); z = .500 + .035 * (ax / .685) ** 2; p = np.stack([x, y, z], 1)
    add('karbon', sapu(p, [(.018, -.110), (.026, -.070), (.030, -.030), (.024, -.008), (.010, .002), (-.02, .004), (-.10, .002), (-.10, -.11)], tajam=.45))
    zk = np.interp(ax, [0, .2, .4, .55, .64, .69], [1.13, 1.12, 1.06, .97, .86, .74]); Kd, _ = ke_permukaan(np.stack([zk, ax], 1), 1, 1.4, .4); Kd[:, 0] = x; Kd[:, 1] = np.minimum(Kd[:, 1] - .012, .76); a = p + [0, .002, .09]; md = (a + Kd) / 2 + [0, .006, 0]; v = np.vstack([a, md, Kd]); q = np.arange(40); fs = []
    for o in (0, 41): fs += [np.stack([q + o, q + o + 41, q + o + 1], 1), np.stack([q + o + 1, q + o + 41, q + o + 42], 1)]
    add('karbon', (v, np.vstack(fs), np.tile([0, 1., 0], (123, 1)))); add('gelap', sapu(Kd + [0, .010, -.02], kotak(.012, .005, .4)), sapu(p + [0, -.001, -.0295], kotak(.002, .0022, .4)))
    for xx in (-.60, -.44, .06, .56): i = np.argmin(abs(x - xx)); bt(p[i] + [0, -.030, -.0305], (0, .1, -1))
    # muka bawah dasbor miring ke ruang kaki, lubang di depan kaki
    for x0, x1 in ((-.70, -.115), (.02, .70)): m = [i for i in range(41) if x0 <= x[i] <= x1]; add('karbon', sapu(p[m] + [0, -.150, .030], [(.004, -.035), (.014, -.02), (.018, .035), (-.02, .042), (-.05, -.035)], tajam=.5))
    add('gelap', balok((1.40, .02, .30), (0, .615, .70), (-.25, 0, 0), b=0))
    # ---- rumah layar balap + braket + baut ----
    rx = -.16; c = np.array([X, .772, .448]); T = lambda m: pindah(m, c, rx); w, h = .1015, .0385
    bd = [(-w - .024, .040), (-w - .012, .055), (-.07, .062), (.07, .062), (w + .012, .055), (w + .024, .040), (w + .020, .012), (w + .026, -.020), (w + .014, -.047), (.065, -.054), (-.065, -.054), (-w - .014, -.047), (-w - .026, -.020), (-w - .020, .012)]
    add('hitam', T(pelat(halus(bd, 2)[::-1], .030, 2, .017, .005, 3))); fr = np.array([(px_, py_, -.001) for px_, py_ in halus([(-w - .004, -h - .004), (w + .004, -h - .004), (w + .004, h + .004), (-w - .004, h + .004)], 2)]); add('abu', T(sapu(fr, kotak(.0035, .0045, .5), up=(0, 0, -1), loop=True, tajam=.4))); add('gauge', T(quad((0, 0, -.0012), w * 2, w * 2 * 288 / 768)))
    for sx in (1, -1):
        for yy in (.038, -.036): q_ = T((np.array([[sx * (w + .0135), yy, .001]]), np.array([[0, 0, 0]]), np.array([[0, 0, -1.]]))); bt(q_[0][0], q_[2][0], .0052)
        add('abu', pipa([(X + sx * .085, .735, .465), (X + sx * .100, .700, .500), (X + sx * .09, .665, .53)], .008, 8), balok((.016, .05, .02), (X + sx * .135, .752, .478), (.2, 0, sx * .3), b=.004))
    # ---- tiga turbin udara dalam satu rumah ----
    o = np.array([-.075, .800, .462]); R = -.10; T = lambda m: pindah(m, o, R); xs = (.102, 0, -.102); rr = .0465
    t = np.linspace(0, np.pi, 9); top = []
    for k in xs: top += [(k + .055 * np.cos(u), .004 + .050 * np.sin(u)) for u in t]
    pod = [(.166, -.054)] + [(a * 1.0 + (.004 if a > .15 else -.004 if a < -.15 else 0), b) for a, b in top] + [(-.166, -.054)]; pod = [pod[0]] + [q for i, q in enumerate(pod[1:-1]) if q[1] > .012 or i in (0, len(pod) - 3)] + [pod[-1]]
    add('karbon', T(pelat(pod, .075, 2, .040, .007, 2)))
    for k in xs:
        C = lambda m: T(pindah(m, (k, 0, 0))); add('gelap', C(putar([(-.0005, rr - .003), (-.0005, .0001)], 32, 2))); add('krom', C(putar([(.002, rr), (-.008, rr), (-.012, rr - .003), (-.012, rr - .006), (-.007, rr - .009), (-.0015, rr - .010)], 40, 2, tajam=.5)))
        add('abu', *[C(pindah(balok((.0026, rr - .016, .010), (0, (rr - .004) / 2 + .002, -.006), (0, .55, 0), b=0), rz=u)) for u in np.arange(12) * np.pi / 6]); add('krom', C(putar([(0, .0095), (-.012, .0090), (-.014, .0070), (-.014, .0045), (-.022, .0042), (-.024, .0030), (-.024, .0001)], 20, 2, tajam=.6)))
    for k in (-.153, -.051, .051, .153): q_ = T((np.array([[k, -.044, .002]]), np.array([[0, 0, 0]]), np.array([[0, 0, -1.]]))); bt(q_[0][0], q_[2][0], .0045); 
    # ---- panel sakelar logam ----
    o = np.array([-.075, .676, .452]); R = .16; T = lambda m: pindah(m, o, R); add('karbon', T(pelat([(.180, .058), (-.180, .058), (-.180, .010), (-.150, -.052), (.150, -.052), (.180, .010)], .10, 2, .054, .008, 2)))
    pn = [(.140 * s + (.010 * np.cos(u)) * s, 0) for s in (1,) for u in (0,)]; uu = np.linspace(-np.pi / 2, np.pi / 2, 7); pl = [(.112 + .029 * np.cos(u), .029 * np.sin(u)) for u in uu] + [(-.112 - .029 * np.cos(u), -.029 * np.sin(u)) for u in uu]; add('titanium', T(pelat(pl, .004, 2, .002, .0012, 1)))
    for i in range(5):
        k = .088 - i * .0415; C = lambda m: T(pindah(m, (k, -.001, 0))); add('layar', T(quad((k, .0195, -.0008), .030, .0072, uv=hal(2 + i * 205, 26, 202 + i * 205, 102))))
        if i < 4: add('krom', C(putar([(0, .0085), (-.003, .0085), (-.003, .0065), (-.009, .0060), (-.010, .0045)], 12, 2, tajam=.7)), C(sapu([(0, 0, -.008), (0, .006 if i % 2 else -.006, -.017), (0, .010 if i % 2 else -.010, -.026)], bulat(1, 10), skala=[.0026, .0030, .0042], tajam=.4)))
        else: add('merah3', C(balok((.019, .030, .007), (0, .001, -.004), b=.002)), C(balok((.004, .026, .018), (.0075, .002, -.013), b=.0012, s=1)), C(balok((.004, .026, .018), (-.0075, .002, -.013), b=.0012, s=1)), C(balok((.019, .017, .004), (0, .008, -.023), (.35, 0, 0), b=.0015)))
    for sx in (1, -1):
        for sy in (1, -1): q_ = T((np.array([[sx * .122, sy * .018, 0]]), np.array([[0, 0, 0]]), np.array([[0, 0, -1.]]))); bt(q_[0][0], q_[2][0], .0045)
    # ---- balok tengah turun ke belakang ----
    J = lengkung([(-.045, .625, .500), (-.045, .560, .36), (-.045, .455, .14), (-.045, .375, -.10), (-.045, .345, -.45)], 16); add('karbon', sapu(J, [(-.075, -.16), (-.075, .010), (-.068, .018), (-.052, .018), (-.048, .012), (.048, .012), (.052, .018), (.068, .018), (.075, .010), (.075, -.16)], tajam=.55))
    for i in (3, 6, 9, 12): [bt(J[i] + [s * .060, .018, 0], (0, 1, -.3), .0055) for s in (1, -1)]
    o = J[8] + [0, .014, 0]; add('gelap', pindah(balok((.075, .010, .13), b=.003), o, -.42)); [add('layar', pindah(cakram((0, 0, 0), .0125, hal(16 + i * 256, 144, 240 + i * 256, 368), n=20), o + [(.017 if i % 2 else -.017), .012 + (.016 if i < 2 else -.012), .034 if i < 2 else -.030], np.pi / 2 - .42)) for i in range(4)]
    # ---- pedal logam berlubang ----
    for xx, w_, h_, yy in ((X + .105, .056, .125, .400), (X - .005, .060, .125, .410), (X - .105, .052, .165, .395)):
        P = lambda m: pindah(m, (xx, yy, .66), -.34); add('krom', P(balok((w_, h_, .006), b=.0022))); nr = int(h_ / .024)
        for i in range(3):
            for j in range(nr): add('gelap', P(pindah(putar([(-.0032, .0062), (-.0032, .0001)], 9, 2), ((i - 1) * w_ * .30, (j - (nr - 1) / 2) * .0235, 0))))
        add('abu', pipa([(xx, yy + .03, .672), (xx, yy + .10, .72), (xx, .64, .76)], .009, 8))
    # ---- bak: lantai, dinding kaki, sekat depan & belakang ----
    add('karbon', balok((1.42, .02, 1.72), (0, .165, .15), b=0), balok((1.32, .54, .03), (0, .40, .985), (.18, 0, 0), b=0), balok((.05, .40, .60), (.045, .36, .74), b=.01), balok((.05, .40, .60), (-.135, .36, .74), b=.01)); add('abu', *[balok((.34, .006, .30), (s * X, .185, .42), (-.12, 0, 0), b=.002) for s in (1, -1)])
    for s in (1, -1): [bt((s * X + dx, .192 + (dz * .12), .42 + dz), (0, 1, 0), .006) for dx in (-.15, .15) for dz in (-.13, .13)]
    add('karbon', pelat([(.72, .16), (.72, .64), (.50, .70), (.45, .80), (.39, .885), (.27, .935), (0, .955), (-.27, .935), (-.39, .885), (-.45, .80), (-.50, .70), (-.72, .64), (-.72, .16)], .03, 2, -.645, 0))
    add('hitam', *[balok((.10, .055, .012), (s * .10, .70, -.636), b=.004) for s in (1, -1)])
    # ---- pintu / sisi bak: lekuk karbon besar, lubang tarikan bundar ----
    for s in (1, -1):
        zz = np.linspace(1.00, -.66, 26); pt = np.stack([np.full(26, s * .728) - s * .030 * ss_(.55, 1.0, zz), np.full(26, .47), zz], 1); lip = np.interp(zz, [-.66, -.2, .3, .6, 1.0], [.02, .035, .055, .02, .0])
        pr = lambda P: P if s > 0 else [(-a, b) for a, b in P][::-1]; add('karbon', sapu(pt, pr([(-.05, -.32), (.050, -.31), (.075, -.24), (.050, -.13), (.012, -.03), (.002, .06), (.010, .14), (.030, .195), (.030, .225), (.012, .245), (-.05, .250)]), up=(0, 1, 0), tajam=.4))
        add('karbon', sapu(lengkung([(s * .690, .700, .60), (s * .672, .655, .42), (s * .690, .560, .18), (s * .690, .450, -.10), (s * .680, .400, -.45)], 16), pr([(-.045, -.028), (.004, -.020), (.016, .0), (.006, .018), (-.045, .032)]), tajam=.5))
        d = np.array([s * .7215, .565, .345]); tt = -s * np.pi / 2; Q = lambda m: pindah(m, d, 0, tt * -1); add('gelap', Q(putar([(-.004, .044), (-.004, .0001)], 28, 2))); add('krom', Q(putar([(.006, .052), (-.010, .054), (-.016, .051), (-.016, .047), (-.004, .043)], 34, 2, tajam=.5)))
        [bt((s * .7225, yy, z_), (-s, 0, 0), .007) for yy, z_ in ((.645, .40), (.52, .16), (.50, .55), (.60, -.05))]
        add('sabuk', sapu(lengkung([(s * .715, .650, .02), (s * .690, .635, .015), (s * .682, .590, .010), (s * .695, .555, .0), (s * .715, .560, -.005)], 12), kotak(.0022, .012, .4), up=(0, .1, 1)))
        # roll cage
        A = [(s * .405, 1.052, .270), (s * .478, .985, .420), (s * .560, .860, .600), (s * .625, .735, .745), (s * .655, .560, .90), (s * .660, .19, .95)]; add('piano', pipa(A, .0175, 12, 22)); add('abu', pindah(putar([(-.006, .034), (.004, .034), (.010, .024)], 18, 1, tajam=.6), (s * .618, .742, .728)))
        add('piano', pipa([(s * .405, 1.052, .270), (s * .455, 1.035, .06), (s * .460, 1.000, -.20), (s * .435, .965, -.46)], .0160, 12, 12), pipa([(s * .435, .965, -.46), (s * .500, .86, -.50), (s * .585, .66, -.53), (s * .620, .20, -.54)], .0175, 12, 14), pipa([(s * .655, .60, .88), (s * .665, .47, .30), (s * .650, .42, -.52)], .015, 10, 12), pipa([(s * .43, .955, -.47), (-s * .30, .30, -.60)], .014, 10)); add('abu', sapu([(s * .492, .968, .447), (s * .508, .945, .482)], bulat(.0205, 14), tajam=.6))
    add('piano', pipa([(.405, 1.052, .270), (.20, 1.078, .285), (0, 1.086, .290), (-.20, 1.078, .285), (-.405, 1.052, .270)], .0155, 12, 14), pipa([(.435, .965, -.46), (.2, 1.010, -.455), (0, 1.018, -.452), (-.2, 1.010, -.455), (-.435, .965, -.46)], .0175, 12, 14))
    # ---- spion kecil, pemadam, selang ----
    add('gelap', bola(1, (-.02, 1.028, .372), (.100, .027, .017), 5., 24), pipa([(-.02, 1.075, .31), (-.02, 1.045, .372)], .006, 8)); add('spion', quad((-.02, 1.028, .3545), .176, .040))
    add('merah3', pindah(putar([(-.17, .0001), (-.165, .030), (-.15, .048), (.13, .050), (.155, .036), (.165, .014)], 24, 0, tajam=.4), (-.34, .250, .66))); add('krom', pindah(putar([(.16, .012), (.185, .016), (.195, .0001)], 12, 0), (-.34, .250, .66)), *[pindah(balok((.012, .108, .108), b=.004), (-.34 + d, .250, .66)) for d in (-.08, .08)])
    add('abu', *[pipa(P, .0065, 8) for P in ([(-.13, .60, .50), (-.17, .50, .52), (-.15, .38, .50), (-.16, .22, .56)], [(-.22, .62, .52), (-.24, .50, .55), (-.20, .36, .56), (-.22, .20, .60)], [(.60, .60, .56), (.62, .48, .55), (.60, .34, .60), (.62, .20, .66)], [(.06, .60, .55), (.075, .46, .56), (.075, .30, .58)])]); add('krom', *[balok((.020, .026, .020), q, b=.003) for q in ((-.16, .44, .51), (-.215, .44, .555), (.61, .42, .575))])
    # ---- jok ember karbon + bantalan + sabuk ----
    import bmesh
    for s in (1, -1):
        c = s * X; P = lengkung([(c, .315, .13), (c, .270, -.06), (c, .285, -.24), (c, .40, -.375), (c, .62, -.450), (c, .80, -.505), (c, .92, -.540), (c, .965, -.552)], 20); t = np.linspace(0, 1, 20); w = np.interp(t, [0, .3, .5, .75, .86, .94, 1], [.205, .215, .225, .230, .165, .130, .10]); Tt = np.gradient(P, axis=0); N = np.cross(Tt, [1, 0, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.where(N @ np.array([0, .7, .7]) < 0, -1, 1)[:, None]; bol = np.interp(t, [0, .25, .55, .75, .9, 1], [.07, .13, .14, .10, .06, .03])
        for k, bm in (('karbon', [(-1, 1.0), (-1.05, 1.04), (-1.08, .98), (-1.03, -.25), (-.5, -.42), (.5, -.42), (1.03, -.25), (1.08, .98), (1.05, 1.04), (1, 1.0), (.90, .10), (.5, -.12), (-.5, -.12), (-.90, .10)]), ('alkantara', [(-.97, .80), (-.90, .84), (-.78, .55), (-.60, .16), (0, .06), (.60, .16), (.78, .55), (.90, .84), (.97, .80), (.88, .05), (.5, -.14), (-.5, -.14), (-.88, .05)])):
            q = bmesh.new(); nb = len(bm); rg = [[q.verts.new(P[i] + np.array([1, 0, 0]) * a * w[i] + N[i] * b * bol[i]) for a, b in bm] for i in (range(20) if k == 'karbon' else range(1, 19))]
            for a_, b_ in zip(rg[:-1], rg[1:]):
                for j in range(nb): q.faces.new([a_[j], a_[(j + 1) % nb], b_[(j + 1) % nb], b_[j]])
            q.faces.new(rg[0]); q.faces.new(rg[-1]); bmesh.ops.recalc_face_normals(q, faces=q.faces); add(k, _keluar(q, .4))
        for sg in (1, -1): add('sabuk', sapu(np.array([P[i] + [sg * (.062 + .02 * max(0, i - 12) / 6), 0, 0] + N[i] * (.10 * bol[i] + .012 + .030 * np.sin(np.pi * min(1, (i - 5) / 11))) for i in range(5, 17)]), kotak(.024, .0018, .4), up=N[5:17])); add('sabuk', sapu(lengkung([(c + sg * .20, .335, -.20), (c + sg * .13, .352, -.17), (c + sg * .02, .350, -.13)], 8), kotak(.022, .0018, .4), up=(0, 1, -.4)))
        add('merah3', pindah(putar([(0, .026), (.008, .025), (.011, .020), (.011, .0001)], 20, 1, tajam=.6), (c, .352, -.135), .35)); add('krom', *[pindah(balok((.05, .003, .035), b=.001), P[13] + [sg * .066, 0, 0] + N[13] * (.10 * bol[13] + .042), 1.25) for sg in (1, -1)])
    return B
def ss_(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def setir():
    """Setir alcantara rata bawah, pelat karbon tiga palang, tuas logam panjang."""
    B = defaultdict(list)
    def add(k, *m): B[k].extend(L.uvk(q, .040) if k == 'karbon' and len(q) == 3 else q for q in m)
    kr = np.array([(0, .158), (.075, .152), (.125, .118), (.153, .065), (.163, .010), (.158, -.045), (.136, -.092), (.098, -.128), (.070, -.137), (0, -.137)]); kr = np.vstack([kr, (kr * [-1, 1])[::-1][1:-1]]); m = len(kr); from bagian import lengkung as lk; e = np.vstack([kr[-3:], kr, kr[:4]]); Pt = lk(np.c_[e, np.zeros(len(e))], 400); i0 = np.argmin(np.linalg.norm(Pt[:80] - Pt[0] * 0 - np.r_[kr[0], 0], axis=1)); i1 = 200 + np.argmin(np.linalg.norm(Pt[200:] - np.r_[kr[0], 0], axis=1)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pt[i0:i1 + 1], axis=0), axis=1))]; u = np.linspace(0, d[-1], 97)[:-1]; P = np.stack([np.interp(u, d, Pt[i0:i1 + 1, k]) for k in range(3)], 1)
    ang = np.arctan2(P[:, 0], P[:, 1]); jem = np.exp(-((np.abs(ang) - 1.15) / .25) ** 2); r = .0160 + .0030 * jem - .0010 * (np.abs(ang) > 2.5)
    add('alkantara', sapu(P, bulat(1, 14), up=(0, 0, 1), skala=[(q, q * 1.12) for q in r], loop=True, tajam=.2)); dalam = P * (1 - (r * .97 / np.linalg.norm(P, axis=1))[:, None]); add('jahit', jahitan(np.vstack([dalam, dalam[:1]]) + [0, 0, -.004], np.vstack([-P, -P[:1]]) / .15, .0085, .0009))
    for a in (.72, -.72, 1.95, -1.95): i = np.argmin(abs(ang - a)); add('gelap', sapu(P[[i - 1, i, i + 1]] * [1, 1, 1], bulat(1, 14), up=(0, 0, 1), skala=[(r[i] + s, (r[i] + s) * 1.12) for s in (-.004, .0004, -.004)], tutup=False))
    # pelat tiga palang
    k = [(.022, .056), (.060, .046), (.100, .032), (.150, .024), (.152, -.018), (.105, -.020), (.066, -.034), (.040, -.062), (.028, -.095), (.026, -.132)]; pl = np.vstack([k, (np.array(k) * [-1, 1])[::-1]]); w = pelat(halus(pl, 2)[::-1], .0065, 2, -.004, .0018, 2); nn = w[2] + np.c_[w[0][:, :2] / .15, np.zeros(len(w[0]))] * .8; add('karbon', (w[0], w[1], nn / np.linalg.norm(nn, axis=1, keepdims=True)));       # normal dibuat cembung supaya kilap matahari tidak memenuhi pelat add('abu', pelat(halus(pl * [.985, .97], 1)[::-1], .004, 2, .003, .001, 1))
    for q in ((.046, .036), (.104, .012), (.0, -.076)):
        for sx in ((1, -1) if q[0] else (1,)): [add(a, b) for a, b in baut((sx * q[0], q[1], -.0078), (0, 0, -1), .0072)]
    for sx in (1, -1): add('gelap', pindah(putar([(-.006, .0060), (-.013, .0056), (-.014, .0040), (-.014, .0001)], 14, 2), (sx * .126, .004, 0))); add('merah3' if sx > 0 else 'kuning', pindah(putar([(-.0125, .0040), (-.0155, .0036), (-.0160, .0001)], 12, 2), (sx * .126, .004, 0)))
    # tutup tengah + lencana
    add('kulit', putar([(-.004, .0440), (-.012, .0440), (-.0155, .0420), (-.0170, .036), (-.0178, .018), (-.0180, .0001)], 44, 2, tajam=.4)); add('gelap', putar([(-.0072, .0462), (-.0085, .0452), (-.0080, .0440)], 44, 2)); add('krom', pindah(bola(1, (0, 0, 0), (.0345, .0072, .0030), 2, 24), (0, .001, -.0178))); add('stiker', quad((0, .001, -.0212), .064, .0128, uv=L.px(1040, 4, 1300, 114)))
    # tuas logam melengkung panjang
    for sx in (1, -1):
        q = lengkung([(sx * .090, .084, .026), (sx * .108, .060, .023), (sx * .119, .025, .021), (sx * .121, -.012, .021), (sx * .115, -.045, .023), (sx * .100, -.076, .026)], 16); add('titanium', sapu(q, kotak(.0095, .0022, .5), up=(0, 0, -1), skala=[(v, 1) for v in np.r_[.55, .85, np.ones(12), .85, .55]], tajam=.5)); add('abu', balok((.045, .016, .008), (sx * .100, .000, .026), b=.002))
    add('abu', putar([(.002, .040), (.018, .040), (.022, .032), (.036, .030), (.040, .036), (.052, .036), (.056, .026), (.17, .026)], 28, 2, tajam=.6)); add('krom', putar([(.024, .0335), (.034, .0335)], 28, 2)); return B
