"""Ferrari SF90 Stradale: medan bodi mesin-tengah sendiri + panel + komponen luar. Angka diukur dari ref/sf90-*.png (skala jarak sumbu roda)."""
import numpy as np, bodi
from bodi import tab, smax, smin, bump, ss
from potong import *; from bagian import *
from collections import defaultdict
FC, RC, FR, RR = (1.325, .343), (-1.325, .349), .392, .402
# garis tengah: kaca depan - atap - kaca mesin - bibir ekor
ROOF = tab([(2.4,-.6),(2.0,.05),(1.7,.50),(1.4,.70),(1.25,.782),(1.1,.846),(.9,.935),(.7,1.020),(.5,1.094),(.35,1.137),(.2,1.166),(0,1.185),(-.2,1.183),(-.4,1.165),(-.6,1.133),(-.8,1.093),(-1.,1.052),(-1.2,1.012),(-1.5,.958),(-1.8,.914),(-2.0,.900),(-2.3,.896)], .04)
HOOD = tab([(2.5,.36),(2.40,.440),(2.3,.510),(2.2,.560),(2.0,.642),(1.8,.710),(1.6,.762),(1.4,.800),(1.2,.826),(1.05,.838),(.8,.84),(0,.80),(-.9,.82),(-1.3,.862),(-1.7,.882),(-2.0,.892),(-2.15,.899),(-2.4,.903)], .04)
CROWN = tab([(2.5,.34),(2.4,.405),(2.3,.468),(2.2,.530),(2.1,.588),(2.0,.640),(1.9,.690),(1.8,.735),(1.7,.773),(1.6,.805),(1.5,.829),(1.4,.845),(1.3,.853),(1.15,.853),(1.,.846),(.8,.830),(.5,.806),(.2,.792),(-.1,.792),(-.35,.812),(-.6,.858),(-.85,.905),(-1.05,.930),(-1.25,.941),(-1.45,.938),(-1.65,.926),(-1.85,.909),(-2.05,.892),(-2.25,.868),(-2.4,.83)], .05)
CROWNX = tab([(2.4,.60),(2.1,.66),(1.8,.71),(1.4,.745),(1.,.75),(.5,.76),(0,.77),(-.5,.775),(-1.,.775),(-1.4,.765),(-1.8,.72),(-2.2,.64)], .08)
WIDTH = tab([(2.5,.83),(2.2,.885),(2.0,.922),(1.8,.948),(1.6,.965),(1.4,.974),(1.2,.970),(1.,.950),(.8,.932),(.5,.922),(.2,.920),(-.1,.922),(-.4,.934),(-.65,.952),(-.9,.972),(-1.15,.985),(-1.35,.985),(-1.55,.976),(-1.75,.955),(-1.95,.925),(-2.15,.89),(-2.4,.85)], .06)
NOSEP = tab([(0,0),(.15,.004),(.30,.022),(.42,.055),(.545,.112),(.65,.178),(.712,.228),(.796,.330),(.845,.430),(.90,.58),(.96,.86),(1.05,1.3)], .025, 0, 1.2, 1200)
TAILP = tab([(0,0),(.25,.006),(.46,.028),(.60,.066),(.70,.120),(.80,.225),(.85,.320),(.887,.42),(.93,.55),(.98,.84),(1.05,1.2)], .025, 0, 1.2, 1200)
NOSEZ = tab([(.05,2.30),(.14,2.32),(.20,2.315),(.28,2.305),(.34,2.325),(.385,2.375),(.42,2.402),(.455,2.412),(.49,2.408),(.55,2.39),(.7,2.36),(1.4,2.3)], .013, 0, 1.5, 1500)
TAILZ = tab([(.05,-2.02),(.14,-2.09),(.22,-2.17),(.30,-2.215),(.36,-2.238),(.44,-2.262),(.475,-2.262),(.515,-2.232),(.60,-2.212),(.70,-2.192),(.80,-2.188),(.84,-2.200),(.865,-2.232),(.885,-2.258),(.905,-2.265),(1.,-2.26),(1.5,-2.26)], .008, 0, 1.5, 1500)
FLOOR = tab([(2.5,.125),(1.7,.12),(.8,.135),(-.8,.135),(-1.7,.13),(-2.0,.15),(-2.4,.20)], .05)
CABY = tab([(.60,.90),(.75,.835),(.80,.808),(.9,.742),(1.0,.672),(1.08,.606),(1.14,.545),(1.19,.47),(1.3,.32)], .02, 0, 1.6, 1600)
CABZ = tab([(1.4,-.24),(1.1,-.125),(.9,-.066),(.7,-.028),(.5,-.008),(.2,0),(-.1,-.004),(-.4,-.035),(-.7,-.092),(-1.,-.155),(-1.3,-.215),(-1.7,-.29),(-2.3,-.38)], .08)
PINTUY = tab([(-2.4,.62),(-1.,.62),(-.4,.56),(0,.44),(.4,.34),(.8,.27),(1.1,.25),(2.4,.25)], .10)
KANTUNG = tab([(0,-.50),(.45,-.50),(.62,-.49),(.72,-.52),(.82,-.60),(.92,-.76),(1.1,-.95),(1.6,-.95)], .05, 0, 1.6, 800)
def melintang(z): return .66 * ss(-.1, .55, z)
def deck(x, z):
    cx = CROWNX(z); dp = ss(.6, 1.1, z); bl = ss(-.8, -1.2, z)
    # kap: punggung tengah, lalu lembah lipatan di sepanjang garis merah
    xl = np.interp(z, [1.0, 1.35, 1.65, 2.0, 2.4], [.68, .56, .40, .29, .22]); h = HOOD(z) - .055 * x ** 2 - dp * .055 * ss(-.05, .20, x - xl) * ss(2.35, 1.95, z)
    f = CROWN(z) - (x - cx) ** 2 / (2 * np.where(x > cx, .26, np.where(z > 0, .235, .30)))
    return smax(h, f, .045)
def side(z, y):
    w = WIDTH(z); wf, wr = bump(z, 1.325, .50), bump(z, -1.325, .58); door = ss(1.02, .55, z) * ss(-1.08, -.24, z)
    up = np.maximum(y - .64, 0); w = w - up ** 2 * (1.75 - .5 * wf - .7 * wr)
    # pahatan pintu: garis bahu depan mengalir turun ke ambang, cekung dalam di bawahnya
    yl = PINTUY(z); d = yl - y
    w = w - door * (.094 * ss(-.018, .125, d) * ss(.02, .20, y - .10) - .030 * bump(d, -.10, .09))
    w = w - door * .022 * bump(y, .74, .05) - np.maximum(.42 - y, 0) * .16 * (1 - door)
    # kantung udara di depan spatbor belakang: bidang pintu masuk ke dalam, pundak menonjol
    k = KANTUNG(y); w = w - .062 * ss(.12, -.03, z - k) * ss(-.36, -.08, z - k) * ss(.42, .60, y) * ss(.925, .74, y)
    for c, R, yc in ((1.325, FR, .343), (-1.325, RR, .349)): w = w + .013 * bump(np.hypot(z - c, y - yc), R + .014, .032)
    return w
def atap(x, z):
    r = ROOF(z + melintang(z) * x * x) - x * x * (.17 + .02 * ss(-.8, -1.6, z)); return r
PANELX = tab([(0,.86),(.2,.855),(.35,.835),(.48,.80),(.58,.745),(.66,.66),(1.4,.60)], .03, 0, 1.4, 700)
def cekung(x, y): return .034 * ss(.030, -.026, smax(x - PANELX(y), y - .655, .05)) * ss(.05, .14, y)      # panel tengah bumper belakang masuk ke dalam, sayap spatbor membingkainya
def field(x, y, z):
    ny = lambda f, a, b: f / np.sqrt(1 + a * a + b * b); d = 1e-3
    h = deck(x, z); top = ny(y - h, (deck(x + d, z) - h) / d, (deck(x, z + d) - h) / d)
    s = side(z, y); sd = ny(x - s, np.clip((side(z + d, y) - s) / d, -1.2, 1.2), np.clip((side(z, y + d) - s) / d, -1.2, 1.2)); body = smax(top, sd, .075)
    n0 = NOSEZ(y) - NOSEP(x); nose = ny(z - n0, (NOSEP(x + d) - NOSEP(x)) / d, np.clip((NOSEZ(y + d) - NOSEZ(y)) / d, -1.5, 1.5)); body = smax(body, nose, .045)
    r = atap(x, z); rt = ny(y - r, (atap(x + d, z) - r) / d, (atap(x, z + d) - r) / d)
    g = CABY(y) + CABZ(z); gs = ny(x - g, (CABZ(z + d) - CABZ(z)) / d, (CABY(y + d) - CABY(y)) / d); cab = smax(rt, gs, .055)
    body = smin(body, cab, .014 + .13 * ss(-.55, -1.25, z))
    t0 = TAILZ(y) + TAILP(x) + cekung(x, y); tail = ny(t0 - z, (TAILP(x + d) - TAILP(x)) / d, np.clip((TAILZ(y + d) - TAILZ(y)) / d, -1.5, 1.5)); body = smax(body, tail, .026)
    return smax(body, FLOOR(z) - y, .02)
def pakai(): bodi.pakai(field, (1.03, .08, 1.24, -2.32, 2.46))
def persegi(cx, cy, a, b, r=.4, n=3):
    c = min(a, b) * r; return [(cx + x, cy + y) for x, y in halus([(a, b), (-a, b), (-a, -b), (a, -b)], 1) * 1.0] if r is None else [(cx + sx * (a - c) + c * np.cos(t), cy + sy * (b - c) + c * np.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (t0 + np.linspace(0, 1, n + 2)) * np.pi / 2]
LAMPU = [(.905, .612), (.80, .586), (.66, .545), (.585, .496), (.530, .425), (.520, .378), (.545, .366), (.64, .386), (.80, .428), (.862, .462), (.893, .520)]
HEX = [(-.845, -.3), (-.845, .330), (-1.36, .462), (-1.475, .425), (-1.725, .235), (-1.765, .16), (-1.775, -.3)]
SARANG = (.02, .22, .02, .42)       # petak pola sarang lebah di stiker (u0,u1,v0,v1), 12 cm per petak
def sarang(m, sumbu, skala=.13):
    """Beri uv pola kawat sarang lebah pada sub-mesh (dipotong per segitiga supaya tidak keluar petak)."""
    v, f, n = m[:3]; o = {0: [2, 1], 1: [2, 0], 2: [0, 1]}[sumbu]; P = v[f]; b = np.floor(P[:, :, o].mean(1) / skala); V = P.reshape(-1, 3); N = n[f].reshape(-1, 3); q = np.repeat(b, 3, 0); u = np.clip(V[:, o] / skala - q, 0, 1); U = np.stack([SARANG[0] + u[:, 0] * (SARANG[1] - SARANG[0]), SARANG[2] + u[:, 1] * (SARANG[3] - SARANG[2])], 1); return V + N * .0015, np.arange(len(V)).reshape(-1, 3), N, U

def kisi_hex(add, daerah, sumbu, dari, ke, dalam, s=.030, t=.0032, arah=1):
    """Kawat sarang lebah sungguhan (batang tipis datar) di dalam bukaan. daerah: poligon 2D."""
    P = np.array(daerah); x0, y0 = P.min(0); x1, y1 = P.max(0); V, F, N = [], [], []; h = s * np.sqrt(3) / 2; segs = []
    for j in range(int((y1 - y0) / (1.5 * s / np.sqrt(3))) + 2):
        for i in range(int((x1 - x0) / s) + 2):
            c = np.array([x0 + i * s + (j % 2) * s / 2, y0 + j * 1.5 * s / np.sqrt(3)]); r = s / np.sqrt(3); p = [c + r * np.array([np.sin(k * np.pi / 3), np.cos(k * np.pi / 3)]) for k in range(4)]; segs += [(p[0], p[1]), (p[1], p[2]), (p[2], p[3])]
    A = np.array([a for a, _ in segs]); B = np.array([b for _, b in segs]); ok = (sdf(A, daerah) < .004) & (sdf(B, daerah) < .004); A, B = A[ok], B[ok]
    pa, na = ke_permukaan(A, sumbu, dari, ke); ka = ke_permukaan.kena.copy(); pb, nb = ke_permukaan(B, sumbu, dari, ke); k = ka & ke_permukaan.kena; pa, pb = pa[k], pb[k]; D = np.zeros(3); D[sumbu] = arah; pa = pa - D * dalam; pb = pb - D * dalam; T = pb - pa; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(D, T) * t / 2; m = len(pa); v = np.vstack([pa + S, pb + S, pb - S, pa - S]); q = np.arange(m); f = np.vstack([np.stack([q, q + m, q + 2 * m], 1), np.stack([q, q + 2 * m, q + 3 * m], 1)])
    if np.dot(np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]), D) < 0: f = f[:, ::-1]
    add('kawat', dua((v, f, np.tile(D, (4 * m, 1)))))

def rakit_mobil(h=.013):
    pakai(); B = defaultdict(list); add = lambda k, *m: B[k].extend(m)
    v, f, n = bodi.mesh(h); keep = v[f].mean(1)[:, 0] > -h * .6; f = f[keep]; K = Kulit(v, f, n)
    K.potong('buang', lambda p: p[:, 0] - 5e-4, lambda c, m: c[:, 0] < h * 2); on = np.abs(K.v[:, 0]) < 1.5e-3; K.v[on, 0] = 0
    K.potong('buang', lambda p: lingkar(p[:, SISI], FC, FR), lambda c, m: c[:, 0] > .54); K.potong('buang', lambda p: lingkar(p[:, SISI], RC, RR), lambda c, m: c[:, 0] > .52)
    kiri = lambda c, m: (c[:, 0] > .40) & (m[:, 0] > .22); atas = lambda c, m: m[:, 1] > .05; muka = lambda c, m: (c[:, 2] > 1.5) & (m[:, 2] > -.1); buntut = lambda c, m: (c[:, 2] < -1.55) & (m[:, 2] < .25)
    dr = lambda p: (deck(np.abs(p[:, 0]), p[:, 2]) - atap(np.abs(p[:, 0]), p[:, 2])) * .75
    # ---- kaca depan, atap, kaca mesin ----
    ws = [(.385, -.3), (.385, .20), (.365, .36), (.325, .485), (.45, .555), (.65, .630), (.85, .700), (.95, .735), (1.7, .735), (1.7, -.3)]
    K.potong('bingkai', lambda p: np.maximum(sdf(p[:, ATAS], ws), dr(p) - .012), atas); K.potong('kaca', lambda p: np.maximum(sdf(p[:, ATAS], ws) + .026, dr(p) + .030), atas, ('bingkai',))
    K.potong('bingkai', lambda p: sdf(p[:, ATAS], HEX), atas); K.potong('kaca', lambda p: sdf(p[:, ATAS], HEX) + .030, atas, ('bingkai',))
    pojok = [(-1.375, .480), (-1.45, .535), (-1.545, .545), (-1.655, .470), (-1.755, .305), (-1.79, .205), (-1.735, .258), (-1.485, .445)]; K.potong('jala', lambda p: sdf(p[:, ATAS], halus(pojok, 1)), atas)
    rp = [(.375, -.6), (.375, .20), (.355, .36), (.31, .495), (.20, .56), (-.20, .60), (-.42, .56), (-.70, .470), (-.835, .345), (-.835, -.6)]; K.potong('piano', lambda p: sdf(p[:, ATAS], rp), atas)
    dlo = halus([(.835, .792), (.72, .868), (.60, .938), (.45, 1.015), (.30, 1.072), (.12, 1.098), (-.10, 1.098), (-.30, 1.080), (-.45, 1.050), (-.70, .985), (-.62, .935), (-.45, .868), (-.30, .818), (-.12, .800), (.35, .790)], 2)
    K.potong('piano', lambda p: np.maximum(sdf(p[:, SISI], dlo) - .030, p[:, 0] - CABY(p[:, 1]) - CABZ(p[:, 2]) - .010), lambda c, m: (c[:, 0] > .40) & (c[:, 1] > .74)); K.potong('bingkai', lambda p: sdf(p[:, SISI], dlo), kiri, ('cat', 'piano')); g = lambda p: sdf(p[:, SISI], dlo) + .016
    K.potong('kaca', lambda p: np.maximum(g(p), -(p[:, 2] + .345 + (p[:, 1] - .9) * .28)), kiri, ('bingkai',)); K.potong('kaca', lambda p: np.maximum(g(p) + .006, p[:, 2] + .40 + (p[:, 1] - .9) * .28), kiri, ('bingkai',))
    # ---- lampu depan C ----
    HL = halus(LAMPU, 1); K.potong('lampu', lambda p: sdf(p[:, DEPAN], HL), muka)
    # ---- bumper: dua bukaan luar + tengah, sirip cat di antaranya ----
    gl = halus([(.835, .352), (.79, .346), (.55, .318), (.315, .296), (.292, .282), (.278, .162), (.292, .150), (.780, .150), (.800, .160)], 1); gt = halus([(-.6, .272), (.205, .272), (.222, .262), (.196, .158), (.180, .150), (-.6, .150)], 1)
    K.potong('grill', lambda p: sdf(p[:, DEPAN], gl), muka); K.potong('grill', lambda p: sdf(p[:, DEPAN], gt), muka); K.potong('hitam', lambda p: p[:, 1] - .142, lambda c, m: c[:, 2] > 1.4)
    # ---- samping: mulut udara, rok ----
    it = halus([(-.985, .880), (-.94, .908), (-.80, .902), (-.68, .858), (-.590, .780), (-.532, .690), (-.532, .640), (-.575, .640), (-.66, .725), (-.78, .795), (-.92, .845)], 1); K.potong('intake', lambda p: sdf(np.stack([p[:, 2], p[:, 1] - .45 * np.minimum(p[:, 0] - .915, 0) * (p[:, 1] > .5)], 1), it), lambda c, m: c[:, 0] > .55)
    K.potong('hitam', lambda p: sdf(p[:, SISI], [(.93, .205), (.40, .212), (-.25, .222), (-.55, .205), (-.84, .150), (-.97, .125), (-.97, .02), (.93, .02)]), lambda c, m: (c[:, 0] > .5) & (m[:, 0] > -.2))
    # ---- belakang ----
    K.potong('ceruk', lambda p: sdf(p[:, DEPAN], halus([(-.6, .826), (.62, .826), (.83, .806), (.86, .775), (.835, .712), (.78, .698), (.52, .700), (.40, .716), (-.6, .716)], 2)), buntut)
    for x in (.735, .582): K.potong('cincinlampu', lambda p, x=x: sdf(p[:, DEPAN], persegi(x, .762, .062, .038, .6)), buntut, ('cat', 'ceruk')); K.potong('kacalampu', lambda p, x=x: sdf(p[:, DEPAN], persegi(x, .762, .050, .026, .6)), buntut, ('cincinlampu',))
    K.potong('lubang', lambda p: lingkar(p[:, DEPAN], (.300, .575), .080), buntut); K.potong('jala', lambda p: sdf(p[:, DEPAN], [(-.4, .583), (.235, .583), (.225, .525), (.20, .508), (-.4, .508)]), buntut)
    K.potong('jala', lambda p: sdf(p[:, DEPAN], halus([(.40, .505), (.55, .520), (.73, .510), (.790, .470), (.800, .418), (.50, .418), (.42, .450)], 1)), buntut)
    K.potong('plat', lambda p: sdf(p[:, DEPAN], halus([(-.6, .478), (.225, .478), (.250, .462), (.243, .352), (-.6, .352)], 1)), buntut)
    K.potong('rangka', lambda p: sdf(p[:, DEPAN], [(.865, .20), (.830, .405), (.805, .425), (.505, .425), (.465, .405), (.360, .262), (-.6, .262), (-.6, .02), (.99, .02), (.99, .20)]), buntut)
    K.potong('jala', lambda p: sdf(p[:, DEPAN], halus([(.795, .315), (.490, .315), (.440, .268), (.780, .262)], 1)), buntut, ('rangka',)); K.potong('pantul', lambda p: sdf(p[:, DEPAN], persegi(.640, .366, .128, .013, .6)), buntut, ('rangka',))
    K.f, K.l = K.f[K.l != 'buang'], K.l[K.l != 'buang']
    # ---- keluarkan panel ----
    P = lambda *a, **k: dua(K.ambil(*a, **k)); add('cat', P('cat'), P('plat', geser=-.014, dinding=True, arah=(0, 0, -1))); add('piano', P('piano'), P('bingkai', geser=-.001)); add('kaca', P('kaca', geser=-.002)); add('hitam', P('hitam', geser=-.002, dinding=True))
    add('gelap', P('intake', geser=-.095, dinding=True, arah=(.8, 0, .6)), P('grill', geser=-.085, dinding=True, arah=(0, 0, 1)), P('lubang', geser=-.06, dinding=True, arah=(0, 0, -1)), P('jala', geser=-.028, dinding=True)); add('karbon', P('rangka', geser=.026, dinding=True)); add('gelap', P('ceruk', geser=-.012, dinding=True)); add('merah', P('cincinlampu', geser=.004, dinding=True)); add('gelap', P('kacalampu', geser=-.012, dinding=True)); add('merah2', P('pantul', geser=.028, dinding=True))
    kisi_hex(add, gl, 2, 2.46, 1.5, .030, .042, .0038, 1); kisi_hex(add, gt, 2, 2.46, 1.5, .030, .042, .0038, 1); kisi_hex(add, [(-.012, .578), (.222, .578), (.215, .512), (-.012, .512)], 2, -2.4, -1.5, .010, .029, .0032, -1); kisi_hex(add, halus([(.42, .50), (.55, .515), (.73, .505), (.785, .468), (.795, .422), (.51, .422), (.44, .452)], 1), 2, -2.4, -1.5, .010, .029, .0032, -1); kisi_hex(add, halus(pojok, 1), 1, 1.3, .5, .008, .029, .0032, 1); kisi_hex(add, it, 0, 1.05, .5, .045, .038, .0038, 1)
    # ---- isi lampu depan: rumah, garis DRL berbentuk C, tiga proyektor ----
    lv, lf, ln = K.ambil('lampu'); add('mika', dua((lv + ln * .001, lf, ln))); add('gelap', P('lampu', geser=-.040, dinding=True))
    q, qn = ke_permukaan(lengkung([(.888, .585), (.880, .530), (.862, .486), (.825, .462), (.72, .432), (.60, .403), (.537, .388)], 22), 2, 2.46, 1.2); add('drl', dua(sapu(q - qn * .012, kotak(.0105, .006, .5), up=qn, skala=np.r_[.6, np.ones(20), .5]))); q, qn = ke_permukaan(lengkung([(.845, .500), (.80, .474), (.70, .447), (.61, .424)], 14), 2, 2.46, 1.2); add('drl', dua(sapu(q - qn * .016, kotak(.004, .004, .5), up=qn)))
    for (x, y), w in (((.800, .548), .040), ((.706, .525), .036), ((.622, .488), .032)):
        c, cn = ke_permukaan([(x, y)], 2, 2.46, 1.2); c = c[0] - cn[0] * .020; ry = np.arctan2(cn[0][0], cn[0][2]); add('abu', dua(pindah(balok((w * 1.9, .044, .020), b=.007), c, -.35, ry))); add('krom', dua(pindah(balok((w * 1.35, .026, .006), (0, 0, .011), b=.006), c, -.35, ry))); add('kacamata', dua(pindah(bola(1, (0, 0, .013), (w * .56, .0095, .004), 3, 12), c, -.35, ry)))
    # ---- mesin V8 di bawah kaca segi enam ----
    add('gelap', balok((1.0, .02, 1.05), (0, .74, -1.32), b=0), balok((.86, .28, .02), (0, .87, -.86), b=0), *[pelat([(-.86, .74), (-.86, .96), (-1.35, .895), (-1.75, .835), (-1.80, .74)], .02, 0, s * .47, 0) for s in (1, -1)]); add('hitam', pindah(balok((.30, .070, .56), b=.025, s=3, taper=(.72, .92)), (0, .855, -1.24), -.06), balok((.62, .05, .70), (0, .775, -1.28), b=.02))
    for s in (1, -1):
        add('tutupmesin', pindah(balok((.125, .050, .44), b=.014, s=3, taper=(.8, .96)), (s * .245, .842, -1.25), -.05, 0, -s * .34)); add('krom', *[pindah(putar([(0, .013), (.012, .012), (.014, .0001)], 12, 1), (s * (.245 + d), .870 - d * s * .3 * s, z)) for z in (-1.42, -1.25, -1.08) for d in (-.035, .035)]); add('gelap', *[pindah(balok((.10, .004, .008), b=0), (s * .245, .869, -1.25 + k * .05), 0, 0, -s * .34) for k in range(-3, 4)])
        add('abu', sapu(lengkung([(s * .30, .82, -1.48), (s * .33, .865, -1.55), (s * .24, .875, -1.60), (s * .13, .85, -1.56)], 12), bulat(.030, 10))); add('abu', putarx((s * .345, .80, -1.55), .062)); add('hitam', sapu(lengkung([(s * .13, .86, -1.52), (s * .10, .88, -1.42), (s * .10, .875, -1.30)], 9), bulat(.024, 10)))
    m = tempel_datar((-.135, .135, -1.36, -1.28), .8915, (.0, .5, .50, .625)); add('stiker', m)
    # ---- garis merah ----
    A = lambda p, **k: dua(pita(p, 1, 1.4, .3, **k)); S = lambda p, **k: dua(pita(p, 0, 1.05, .45, **k)); D = lambda p, **k: pita(p, 2, 2.5, 1.2, **k); Z = lambda p, **k: pita(p, 2, -2.5, -1.3, **k)
    add('garis', A(lengkung([(1.10, .705), (1.26, .625), (1.42, .520), (1.60, .418), (1.85, .325), (2.08, .262), (2.27, .222)], 30), lebar=.0075, naik=.0024)); bibir_, _ = ke_permukaan(np.stack([np.linspace(0, .795, 40), .884 - .050 * np.linspace(0, 1, 40) ** 3], 1), 2, -2.5, -1.3); add('garis', dua(sapu(bibir_ + [0, .004, -.001], kotak(.0045, .003, .4), up=(0, 1, 0))))
    # ---- garis panel ----
    kap = halus([(2.225, 0), (2.205, .20), (2.13, .40), (1.99, .555), (1.86, .635), (1.66, .690), (1.42, .695), (1.22, .690), (1.13, .712)], 2, False); add('celah', A(kap)); add('celah', A(halus([(-1.86, 0), (-1.85, .20), (-1.74, .47), (-1.55, .64), (-1.25, .665), (-.98, .60)], 2, False)))
    pintu = halus([(.838, .782), (.858, .70), (.852, .50), (.838, .30), (.832, .218)], 2, False); add('celah', S(pintu), S(halus([(-.462, .872), (-.505, .80), (-.540, .690), (-.545, .60), (-.515, .47), (-.44, .33), (-.360, .228)], 2, False)), S([(-.56, .395), (-.75, .392), (-.93, .388)]), S(halus([(1.72, .600), (1.82, .600), (1.93, .585)], 1, False)), S(halus([(-1.70, .640), (-1.80, .715), (-1.93, .785), (-2.05, .805)], 2, False)))
    pu = [(-.42, .632), (-.27, .632), (-.27, .596), (-.42, .596)]; hp = [(-.345 + x, .612 + y) for x, y in persegi(0, 0, .076, .018, .8)]; add('celah', S(hp, tutup=True, lebar=.0045)); add('gelap', dua(pita([(-.41, .618), (-.29, .618)], 0, 1.05, .5, lebar=.013)))
    q, qn = ke_permukaan(lengkung([(-1.62, .705), (-1.78, .745), (-1.93, .752)], 10), 0, 1.05, .45); add('gelap', dua(sapu(q, kotak(.012, .002, .5), up=qn, skala=np.sin(np.linspace(.2, 2.9, 10)) ** .5)))
    t = np.linspace(0, 2 * np.pi, 28)
    for x, y in ((.40, .372),): add('celah', dua(D(np.stack([x + .013 * np.cos(t), y + .013 * np.sin(t)], 1), lebar=.003, jarak=.007)))
    add('celah', dua(Z(np.stack([.36 + .013 * np.cos(t), .415 + .013 * np.sin(t)], 1), lebar=.003, jarak=.007)))
    # ---- bibir depan melayang ----
    xa = np.linspace(0, .79, 24); mk, _ = ke_permukaan(np.stack([xa, np.full(24, .150)], 1), 2, 2.5, 1.2); kn = np.stack([xa, .122 + .012 * ss(.45, .86, xa), mk[:, 2] + .020 + .020 * ss(.2, .8, xa)], 1); kn = np.vstack([kn, [(.835, .136, 1.965), (.868, .142, 1.86), (.884, .148, 1.76), (.888, .150, 1.70)]]); path = lengkung(np.vstack([(kn * [-1, 1, 1])[:0:-1], kn]), 70); prof = [(-.052, .004), (-.030, .012), (.13, .022), (.13, -.006), (-.040, -.008)]; add('karbon', sapu(path, prof, tajam=.8)); T_ = np.gradient(path, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); S_ = np.cross([0, 1, 0], T_); add('garis', sapu(path + S_ * -.050 + [0, .0055, 0], kotak(.0035, .0035, .4)))
    # sirip pahat menonjol di antara bukaan, melebar ke bibir; taring luar dari bawah lampu ke ujung bibir
    q, _ = ke_permukaan(np.array([(.262, .330), (.256, .285), (.248, .235), (.240, .190), (.232, .150)]), 2, 2.5, 1.2); q[:, 2] = np.maximum.accumulate(q[:, 2]) + [-.012, .004, .018, .032, .046]; add('cat', dua(sapu(lengkung(q, 12), [(-.030, -.060), (-.006, .012), (.006, .012), (.030, -.060)], up=(0, .3, 1), skala=[(a, 1) for a in np.linspace(.45, 1.15, 12)], tajam=.6)))
    q, _ = ke_permukaan(np.array([(.858, .372), (.846, .310), (.832, .245), (.822, .190), (.824, .152)]), 2, 2.5, 1.2); q = q + np.array([(0, 0, -.010), (0, 0, .006), (0, 0, .020), (0, 0, .036), (0, 0, .050)]); add('cat', dua(sapu(lengkung(q, 12), [(-.040, -.070), (-.010, .010), (.004, .012), (.040, -.070)], up=(.45, .2, 1), skala=[(a, 1) for a in np.linspace(.40, 1.1, 12)], tajam=.6)))
    # sirip pengarah di sudut bumper
    # ---- rok samping ----
    add('karbon', dua(sapu(lengkung([(.955, .122, .90), (.958, .120, .5), (.955, .120, 0), (.955, .120, -.45), (.968, .124, -.86)], 18), [(-.012, .000), (-.008, .008), (.10, .030), (.10, -.018), (-.008, -.012)], skala=[(1, a) for a in np.r_[.5, .8, np.ones(14), .8, .5]], tajam=.8))); add('karbon', dua(pelat([(-.66, .13), (-.70, .175), (-.94, .165), (-.955, .125)], .014, 0, .945, .003, 1)))
    # ---- diffuser + knalpot + sirip hiu ----
    dfx = np.linspace(-.80, .80, 25); dif = np.stack([dfx, .150 + 0 * dfx, np.full(25, -2.02)], 1); add('karbon', sapu(np.stack([dfx, np.full(25, .245), -2.215 + .06 * np.abs(dfx / .8) ** 3], 1), kotak(.014, .010, .5), up=(0, 1, 0)), balok((1.52, .012, .36), (0, .196, -2.04), (.22, 0, 0), b=.003), *[dua(pelat([(-1.80, .13), (-1.80, .20), (-2.08, .27), (-2.165, .262), (-2.175, .235), (-2.02, .125)], .014, 0, s_ * .800, .003, 1)) for s_ in (1, -1)])
    sir = lambda x, y1=.236, zb=-2.244: pelat([(-1.98, y1 - .03), (zb + .05, y1), (zb + .010, y1 - .012), (zb, y1 - .05), (zb + .010, .118), (zb + .040, .098), (-1.99, .115)], .010, 0, x, .003, 1); add('karbon', *[dua(sir(x)) for x in (.118, .335)], *[dua(sir(x, .236, -2.222 + (x - .5) * .16)) for x in (.525, .705)])
    pp = putar([(.10, .0001), (.10, .046), (-.02, .049)], 32, 2); ck = putar([(.03, .0615), (-.026, .0600), (-.034, .0560), (-.031, .0510), (.02, .0490)], 40, 2); add('gelap', *[pindah(pp, (s * .300, .575, -2.200)) for s in (1, -1)]); add('krom', *[pindah(ck, (s * .300, .575, -2.200)) for s in (1, -1)]); add('gelap', *[pindah(putar([(.02, .080), (-.004, .080), (-.010, .073), (.05, .070)], 36, 2), (s * .300, .575, -2.204)) for s in (1, -1)])
    add('piano', pindah(pelat([(.055, 0), (.020, .022), (-.045, .058), (-.062, .056), (-.062, 0)], .020, 0, 0, .006, 2), (0, 1.128, -.56), -.10))
    # ---- spion: rumah lancip mengilap, tangkai ----
    m = bola(1, (0, 0, 0), (.122, .062, .092), 2.4, 26); vv = m[0].copy(); a = vv[:, 0] / .122; vv[:, 1] *= 1 - .20 * a; vv[:, 1] += .012 * a; vv[:, 2] -= .030 * a ** 2; m = (vv, m[1], m[2]); at = lambda q, c=(.955, .872, .560): (q[0] + np.array(c), q[1], q[2]); add('piano', dua(at(m)))
    from mobil.gt3rs_luar import kaca_spion
    kc = kaca_spion(.098, .046, -.0945); kv = at((kc[0] + [0, .003, 0], *kc[1:3])); add('spionluar', (*kv, kc[3]), (*cermin(kv), kc[3] * [-1, 1] + [1, 0])); add('gelap', dua(sapu(at((np.stack([.1005 * np.cos(t), .0485 * np.sin(t) + .005, np.full(28, -.090)], 1), 0, 0))[0], kotak(.004, .006, .5), up=(0, 0, 1), loop=False))) if False else None
    add('piano', dua(sapu(lengkung([(.915, .832, .585), (.880, .785, .615), (.845, .752, .640), (.80, .745, .655)], 10), kotak(.036, .013, .6), up=(0, .4, 1), skala=np.linspace(.75, 1.15, 10))))
    # ---- wiper, lambang ----
    for s, a0 in ((1, .30), (-1, .22)): q, qn = ke_permukaan(np.array([(1.205, .06 if s < 0 else .02), (1.165, .28), (1.05, .50), (.96, .62)]), 1, 1.4, .4); q[:, 0] *= s; q[:, 0] += -.10 if s > 0 else -.02; add('gelap', sapu(lengkung(q + [0, .012, 0], 16), kotak(.008, .006, .4)))
    add('stiker', tempel((-.024, .024, .412, .470), 2, 2.5, 1.2, (.50, .61, .0, .25), 5, 6, naik=.0025), tempel((1.105, 1.175, .672, .757), 0, 1.05, .5, (.62, .74, .0, .25), 6, 7, naik=.0022, balik=True)); m = tempel((1.105, 1.175, .672, .757), 0, 1.05, .5, (.62, .74, .0, .25), 6, 7, naik=.0022); add('stiker', cermin(m[:3]) + (m[3],)); add('stiker', tempel((-.036, .036, .690, .782), 2, -2.5, -1.3, (.75, .86, .0, .25), 6, 6, naik=.003, balik=True))
    # ---- ruang roda ----
    for c_, R_, x0 in ((FC, FR, .52), (RC, RR, .50)): w = putar([(x0, .0001), (x0, R_ + .010), (.90, R_ + .010)], 44); w = pindah(w, (0, c_[1], c_[0])); vv = w[0].copy(); lu = vv[:, 0] > .89; vv[lu, 0] = side(vv[lu, 2], np.clip(vv[lu, 1], .14, 1)) - .005; w = (vv, w[1], w[2]); tri = w[0][w[1]].mean(1); ok = tri[:, 1] > .135; add('gelap', dua((w[0], w[1][ok][:, ::-1], -w[2])))
    return B, K
def putarx(c, r): return pindah(putar([(-.02, .0001), (-.02, r), (.02, r), (.028, r * .6), (.028, .0001)], 24, 2), c)
def tempel_datar(r, y, uv):
    v = np.array([(r[0], y, r[2]), (r[1], y, r[2]), (r[1], y, r[3]), (r[0], y, r[3])]); return v, np.array([(0, 2, 1), (0, 3, 2)]), np.tile([0, 1., 0], (4, 1)), np.array([(uv[1], uv[2]), (uv[0], uv[2]), (uv[0], uv[3]), (uv[1], uv[3])])[:, :]

def roda(depan):
    """Velg bintang lima palang ganda, hitam."""
    B = defaultdict(list); R, w, rim = (.343, .262, .258) if depan else (.349, .322, .260); o = w / 2
    pr = [(-o + .012, rim - .004), (-o, rim + .012), (-o - .004, (R + rim) / 2 + .008), (-o + .010, R - .018), (-o + .030, R - .003)]
    for x in np.linspace(-o + .062, o - .062, 4): pr += [(x - .006, R), (x - .005, R - .008), (x + .005, R - .008), (x + .006, R)]
    pr += [(o - .030, R - .003), (o - .010, R - .018), (o + .004, (R + rim) / 2 + .008), (o, rim + .012), (o - .012, rim - .004)]; B['ban'].append(putar(pr, 60, tajam=.8))
    B['velg'].append(putar([(o - .012, rim - .002), (o - .001, rim + .004), (o + .002, rim - .003), (o - .006, rim - .012), (o - .035, rim - .020), (-o + .02, rim - .028)], 60, tajam=.8)); re = rim - .010
    for k in range(5):
        a0 = k * 2 * np.pi / 5
        for s in (-1, 1):   # dua bilah rapat di pusat, sedikit membuka ke lingkar, punggung tajam
            r = np.array([.036, .075, .12, .17, .22, re]); a = a0 + s * np.array([.20, .165, .125, .108, .104, .112]); x = o - np.array([.058, .050, .040, .031, .021, .010]); B['velg'].append(sapu(lengkung(np.stack([x, r * np.cos(a), r * np.sin(a)], 1), 10), [(.0105, .004), (.003, .011), (-.003, .011), (-.0105, .004), (-.0095, -.018), (.0095, -.018)], up=(1, 0, 0), skala=[(q, 1) for q in np.interp(np.linspace(0, 1, 10), [0, .4, .75, 1], [1.1, 1.0, .95, 1.35])], tajam=.75))
        a = a0 + .628; B['krom'].append(pindah(putar([(0, .0070), (.010, .0066), (.012, .004), (.004, .0035), (.004, .0001)], 10), (o - .060, .058 * np.cos(a), .058 * np.sin(a)))); B['gelap'].append(pindah(putar([(0, .0055), (.008, .005), (.009, .0001)], 8), (o - .052, .058 * np.cos(a0), .058 * np.sin(a0))))
    B['velg'].append(putar([(o - .085, .078), (o - .064, .074), (o - .055, .060), (o - .053, .036)], 36)); B['gelap'].append(putar([(o - .054, .038), (o - .034, .036), (o - .031, .032), (o - .031, .0001)], 28))
    t = np.arange(24) / 24 * 2 * np.pi; r = .0315; v = np.vstack([[0, 0], np.stack([r * np.cos(t), r * np.sin(t)], 1)]); q = np.arange(24); uv = np.stack([.93 + v[:, 1] * -.055 / r, .125 + v[:, 0] * .11 / r], 1); B['stiker'].append((np.column_stack([np.full(25, o - .0300), v[:, 0], v[:, 1]]), np.stack([0 * q, q + 1, (q + 1) % 24 + 1], 1), np.tile([1., 0, 0], (25, 1)), uv))
    d = o - .125 if depan else o - .155; rd = .199 if depan else .190; B['cakram'].append(putar([(d + .017, .088), (d + .017, rd), (d - .017, rd), (d - .017, .088)], 52)); B['gelap'].append(putar([(d + .021, .088), (d + .040, .082), (d + .048, .055)], 26))
    for k in range(30):     # lubang cakram karbon-keramik
        a = k * 2 * np.pi / 30
        for j, rr in enumerate((.112, .138, .165)): B['gelap'].append((lambda m: m)(pindah(putar([(0, .0042), (.0006, .0001)], 6), (d + .0172, rr * np.cos(a + j * .07), rr * np.sin(a + j * .07)))))
    B['gelap'].append(putar([(-o + .03, .0001), (-o + .03, rim - .03)], 30)); return B
def kaliper(depan):
    o = .131 if depan else .161; d = o - .125 if depan else o - .155; r = .168 if depan else .160; a = np.linspace(-.66, .66, 12); return sapu(np.stack([np.full(12, d + .012), r * np.sin(a), -r * np.cos(a)], 1), kotak(.042, .044, .4), up=(1, 0, 0), skala=np.r_[.85, np.ones(10), .85], tajam=.6)
