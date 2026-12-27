"""Pagani Zonda R: medan bodi sendiri (tabel diukur dari foto samping/atas), potongan panel, komponen luar, roda."""
import numpy as np, bodi
from bodi import tab, smax, smin, ss, bump
from potong import *; from bagian import *; from bagian import _keluar
from collections import defaultdict
ZF, ZR, FC, RC, FR, RR = 1.3925, -1.3925, (1.3925, .345), (-1.3925, .355), .372, .386
# ---------- tabel ----------
ROOF = tab([(1.60,.40),(1.42,.62),(1.30,.735),(1.18,.822),(1.05,.905),(.92,.975),(.80,1.030),(.68,1.076),(.55,1.108),(.42,1.127),(.28,1.137),(.12,1.139),(-.05,1.131),(-.2,1.113),(-.35,1.085),(-.55,1.030),(-.75,.962),(-.95,.885),(-1.15,.80),(-1.4,.69),(-2.4,.3)], .04)
HB = tab([(2.45,.300),(2.33,.352),(2.2,.408),(2.05,.462),(1.9,.510),(1.7,.565),(1.5,.615),(1.3,.655),(1.1,.690),(.8,.700),(0,.70),(-.5,.715),(-.8,.715),(-1.1,.700),(-1.4,.675),(-1.7,.640),(-2.0,.600),(-2.2,.575),(-2.4,.56)], .05)
RID = tab([(2.40,.030),(2.2,.050),(1.9,.068),(1.6,.082),(1.35,.080),(1.1,.03),(.9,0)], .05)       # tinggi punggung V
RIW = tab([(2.40,.05),(2.2,.13),(1.9,.24),(1.6,.37),(1.35,.50),(1.1,.60)], .05)                     # setengah lebar punggung V
CROWN = tab([(2.5,.28),(2.36,.365),(2.27,.430),(2.18,.488),(2.08,.548),(1.98,.606),(1.88,.664),(1.78,.715),(1.68,.756),(1.56,.786),(1.42,.803),(1.28,.803),(1.14,.785),(1.0,.751),(.85,.715),(.7,.693),(.45,.684),(.2,.692),(-.1,.716),(-.4,.750),(-.7,.790),(-1.0,.832),(-1.25,.858),(-1.45,.860),(-1.65,.834),(-1.85,.780),(-2.05,.712),(-2.25,.640),(-2.5,.55)], .06)
CROWNX = tab([(2.4,.66),(2.1,.72),(1.8,.755),(1.4,.775),(1.0,.765),(.6,.745),(.2,.735),(-.3,.735),(-.8,.745),(-1.4,.765),(-1.9,.74),(-2.3,.70)], .08)
WIDTH = tab([(2.4,.90),(2.2,.955),(2.0,.980),(1.8,.996),(1.6,1.004),(1.4,1.007),(1.2,1.000),(1.02,.975),(.85,.930),(.7,.898),(.5,.880),(.2,.872),(-.1,.872),(-.35,.884),(-.55,.910),(-.75,.942),(-.95,.968),(-1.15,.988),(-1.4,1.003),(-1.65,1.003),(-1.85,.990),(-2.05,.965),(-2.3,.93)], .06)
NOSEP = tab([(0,0),(.04,.004),(.15,.040),(.30,.082),(.45,.118),(.60,.165),(.70,.215),(.80,.300),(.88,.42),(.94,.58),(1.0,.85),(1.1,1.2)], .025, 0, 1.2, 1200)
NOSEZ = tab([(.05,2.23),(.12,2.24),(.20,2.27),(.27,2.315),(.32,2.350),(.37,2.350),(.42,2.335),(.50,2.32),(1.4,2.3)], .012, 0, 1.5, 1500)
TAILP = tab([(0,0),(.5,.004),(.65,.018),(.76,.055),(.85,.120),(.92,.22),(.98,.40),(1.05,.7)], .03, 0, 1.2, 1200)
TAILZ = tab([(.05,-2.02),(.16,-2.07),(.26,-2.14),(.33,-2.175),(.40,-2.185),(.50,-2.205),(.56,-2.235),(.59,-2.285),(.62,-2.300),(.68,-2.29),(1.5,-2.2)], .010, 0, 1.5, 1500)
FLOOR = tab([(2.5,.150),(1.7,.13),(.8,.115),(-.8,.115),(-1.7,.13),(-2.0,.18),(-2.4,.26)], .05)
CABY = tab([(.60,.705),(.70,.690),(.78,.672),(.86,.645),(.94,.606),(1.0,.565),(1.05,.52),(1.10,.45),(1.2,.25)], .02, 0, 1.6, 1600)
CABZ = tab([(1.5,-.52),(1.35,-.36),(1.2,-.235),(1.05,-.14),(.9,-.075),(.7,-.026),(.45,-.002),(.2,0),(0,-.010),(-.2,-.036),(-.4,-.082),(-.6,-.145),(-.8,-.225),(-1.0,-.315),(-1.2,-.41),(-1.4,-.52),(-2.4,-.9)], .07)
SPY = tab([(.2,.9),(.0,1.02),(-.15,1.092),(-.35,1.072),(-.6,1.010),(-.8,.962),(-1.0,.924),(-1.3,.880),(-1.6,.826),(-1.9,.755),(-2.1,.695),(-2.25,.640),(-2.4,.57)], .05)
SPW = tab([(.1,.150),(-.35,.185),(-.8,.178),(-1.3,.162),(-1.8,.150),(-2.3,.140)], .06)

def side(z, y):
    w = WIDTH(z); door = ss(1.02, .62, z) * ss(-.92, -.52, z); up = np.maximum(y - .60, 0); w = w - up ** 2 * 1.75
    w = w - door * (.050 * ss(.42, .24, y) * ss(.10, .19, y))                                         # ambang masuk di atas bilah
    w = w - .112 * ss(.10, -.40, z) * ss(-.64, -.50, z) * ss(.668, .600, y + .05 * ss(-.45, .1, z)) * ss(.27, .47, y)     # parit menuju lubang samping
    w = w + .024 * bump(y, .690, .021) * door * ss(-.60, -.30, z)                                                             # garis bahu
    yl = .205 + .17 * ss(.75, -.95, z) ** 1.6; w = w + .022 * np.where(y > yl, bump(y, yl, .050), bump(y, yl, .022)) * ss(.98, .70, z) * ss(-1.02, -.85, z)      # garis ambang yang naik ke spatbor belakang
    w = w - np.maximum(.36 - y, 0) * .16 * (1 - door)
    for c, y0, R in ((ZF, .345, FR), (ZR, .355, RR)): r = np.hypot(z - c, y - y0); w = w + .010 * bump(r, R + .014, .028)
    return w
def geladak(x, z):
    q = np.sqrt(x * x + 2e-4); rid = RID(z) * np.maximum(1 - q / RIW(z), 0) ** 1.15; h = HB(z) - .03 * x * x + rid; cx = CROWNX(z); f = CROWN(z) - (x - cx) ** 2 / (2 * np.where(x > cx, .34, .17 + .06 * ss(-.4, -1.2, z)))
    return smax(h, f, .045)
def atap(x, z): c = np.where(z > .15, .46 * ss(.15, .75, z), 0); return ROOF(z + c * x * x) - x * x * (.20 + .10 * ss(-.1, -.8, z))
def medan(x, y, z):
    d = 1e-3; ny = lambda f, a, b: f / np.sqrt(1 + a * a + b * b); h = geladak(x, z); top = ny(y - h, (geladak(x + d, z) - h) / d, (geladak(x, z + d) - h) / d); s = side(z, y); sd = ny(x - s, (side(z + d, y) - s) / d, (side(z, y + d) - s) / d); b = smax(top, sd, .075)
    r = atap(x, z); rt = ny(y - r, (atap(x + d, z) - r) / d, (atap(x, z + d) - r) / d); g = CABY(y) + CABZ(z); gs = ny(x - g, (CABZ(z + d) - CABZ(z)) / d, (CABY(y + d) - CABY(y)) / d); cab = smax(rt, gs, .085); b = smin(b, cab, .030 + .07 * ss(-.2, -.9, z))
    sy = SPY(z); sp = smax(y - sy, x - SPW(z) - .10 * np.maximum(sy - .03 - y, 0), .050) * .95; b = smin(b, smax(sp, z - .02, .05), .030 + .05 * ss(-1.2, -2., z))
    n0 = NOSEZ(y) - NOSEP(x); nose = ny(z - n0, (NOSEP(x + d) - NOSEP(x)) / d, np.clip((NOSEZ(y + d) - NOSEZ(y)) / d, -1.5, 1.5)); b = smax(b, nose, .035)
    t0 = TAILZ(y) + TAILP(x); tail = ny(t0 - z, (TAILP(x + d) - TAILP(x)) / d, np.clip((TAILZ(y + d) - TAILZ(y)) / d, -1.5, 1.5)); b = smax(b, tail, .022)
    return smax(b, FLOOR(z) - y, .02)

UVK = .052
def uvk(m, s=UVK):
    """UV anyaman per muka (bukan per titik) supaya tidak ada segitiga melar di pergantian arah."""
    v, f, n = m[:3]; f = np.asarray(f); N = np.abs(n[f].sum(1)); N[:, 1] *= 1.12; ax = np.argmax(N, 1); V, F, NN, U = [], [], [], []; b = 0
    for a, o in ((0, [2, 1]), (1, [0, 2]), (2, [0, 1])):
        q = f[ax == a]
        if not len(q): continue
        u, inv = np.unique(q, return_inverse=True); V.append(v[u]); NN.append(n[u]); U.append(v[u][:, o] / s); F.append(inv.reshape(-1, 3) + b); b += len(u)
    return np.vstack(V), np.vstack(F), np.vstack(NN), np.vstack(U)
WS = np.array([(.455, -.3), (.455, .10), (.480, .24), (.530, .36), (.610, .455), (.75, .530), (.90, .590), (1.03, .622), (1.6, .66), (1.6, -.3)])
DLO = halus([(-.02, .815), (.055, .985), (.115, 1.030), (.30, 1.040), (.43, 1.025), (.55, .965), (.70, .880), (.835, .790), (.79, .762), (.55, .768), (.25, .782)], 2)
def lensa(P, c, L, W, th):       # bentuk almon: irisan dua lingkaran
    q = P - np.array(c); u = q[:, 0] * np.cos(th) + q[:, 1] * np.sin(th); v = -q[:, 0] * np.sin(th) + q[:, 1] * np.cos(th); R = (L * L + W * W) / (2 * W); return np.maximum(np.hypot(u, v - (R - W)), np.hypot(u, v + (R - W))) - R
def bidang(P4, uv, balik=False):  # segi empat bertekstur
    P4 = np.array(P4, float); n = np.cross(P4[1] - P4[0], P4[2] - P4[0]); n /= np.linalg.norm(n); return P4, np.array([(0, 1, 2), (0, 2, 3)]), np.tile(n, (4, 1)), np.array([(uv[0], uv[2]), (uv[1], uv[2]), (uv[1], uv[3]), (uv[0], uv[3])])
def px(x0, y0, x1, y1): return x0 / 2048, x1 / 2048, 1 - y1 / 1024, 1 - y0 / 1024
SARANG = px(4, 240, 1020, 700)
def tabung(P, r, n=10, m=None): return sapu(lengkung(P, m or max(2, len(P) * 4)) if len(P) > 2 else P, bulat(r, n), tajam=.3)
LAMPU = [((1.860, .772), .162, .030, -.10), ((1.900, .648), .162, .030, -.13)]

def rakit_mobil(h=.013):
    bodi.pakai(medan, (1.06, .06, 1.18, -2.36, 2.42)); B = defaultdict(list)
    def add(k, *m): B[k].extend(uvk(q) if k == 'karbon' and len(q) == 3 else q for q in m)
    v, f, n = bodi.mesh(h); f = f[v[f].mean(1)[:, 0] > -h * .6]; K = Kulit(v, f, n); K.potong('buang', lambda p: p[:, 0] - 5e-4, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .56); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .54)
    kiri = lambda c, m: (c[:, 0] > .30) & (m[:, 0] > .20); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.6) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.7) & (m[:, 2] < .1)
    dk = lambda p: geladak(np.abs(p[:, 0]), p[:, 2]) - p[:, 1]                                       # <0 = di atas geladak
    # ---- kaca ----
    K.potong('bingkai', lambda p: np.maximum(sdf(p[:, ATAS], WS), dk(p) + .012), atas); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], WS) + .020, dk(p) + .040), atas, ('bingkai',))
    K.potong('bingkai', lambda p: sdf(p[:, SISI], DLO), kiri); K.potong('kaca', lambda p: sdf(p[:, SISI], DLO) + .018, kiri, ('bingkai',))
    kb = halus([(-.42, .225), (-.42, .43), (-.62, .40), (-.90, .285), (-.98, .205), (-.80, .215)], 2); K.potong('bingkai', lambda p: np.maximum(sdf(p[:, ATAS], kb), .775 - p[:, 1]), atas); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], kb) + .014, .785 - p[:, 1]), atas, ('bingkai',))
    # ---- lampu depan almon ----
    for i, L in enumerate(LAMPU): K.potong('lampu', lambda p, L=L: lensa(p[:, ATAS], *L), atas); K.potong('cincin', lambda p, L=L: lensa(p[:, ATAS], L[0], L[1] + .006, L[2] + .0026, L[3]), atas)
    # ---- lubang kap, bukaan depan ----
    vent = halus([(1.455, .520), (1.60, .545), (1.725, .500), (1.790, .185), (1.770, .160), (1.63, .285), (1.51, .425)], 1); K.potong('ventkap', lambda p: sdf(p[:, ATAS], vent), atas)
    K.potong('mulut', lambda p: sdf(p[:, DEPAN], halus([(.026, .305), (.10, .306), (.44, .312), (.495, .296), (.506, .05), (.026, .05)], 1)), muka); K.potong('mulut', lambda p: sdf(p[:, DEPAN], halus([(.535, .262), (.72, .262), (.82, .215), (.850, .05), (.535, .05)], 1)), muka)
    # ---- samping ----
    K.potong('intake', lambda p: sdf(p[:, SISI], halus([(-.655, .668), (-.585, .672), (-.530, .625), (-.440, .400), (-.430, .335), (-.475, .322), (-.545, .372), (-.625, .560)], 2)), kiri)
    K.potong('sendok', lambda p: lensa(p[:, ATAS], (-1.375, .640), .135, .058, 0.), atas)
    # ---- belakang ----
    buka = halus([(.150, .545), (.545, .545), (.610, .520), (.632, .455), (.600, .385), (.545, .362), (.150, .362)], 2); K.potong('sarang', lambda p: sdf(p[:, DEPAN], buka), buntut)
    K.potong('kotaklampu', lambda p: sdf(p[:, DEPAN], halus([(.665, .558), (.850, .552), (.885, .525), (.875, .470), (.70, .452), (.655, .480)], 2)), buntut)
    K.potong('sudut', lambda p: sdf(p[:, DEPAN], halus([(.665, .405), (.875, .415), (.900, .33), (.870, .16), (.665, .22)], 1)), buntut)
    K.potong('difuser', lambda p: np.maximum(p[:, 1] - .330, p[:, 2] + 1.80), None); K.potong('hitam', lambda p: p[:, 1] - .140, None)
    K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']; P = lambda *a, **k: dua(K.ambil(*a, **k))
    add('karbon', P('cat')); add('kaca', P('kaca', geser=-.002)); add('piano', P('bingkai', geser=-.001)); add('hitam', P('hitam'), P('ventkap', geser=-.11, dinding=True), P('intake', geser=-.090, dinding=True), P('sendok', geser=-.055, dinding=True), P('difuser', geser=-.01)); add('gelap', P('mulut', geser=-.24, dinding=True, arah=(0, 0, 1)), P('sarang', geser=-.20, dinding=True, arah=(0, 0, -1)), P('sudut', geser=-.10, dinding=True, arah=(0, 0, -1)))
    add('hitam', P('kotaklampu', geser=-.022, dinding=True, arah=(0, 0, -1))); lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv + ln * .002, lf, ln))); add('abu', P('lampu', geser=-.050, dinding=True)); add('krom', P('cincin', geser=.0015, dinding=True))
    # lampu: proyektor + rusuk
    from mathutils import Vector
    for c, L, W, th in LAMPU:
        a, an = ke_permukaan([c], 1, 1.4, .3); a, an = a[0], an[0]; R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(an * .55 + np.array([0, .25, .85]))).to_matrix()); T = lambda m: (m[0] @ R.T + a - an * .016, m[1], m[2] @ R.T)
        add('krom', dua(T(putar([(-.018, .020), (.010, .0275), (.014, .0245), (.004, .0200)], 26, 2)))); add('drl', dua(T(putar([(.004, .0200), (.010, .0140), (.013, .0001)], 22, 2, tajam=.2))))
        for t in np.linspace(-.78, .78, 12):
            if abs(t) < .24: continue
            w = W * (1 - t * t) * .80; o = lambda q: np.array([[c[0] + t * L * np.cos(th) - q * np.sin(th), c[1] + t * L * np.sin(th) + q * np.cos(th)]]); e = np.vstack([ke_permukaan(o(q), 1, 1.4, .3)[0] for q in (-w, 0, w)]); add('krom', dua(sapu(e - an * .020, [(-.0022, -.010), (.0022, -.010), (.0022, .010), (-.0022, .010)])))
    # ---- celah panel ----
    S = lambda p, **k: dua(pita(p, 0, 1.10, .45, **k)); A = lambda p, **k: dua(pita(p, 1, 1.4, .4, **k)); Zb = lambda p, **k: pita(p, 2, -2.5, -1.7, **k)
    pintu = halus([(.86, .70), (.90, .66), (.905, .56), (.86, .40), (.80, .325), (.70, .305), (.30, .305), (-.02, .335), (-.10, .385), (-.155, .52), (-.175, .66), (-.13, .735), (-.05, .80), (.045, 1.00), (.10, 1.055)], 2, False); add('gelap', S(pintu, lebar=.006))
    add('gelap', S([(-.75, .425), (-1.0, .432)]), S(halus([(-1.80, .45), (-1.95, .455), (-2.10, .452)], 1, False)), S([(1.80, .43), (1.95, .42), (2.10, .395)]), A([(-.30, .47), (-.33, .56), (-.35, .66)]), A(halus([(1.36, .02), (1.30, .30), (1.15, .56), (1.02, .69), (.93, .75)], 2, False), lebar=.005), A([(-1.05, .22), (-1.6, .205), (-2.15, .195)], lebar=.005))
    t = np.linspace(0, 2 * np.pi, 34)
    for z, y in ((-.215, .905),): add('gelap', S(np.stack([z + .030 * np.cos(t), y + .030 * np.sin(t)], 1), lebar=.004, jarak=.01)); a, an = ke_permukaan([(z, y)], 0, 1.1, .2); add('krom', dua(sapu([a[0] - an[0] * .002, a[0] + an[0] * .004], bulat(.018, 20), up=(0, 0, 1), tajam=.7)))
    bt = [(.86, .59, 0), (-.13, .60, 0), (.77, .335, 0), (.02, .345, 0), (.06, .345, 0), (-.80, .395, 0), (-.80, .30, 0), (-.98, .395, 0), (.93, .335, 0), (-1.87, .54, 0), (-1.98, .53, 0), (1.72, .47, 0)]           # baut
    for z, y, _ in bt: a, an = ke_permukaan([(z, y)], 0, 1.1, .45); a, an = a[0], an[0]; add('krom', dua(sapu([a - an * .001, a + an * .0025], bulat(.0072, 8), up=(0, 0, 1), tajam=.7)))
    for z, x in ((1.30, .30), (1.19, .49), (-.95, .215), (-1.45, .21), (-2.05, .215), (1.02, .70), (-2.15, .30), (-2.15, .60)): a, an = ke_permukaan([(z, x)], 1, 1.4, .3); a, an = a[0], an[0]; add('krom', dua(sapu([a - an * .001, a + an * .003], bulat(.0072, 8), up=(0, 0, 1), tajam=.7)))
    # sarang lebah: lubang samping & buritan
    u = SARANG; q = lambda a, b, c, d: (u[0] + a * (u[1] - u[0]), u[0] + b * (u[1] - u[0]), u[2] + c * (u[3] - u[2]), u[2] + d * (u[3] - u[2])); m = tempel((-.70, -.40, .29, .70), 0, 1.1, .4, q(0, .5, 0, .95), 7, 8, naik=-.034); add('stiker', m, cermin(m[:3]) + (m[3],))
    Zs = -2.075; m = bidang([(.665, .335, Zs), (.12, .335, Zs), (.12, .575, Zs), (.665, .575, Zs)], q(0, .92, .02, .60)); add('stiker', m, cermin(m[:3]) + (m[3],))
    # ---- isi buritan: suspensi, peredam kejut, gearbox ----
    zb = -2.135; add('krom', dua(tabung([(.20, .38, zb), (.385, .50, zb - .005), (.61, .535, zb + .03)], .0085)), dua(tabung([(.20, .455, zb + .03), (.62, .45, zb + .04)], .0105)), dua(pindah(putar([(-.050, .0001), (-.050, .026), (-.030, .036), (-.012, .038), (-.010, .030), (.010, .030), (.012, .038), (.030, .036), (.050, .026), (.050, .0001)], 18, 1), (.385, .452, zb + .02))), dua(pindah(putar([(-.075, .012), (.075, .012)], 12, 0), (.385, .452, zb + .02))), dua(tabung([(.385, .37, zb + .02), (.385, .53, zb + .02)], .012)), dua(tabung([(.26, .37, zb), (.21, .52, zb)], .007)))
    add('abu', dua(tabung([(.34, .52, zb + .03), (.30, .54, zb + .04), (.27, .51, zb + .05), (.23, .53, zb + .06)], .012)), balok((.30, .16, .10), (0, .45, -2.02), b=.03))
    # ---- knalpot empat pipa dalam cincin ----
    zc = -2.235; yc = .468; add('karbon', pindah(putar([(.10, .150), (-.075, .150), (-.092, .143), (-.092, .124), (-.080, .119), (.06, .117)], 56, 2, tajam=.6), (0, yc, zc))); add('gelap', pindah(putar([(.02, .118), (.02, .0001)], 40, 2), (0, yc, zc))); add('krom', *[pindah(putar([(-.004, .0035), (-.004, .0065), (0, .0068), (.003, .0068)], 8, 2), (.134 * np.cos(k), yc + .134 * np.sin(k), zc - .090)) for k in np.arange(12) * np.pi / 6 + .26])
    for x in (.049, -.049):
        for y in (.049, -.049): add('titanium', pindah(putar([(.08, .040), (-.118, .0435), (-.124, .0425), (-.124, .0400), (-.05, .0385)], 30, 2, tajam=.6), (x, yc + y, zc))); add('gelap', pindah(putar([(-.055, .0385), (-.055, .0001)], 24, 2), (x, yc + y, zc)))
    # ---- lampu belakang bundar ----
    for i, x in enumerate((.700, .765, .830)):
        a, an = ke_permukaan([(x, .505)], 2, -2.5, -1.7); c = a[0] + [0, 0, .012]; add('krom', dua(pindah(putar([(.02, .0305), (-.010, .0305), (-.014, .0285), (-.012, .0262), (.0, .0255)], 28, 2, tajam=.6), c))); add('merah2', dua(pindah(putar([(-.002, .0258), (-.010, .0215), (-.0085, .0195), (-.0125, .0150)], 28, 2, tajam=.8), c))); add('merah', dua(pindah(putar([(-.0125, .0150), (-.0105, .0125), (-.0145, .0085), (-.0150, .0001)], 24, 2, tajam=.5), c)))
    # ---- difuser + sirip ----
    xs = np.r_[np.linspace(-.955, -.60, 9), np.linspace(-.50, .50, 13), np.linspace(.60, .955, 9)]; ax = np.abs(xs); yy = np.interp(ax, [0, .12, .30, .55, .80, .90, .955], [0, 0, .004, .002, -.012, -.024, -.034]); zz = .10 * (ax / .955) ** 3
    m = sapu(np.stack([xs, .300 + yy, -2.31 + zz], 1), [(-.02, .012), (.125, -.004), (.135, -.012), (.125, -.020), (.0, -.045), (-.30, -.135), (-.55, -.190), (-.56, -.180), (-.32, -.02), (-.16, .02)], tajam=.75); m[0][:, 1] = np.maximum(m[0][:, 1], .075); add('karbon', m)
    def sirip(x, z0, y1, tb=.010): return pelat(halus([(z0 + .40, y1 - .07), (z0 + .16, y1), (z0 + .02, y1 - .004), (z0 - .015, y1 - .03), (z0 + .012, .12), (z0 + .035, .066), (z0 + .075, .060), (z0 + .40, .115)], 1), tb, 0, x, .003, 1)
    add('karbon', *[dua(sirip(x, -2.435 + dz, y1)) for x, dz, y1 in ((.105, 0, .295), (.300, .004, .300), (.530, .025, .288), (.755, .070, .238))], *[dua(pelat(halus([(-2.375, .072), (-2.385, .268), (-2.34, .290), (-2.10, .245), (-1.84, .165), (-1.80, .125), (-1.795, .072)], 1), .014, 0, .962, .004, 1))])
    # ---- kait derek ----
    def kait(c, s): c = np.array(c); a = np.linspace(-.35, np.pi + .35, 18); R_ = np.stack([.036 * np.cos(a), -.030 - .036 * np.sin(a), 0 * a], 1); return tabung(np.vstack([[(.026, .008, 0)], R_, [(-.026, .008, 0)]]) + c, .0072, 10, 30)
    add('merah3', kait((0, .245, -2.465), -1), kait((.22, .128, 2.432), 1)); add('krom', balok((.075, .020, .016), (0, .252, -2.462), b=.004), balok((.075, .018, .016), (.22, .124, 2.428), b=.004)); add('hitam', balok((.19, .048, .06), (0, .262, -2.42), b=.008))
    # ---- splitter ----
    pl = [(0, 2.440), (.10, 2.428), (.30, 2.392), (.44, 2.356), (.50, 2.320), (.60, 2.295), (.70, 2.262), (.80, 2.205), (.875, 2.120), (.935, 2.010), (.965, 1.900), (.972, 1.815)]; q2 = lengkung(pl, 26); ol = np.vstack([q2, [(.90, 1.80), (.55, 1.86), (0, 1.90)]]); ol = np.vstack([ol, (ol * [-1, 1])[::-1][1:-1]]); add('karbon', pelat(ol, .016, 1, .108, .005, 2) if False else pelat([(p[1], p[0]) for p in ol], .016, 1, .108, .005, 2)); Pn = np.stack([q2[:, 0], np.full(26, .120), q2[:, 1] - .006], 1); Pn = np.vstack([(Pn * [-1, 1, 1])[:0:-1], Pn]); add('karbon', sapu(Pn, kotak(.005, .012, .5), tajam=.6))
    add('karbon', dua(sapu(lengkung([(.965, .120, 1.80), (.985, .150, 1.90), (.985, .185, 2.00), (.950, .205, 2.09)], 12), kotak(.008, .030, .5), tajam=.6)))
    # lunas tengah + rusuk + saluran samping (pod)
    add('karbon', sapu(lengkung([(0, .335, 2.318), (0, .285, 2.342), (0, .205, 2.366), (0, .112, 2.390)], 10), [(-.062, -.16), (-.040, -.06), (-.016, -.004), (0, .010), (.016, -.004), (.040, -.06), (.062, -.16)], up=(0, 0, 1), skala=[(q, 1) for q in np.linspace(.75, 1.15, 10)], tajam=.35))
    for x, y0, y1, zz_ in ((.506, .12, .285, 2.262),): add('karbon', dua(pindah(balok((.020, .19, .26), (0, 0, 0), b=.006), (x, .185, zz_ - .13), 0, .10, 0)))
    L0 = [(.515, .118), (.505, .225), (.540, .268), (.755, .255), (.815, .215), (.850, .120)]
    for k, (q, zz_) in enumerate(((1., 2.300),)):
        lp = halus(L0, 2); c = lp.mean(0); R0 = np.array([(x, y, zz_ - .30 * (x - .52) ** 1.1) for x, y in lp]); R1 = np.array([(c[0] + (x - c[0]) * .90, c[1] + (y - c[1]) * .82, z - .28) for x, y, z in R0]); Ro = np.array([(c[0] + (x - c[0]) * 1.10, c[1] + (y - c[1]) * 1.18 + .003, z - .008) for x, y, z in R0]); Rb = np.array([(x, y + .035, z - .20) for x, y, z in Ro]); import bmesh; q = bmesh.new(); rg = [[q.verts.new(p) for p in r] for r in (R1, R0, Ro, Rb)]; m_ = len(lp)
        for a, b in zip(rg[:-1], rg[1:]):
            for i in range(m_): q.faces.new([a[i], a[(i + 1) % m_], b[(i + 1) % m_], b[i]])
        bmesh.ops.recalc_face_normals(q, faces=q.faces); w = _keluar(q, .7); add('karbon', dua(w)); g = bidang([(x, y, 2.02) for x, y in ((.50, .10), (.84, .10), (.84, .25), (.50, .25))], (0, 1, 0, 1))[:3]; add('gelap', dua(g))
    # garis oranye + sirip samping depan (canard)
    for (z0, y0), (z1, y1), lb in (((1.775, .300), (2.090, .345), .055), ((1.775, .195), (2.075, .235), .060)):
        s = np.linspace(0, 1, 12); a, an = ke_permukaan(np.stack([z0 + (z1 - z0) * s, y0 + (y1 - y0) * s ** 1.4], 1), 0, 1.15, .5); add('karbon', dua(sapu(a - an * .008, [(-.006, -.004), (-.006, .004), (lb, .006), (lb + .004, .002), (lb, -.003)], up=(0, 1, 0), skala=[(-q, 1) for q in np.sin(np.pi * np.clip(s * .86 + .10, 0, 1)) ** .55], tajam=.6)))
    a, an = ke_permukaan(np.array([(2.02, .455), (2.055, .405), (2.085, .360), (2.075, .315), (2.035, .255), (2.02, .215)]), 0, 1.15, .4); add('oranye', dua(sapu(lengkung(a + an * .001, 22), kotak(.0055, .0022, .5), up=np.repeat(an, 4, 0)[:22], skala=[(q, 1) for q in np.sin(np.linspace(.25, np.pi - .25, 22)) ** .6], tajam=.6)))
    # ---- bilah samping ----
    add('karbon', dua(sapu(lengkung([(.900, .118, .965), (.925, .120, .80), (.918, .122, .4), (.915, .122, 0), (.922, .122, -.4), (.945, .124, -.80), (.955, .126, -.975)], 22), [(-.030, -.004), (-.030, .006), (-.022, .012), (.0, .018), (.06, .040), (.11, .085), (.13, .085), (.13, -.018), (-.026, -.010)][::-1], skala=[(1, q) for q in np.r_[.35, .8, np.ones(18), .8, .4]], tajam=.7)))
    add('karbon', dua(sapu(lengkung([(.86, .36, .975), (.885, .27, .955), (.90, .19, .93), (.905, .135, .90)], 10), kotak(.030, .012, .5), up=(1, 0, 0), tajam=.6)))
    # ---- snorkel atap ----
    zs = np.array([.385, .365, .28, .16, .02, -.12, -.26, -.40, -.52]); wd = np.array([.170, .176, .182, .186, .186, .184, .180, .172, .155]); ta = np.array([1.216, 1.222, 1.226, 1.222, 1.208, 1.184, 1.148, 1.098, 1.035]); bw = np.array([1.146, 1.140, 1.130, 1.118, 1.10, 1.08, 1.05, 1.00, .94]); u = np.arange(30) / 30 * 2 * np.pi; sg = lambda c, p: np.sign(c) * np.abs(c) ** p
    ring = lambda i, k=1., dz=0.: np.stack([wd[i] * k * sg(np.cos(u), .62), (ta[i] + bw[i]) / 2 + (ta[i] - bw[i]) / 2 * (k if k == 1 else k - .10) * sg(np.sin(u), .78), np.full(30, zs[i] + dz) - .035 * (np.cos(u) ** 2) * (i < 2)], 1); import bmesh; q = bmesh.new(); RG = [ring(3, .86), ring(0, .92, -.012), ring(0, .955, .004)] + [ring(i) for i in range(9)]; rg = [[q.verts.new(p) for p in r] for r in RG]
    for a, b in zip(rg[:-1], rg[1:]):
        for i in range(30): q.faces.new([a[i], a[(i + 1) % 30], b[(i + 1) % 30], b[i]])
    bmesh.ops.recalc_face_normals(q, faces=q.faces); w = _keluar(q, .6); add('karbon', w); add('krom', sapu(ring(0, .972, .006), bulat(.0032, 6), up=(0, 0, 1), loop=True, tajam=.2)); e = ring(3, .88); add('gelap', (np.vstack([e.mean(0)[None], e]), np.array([(0, 1 + (i + 1) % 30, 1 + i) for i in range(30)])[:, ::-1], np.tile([0, 0, 1.], (31, 1)))); add('karbon', balok((.10, .05, .16), (0, 1.120, .27), b=.012))
    for z in (-1.02, -1.52): a, an = ke_permukaan(np.array([(z, .175), (z, .12), (z, .0)]), 1, 1.4, .4); a = np.vstack([a, (a * [-1, 1, 1])[1::-1]]); add('abu', sapu(a + [0, .001, 0], kotak(.012, .002, .4), up=(0, 1, 0)))
    # ---- sendok spatbor belakang ----
    c = np.array([(-1.255, .640), (-1.30, .640), (-1.37, .640), (-1.45, .640), (-1.51, .640)]); a, an = ke_permukaan(c, 1, 1.4, .3); w_ = np.array([.070, .074, .066, .044, .010]); hh = np.array([.056, .060, .048, .026, .003]); q = bmesh.new(); uu = np.linspace(np.pi, 0, 15); rg = []
    for i in range(5):
        P_ = np.stack([a[i][0] + w_[i] * np.cos(uu), a[i][1] - .014 + (hh[i] + .014) * np.sin(uu) ** .8, np.full(15, a[i][2]) - .02 * np.sin(uu) * (i == 0)], 1); rg.append([q.verts.new(p) for p in P_])
    P_ = np.stack([a[1][0] + w_[1] * .86 * np.cos(uu), a[1][1] - .016 + (hh[1] + .004) * np.sin(uu) ** .8, np.full(15, a[1][2])], 1); d_ = np.stack([a[0][0] + w_[0] * .90 * np.cos(uu), a[0][1] - .014 + (hh[0] + .006) * np.sin(uu) ** .8, np.full(15, a[0][2]) + .002 - .02 * np.sin(uu)], 1); rg = [[q.verts.new(p) for p in P_], [q.verts.new(p) for p in d_]] + rg
    for A_, B_ in zip(rg[:-1], rg[1:]):
        for i in range(14): q.faces.new([A_[i], A_[i + 1], B_[i + 1], B_[i]])
    bmesh.ops.recalc_face_normals(q, faces=q.faces); w = _keluar(q, .6)
    if (w[2][:, 1] * (w[0][:, 1] - a[2][1])).sum() < 0: w = (w[0], w[1][:, ::-1], -w[2])
    add('karbon', dua(w)); add('krom', dua(sapu(d_, bulat(.0025, 6), up=(0, 0, 1), tajam=.2)))
    # ---- sayap besar ----
    def foil(c, t, cam, a): u = (1 - np.cos(np.linspace(0, np.pi, 13))) / 2; y = 5 * t * (.2969 * np.sqrt(u) - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1015 * u ** 4); m = -cam * 4 * u * (1 - u); p = np.vstack([np.stack([u, m + y], 1), np.stack([u, m - y], 1)[::-1][1:-1]]) * c; ca, sa = np.cos(a), np.sin(a); return [(q[0] * ca + q[1] * sa, q[1] * ca + q[0] * sa) for q in p][::-1]
    X_ = np.linspace(-.982, .982, 25); add('karbon', sapu(np.stack([X_, 1.045 + .010 * (1 - (X_ / .98) ** 2), np.full(25, -1.965)], 1), foil(.40, .11, .045, .12), tajam=.5)); add('karbon', sapu(np.stack([X_[[0, 12, 24]], [1.108, 1.118, 1.108], np.full(3, -2.352)], 1), kotak(.004, .013, .3)))
    ep = np.array([(-2.418, 1.150), (-2.405, 1.160), (-2.12, 1.138), (-1.945, 1.120), (-1.925, 1.102), (-1.932, 1.050), (-1.985, .930), (-2.030, .820), (-2.052, .690), (-2.075, .655), (-2.155, .655), (-2.180, .690), (-2.190, .780), (-2.235, .900), (-2.330, 1.010), (-2.405, 1.090)]); w = pelat(halus(ep, 1), .012, 0, .988, .004); vv = w[0].copy(); vv[:, 0] -= .085 * np.clip((1.10 - vv[:, 1]) / .45, 0, 1) ** 1.7; add('karbon', dua((vv, w[1], w[2])))
    add('krom', *[dua(sapu([(.990, y, z), (.997, y, z)], bulat(.007, 8), tajam=.7)) for y, z in ((1.10, -2.30), (1.095, -2.22))])
    add('karbon', dua(pelat(halus([(-1.985, .60), (-2.005, .80), (-2.03, 1.00), (-2.05, 1.045), (-2.17, 1.055), (-2.165, 1.00), (-2.135, .80), (-2.14, .60)], 2), .015, 0, .430, .005))); a, an = ke_permukaan([(-2.06, .43)], 1, 1.4, .3); add('karbon', dua(balok((.075, .012, .19), a[0] + [0, .005, 0], (.10, 0, 0), .004))); add('krom', *[dua(pindah(putar([(0, .008), (.010, .0075), (.012, .005), (.012, .0001)], 8, 1), a[0] + [dx, .010 + dz * .1, dz])) for dx in (-.026, .026) for dz in (-.07, .07)])
    # ---- spion tangkai di atas spatbor ----
    b, bn = ke_permukaan([(1.12, .770)], 1, 1.4, .3); b, bn = b[0], bn[0]; add('karbon', dua(pindah(putar([(-.006, .078), (.006, .068), (.012, .040), (.018, .018)], 30, 1, tajam=.4), b))); add('krom', dua(pindah(putar([(.012, .022), (.020, .020), (.024, .012)], 20, 1), b)))
    C = np.array([.960, 1.030, .985]); add('hitam', dua(tabung([b + [0, .015, 0], b + [.035, .085, -.015], b + [.095, .165, -.060], C + [-.055, -.018, .008]], .0085, 10, 16)))
    M = bola(1, (0, 0, 0), (.118, .056, .058), 2., 26); vv = M[0].copy(); k = np.abs(vv[:, 0] / .118); vv[:, 1] *= 1 - .30 * k ** 2; vv[:, 2] = np.where(vv[:, 2] < 0, vv[:, 2] * .35, vv[:, 2] * 1.35); vv[:, 1] += vv[:, 0] * .06; add('karbon', dua((vv + C, M[1], M[2])))
    t = np.arange(36) / 36 * 2 * np.pi; x, y = .106 * np.cos(t), .045 * np.sin(t) * (1 - .25 * np.cos(t) ** 2); vm = np.vstack([[0, 0, -.0225], np.stack([x, y + x * .06, np.full(36, -.0225)], 1)]) + C; q_ = np.arange(36); uvm = np.stack([.5 - (vm[:, 0] - C[0]) / .106 * .36, .5 + (vm[:, 1] - C[1]) / .045 * .45], 1); mm = (vm, np.stack([0 * q_, (q_ + 1) % 36 + 1, q_ + 1], 1), np.tile([0, 0, -1.], (37, 1))); add('spionluar', (*mm, uvm), (*cermin(mm), uvm * [-1, 1] + [1, 0]))
    # ---- wiper tunggal, jepit kap, lencana ----
    a, an = ke_permukaan(np.array([(1.30, -.02), (1.18, .10), (1.03, .22), (.90, .33), (.80, .42)]) * [1, 1], 1, 1.4, .4); w = lengkung(a + an * .016, 18); add('gelap', sapu(w, kotak(.007, .005, .4), up=(0, 1, .6)), sapu(w - an.mean(0) * .010 + [.006, 0, .006], kotak(.0035, .007, .3), up=(0, 1, .6)), pindah(putar([(-.01, .020), (.012, .018), (.018, .010), (.018, .0001)], 16, 1), a[0] + [0, .006, 0]))
    ld = halus([(1.375, .0), (1.360, .048), (1.310, .060), (1.250, .042), (1.215, .012), (1.205, .0)], 1); bd = np.vstack([ld, (ld * [1, -1])[::-1]]); q = ke_permukaan(np.array([(p[0], abs(p[1])) for p in bd]), 1, 1.4, .3); y_ = q[0][:, 1]; m = pelat([(p[0], p[1]) for p in bd[::1]], .010, 1, 0, .003, 1); vv = m[0].copy(); H_ = lambda x, z: np.maximum(geladak(np.abs(x), z), atap(np.abs(x), z)); vv[:, 1] += H_(vv[:, 0], vv[:, 2]) + .004; add('karbon', (vv, m[1], m[2]))
    add('stiker', (lambda m: (m[0] + [0, .010, 0], *m[1:]))(tempel((-.043, .043, .690, .722), 2, 2.4, 1.0, px(1040, 4, 1300, 114), 8, 4)))
    m = tempel((.635, .500, -.290, .290), 1, 1.4, .3, (0, 1, 0, 1), 8, 40, naik=.003); u_ = px(4, 4, 1020, 184); v_ = m[0]; ab = np.stack([m[3][:, 1], m[3][:, 0]], 1); add('stiker', (v_, m[1], m[2], np.stack([u_[0] + (u_[1] - u_[0]) * ab[:, 0], u_[2] + (u_[3] - u_[2]) * ab[:, 1]], 1)))
    s = tempel((.0, .33, 1.052, 1.088), 0, 1.0, .1, px(4, 4, 1020, 184), 20, 4, naik=.003, balik=True); add('stiker', s); s = tempel((.0, .33, 1.052, 1.088), 0, 1.0, .1, px(4, 4, 1020, 184), 20, 4, naik=.003); add('stiker', cermin(s[:3]) + (s[3],))
    for k in (1, -1): add('stiker', (lambda m: m if k > 0 else cermin(m[:3]) + (m[3],))(tempel((-1.00, -.70, .515, .562), 0, 1.15, .5, px(1040, 730, 1680, 830), 12, 3, naik=.002, balik=k > 0)))
    add('stiker', bidang([(-.075, .306, -2.442), (-.16, .306, -2.442), (-.16, .28, -2.448), (-.075, .28, -2.448)][::-1], px(1320, 4, 1480, 60)))
    # ---- ruang roda ----
    for c_, R_, x0 in ((FC, FR, .56), (RC, RR, .54)): w = putar([(x0, .0001), (x0, R_ + .012), (.93, R_ + .012)], 44); w = pindah(w, (0, c_[1], c_[0])); ok = w[0][w[1]][:, :, 1].min(1) > .10; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    return B, K

def roda(depan):
    """12 palang hitam, mur tengah, ban slick."""
    B = defaultdict(list); R, w, rim = (.345, .275, .252) if depan else (.355, .335, .262); o = w / 2
    B['ban'].append(putar([(-o + .012, rim - .004), (-o, rim + .010), (-o - .006, (R + rim) / 2), (-o + .006, R - .020), (-o + .030, R - .003), (0, R), (o - .030, R - .003), (o - .006, R - .020), (o + .006, (R + rim) / 2), (o, rim + .010), (o - .012, rim - .004)], 64, tajam=.55))
    B['velg'].append(putar([(o - .012, rim - .002), (o - .001, rim + .003), (o + .002, rim - .003), (o - .004, rim - .012), (o - .040, rim - .024), (-o + .02, rim - .030)], 64, tajam=.75))
    for k in range(12):
        a0 = (k + .5) * np.pi / 6; r = np.array([.052, .085, .135, .185, rim - .012]); a = a0 + np.array([0, 0, 0, 0, 0]); x = o - np.array([.050, .044, .036, .026, .013]); P_ = lengkung(np.stack([x, r * np.cos(a), r * np.sin(a)], 1), 9)
        B['velg'].append(sapu(P_, [(.0105, .002), (.0075, .009), (-.0075, .009), (-.0105, .002), (-.0085, -.018), (.0085, -.018)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, 9), [0, .25, .6, .9, 1], [1.45, 1.0, .95, 1.25, 1.7])], tajam=.75))
    B['velg'].append(putar([(o - .075, .064), (o - .050, .062), (o - .040, .054), (o - .038, .036)], 36)); B['krom'].extend(pindah(putar([(o - .040, .0001), (o - .040, .0035), (o - .036, .0035), (o - .035, .0001)], 8), (0, .046 * np.cos(k), .046 * np.sin(k))) for k in np.arange(12) * np.pi / 6)
    B['titanium'].append(putar([(o - .040, .034), (o - .022, .032), (o - .012, .027), (o - .010, .021), (o - .016, .018), (o - .016, .0001)], 24, tajam=.7)); B['krom'].append(putar([(o - .016, .012), (o - .004, .0105), (o - .002, .007), (o - .008, .005), (o - .008, .0001)], 18, tajam=.7)); B['krom'].extend(pindah(balok((.012, .010, .016), (o - .018, .0315, 0), b=.002, s=1), rx=k) for k in np.arange(6) * np.pi / 3)
    d = o - .130 if depan else o - .165; rc = .192; B['cakram'].append(putar([(d + .016, .100), (d + .016, rc), (d - .016, rc), (d - .016, .100)], 52)); B['gelap'].append(putar([(d + .02, .100), (d + .038, .092), (d + .046, .060)], 28)); B['krom'].extend(pindah(balok((.006, .012, .012), (d + .019, .097, 0), b=.002, s=1), rx=k) for k in np.arange(10) * np.pi / 5); B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 32))
    n = 48; t = np.arange(n) / n * 2 * np.pi; ri = np.vstack([np.stack([np.full(n, d + .0172), q * np.cos(t), q * np.sin(t)], 1) for q in (.102, rc - .001)]); q = np.arange(n); f = np.vstack([np.stack([q, q + n, (q + 1) % n], 1), np.stack([(q + 1) % n, q + n, (q + 1) % n + n], 1)]); u = px(1040, 204, 1552, 716); B['stiker'].append((ri, f if np.cross(ri[f[0][1]] - ri[f[0][0]], ri[f[0][2]] - ri[f[0][0]])[0] > 0 else f[:, ::-1], np.tile([1., 0, 0], (2 * n, 1)), np.stack([(u[0] + u[1]) / 2 + ri[:, 1] / rc * (u[1] - u[0]) / 2, (u[2] + u[3]) / 2 + ri[:, 2] / rc * (u[3] - u[2]) / 2], 1)))
    return B
def kaliper(depan):
    o = .1375 if depan else .1675; d = o - .130 if depan else o - .165; r = .165; a = np.linspace(-.66, .66, 12); return sapu(np.stack([np.full(12, d + .012), r * np.sin(a), -r * np.cos(a)], 1), kotak(.038, .040, .35), up=(1, 0, 0), tajam=.7)
