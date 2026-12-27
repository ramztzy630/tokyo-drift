"""911 Turbo S (992): kap polos, bumper Turbo dengan dua bilah lampu, lubang udara di spatbor belakang, spoiler rendah, empat knalpot."""
import numpy as np, bodi
from potong import *; from bagian import *; from collections import defaultdict
from mobil import turbos_bodi as TB; from mobil.gt3rs_luar import kaca_spion
FC, RC, FR, RR = (1.225, .343), (-1.225, .361), .366, .390
XF, XR = .792, .789
def belah(m, y):
    """Potong jala tepat di ketinggian y, sisakan bagian atasnya."""
    import bmesh; from bagian import _keluar
    b = bmesh.new(); V = [b.verts.new(p) for p in m[0]]
    for t in m[1]:
        if len(set(map(int, t))) == len(t):
            try: b.faces.new([V[i] for i in t])
            except ValueError: pass
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, y, 0), plane_no=(0, 1, 0), clear_inner=True); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-5); v, f, _ = _keluar(b, 3.2)
    _, q = np.unique(np.round(v, 5), axis=0, return_inverse=True); q = q.ravel(); N = np.zeros((q.max() + 1, 3)); w = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])      # normal halus per titik
    for k in range(3): np.add.at(N, q[f[:, k]], w)
    return v, f, (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12))[q]
def rakit_mobil(h=.013):
    bodi.pakai(TB.medan, TB.KOTAK); B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    v, f, n = bodi.mesh(h); f = f[v[f].mean(1)[:, 0] > -h * .6]; K = Kulit(v, f, n)
    K.potong('buang', lambda p: p[:, 0] - 5e-4, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .52); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .50)
    kiri = lambda c, m: (c[:, 0] > .45) & (m[:, 0] > .25); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.35) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.45) & (m[:, 2] < .25)
    def deckroof(p):
        x, z = np.abs(p[:, 0]), p[:, 2]; c = np.where(z > 0, .52 * bodi.ss(0, .45, z), 0); r = TB.ROOF(z + c * x * x) - x * x * .13; return (TB.HOOD(z) - .10 * x ** 2 - r) * .75
    # ---- kaca & atap hitam ----
    ws = [(.135, -.3), (.135, .20), (.115, .40), (.095, .525), (.13, .575), (.25, .618), (.45, .682), (.60, .722), (.70, .735), (1.2, .735), (1.2, -.3)]
    K.potong('bingkai', lambda p: np.maximum(sdf(p[:, ATAS], ws), deckroof(p)), atas); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], ws) + .032, deckroof(p) + .028), atas, ('bingkai',))
    K.potong('bingkai', lambda p: np.maximum(np.abs(deckroof(p) - .010) - .014, np.maximum(np.abs(p[:, 0]) - .70, .5 - p[:, 2])), atas)
    rg = halus([(-.915, -.6), (-.915, .3), (-.925, .505), (-1.05, .512), (-1.40, .505), (-1.63, .488), (-1.63, -.6)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, ATAS], rg), atas); K.potong('kaca', lambda p: sdf(p[:, ATAS], rg) + .040, atas, ('bingkai',))
    K.potong('mesin', lambda p: sdf(p[:, ATAS], halus([(-1.63, -.6), (-1.63, .484), (-1.70, .482), (-1.80, .488), (-1.915, .505), (-1.93, -.6)], 1)), atas)
    K.potong('celah', lambda p: sdf(p[:, ATAS], halus([(-1.93, -.6), (-1.918, .505), (-1.96, .575), (-2.02, .585), (-2.055, .56), (-2.10, -.6)], 1)), atas)
    K.potong('atap', lambda p: sdf(p[:, ATAS], halus([(.135, -.6), (.135, .20), (.115, .40), (.085, .535), (-.30, .533), (-.60, .518), (-.90, .495), (-.915, .3), (-.915, -.6)], 1)), atas)
    dlo = halus([(-1.225, .985), (-1.17, 1.030), (-1.0, 1.088), (-.8, 1.143), (-.6, 1.183), (-.4, 1.204), (-.2, 1.209), (0, 1.191), (.1, 1.162), (.2, 1.111), (.3, 1.047), (.4, .978), (.50, .905), (.515, .888), (.45, .886), (.1, .892), (-.4, .905), (-.8, .928), (-1.0, .942), (-1.15, .960)], 2)
    K.potong('bingkai', lambda p: sdf(p[:, SISI], dlo), kiri); g = lambda p: sdf(p[:, SISI], dlo) + .018
    K.potong('kaca', lambda p: np.maximum(g(p), -(p[:, 2] + .515 + (p[:, 1] - .92) * .32)), kiri, ('bingkai',)); K.potong('kaca', lambda p: np.maximum(g(p) + .006, p[:, 2] + .640 + (p[:, 1] - .92) * -.10), kiri, ('bingkai',))
    # ---- lampu depan ----
    HL = (.655, .728); hl = lambda p: elips(p[:, DEPAN], HL, .118, .116); K.potong('lampu', hl, muka); K.potong('cincin', lambda p: hl(p) - .007, muka)
    # ---- bumper depan: bukaan tengah lebar, dua bukaan samping, tiang sewarna bodi ----
    K.potong('grill', lambda p: sdf(p[:, DEPAN], halus([(-.6, .398), (.315, .402), (.342, .390), (.330, .30), (.312, .215), (.28, .192), (-.6, .192)], 1)), muka)
    si = halus([(.392, .404), (.42, .424), (.52, .446), (.70, .456), (.775, .444), (.812, .392), (.815, .30), (.79, .242), (.70, .224), (.45, .214), (.388, .222), (.380, .30)], 1)
    K.potong('samping', lambda p: sdf(p[:, DEPAN], si), muka)
    K.potong('garis', lambda p: sdf(p[:, DEPAN], [(-.6, .428), (.345, .430), (.398, .438), (.398, .414), (.36, .402), (-.6, .396)]), muka, ('cat', 'grill', 'samping'))
    # ---- samping ----
    K.potong('intake', lambda p: sdf(p[:, SISI], halus([(-.985, .800), (-.968, .848), (-.915, .868), (-.845, .858), (-.785, .805), (-.732, .700), (-.694, .595), (-.690, .540), (-.715, .522), (-.755, .536), (-.812, .612), (-.885, .700), (-.950, .755)], 2)), kiri)
    K.potong('oranye', lambda p: sdf(p[:, SISI], [(1.72, .560), (1.90, .548), (1.95, .530), (1.93, .516), (1.80, .520), (1.70, .536)]), kiri)
    K.potong('sayap', lambda p: sdf(p[:, SISI], [(1.595, .385), (1.66, .378), (1.70, .335), (1.725, .255), (1.80, .225), (2.06, .205), (2.06, .172), (1.55, .172)]), lambda c, m: (c[:, 0] > .6) & (m[:, 0] > .1))
    # ---- belakang ----
    tl = halus([(-.4, .746), (.42, .746), (.50, .735), (.56, .706), (.80, .708), (.858, .740), (.880, .800), (.855, .834), (.74, .826), (.52, .810), (.40, .802), (-.4, .802)], 1)
    K.potong('mika', lambda p: sdf(p[:, DEPAN], tl), buntut); K.potong('merah2', lambda p: sdf(p[:, DEPAN], [(.565, .724), (.79, .726), (.835, .752), (.845, .776), (.555, .764)]), buntut, ('mika',))
    K.potong('merah2', lambda p: sdf(p[:, DEPAN], [(.645, .398), (.875, .462), (.880, .434), (.665, .366)]), buntut); K.potong('lubang', lambda p: sdf(p[:, DEPAN], halus([(.695, .356), (.875, .416), (.880, .350), (.80, .306), (.725, .300)], 1)), buntut)
    K.potong('difuser', lambda p: np.maximum(sdf(p[:, DEPAN], halus([(-.8, .372), (.56, .372), (.645, .350), (.690, .280), (.745, .225), (.90, .200), (.90, .02), (-.8, .02)], 1)), p[:, 2] + 1.62), None)
    K.potong('plat', lambda p: sdf(p[:, DEPAN], halus([(-.6, .560), (.255, .560), (.280, .545), (.290, .405), (-.6, .405)], 1)), buntut)
    K.potong('hitam', lambda p: p[:, 1] - .165, None); K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']
    # ---- keluarkan panel ----
    P = lambda *a, **k: dua(K.ambil(*a, **k)); add('cat', P('cat'), P('plat', geser=-.012, dinding=True, arah=(0, 0, -1)), P('sayap', geser=.012, dinding=True))
    add('kaca', P('kaca', geser=-.002)); add('piano', P('atap', geser=.0005), P('garis'))
    add('hitam', P('bingkai', geser=-.001), P('hitam'), P('intake', geser=-.065, dinding=True), P('mesin', geser=-.045, dinding=True), P('celah', geser=-.045, dinding=True), P('grill', geser=-.065, dinding=True, arah=(0, 0, 1)), P('samping', geser=-.055, dinding=True, arah=(0, 0, 1)), P('lubang', geser=-.04, dinding=True, arah=(0, 0, -1)), P('mika', geser=-.006, dinding=True))
    add('abu', P('difuser', geser=-.002)); add('merah2', P('merah2', geser=.001)); add('piano', P('oranye', geser=.0025, dinding=True))
    # bilah lampu menyambung selebar buritan + garis lampu di sudut
    add('merah', pita([(x, .785 + .030 * (abs(x) / .85) ** 3) for x in np.linspace(-.845, .845, 64)], 2, -2.4, -1.3, lebar=.012, naik=.0022))
    for y0, x0, x1 in ((.722, .575, .795), (.750, .575, .838)): add('merah', dua(pita([(x, y0 + .02 * max(0, (x - .72) / .12) ** 2) for x in np.linspace(x0, x1, 12)], 2, -2.4, -1.3, lebar=.0055, naik=.003)))
    # lampu depan: mangkuk, cincin, 4 proyektor, kaca
    lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv + ln * .001, lf, ln))); add('cahaya', P('lampu', geser=-.045, dinding=True)); add('piano', P('cincin', geser=.0015, dinding=True))
    c, cn = ke_permukaan([HL], 2, 2.3, 1.2); c, cn = c[0], cn[0]; from mathutils import Vector; q = Vector((1, 0, 0)).rotation_difference(Vector(cn)); R = np.array(q.to_matrix()); ori = lambda m, o=(0, 0, 0): (m[0] @ R.T + c + R @ np.array(o), m[1], m[2] @ R.T)
    # proyektor tengah (lensa terang dalam cincin krom), piring pemantul, lalu 4 balok DRL besar mengelilinginya
    add('krom', dua(ori(putar([(-.030, .047), (-.006, .053), (-.003, .048), (-.020, .037)], 32)))); add('drl', dua(ori(putar([(-.008, .0001), (-.010, .016), (-.015, .029), (-.022, .038)], 24, tajam=.2))))
    add('krom', dua(ori(putar([(-.036, .053), (-.032, .070), (-.022, .092), (-.010, .104)], 36)))); add('piano', *[dua(ori(pindah(balok((.010, .007, .046), b=.001), rx=np.radians(t) - np.pi / 2), (-.018, .078 * np.cos(np.radians(t)), .078 * np.sin(np.radians(t))))) for t in (0, 90, 180, 270)])
    for t in (45, 135, 225, 315): a = np.radians(t); add('drl', dua(ori(pindah(balok((.014, .066, .046), b=.008, taper=(1, .60)), rx=a - np.pi / 2), (-.010, .078 * np.cos(a), .078 * np.sin(a)))))
    # ---- bilah DRL ganda melayang di bukaan samping, kisi mendatar ----
    xs = np.linspace(.405, .795, 16); yb = lambda x: .404 + .020 * np.clip((x - .40) / .3, 0, 1); a, an = ke_permukaan(np.stack([xs, yb(xs)], 1), 2, 2.4, 1.2); a = a - [0, 0, .004]
    add('piano', dua(sapu(a, kotak(.018, .017, .3), up=(0, 1, 0))))
    s_ = (xs > .435) & (xs < .770)
    for d in (-.0098, .0098): add('drl', dua(sapu(a[s_] + an[s_] * .0145 + [0, d, 0], kotak(.0056, .0040, .5), up=(0, 1, 0))))
    for y in (.352, .318, .284, .250): x = np.linspace(.388, .800, 14); q, _ = ke_permukaan(np.stack([x, np.full(14, y)], 1), 2, 2.4, 1.2); add('abu', dua(sapu(q - [0, 0, .022], [(-.018, -.006), (.012, .002), (.013, .006), (-.018, .002)], up=(0, 1, 0))))
    for y in np.linspace(.222, .372, 7): x = np.linspace(-.325, .325, 14); q, _ = ke_permukaan(np.stack([np.abs(x), np.full(14, y)], 1), 2, 2.4, 1.2); q[:, 0] = x; add('gelap' if y < .36 else 'abu', sapu(q - [0, 0, .030], kotak(.010, .0035, .4), up=(0, 1, 0)))
    add('abu', *[balok((.004, .165, .012), (x, .295, 2.180), b=0) for x in np.linspace(-.24, .24, 7)])
    # ---- garis panel ----
    S = lambda p, **k: dua(pita(p, 0, 1.05, .5, **k)); A = lambda p, **k: dua(pita(p, 1, 1.4, .4, **k)); D = lambda p, **k: pita(p, 2, 2.4, 1.2, **k); Z = lambda p, **k: pita(p, 2, -2.4, -1.3, **k)
    door = halus([(.585, .884), (.64, .855), (.68, .78), (.702, .66), (.70, .50), (.682, .33), (.665, .262), (.62, .255), (.2, .262), (-.2, .272), (-.30, .295), (-.40, .36), (-.50, .49), (-.56, .62), (-.585, .75), (-.565, .84), (-.525, .905)], 2, False)
    kap = halus([(.70, .702), (.80, .690), (1.0, .640), (1.3, .555), (1.6, .478), (1.85, .418), (2.02, .372), (2.085, .345), (2.115, .29), (2.128, .15), (2.130, 0)], 1, False)
    add('gelap', S(door), A(kap, lebar=.005), S(halus([(2.03, .600), (1.86, .590), (1.70, .592), (1.585, .604)], 2, False)), A(halus([(-1.62, .505), (-1.80, .512), (-1.93, .560), (-2.02, .640), (-2.09, .720)], 1, False)), S(halus([(-1.60, .592), (-1.75, .600), (-1.95, .640)], 1, False)))
    t = np.linspace(0, 2 * np.pi, 40)
    if True: add('gelap', cermin(pita(np.stack([.900 + .078 * np.cos(t), .782 + .058 * np.sin(t)], 1), 0, 1.05, .5)))                 # tutup bensin di spatbor kanan
    for x, y, r in ((.33, .60, .011), (.58, .475, .011)): add('gelap', dua(Z(np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), lebar=.003, jarak=.007)))
    add('gelap', dua(D(np.stack([.475 + .013 * np.cos(t), .500 + .013 * np.sin(t)], 1), lebar=.003, jarak=.007)))
    # ---- bibir depan sewarna bodi di samping, hitam di tengah ----
    xa = np.linspace(.335, .80, 16); m_, _ = ke_permukaan(np.stack([xa, np.full(16, .205)], 1), 2, 2.4, 1.2); kn = np.stack([xa, .186 + .012 * ((xa - .3) / .54) ** 2, m_[:, 2] + .006], 1); kn[:, 1] = .190; e = kn[-1]; kn = np.vstack([kn[:-1], [(.835, .192, e[2] - .075), (.862, .196, e[2] - .16), (.878, .200, min(1.66, e[2] - .24))]])
    add('cat', dua(sapu(lengkung(kn, 34), [(-.004, .026), (.012, .019), (.021, .004), (.017, -.012), (.0, -.018), (-.05, -.018), (-.05, .022)], skala=[(q, 1) for q in np.r_[np.ones(28), .9, .8, .7, .6, .5, .4]], tajam=.5)))
    xc = np.linspace(-.338, .338, 15); m_, _ = ke_permukaan(np.stack([np.abs(xc), np.full(15, .20)], 1), 2, 2.4, 1.2); add('hitam', sapu(np.stack([xc, np.full(15, .172), m_[:, 2] + .004], 1), [(.0, .016), (.016, .008), (.018, -.004), (.0, -.010), (-.08, -.010), (-.08, .016)], tajam=.6))
    # tiang sewarna bodi di kiri-kanan bukaan tengah
    q, qn = ke_permukaan(np.array([(.366, .398), (.356, .31), (.346, .208)]), 2, 2.4, 1.2); add('cat', dua(sapu(lengkung(q + qn * [0, 0, .010], 10), kotak(.016, .017, .55), up=(0, 0, 1), skala=np.linspace(.9, 1.35, 10), tajam=.4)))
    # ---- rok samping ----
    add('cat', dua(sapu(lengkung([(.880, .185, .80), (.884, .182, .4), (.884, .182, 0), (.888, .184, -.45), (.905, .192, -.80)], 14), [(.018, .000), (.014, .020), (-.03, .034), (-.05, -.020), (.010, -.018)], skala=[(1, q) for q in np.r_[.5, .85, np.ones(10), .9, .7]], tajam=.6)))
    # ---- difuser & empat knalpot ----
    fin = lambda x, y0, y1: pelat([(-1.95, y1), (-2.185, y1), (-2.198, y1 - .02), (-2.17, y0 + .02), (-2.13, y0), (-1.95, y0)], .010, 0, x, .003, 1); add('hitam', *[dua(fin(x, .165, .300)) for x in (.07, .20)], balok((.62, .105, .06), (0, .262, -2.195), b=.02, s=3))
    a = np.arange(28) / 28 * 2 * np.pi; se = lambda rx, ry: np.stack([rx * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .62, ry * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .62], 1)
    for x in (.415, .532):
        L = se(.050, .038); lp = np.column_stack([L[:, 0] + x, L[:, 1] + .272, np.full(28, -2.236) + .02 * (x - .415)]); add('krom', dua(sapu(lp, [(-.004, .020), (.0035, .016), (.0045, -.034), (-.003, -.034)], up=(0, 0, -1), loop=True, tajam=.5)))
        for zz, k in ((-2.236, 'gelap'),): v0 = np.vstack([[x, .272, zz + .055], np.column_stack([L * .97 + [x, .272], np.full(28, zz + .040)])]); i = np.arange(28); add(k, dua((v0, np.stack([0 * i, (i + 1) % 28 + 1, i + 1], 1), np.tile([0, 0, -1.], (29, 1)))))
    L = se(.128, .058); add('abu', dua(sapu(np.column_stack([L[:, 0] + .4735, L[:, 1] + .270, np.full(28, -2.208)]), kotak(.010, .018, .6), up=(0, 0, 1), loop=True, tajam=.3))); v0 = np.vstack([[.4735, .270, -2.190], np.column_stack([L + [.4735, .270], np.full(28, -2.196)])]); i = np.arange(28); add('gelap', dua((v0, np.stack([0 * i, (i + 1) % 28 + 1, i + 1], 1), np.tile([0, 0, -1.], (29, 1)))))
    # ---- spoiler rendah dua lapis + lampu rem ketiga ----
    sp = .775; x = np.linspace(-sp, sp, 33); u = np.abs(x) / sp; tepi = np.sqrt(np.clip(1 - u ** 9, .02, 1))
    pa = np.stack([x, .932 - .030 * u ** 2.4, -2.075 + .150 * u ** 2.6], 1); prof = [(-.142, .004), (-.125, .013), (-.06, .020), (.03, .024), (.115, .030), (.137, .031), (.139, .026), (.10, .013), (0, .003), (-.09, -.005), (-.13, -.004)]
    add('cat', sapu(pa, [(-a, b) for a, b in prof], skala=[(.45 + .55 * q, .6 + .4 * q) for q in tepi], tajam=.45))
    add('hitam', dua(balok((.028, .085, .10), (.40, .895, -2.02), (.25, 0, 0), b=.008))); add('merah', balok((.50, .010, .012), (0, .926, -2.155), b=.003, s=1)); add('gelap', balok((.54, .024, .03), (0, .926, -2.135), b=.004, s=1))
    # bilah tegak di atas mesin
    for x in np.linspace(-.445, .445, 19):
        w = .015 * (abs(x) / .445) ** 2; a, an = ke_permukaan(np.array([(-1.64 - w, abs(x)), (-1.74 - w, abs(x)), (-1.84, abs(x) * 1.01), (-1.92, abs(x) * 1.02)]), 1, 1.4, .4); a[:, 0] *= np.sign(x) or 1; add('hitam', sapu(a - [0, .012, 0], kotak(.0035, .016, .3))); add('krom', sapu(a + [0, .0045, 0], kotak(.0022, .0014, .4)))
    # ---- spion ----
    m = bola(1, (0, 0, 0), (.116, .070, .084), 2.5, 24); vv = m[0].copy(); vv[:, 1] *= 1 - .24 * (vv[:, 0] / .116); vv[:, 2] = np.maximum(vv[:, 2] - .02 * (vv[:, 0] / .116) ** 2, -.0795); m = (vv, m[1], m[2]); m_at = belah(m, -.040); at = lambda q, c=(.900, .955, .335): (q[0] + np.array(c), q[1], q[2])
    add('cat', dua(at(m_at))); add('piano', dua(at((m[0] * [.97, 1, .97], m[1], m[2])))); kc = kaca_spion(); kv = at(kc[:3]); add('spionluar', (*kv, kc[3]), (*cermin(kv), kc[3] * [-1, 1] + [1, 0]))
    add('piano', dua(sapu(lengkung([(.90, .905, .345), (.855, .868, .36), (.80, .850, .385)], 6), kotak(.030, .017, .5))))
    # ---- gagang pintu, wiper ----
    hp, hn = ke_permukaan(lengkung([(-.51, .728), (-.45, .737), (-.38, .739), (-.31, .733), (-.262, .712)], 12), 0, 1.05, .5); add('cat', dua(sapu(hp + hn * .012, kotak(.018, .008, .6), up=hn, skala=np.sin(np.linspace(.35, np.pi - .35, 12)) ** .4))); add('gelap', dua(pita(halus([(-.50, .722), (-.30, .716), (-.33, .702), (-.45, .702)], 1), 0, 1.05, .5, lebar=.010, tutup=True)))
    for s in (1, -1): a, an = ke_permukaan(np.array([(.985, .02), (.93, .22), (.83, .42), (.74, .58)]), 1, 1.4, .4); a[:, 0] = a[:, 0] * s - (.05 if s > 0 else -.02); add('gelap', sapu(lengkung(a + [0, .012, 0], 14), kotak(.009, .006, .4)))
    # ---- stiker: PORSCHE, 911 turbo S, lencana ----
    add('stiker', tempel((-.30, .30, .748, .773), 2, -2.4, -1.3, (0, 1, .75, 1), 24, 2, naik=.003, balik=True), tempel((-.145, .145, .640, .690), 2, -2.4, -1.3, (0, 1, .45, .75), 18, 4, naik=.003, balik=True)); add('stiker', tempel((-.030, .030, .622, .694), 2, 2.4, 1.2, (0, .105, .0, .25), 5, 5))
    # ---- ruang roda ----
    for c_, R_, x0 in ((FC, FR, .50), (RC, RR, .46)): w = putar([(x0, .0001), (x0, R_ + .012), (.875, R_ + .012)], 40); w = pindah(w, (0, c_[1], c_[0])); tri = w[0][w[1]].mean(1); ok = tri[:, 1] > .16; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    return B, None

def roda(depan):
    """Velg Turbo S: lima pasang palang, tepi dibubut perak berbentuk kelopak, mur tengah."""
    B = defaultdict(list); R, w, rim = (.343, .255, .258) if depan else (.361, .305, .270); o = w / 2
    pr = [(-o + .012, rim - .004), (-o, rim + .010), (-o - .003, (R + rim) / 2 + .008), (-o + .010, R - .016), (-o + .030, R - .003)]
    for x in np.linspace(-o + .062, o - .062, 4): pr += [(x - .006, R), (x - .005, R - .007), (x + .005, R - .007), (x + .006, R)]
    pr += [(o - .030, R - .003), (o - .010, R - .016), (o + .003, (R + rim) / 2 + .008), (o, rim + .010), (o - .012, rim - .004)]; B['ban'].append(putar(pr, 56, tajam=.8))
    B['perak'].append(putar([(o - .010, rim - .001), (o + .001, rim + .004), (o + .003, rim - .002), (o - .003, rim - .009)], 60, tajam=.8)); B['velg'].append(putar([(o - .003, rim - .009), (o - .034, rim - .020), (-o + .02, rim - .028)], 56, tajam=.8))
    P3 = lambda r, a, x: np.stack([x, r * np.cos(a), r * np.sin(a)], 1); xr = lambda r: o - np.interp(r, [.05, .10, .16, .22, rim], [.060, .050, .040, .026, .008])
    for k in range(5):
        a0 = k * 2 * np.pi / 5; r = np.array([.050, .085, .125, .165, .205, rim - .006]); da = np.array([.12, .13, .15, .185, .215, .240])
        for s in (-1, 1): B['velg'].append(sapu(lengkung(P3(r, a0 + s * da, xr(r)), 12), [(.0125, .003), (.009, .009), (-.009, .009), (-.0125, .003), (-.0115, -.018), (.0115, -.018)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, 12), [0, .3, .7, 1], [1.0, .80, .82, 1.25])], tajam=.75))
        # kelopak perak di antara dua pasang palang: turun di satu tepi, membulat di dekat pusat, naik di tepi lain
        am = a0 + np.pi / 5; hw = np.pi / 5 - np.array([.262, .222, .200, .188]); rr = np.array([rim - .010, .205, .150, .112]); hw = np.pi / 5 - np.array([.285, .262, .232, .232])
        kiri_ = [(q, am - z) for q, z in zip(rr, hw)]; kanan = [(q, am + z) for q, z in zip(rr[::-1], hw[::-1])]; jl = kiri_ + [(.088, am - .20), (.080, am), (.088, am + .20)] + kanan; j = np.array(jl); B['perak'].append(sapu(lengkung(P3(j[:, 0], j[:, 1], xr(j[:, 0]) + .0095), 40), kotak(.0040, .0024, .5), up=(1, 0, 0), tajam=.4))
    B['velg'].append(putar([(o - .085, .075), (o - .056, .074), (o - .048, .066), (o - .046, .040)], 40)); B['gelap'].append(putar([(o - .050, .040), (o - .024, .037), (o - .020, .032), (o - .026, .026), (o - .026, .0001)], 6 * 5)); B['perak'].append(putar([(o - .030, .0385), (o - .0225, .0365), (o - .0215, .0345)], 30))
    B['stiker'].append((np.array([(o - .0215, a * .020, b * .023) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])[:, [0, 2, 1]], np.array([(0, 2, 1), (0, 3, 2)]), np.tile([1., 0, 0], (4, 1)), np.array([(.105, 0), (0, 0), (0, .25), (.105, .25)])))
    d = o - .120 if depan else o - .145; B['cakram'].append(putar([(d + .016, .085), (d + .016, .210 if depan else .195), (d - .016, .210 if depan else .195), (d - .016, .085)], 48)); B['gelap'].append(putar([(d + .02, .085), (d + .040, .080), (d + .046, .055)], 24)); B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 30))
    return B
def kaliper(depan):
    o = .1275 if depan else .1525; d = o - .120 if depan else o - .145; r = .176 if depan else .166; a = np.linspace(-.66, .66, 10) * (1 if depan else .8); return sapu(np.stack([np.full(10, d + .010), r * np.sin(a), -r * np.cos(a)], 1), kotak(.040, .040, .35), up=(1, 0, 0), tajam=.7)
