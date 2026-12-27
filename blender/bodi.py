"""Mesin permukaan (medan implisit) + medan bawaan 911 GT3 RS dari ukuran foto. Sumbu: x samping (setengah mobil, x>=0), y atas, z depan; z=0 tengah wheelbase; meter."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, gaussian_filter

def tab(pts, sig=.03, lo=-3., hi=3., n=6001):
    p = np.array(sorted(pts), float); g = np.linspace(lo, hi, n)
    v = PchipInterpolator(p[:, 0], p[:, 1])(np.clip(g, p[0, 0], p[-1, 0]))
    v = gaussian_filter1d(v, sig / (g[1] - g[0]), mode='nearest')
    return lambda q: np.interp(q, g, v)

# garis tengah kabin: kaca depan - atap - kaca belakang - buritan
ROOF = tab([(1.9,.0),(1.4,.45),(1.10,.74),(.92,.868),(.76,.950),(.6,1.030),(.5,1.079),(.4,1.128),(.3,1.178),(.2,1.226),(.1,1.267),(0,1.296),(-.1,1.313),(-.2,1.321),(-.3,1.322),(-.4,1.317),(-.5,1.307),(-.6,1.292),(-.7,1.271),(-.85,1.228),(-1.,1.180),(-1.2,1.112),(-1.4,1.043),(-1.6,.985),(-1.8,.938),(-1.95,.925),(-2.04,.940),(-2.11,.955),(-2.3,.965)], .035)
HOOD = tab([(2.40,.42),(2.27,.505),(2.2,.553),(2.12,.602),(2.,.664),(1.9,.710),(1.8,.752),(1.7,.790),(1.6,.823),(1.5,.850),(1.3,.886),(1.1,.910),(.9,.925),(.7,.93),(0,.90),(-1,.9),(-2.4,.86)], .04)
CROWN = tab([(2.4,.40),(2.25,.485),(2.15,.555),(2.05,.605),(1.95,.655),(1.85,.712),(1.75,.768),(1.65,.812),(1.55,.843),(1.45,.862),(1.3,.878),(1.1,.886),(.8,.888),(.5,.890),(0,.898),(-.5,.908),(-.8,.922),(-1.05,.932),(-1.3,.928),(-1.5,.914),(-1.7,.892),(-1.9,.862),(-2.05,.838),(-2.2,.80),(-2.4,.70)], .05)
CROWNX = tab([(2.3,.60),(2.,.64),(1.7,.675),(1.4,.70),(1.,.71),(.5,.72),(0,.72),(-.5,.72),(-.9,.74),(-1.3,.745),(-1.7,.68),(-2.1,.58)], .08)
WIDTH = tab([(2.4,.86),(2.0,.885),(1.8,.905),(1.6,.925),(1.4,.940),(1.23,.945),(1.05,.932),(.85,.898),(.65,.872),(.4,.862),(0,.858),(-.4,.858),(-.6,.866),(-.8,.894),(-.95,.922),(-1.1,.942),(-1.25,.950),(-1.45,.945),(-1.65,.925),(-1.85,.895),(-2.1,.86),(-2.4,.83)], .05)
# denah hidung & buritan: jarak mundur dari ujung sebagai fungsi x
NOSEP = tab([(0,0),(.15,.006),(.3,.030),(.45,.085),(.55,.140),(.65,.225),(.75,.345),(.83,.49),(.90,.72),(.96,1.0)], .03, 0, 1.2, 1200)
TAILP = tab([(0,0),(.2,.006),(.4,.028),(.55,.070),(.65,.125),(.75,.215),(.83,.34),(.90,.52),(.96,.80)], .03, 0, 1.2, 1200)
NOSEZ = tab([(.05,2.17),(.14,2.20),(.22,2.215),(.32,2.225),(.40,2.238),(.45,2.255),(.50,2.262),(.56,2.255),(.65,2.24),(1.4,2.2)], .012, 0, 1.5, 1500)
TAILZ = tab([(.05,-2.02),(.14,-2.10),(.22,-2.17),(.30,-2.22),(.37,-2.255),(.42,-2.262),(.52,-2.262),(.60,-2.268),(.665,-2.262),(.705,-2.215),(.735,-2.165),(.78,-2.150),(.825,-2.135),(.86,-2.108),(.90,-2.105),(.945,-2.125),(1.0,-2.13),(1.5,-2.13)], .009, 0, 1.5, 1500)
FLOOR = tab([(2.4,.135),(1.7,.13),(.8,.165),(-.8,.165),(-1.7,.14),(-2.0,.16),(-2.4,.20)], .05)
# kabin: setengah lebar menurut tinggi, dan penyempitan menurut z
CABY = tab([(.80,.772),(.90,.760),(1.0,.728),(1.08,.695),(1.15,.658),(1.22,.608),(1.28,.55),(1.4,.40)], .02, 0, 1.6, 1600)
CABZ = tab([(1.1,-.10),(.8,-.055),(.6,-.022),(.4,-.004),(.1,0),(-.3,-.004),(-.6,-.022),(-.9,-.058),(-1.2,-.105),(-1.5,-.150),(-1.8,-.19),(-2.3,-.23)], .08)

def smax(a, b, k):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k): return -smax(-a, -b, k)
def bump(v, c, w): return np.exp(-((v - c) / w) ** 2)
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def side(z, y):
    """setengah lebar sisi bodi: bahu, pintu cekung, ambang melebar"""
    w = WIDTH(z); door = ss(1.0, .55, z) * ss(-1.0, -.45, z)
    wf, wr = bump(z, 1.2285, .52), bump(z, -1.2285, .55)
    up = np.maximum(y - .66, 0); w = w - up ** 2 * (1.55 - .35 * wf - .5 * wr) * 1.0
    w = w - door * (.030 * bump(y, .43, .13) - .012 * bump(y, .75, .05) - .020 * ss(.30, .20, y))
    w = w - np.maximum(.45 - y, 0) * .10 * (1 - door)
    for c, R in ((1.2285, .372), (-1.2285, .397)):       # bibir spatbor
        r = np.hypot(z - c, y - (.35 if c > 0 else .367)); w = w + .010 * bump(r, R + .012, .030)
    return w

def field_gt3rs(x, y, z):
    ny = lambda f, a, b: f / np.sqrt(1 + a * a + b * b)
    d = 1e-3
    cx = CROWNX(z)
    def deck(x, z):
        cx = CROWNX(z); h = HOOD(z) - .10 * x ** 2 - .16 * np.maximum(x - .42, 0) ** 2 * 4
        f = CROWN(z) - (x - cx) ** 2 / (2 * np.where(x > cx, .30, .20))
        return smax(h, f, .035)
    h = deck(x, z); top = ny(y - h, (deck(x + d, z) - h) / d, (deck(x, z + d) - h) / d)
    s = side(z, y); sd = ny(x - s, (side(z + d, y) - s) / d, (side(z, y + d) - s) / d)
    body = smax(top, sd, .085)
    n0 = NOSEZ(y) - NOSEP(x); nose = ny(z - n0, (NOSEP(x + d) - NOSEP(x)) / d, (NOSEZ(y + d) - NOSEZ(y)) / d)
    t0 = TAILZ(y) + TAILP(x); tail = ny(t0 - z, (TAILP(x + d) - TAILP(x)) / d, np.clip((TAILZ(y + d) - TAILZ(y)) / d, -1.5, 1.5))
    body = smax(body, nose, .065)
    def roof(x, z):
        c = np.where(z > 0, .52 * ss(0, .45, z), 0); return ROOF(z + c * x * x) - x * x * (.13 + .05 * ss(-1.0, -1.7, z))
    r = roof(x, z); rt = ny(y - r, (roof(x + d, z) - r) / d, (roof(x, z + d) - r) / d)
    g = CABY(y) + CABZ(z); gs = ny(x - g, (CABZ(z + d) - CABZ(z)) / d, (CABY(y + d) - CABY(y)) / d)
    cab = smax(rt, gs, .060)
    k = .012 + .16 * ss(-.75, -1.45, z) ; body = smin(body, cab, k)
    body = smax(body, tail, .030)
    return smax(body, FLOOR(z) - y, .02)

field = field_gt3rs; KOTAK = (1.02, .08, 1.38, -2.36, 2.34)     # x maks, y0, y1, z0, z1
def pakai(medan, kotak):
    """Pasang medan implisit mobil lain: medan(x>=0, y, z) -> jarak bertanda kira-kira meter (negatif = di dalam)."""
    global field, KOTAK; field, KOTAK = medan, kotak

def mesh(h=.012):
    from skimage.measure import marching_cubes
    xm, y0, y1, z0, z1 = KOTAK; x = np.arange(-2 * h, xm, h); y = np.arange(y0, y1, h); z = np.arange(z0, z1, h)
    X, Y, Z = np.meshgrid(x, y, z, indexing='ij'); F = field(np.abs(X), Y, Z)
    v, f, _, _ = marching_cubes(F, 0); v = v * h + np.array([x[0], y[0], z[0]])
    for _ in range(3):                                   # tarik titik tepat ke permukaan
        n, F0 = normal(v); v = v - n * F0[:, None]
    return v, f, normal(v)[0]

def normal(v, e=2e-3):
    f = lambda a: field(np.abs(a[:, 0]), a[:, 1], a[:, 2]); g = np.stack([f(v + e * np.eye(3)[i]) - f(v - e * np.eye(3)[i]) for i in range(3)], 1) / (2 * e)
    l = np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; return g / l, f(v) / l[:, 0]
