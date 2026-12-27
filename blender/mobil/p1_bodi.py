"""Medan implisit McLaren P1. Tabel diukur dari foto (kisi meter, dijajarkan pada jarak sumbu roda 2,670 m)."""
import numpy as np
from scipy.ndimage import map_coordinates
from bodi import tab, smax, smin, ss, bump
from potong import sdf, halus
ROOF = tab([(2.5,.20),(1.9,.52),(1.6,.668),(1.45,.737),(1.35,.783),(1.2,.847),(1.1,.890),(1.,.930),(.9,.967),(.8,1.004),(.7,1.038),(.6,1.072),(.5,1.103),(.4,1.129),(.3,1.146),(.2,1.154),(.1,1.156),(0,1.154),(-.1,1.147),(-.2,1.134),(-.3,1.117),(-.4,1.097),(-.5,1.073),(-.6,1.045),(-.7,1.014),(-.8,.980),(-.9,.944),(-1.,.907),(-1.1,.868),(-1.2,.829),(-1.35,.772),(-1.5,.71),(-2.,.50)], .03)
HOOD = tab([(2.6,.33),(2.42,.425),(2.38,.462),(2.3,.506),(2.2,.548),(2.1,.584),(2.0,.616),(1.9,.645),(1.8,.671),(1.7,.694),(1.6,.714),(1.5,.731),(1.4,.744),(1.3,.748),(1.1,.735),(.9,.69),(.6,.62),(.3,.59),(-.3,.62),(-.6,.70),(-.9,.755),(-1.2,.768),(-1.35,.760),(-1.5,.742),(-1.65,.715),(-1.8,.682),(-1.92,.655),(-2.0,.645),(-2.2,.63)], .03)
CROWN = tab([(2.5,.30),(2.24,.435),(2.13,.530),(2.03,.570),(1.93,.605),(1.83,.642),(1.73,.682),(1.63,.717),(1.52,.745),(1.42,.758),(1.32,.762),(1.22,.755),(1.12,.742),(1.0,.722),(.9,.702),(.8,.686),(.6,.672),(.4,.677),(.2,.694),(0,.722),(-.2,.752),(-.4,.782),(-.6,.806),(-.8,.832),(-1.,.855),(-1.2,.868),(-1.32,.870),(-1.42,.867),(-1.52,.856),(-1.62,.838),(-1.73,.810),(-1.83,.775),(-1.89,.752),(-2.1,.66)], .035)
CROWNX = tab([(2.4,.50),(2.2,.58),(2.,.66),(1.8,.70),(1.5,.715),(1.2,.72),(.9,.745),(.6,.765),(.2,.770),(-.2,.770),(-.6,.765),(-1.,.755),(-1.4,.74),(-1.8,.72),(-2.1,.70)], .08)
W_ = tab([(2.4,.84),(2.1,.885),(1.9,.915),(1.7,.938),(1.5,.950),(1.335,.953),(1.15,.945),(1.,.930),(.85,.910),(.7,.895),(.5,.885),(.2,.885),(0,.892),(-.2,.905),(-.4,.922),(-.6,.938),(-.8,.950),(-1.,.960),(-1.2,.968),(-1.335,.970),(-1.5,.962),(-1.65,.945),(-1.8,.918),(-1.95,.882),(-2.2,.82)], .06)
NOSEP = tab([(0,0),(.1,.003),(.2,.013),(.3,.036),(.4,.076),(.5,.134),(.6,.212),(.7,.312),(.8,.440),(.87,.570),(.93,.74),(.98,.98)], .02, 0, 1.2, 1200)
NOSEZ = tab([(.05,2.30),(.13,2.335),(.2,2.362),(.30,2.395),(.37,2.415),(.405,2.420),(.42,2.425),(.45,2.418),(.50,2.385),(.56,2.345),(1.4,2.30)], .010, 0, 1.5, 1500)
TAILP = tab([(0,0),(.4,.006),(.6,.022),(.72,.045),(.80,.072),(.87,.115),(.92,.18),(.97,.34)], .03, 0, 1.2, 1200)
TAILZ = tab([(.05,-1.80),(.13,-1.92),(.20,-2.00),(.28,-2.065),(.36,-2.105),(.42,-2.120),(.455,-2.118),(.475,-2.095),(.50,-2.075),(.54,-2.052),(.60,-2.030),(.645,-2.022),(.70,-2.010),(.76,-1.99),(1.4,-1.97)], .008, 0, 1.5, 1500)
FLOOR = tab([(2.5,.150),(1.9,.140),(1.6,.125),(-1.5,.125),(-1.75,.14),(-2.2,.20)], .05)
CABZ = tab([(2.4,-.7),(1.8,-.05),(1.5,.40),(1.35,.565),(1.2,.650),(1.05,.695),(.9,.714),(.7,.718),(.5,.710),(.3,.695),(.1,.673),(-.1,.643),(-.3,.605),(-.5,.560),(-.7,.508),(-.9,.452),(-1.1,.395),(-1.3,.338),(-1.6,.24),(-2.4,-.05)], .06)
CABY = tab([(.6,.02),(.78,.006),(.82,0),(.90,-.036),(1.0,-.098),(1.07,-.155),(1.12,-.210),(1.2,-.32)], .02, 0, 1.6, 1600)
# cekungan pintu (z,y): tepi atas menyapu dari roda depan, tepi belakang = bibir panel belakang
PINTU = halus([(1.03,.428),(.955,.436),(.880,.452),(.70,.512),(.50,.552),(.30,.586),(0,.624),(-.20,.652),(-.40,.678),(-.655,.686),(-.625,.620),(-.555,.525),(-.455,.436),(-.35,.362),(-.21,.302),(-.05,.262),(.20,.224),(.42,.205),(.60,.197),(.69,.208),(.755,.252),(.810,.318),(.880,.400),(.93,.408),(1.03,.402)], 2)
_g = 5e-3; _z, _y = np.arange(-1.0, 1.4, _g), np.arange(.05, .95, _g); _P = np.stack(np.meshgrid(_z, _y, indexing='ij'), -1).reshape(-1, 2); _S = np.clip(sdf(_P, PINTU), -.4, .2).reshape(len(_z), len(_y))
def cekung(z, y): z, y = np.broadcast_arrays(np.asarray(z, float), np.asarray(y, float)); return map_coordinates(_S, [(z.ravel() + 1.) / _g, (y.ravel() - .05) / _g], order=1, mode='nearest').reshape(z.shape)
def dalam(z, y):
    """kedalaman panel hitam pintu: dangkal di depan, makin dalam ke belakang (saluran udara)"""
    r = .515 - (.30 - z) * .235; return .030 + .060 * ss(.80, .1, z) + .075 * ss(.05, -.50, z) - .034 * np.exp(-((y - r) / .030) ** 2) * ss(.70, .25, z) + .022 * ss(.03, -.05, y - r) * ss(.6, .2, z)
def luar(z, y):
    w = W_(z); w = w - np.maximum(y - .58, 0) ** 2 * (1.05 + .55 * bump(z, .2, .7)); pintu = ss(1.0, .6, z) * ss(-.75, -.2, z)
    w = w - pintu * (.030 * ss(.68, .50, y) - .020 * ss(.26, .17, y))
    w = w + .010 * bump(y, .232 - .02 * (z + .5), .034) * ss(.05, -.40, z)                      # garis sorot di bawah panel belakang
    w = w - np.maximum(.38 - y, 0) * .10 * ss(1.5, 1.8, z)
    for c, R, q in ((1.335, .375, .327), (-1.335, .397, .3485)): w = w + .008 * bump(np.hypot(z - c, y - q), R + .012, .028)
    return w
# ceruk sayap di dek belakang (z,x): tepi belakang tajam berbentuk U, ke depan melandai ke penutup mesin
CERUK = halus([(-1.10, -.9), (-1.10, .56), (-1.24, .640), (-1.42, .672), (-1.56, .655), (-1.67, .600), (-1.755, .500), (-1.810, .350), (-1.832, .150), (-1.835, 0), (-1.835, -.9)], 2)
_cz, _cx = np.arange(-2.0, -1.0, _g), np.arange(-.05, .85, _g); _Q = np.stack(np.meshgrid(_cz, _cx, indexing='ij'), -1).reshape(-1, 2); _C = sdf(_Q, CERUK).reshape(len(_cz), len(_cx))
def ceruk(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); q = -map_coordinates(_C, [(z.ravel() + 2.) / _g, (np.abs(x.ravel()) + .05) / _g], order=1, mode='nearest').reshape(z.shape)
    return (.030 + .046 * ss(.18, .56, x)) * ss(-.003, .026 + .060 * ss(.44, .62, x), q) * ss(-1.36 + .16 * ss(.50, .36, x), -1.62, z)
side = luar      # cekungan pintu dibuat sebagai panel terpisah (p1_luar) supaya tepinya tajam
def _dek(x, z):
    cx = CROWNX(z); h = HOOD(z) - .08 * x ** 2 - .25 * np.maximum(x - .45, 0) ** 2 * ss(1.2, 1.5, z)
    f = CROWN(z) - (x - cx) ** 2 / (2 * np.where(x > cx, .30, np.where(z > .9, .34, .20 + .09 * ss(-.6, -1.2, z))))
    xo = .125 + np.clip(1.985 - z, 0, .36) * .95; lub = .052 * ss(1.50, 1.93, z) * ss(2.000, 1.945, z) * ss(.050, .125, x) * ss(xo + .030, xo - .075, x)       # dua lubang kap
    d = smax(h, f, .035 + .035 * ss(-.8, -1.3, z)) - lub - ceruk(x, z)
    return d - .030 * ss(.70, .20, z) * ss(-.75, -.25, z) * bump(x, .690, .055)
def _ny(f, a, b): return f / np.sqrt(1 + a * a + b * b)
D = 1e-3
def badan(x, y, z):
    h = _dek(x, z); top = _ny(y - h, np.clip((_dek(x + D, z) - h) / D, -2, 2), np.clip((_dek(x, z + D) - h) / D, -2, 2))
    s = side(z, y); sd = _ny(x - s, np.clip((side(z + D, y) - s) / D, -4, 4), np.clip((side(z, y + D) - s) / D, -4, 4)); b = smax(top, sd, .070)
    n0 = NOSEZ(y) - NOSEP(x); b = smax(b, _ny(z - n0, (NOSEP(x + D) - NOSEP(x)) / D, (NOSEZ(y + D) - NOSEZ(y)) / D), .032); return b
def ekor(x, y, z): t0 = TAILZ(y) + TAILP(x); return _ny(t0 - z, (TAILP(x + D) - TAILP(x)) / D, np.clip((TAILZ(y + D) - TAILZ(y)) / D, -1.5, 1.5))
def _atap(x, z): return ROOF(z + np.where(z > 0, .40 * ss(0, .4, z), 0) * x * x) - x * x * (.13 + .10 * ss(-.4, -1., z))
def kabin(x, y, z):
    r = _atap(x, z); rt = _ny(y - r, (_atap(x + D, z) - r) / D, (_atap(x, z + D) - r) / D); g = CABZ(z) + CABY(y); return smax(rt, _ny(x - g, (CABZ(z + D) - CABZ(z)) / D, (CABY(y + D) - CABY(y)) / D), .045)
def field(x, y, z):
    b = smin(badan(x, y, z), kabin(x, y, z), .030 + .112 * ss(-.45, -1.0, z)); b = smax(b, ekor(x, y, z), .016)
    return smax(b, FLOOR(z) - y, .015)
KOTAK = (1.03, .09, 1.22, -2.17, 2.47)
def kabin_lebar(z, y):
    """setengah lebar kulit kabin pada z, y; di bawah garis sabuk = kulit pintu"""
    z, y = np.asarray(z, float), np.asarray(y, float); return np.where(y > .78, CABZ(z) + CABY(y), np.minimum(CABZ(z), .72))
def tepi_dek(x, z): return _dek(np.asarray(x, float), z)      # tinggi bibir dek belakang
