"""Modul fasad: dimodelkan 3D, dipotret ortografis (dari bawah, seperti dilihat dari jalan), jadi lapisan tekstur yang bisa diulang.
python fasad.py <outdir> <u|s> <daftar indeks> [mode,mode]   u = lantai atas 12.8x13.6 m (4x4 petak), s = toko lantai dasar 9.6x4.2 m"""
import bpy, sys, os, math, numpy as np
from collections import defaultdict
FONT = os.environ.get('FONTDIR', '')
W, H, B, F = 12.8, 13.6, 3.2, 3.4
class M:                                              # kumpulan balok/silinder per bahan
    def __init__(s, seed): s.v, s.f, s.c = defaultdict(list), defaultdict(list), defaultdict(list); s.r = np.random.default_rng(seed); s.txt = []
    def add(s, m, v, f, c=(1, 1, 1)): n = len(s.v[m]); s.v[m] += [tuple(p) for p in v]; s.f[m] += [tuple(i + n for i in q) for q in f]; s.c[m] += [c] * len(v)
    def box(s, m, x0, x1, y0, y1, z0, z1, c=(1, 1, 1)):
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; s.add(m, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c)
    def tube(s, m, a, b, r, c=(1, 1, 1), n=10):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.arange(n) / n * 2 * np.pi; o = r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w)
        s.add(m, np.vstack([a + o, b + o]), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], c)
    def ball(s, m, p, r, c=(1, 1, 1), e=(1, 1, 1), n=14):
        v, f = [], []; k = n // 2
        for j in range(k + 1):
            for i in range(n): a, b = i / n * 2 * np.pi, j / k * np.pi; v.append((p[0] + r * e[0] * np.sin(b) * np.cos(a), p[1] + r * e[1] * np.cos(b), p[2] + r * e[2] * np.sin(b) * np.sin(a)))
        for j in range(k):
            for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        s.add(m, v, f, c)
    def orang(s, x, y, z, c, k=1.):                  # siluet orang sederhana
        s.ball('warna', (x, y + 1.58 * k, z), .11 * k, (.35, .24, .18), (1, 1.2, 1)); s.ball('warna', (x, y + 1.66 * k, z - .02), .115 * k, (.02, .015, .015), (1, .8, 1)); s.ball('warna', (x, y + 1.13 * k, z), .21 * k, c, (1, 1.65, .6)); s.tube('warna', (x - .09, y, z), (x - .07, y + .85 * k, z), .075, (.03, .03, .05)); s.tube('warna', (x + .09, y, z), (x + .07, y + .85 * k, z), .075, (.03, .03, .05))
        for q in (-1, 1): s.tube('warna', (x + q * .2, y + 1.36 * k, z), (x + q * .26, y + .85 * k, z + .08), .045, c)
def hsv(h, s, v): import colorsys; return colorsys.hsv_to_rgb(h % 1, s, v)

def ruang(m, x0, x1, y0, y1, d, rng, warna=(1, .86, .66), isi='kantor', kuat=1.):
    """Isi ruangan di balik kaca: dinding, plafon berlampu, perabot."""
    dl = -d; wl = .55 + rng.random() * .3; m.box('dalam', x0, x1, y0, y1, dl - 3.6, dl - 3.5, (wl, wl * .97, wl * .92)); m.box('dalam', x0, x1, y1 - .02, y1, dl - 3.5, dl, (.8, .8, .8)); m.box('dalam', x0, x1, y0, y0 + .02, dl - 3.5, dl, (.25, .22, .2)); m.box('dalam', x0 - .02, x0, y0, y1, dl - 3.5, dl, (.6, .58, .55)); m.box('dalam', x1, x1 + .02, y0, y1, dl - 3.5, dl, (.6, .58, .55)); w = x1 - x0; e = tuple(np.array(warna) * kuat)
    if isi == 'kantor':
        for z in (-.7, -1.9, -3.): m.box('lampu', x0 + w * .1, x1 - w * .1, y1 - .05, y1 - .03, dl + z - .12, dl + z + .12, e)
        for i in range(int(w / .9)):
            a = x0 + .1 + i * .9 + rng.random() * .2; m.box('warna', a, a + .75, y0, y0 + .72, dl - 2.2, dl - 1.5, (.35, .35, .37)); m.box('warna', a + .15, a + .6, y0 + .8, y0 + 1.12, dl - 1.9, dl - 1.86, (.02, .02, .03))
            if rng.random() < .5: m.box('warna', a, a + .8, y0, y0 + 1.4 + rng.random() * .7, dl - 3.4, dl - 3.1, tuple(np.array(hsv(rng.random(), .25, .45))))
            if rng.random() < .22: m.orang(a + .3, y0, dl - 1.1 - rng.random(), hsv(rng.random(), .4, .35))
    elif isi == 'kamar':
        p = x0 + w * (.3 + .4 * rng.random()); m.ball('lampu', (p, y1 - .25, dl - 1.8), .22, tuple(np.array(e) * 1.8)); m.box('warna', x0 + .1, x0 + .1 + w * .4, y0, y0 + 1.7, dl - 3.4, dl - 3., (.3, .2, .12)); m.box('warna', x1 - w * .45, x1 - .1, y0, y0 + .5, dl - 2.6, dl - 1.6, tuple(np.array(hsv(rng.random(), .4, .5))))
        if rng.random() < .3: m.box('lampu', x1 - w * .5, x1 - w * .2, y0 + .7, y0 + 1.2, dl - 3.3, dl - 3.25, (.4, .7, 1.4))
    else:                                            # bar / izakaya / karaoke
        for i in range(int(w / .8) + 1): m.ball('lampu', (x0 + .3 + i * .8, y1 - .45 - .1 * (i % 2), dl - .9 - .5 * (i % 3)), .11, tuple(np.array(e) * 5))
        m.box('warna', x0, x1, y0, y0 + 1.05, dl - 2.4, dl - 1.9, (.22, .11, .05)); 
        for i in range(int(w / .16)): m.box('warna', x0 + .1 + i * .16, x0 + .2 + i * .16, y0 + 1.5, y0 + 1.75 + rng.random() * .12, dl - 3.45, dl - 3.35, hsv(rng.random(), .8, .7))
        for i in range(int(w / .9)): 
            if rng.random() < .7: m.orang(x0 + .4 + i * .9, y0, dl - 1.4, hsv(rng.random(), .5, .4))
def tirai(m, x0, x1, y0, y1, d, rng, jenis=None):
    j = jenis or rng.choice(['tirai', 'blind', 'separuh', 'kosong'], p=[.3, .25, .2, .25])
    if j == 'tirai':
        c = np.array(hsv(.08 + rng.random() * .1, .2 + .2 * rng.random(), .75)); k = x0
        while k < x1 - .01: m.tube('kain', (k + .05, y0, -d - .1), (k + .05, y1, -d - .1), .062, tuple(c * (.8 + .25 * rng.random())), 8); k += .1
    elif j == 'blind':
        b = y0 + (y1 - y0) * rng.choice([0, 0, .3, .55]); k = b
        while k < y1: m.box('kain', x0, x1, k, k + .035, -d - .10, -d - .07, (.75, .74, .7)); k += .065
    elif j == 'separuh':
        for a, b in ((x0, x0 + (x1 - x0) * .22), (x1 - (x1 - x0) * .22, x1)):
            k = a
            while k < b: m.tube('kain', (k + .05, y0, -d - .1), (k + .05, y1, -d - .1), .06, (.7, .62, .5), 8); k += .1
def jendela(m, x0, x1, y0, y1, d=.16, nx=2, ny=1, fr='bingkai', isi='kantor', warna=(1, .9, .76), kuat=1., gorden=None, kusen=.05):
    m.box('kaca', x0, x1, y0, y1, -d - .015, -d); 
    for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; m.box(fr, x - kusen / 2, x + kusen / 2, y0, y1, -d - .03, -d + .045)
    for i in range(ny + 1): y = y0 + (y1 - y0) * i / ny; m.box(fr, x0, x1, y - kusen / 2, y + kusen / 2, -d - .03, -d + .05)
    tirai(m, x0, x1, y0, y1, d, m.r, gorden); ruang(m, x0 - .1, x1 + .1, y0 - .5 if y1 - y0 < 2 else y0, y1 + .25, d + .22, m.r, warna, isi, kuat)
def dinding(m, mat, bukaan, x0, x1, y0, y1, t=.24, z=0., c=(1, 1, 1)):
    """Dinding dengan lubang jendela (bukaan: x0,x1,y0,y1)."""
    X = sorted({x0, x1, *[a for b in bukaan for a in b[:2]]}); Y = sorted({y0, y1, *[a for b in bukaan for a in b[2:]]})
    for a, b in zip(X, X[1:]):
        for p, q in zip(Y, Y[1:]):
            if not any(o[0] <= a and b <= o[1] and o[2] <= p and q <= o[3] for o in bukaan): m.box(mat, a, b, p, q, z - t, z, c)
def ac(m, x, y, z):                                  # unit AC luar
    m.box('plastik', x - .4, x + .4, y, y + .56, z, z + .28); 
    for r in (.07, .13, .19): 
        n = 18
        for i in range(n): a, b = i / n * 6.283, (i + 1) / n * 6.283; m.tube('gelap', (x - .1 + r * math.cos(a), y + .28 + r * math.sin(a), z + .285), (x - .1 + r * math.cos(b), y + .28 + r * math.sin(b), z + .285), .008, n=4)
    m.ball('gelap', (x - .1, y + .28, z + .27), .21, e=(1, 1, .05)); m.tube('pipa', (x + .3, y + .1, z + .1), (x + .3, y - .3, z + .02), .025); m.box('logam', x - .42, x + .42, y - .05, y, z, z + .3)
def upper(k):
    m = M(100 + k); r = m.r; E = [(b * B, f * F) for f in range(4) for b in range(4)]
    if k == 0:                                       # kantor keramik, jendela pita
        for x, y in E: jendela(m, x, x + B, y + 1.05, y + 3.0, .22, 2, 1, warna=(1, .95, .86)); m.box('keramik', x, x + B, y - .4, y + 1.05, -.3, 0); m.box('logam', x, x + B, y + 1.02, y + 1.08, -.22, .05)
        for b in range(4): m.box('keramik', b * B - .12, b * B + .12, 0, H, -.3, .03)
    if k == 1:                                       # beton lama, jendela lubang, AC tempel
        for x, y in E:
            o = [(x + .75, x + 2.45, y + 1.0, y + 2.6)]; dinding(m, 'beton', o, x, x + B, y, y + F); jendela(m, *o[0], .16, 2, 1, warna=(1, .84, .6), isi=r.choice(['kantor', 'kamar'])); m.box('beton', x + .65, x + 2.55, y + .92, y + 1.0, -.1, .08)
            if r.random() < .6: ac(m, x + 1.1 + r.random(), y + .28, .06)
        m.tube('pipa', (.3, 0, .09), (.3, H, .09), .07); m.tube('pipa', (9.5, 0, .09), (9.5, H, .09), .055); m.box('beton', 0, W, -.06, .06, -.1, .05); m.box('beton', 0, W, 2 * F - .06, 2 * F + .06, -.1, .05)
    if k == 2:                                       # dinding kaca
        for x, y in E: jendela(m, x, x + B, y + .85, y + F, .06, 2, 1, 'gelap', warna=(.92, .97, 1.06)); m.box('kacag', x, x + B, y, y + .85, -.1, -.06); m.box('logam', x, x + B, y + .82, y + .88, -.1, .02); m.box('logam', x, x + B, y - .03, y + .03, -.1, .02)
        for i in range(8): m.box('logam', i * 1.6 - .03, i * 1.6 + .03, 0, H, -.1, .07)
    if k == 3:                                       # apartemen balkon
        for x, y in E:
            o = [(x + .3, x + 1.9, y + .12, y + 2.35), (x + 2.2, x + 2.9, y + .12, y + 2.2)]; dinding(m, 'keramik2', o, x, x + B, y, y + F, z=-1.15); mm = M(int(r.integers(1e6))); jendela(mm, x + .3, x + 1.9, y + .12, y + 2.35, .1, 2, 1, isi='kamar', warna=(1, .78, .5)); mm.box('gelap', x + 2.2, x + 2.9, y + .12, y + 2.2, -.12, -.06)
            for q in mm.v: m.add(q, [(a, b, c - 1.15) for a, b, c in mm.v[q]], mm.f[q]); m.c[q][-len(mm.c[q]):] = mm.c[q]
            m.box('beton', x, x + B, y - .1, y + .12, -1.15, .12); m.box('beton', x - .06, x + .06, y, y + F, -1.15, -.02)
            for i in range(20): m.box('logamt', x + .08 + i * .16, x + .105 + i * .16, y + .12, y + 1.22, .02, .05)
            m.box('logamt', x, x + B, y + 1.2, y + 1.27, 0, .08)
            if r.random() < .6: ac(m, x + 2.55, y + .14, -.75)
            if r.random() < .45:
                m.tube('logamt', (x + .3, y + 2.0, -.35), (x + 2.2, y + 2.0, -.35), .015)
                for i in range(5): a = x + .4 + i * .36; m.box('warna', a, a + .3, y + 1.25 + r.random() * .3, y + 2.0, -.37, -.34, tuple(np.array(hsv(r.random(), .35, .7))))
            m.box('lampu', x + 1.0, x + 1.25, y + F - .15, y + F - .11, -.7, -.45, (.5, .42, .3))
    if k == 4:                                       # gedung serbaguna penuh penyewa
        for x, y in E:
            fl = int(y / F); jendela(m, x + .12, x + B - .12, y + .7, y + 2.75, .12, 2, 1, 'gelap', isi=['bar', 'kantor', 'bar', 'kamar'][fl], warna=[(1, .62, .3), (1, .96, .9), (1, .5, .55), (1, .8, .5)][fl], gorden='kosong'); m.box('panel', x, x + B, y - .1, y + .7, -.2, .02, (.62, .62, .64)); m.box('panel', x, x + B, y + 2.75, y + F - .1, -.2, .02, (.62, .62, .64)); m.box('panel', x - .12, x + .12, y, y + F, -.2, .06, (.5, .5, .52))
            if r.random() < .75: c = hsv(r.random(), .85, .9); a = x + .3 + r.random() * .8; m.box('film', a, a + 1.2, y + .9, y + 1.5, -.115, -.105, c); m.box('film', a + .1, a + 1.1, y + 1.12, y + 1.28, -.104, -.10, (1, 1, 1))
            if fl in (0, 2): m.box('neon', x + .1, x + B - .1, y + 2.85, y + 2.9, .03, .08, [(3, .3, .2), 0, (.4, 1.4, 3)][fl])
        m.tube('pipa', (6.4, 0, .1), (6.4, H, .1), .05)
    if k == 5:                                       # keramik krem, pilar tegak
        for x, y in E: jendela(m, x + .5, x + B - .5, y + .75, y + 2.85, .3, 2, 2, isi=r.choice(['kantor', 'kamar']), warna=(1, .86, .62)); m.box('keramik3', x + .4, x + B - .4, y - .55, y + .75, -.4, -.1)
        for b in range(4): m.box('keramik3', b * B - .45, b * B + .45, 0, H, -.4, .22); m.box('gelap', b * B - .015, b * B + .015, 0, H, .21, .225)
    if k == 6:                                       # kisi logam gelap menyala dari belakang
        for x, y in E: m.box('dalam', x, x + B, y, y + F, -.7, -.65, (.8, .8, .8)); m.box('lampu', x, x + B, y + F - .25, y + F - .15, -.6, -.5, (2.4, 1.7, .9)); m.box('kaca', x, x + B, y, y + F, -.32, -.3)
        y = 0
        while y < H: m.box('logamg', 0, W, y, y + .11, -.18, .10); y += .2125
        for b in range(4): m.box('logamg', b * B - .06, b * B + .06, 0, H, -.25, .14)
        for f in range(4): m.box('logamg', 0, W, f * F - .16, f * F + .2, -.25, .16)
    if k == 7:                                       # pusat belanja: panel pucat + garis cahaya
        for x, y in E:
            m.box('panel', x + .015, x + B - .16, y + .015, y + F / 2 - .015, -.2, .04, (.8, .79, .76)); m.box('panel', x + .015, x + B - .16, y + F / 2 + .015, y + F - .015, -.2, 0, (.74, .73, .7)); m.box('gelap', x, x + B, y, y + F, -.25, -.2); m.box('neon', x + B - .11, x + B - .05, y, y + F, -.17, -.12, (1.8, 1.7, 1.5))
        jendela(m, 4 * B - 3.0, 4 * B - .3, 2 * F + .5, 2 * F + 2.9, .05, 3, 1, 'gelap', warna=(1, .9, .75), gorden='kosong')
    if k == 8:                                       # sisi belakang: beton, pipa, kipas
        o = [(1.0, 1.8, F * f + 1.5, F * f + 2.4) for f in range(4)] + [(7.3, 8.6, F * f + 1.2, F * f + 2.4) for f in (0, 2, 3)]; dinding(m, 'beton', o, 0, W, 0, H)
        for q in o: jendela(m, *q, .12, 1 if q[1] - q[0] < 1 else 2, 1, isi='kamar', warna=(1, .8, .52))
        for x, d in ((2.6, .11), (2.9, .06), (5.2, .16), (10.9, .08), (11.2, .05)): m.tube('pipa', (x, 0, d + .04), (x, H, d + .04), d); [m.box('logam', x - d - .05, x + d + .05, y, y + .05, 0, 2 * d + .06) for y in np.arange(.8, H, 1.7)]
        for f in range(4): m.box('logam', 9.4, 10.2, F * f + 1.7, F * f + 2.4, 0, .16); m.ball('gelap', (9.8, F * f + 2.05, .16), .28, e=(1, 1, .1)); ac(m, 6.4, F * f + .4 + .5 * (f % 2), .05)
        m.tube('logam', (5.2, 5, .2), (6.6, 5, .2), .13); m.box('beton', 0, W, -.08, .08, -.1, .04)
    if k == 9:                                       # menara: kaca + sirip tegak
        for x, y in E: jendela(m, x, x + B, y + .55, y + F, .1, 2, 1, 'gelap', warna=(1, .94, .84), gorden='kosong' if r.random() < .6 else None); m.box('kacag', x, x + B, y, y + .55, -.14, -.1)
        for i in range(8): m.box('aluminium', i * 1.6 - .045, i * 1.6 + .045, 0, H, -.12, .42)
        for f in range(4): m.box('aluminium', 0, W, f * F - .03, f * F + .03, -.12, .10)
    if k == 10:                                      # bata gelap, jendela loteng
        for x, y in E: o = [(x + .35, x + B - .35, y + .7, y + 2.95)]; dinding(m, 'bata', o, x, x + B, y, y + F); jendela(m, *o[0], .18, 4, 3, 'gelap', isi=r.choice(['bar', 'kantor']), warna=(1, .72, .42), gorden='kosong', kusen=.045); m.box('beton', x + .25, x + B - .25, y + 2.95, y + 3.15, -.1, .05); m.box('beton', x + .25, x + B - .25, y + .6, y + .7, -.1, .07)
    if k == 11:                                      # hotel
        for x, y in E:
            for d in (0, 1.6): o = [(x + d + .3, x + d + 1.3, y + .85, y + 2.55)]; dinding(m, 'keramik', o, x + d, x + d + 1.6, y, y + F, c=(.62, .58, .55)); jendela(m, *o[0], .14, 1, 1, isi='kamar', warna=(1, .74, .44)); m.box('logam', x + d + .24, x + d + 1.36, y + .79, y + 2.61, -.05, .035) if False else None
            m.box('panel', x, x + B, y - .06, y + .06, -.1, .06, (.4, .36, .32))
    if k == 12:                                      # jala LED
        for x, y in E: m.box('panel', x + .02, x + B - .02, y + .02, y + F - .02, -.35, -.3, (.12, .12, .14))
        for i in range(32):
            for j in range(34): h = .78 + .22 * math.sin(i * .196) + .06 * math.sin(j * .37); q = .5 + .5 * math.sin(i * .393 + math.sin(j * .3696) * 1.5); m.box('neon', i * .4 + .06, i * .4 + .32, j * .4 + .17, j * .4 + .23, 0, .03, tuple(np.array(hsv(h, .8, 1)) * (.25 + 1.6 * q)))
        for i in range(16): m.box('logamt', i * .8 - .02, i * .8 + .02, 0, H, -.08, -.02)
    if k == 13:                                      # karaoke/hiburan: panel warna + tabung neon
        C = [(.85, .10, .06), (.95, .62, .04), (.9, .06, .30), (.08, .30, .75)]
        for x, y in E:
            f = int(y / F); b = int(x / B); c = C[f]; m.box('panel', x, x + B, y, y + F, -.2, 0, c)
            if (b + f) % 2 == 0: jendela(m, x + .45, x + B - .45, y + .7, y + 2.6, -.02, 2, 1, 'gelap', isi='bar', warna=(1, .5, .7), gorden='kosong')
            else: m.box('film', x + .3, x + B - .3, y + .5, y + 2.8, .02, .05, (1, .95, .85)); m.box('film', x + .5, x + B - .5, y + 1.5, y + 2.5, .05, .07, C[(f + 1) % 4]); m.box('film', x + .6, x + B - .6, y + .75, y + 1.2, .05, .07, C[(f + 2) % 4])
            m.box('neon', x, x + B, y + F - .12, y + F - .06, .03, .09, [(3, 1.6, .2), (3, .3, .2), (.3, 1.8, 3), (3, .4, 1.8)][f])
    if k == 14:                                      # batu klasik: balok, jendela lengkung, pelipit
        for x, y in E:
            o = [(x + .85, x + 2.35, y + .75, y + 2.75)]; dinding(m, 'batu', o, x, x + B, y, y + F, .4); jendela(m, *o[0], .3, 2, 2, 'gelap', isi='kantor', warna=(1, .84, .58), kusen=.045); m.box('batu', x + .7, x + 2.5, y + .62, y + .75, -.2, .14)
            for a in np.linspace(0, np.pi, 9): c, q = math.cos(a), math.sin(a); m.tube('batu', (x + 1.6 + c * .86, y + 2.72 + q * .34, -.05), (x + 1.6 + c * .86, y + 2.72 + q * .34, .10), .10, n=6)
            m.box('batu', x + 1.5, x + 1.7, y + 2.95, y + 3.28, -.1, .16); m.box('batu', x, x + B, y - .14, y + .02, -.2, .16); m.box('batu', x, x + B, y + .02, y + .10, -.2, .24)
        for b in range(4): m.box('batu', b * B - .32, b * B + .32, 0, H, -.4, .12); m.box('batu', b * B - .22, b * B + .22, 0, H, 0, .20); [m.box('gelap', b * B - .33, b * B + .33, y, y + .02, -.1, .205) for y in np.arange(.55, H, .68)]
        for b in range(4): m.box('lampu', b * B - .10, b * B + .10, .25, .32, .22, .34, (9, 6.2, 3.2)); m.box('lampu', b * B - .10, b * B + .10, 2 * F + .25, 2 * F + .32, .22, .34, (9, 6.2, 3.2))
    if k == 15:                                      # kulit aluminium berlubang bulat, menyala dari belakang
        for x, y in E: m.box('panel', x + .015, x + B - .015, y + .015, y + F - .015, -.12, 0, (.86, .85, .83)); m.box('gelap', x, x + B, y, y + F, -.2, -.12)
        for i in range(32):
            for j in range(34):
                q = .5 + .5 * math.sin(i * .393 + 1.7 * math.sin(j * .3696)) * math.cos(j * .1848 * 2 + .8 * math.sin(i * .196)); a = .035 + .125 * q; x, y = i * .4 + .2, j * .4 + .2; m.tube('lampu', (x, y, -.02), (x, y, .004), a, (2.3, 1.75, 1.05), 12); m.tube('logamt', (x, y, -.02), (x, y, .012), a + .014, n=12) if False else None
    if k == 16:                                      # balok kaca bercahaya
        c_ = m.r.random((33, 31))
        for i in range(30):
            for j in range(32): x, y = i * W / 30, j * H / 32; g_ = .55 + .5 * c_[j, i] + .35 * math.sin(j * .7853); m.box('lampu', x + .03, x + W / 30 - .03, y + .03, y + H / 32 - .03, -.10, -.03, (1.5 * g_, 1.12 * g_, .68 * g_)); m.ball('kacag', (x + W / 60, y + H / 64, -.03), .13, e=(1, 1, .22), n=8) if (i + j) % 1 else None
        for i in range(31): m.box('logamt', i * W / 30 - .02, i * W / 30 + .02, 0, H, -.12, .02)
        for j in range(33): m.box('logamt', 0, W, j * H / 32 - .02, j * H / 32 + .02, -.12, .02)
        for f in range(4): m.box('logamg', 0, W, f * F - .10, f * F + .10, -.12, .10)
        for b in range(4): m.box('logamg', b * B - .05, b * B + .05, 0, H, -.12, .12)
    if k == 17:                                      # marmer lebar, sirip perunggu, celah cahaya, etalase kotak
        for x, y in E:
            for d in (0, 1.6): m.box('marmer', x + d + .012, x + d + 1.588, y + .012, y + F - .012, -.2, .02 * (int(x + y + d) % 2), (.86, .82, .75))
            if int(x / B + 2 * (y / F)) % 3 == 0: m.box('emas', x + .22, x + B - .22, y + .55, y + 2.95, -.04, .16); m.box('lampu', x + .34, x + B - .34, y + .67, y + 2.83, .155, .165, (1.4, 1.1, .75)); m.box('warna', x + 1.2, x + 2.0, y + .67, y + 2.1, .165, .19, tuple(np.array(hsv(r.random(), .5, .3)))); m.ball('warna', (x + 1.6, y + 2.25, .17), .22, (.4, .28, .2), (1, 1.2, .15))
        for i in range(9): m.box('emas', i * 1.6 - .028, i * 1.6 + .028, 0, H, -.05, .26)
        for f in range(4): m.box('lampu', 0, W, f * F - .035, f * F + .035, -.03, .03, (3.4, 2.5, 1.4))
    return m, W, H, 21
def rak(m, x0, x1, y0, n, z, r, sat=.8):             # rak barang warna-warni
    for j in range(n):
        y = y0 + j * .36; m.box('warna', x0, x1, y, y + .03, z - .3, z, (.7, .7, .7)); x = x0 + .02
        while x < x1 - .1: w = .06 + r.random() * .09; m.box('warna', x, x + w * .9, y + .03, y + .14 + r.random() * .15, z - .22, z - .02, hsv(r.random(), sat * (.4 + .6 * r.random()), .35 + .6 * r.random())); x += w
def toko(k):
    m = M(300 + k); r = m.r; w, h = 9.6, 4.2; hg = 3.15
    def kotak(mat='panel', c=(.5, .5, .52), papan=(.08, .08, .09), lantai=(.5, .48, .45), dal=(.8, .79, .77), depth=4.5):
        m.box(mat, 0, w, hg, h, -.25, 0, c); m.box('dalam', 0, w, 0, h, -depth - .1, -depth, dal); m.box('dalam', 0, w, hg - .05, hg, -depth, -.1, (.85, .85, .85)); m.box('dalam', 0, w, -.05, 0, -depth, 0, lantai); m.box('panel', .12, w - .12, hg + .14, h - .1, 0, .12, papan)
        m.box(mat, -.2, .2, 0, h, -.3, .05, c)     # satu tiang saja: salinan sebelahnya mengisi sisi kanan
    def etalase(x0, x1, y0=.12, y1=None, nx=3, fr='gelap'): y1 = y1 or hg - .05; m.box('kaca', x0, x1, y0, y1, -.12, -.105); [m.box(fr, x0 + (x1 - x0) * i / nx - .03, x0 + (x1 - x0) * i / nx + .03, 0, y1, -.15, -.06) for i in range(nx + 1)]; m.box(fr, x0, x1, y1 - .05, y1 + .03, -.15, -.05); m.box(fr, x0, x1, 0, y0, -.15, -.05)
    def lampu(c, n=5, z=(-1, -2.6), g=.5): [m.box('lampu', .4 + i * (w - .4) / n, .4 + i * (w - .4) / n + g, hg - .08, hg - .05, q - .15, q + .15, c) for i in range(n) for q in z]
    if k == 0:   # minimarket
        kotak('panel', (.86, .86, .86), (.9, .9, .9)); etalase(.3, 6.2, nx=4, fr='aluminium'); etalase(6.4, 9.3, nx=2, fr='aluminium'); lampu((3.6, 3.7, 3.8), 7); [rak(m, .4 + i * 1.95, 2.2 + i * 1.95, .15, 4, -1.1, r) for i in range(3)]; rak(m, .3, 9.3, .2, 7, -4.2, r); m.box('film', .3, 6.2, .55, .68, -.10, -.09, (.05, .45, .3)); m.box('film', .3, 6.2, .40, .53, -.10, -.09, (.9, .35, .05)); m.orang(7.3, 0, -1.6, (.1, .3, .5)); m.orang(4.6, 0, -2.2, (.6, .5, .4)); rak(m, .5, 2.4, 1.6, 1, -.4, r); m.box('neon', .12, w - .12, hg + .1, hg + .13, .12, .14, (1.6, 1.8, 1.7))
    if k == 1:   # izakaya / ramen
        kotak('kayu', (.5, .3, .16), (.10, .05, .03), (.3, .2, .14), (.62, .42, .25)); lampu((3, 1.7, .7), 6, g=.25)
        for i in range(34): m.box('kayu', .3 + i * .13, .345 + i * .13, .75, hg - .1, -.14, -.05, (.42, .24, .12))
        m.box('kayu', .2, 4.8, 0, .75, -.2, 0, (.35, .2, .1)); m.box('kertas', .3, 4.7, .78, hg - .1, -.18, -.16, (1, .82, .55)); m.box('kayu', 4.8, 5.0, 0, hg, -.2, .05, (.3, .16, .08)); etalase(7.4, 9.3, .8, nx=2, fr='kayu'); m.box('kayu', 7.3, 9.4, 0, .8, -.2, 0, (.35, .2, .1))
        for i in range(5): m.box('noren', 5.05 + i * .46, 5.48 + i * .46, 1.95, 2.95, -.02 + .02 * (i % 2), .0 + .02 * (i % 2), (.05, .07, .22))
        m.txt.append(('居酒屋', 6.2, 2.25, .06, .52, (1, 1, 1), 'teks')); m.box('kayu', 5, 7.4, 2.95, 3.02, -.05, .08, (.3, .16, .08)); m.box('warna', 5.2, 9.2, 0, 1.0, -2.6, -2.2, (.3, .16, .08)); [m.orang(7.6 + i * .8, 0, -1.6, hsv(i * .37, .5, .4)) for i in range(3)]; rak(m, 5.2, 9.2, 1.5, 3, -4.2, r, 1)
        for i in range(6): x = .7 + i * .82; m.ball('lentera', (x, 2.72, .32), .21, (1, .16, .06), (1, 1.35, 1)); m.box('gelap', x - .1, x + .1, 2.98, 3.03, .22, .42); m.box('gelap', x - .1, x + .1, 2.41, 2.46, .22, .42)
        m.box('film', 8.0, 9.2, .95, 1.75, .02, .06, (.95, .9, .8)); m.box('film', 8.08, 8.6, 1.02, 1.68, .06, .07, (.7, .25, .08))
    if k == 2:   # butik
        kotak('panel', (.10, .10, .11), (.05, .05, .055), (.62, .6, .57), (.9, .89, .87)); etalase(.3, 5.9, .25, nx=2); etalase(7.6, 9.3, .25, nx=1); [m.ball('lampu', (.7 + i * .7, hg - .08, -1 - (i % 2)), .07, (20, 17, 13)) for i in range(13)]; m.box('dalam', .3, 5.9, 0, .25, -1.8, -.15, (.9, .9, .9))
        for i in range(5): x = .95 + i * 1.08; c = [(.02, .02, .02), (.75, .7, .62), (.45, .05, .08), (.1, .14, .25), (.8, .8, .78)][i]; m.orang(x, .25, -.85, c, 1.04); m.ball('warna', (x, .25 + 1.65, -.85), .13, (.85, .83, .8), (1, 1.2, 1)); m.ball('warna', (x, .95, -.85), .26, c, (1, 1.5, .7))
        for i in range(12): m.box('warna', 1 + i * .32, 1.24 + i * .32, 1.0, 1.75, -3.2, -2.9, hsv(r.random(), .3, .6))
        m.box('lampu', .3, 9.3, 2.6, 2.66, -4.45, -4.4, (3, 2.7, 2.2)); m.orang(8.3, 0, -2, (.2, .2, .22))
    if k == 3:   # toko obat: barang meluber ke trotoar
        kotak('panel', (.95, .78, .06), (.93, .08, .05), dal=(1, 1, 1)); lampu((4, 4, 3.8), 9, (-.6, -1.8, -3.2)); [rak(m, .3 + i * 1.6, 1.75 + i * 1.6, .12, 5, -.3 - .5 * (i % 2), r, 1) for i in range(6) if i != 3]; rak(m, .2, 9.4, .1, 8, -4.2, r, 1); [m.box('film', .4 + i * 1.12, 1.35 + i * 1.12, 2.45, 3.05, -.08, -.06, [(.95, .1, .06), (1, .85, .1), (.05, .4, .85), (1, 1, 1)][i % 4]) for i in range(8)]; [m.box('film', .55 + i * 1.12, 1.2 + i * 1.12, 2.65, 2.85, -.06, -.05, [(1, .9, .1), (.9, .05, .05), (1, 1, 1), (.9, .1, .1)][i % 4]) for i in range(8)]; m.orang(5.6, 0, -1.2, (.9, .9, .92)); m.orang(5.0, 0, -2.1, (.4, .2, .3)); m.box('neon', .1, w - .1, hg + .06, hg + .11, .1, .15, (3, .3, .2))
    if k == 4:   # pusat gim
        kotak('panel', (.16, .05, .28), (.04, .02, .08), (.1, .1, .14), (.2, .1, .35)); etalase(.3, 3.4, nx=2); etalase(6.2, 9.3, nx=2)
        for q in range(2):
            for i in range(9): x = .5 + i * 1.0; z = -1.0 - q * 1.7; c = hsv(i * .13 + q * .4, .75, 1); m.box('warna', x, x + .82, 0, .85, z - .8, z, tuple(np.array(c) * .8)); m.box('warna', x, x + .82, 1.7, 2.05, z - .8, z, tuple(np.array(c) * .8)); m.box('lampu', x + .06, x + .76, 1.62, 1.68, z - .7, z - .1, (7, 6.5, 6)); m.box('neon', x, x + .82, 1.7, 1.75, z, z + .02, tuple(np.array(c) * 4)); [m.ball('warna', (x + .15 + .16 * j, 1.0 + .08 * (j % 2), z - .35), .11, hsv(r.random(), .5, .95)) for j in range(4)]
        for i in range(6): c = [(4, .4, 2.2), (.3, 2.2, 4), (4, 2.2, .3)][i % 3]; m.box('neon', .2 + i * .06, w - .2 - i * .06, hg - .06 - i * .09, hg - .03 - i * .09, -.3 - i * .5, -.26 - i * .5, c)
        m.orang(4.8, 0, -.6, (.1, .1, .12)); m.orang(4.2, 0, -1.4, (.5, .1, .3))
    if k == 5:   # pintu gulung tertutup
        kotak('beton', (.6, .6, .6), (.3, .3, .3)); y = 0
        while y < hg: m.tube('seng', (.25, y + .04, -.12), (6.3, y + .04, -.12), .05, n=8); m.tube('seng', (6.6, y + .04, -.12), (9.35, y + .04, -.12), .05, n=8); y += .085
        m.box('beton', 6.3, 6.6, 0, hg, -.2, .02); g = r
        for q, (x, y, s) in enumerate(((1.1, 1.1, .7), (3.1, 1.2, .8), (5.0, 1.0, .5), (7.6, 1.0, .5))): m.txt.append((['KAZE', 'スピード', '夜風', 'NEO7'][q], x + .4, y, -.055, s, hsv(.15 + q * .23, .7, .55), 'warna'))
        m.box('logam', 6.35, 6.55, 1.2, 1.5, .02, .1); [m.box('film', 7 + i * .5, 7.4 + i * .5, 1.9, 2.45, -.05, -.04, hsv(r.random(), .4, .7)) for i in range(4)]
    if k == 6:   # kafe
        kotak('bata', (1, 1, 1), (.10, .07, .05), (.45, .3, .2), (.55, .4, .3)); etalase(.4, 6.0, .7, nx=5); m.box('kayu', .3, 6.1, 0, .7, -.25, .02, (.33, .19, .1)); etalase(6.5, 7.8, .05, nx=1, fr='kayu'); etalase(8.0, 9.2, .7, nx=2); m.box('kayu', 7.9, 9.3, 0, .7, -.25, .02, (.33, .19, .1)); [(m.tube('gelap', (.9 + i * .95, hg, -1.2), (.9 + i * .95, 2.45, -1.2), .01), m.ball('lampu', (.9 + i * .95, 2.38, -1.2), .10, (14, 8, 3.4)), m.ball('gelap', (.9 + i * .95, 2.5, -1.2), .19, e=(1, .5, 1))) for i in range(9)]; [m.orang(1.3 + i * 1.3, -.25, -1.5 - .5 * (i % 2), hsv(r.random(), .4, .5)) for i in range(5)]; [m.box('kayu', .9 + i * 1.3, 1.6 + i * 1.3, .72, .77, -1.3, -.7, (.4, .24, .13)) for i in range(4)]; rak(m, 6.2, 9.3, 1.2, 4, -4.2, r, .5); m.box('warna', 6.2, 9.3, 0, 1.1, -3.2, -2.7, (.2, .12, .08))
        for i in range(9): m.box('kain2', .3 + i * .65, .95 + i * .65, 2.85, 3.02, .1, .75, (.75, .72, .66) if i % 2 else (.10, .22, .17))
    if k == 7:   # lobi kantor
        kotak('marmer', (.75, .74, .72), (.45, .44, .43), (.7, .69, .67), (.72, .66, .58), 6); etalase(.4, 9.2, .06, nx=6, fr='aluminium'); lampu((2.6, 2.3, 1.9), 8, (-.8, -2.2, -3.8, -5), .3); m.box('marmer', 3.2, 6.4, 0, 1.1, -4.4, -3.8, (.5, .48, .46)); m.box('lampu', .5, 9.1, 2.3, 2.36, -5.95, -5.9, (3, 2.4, 1.6)); m.orang(4.8, .1, -4.6, (.1, .12, .2)); [m.box('gelap', 7.2 + i * .9, 7.9 + i * .9, 0, 2.3, -5.95, -5.9) for i in range(2)]; [m.ball('daun', (.9, 1.0 + .3 * i, -1.2), .34 - .05 * i) for i in range(4)]
    if k == 8:   # dinding gang
        m.box('beton', 0, w, 0, h, -.25, 0, (.7, .7, .7)); m.box('logam', 1.0, 2.0, 0, 2.15, 0, .05, (.4, .42, .42)); m.ball('logam', (1.85, 1.05, .08), .04); m.box('lampu', 1.3, 1.7, 2.35, 2.47, .02, .16, (5, 4.4, 3.4))
        for i in range(3): m.box('plastik', 2.6 + i * .5, 3.0 + i * .5, 1.2, 1.75, 0, .16); m.ball('gelap', (2.8 + i * .5, 1.52, .16), .13, e=(1, 1, .15))
        for x, d in ((2.35, .06), (5.0, .10), (8.9, .07)): m.tube('pipa', (x, 0, d + .03), (x, h, d + .03), d)
        for q in range(2): x = 5.7 + q * 1.15; c = [(.85, .06, .05), (.88, .88, .9)][q]; m.box('panel', x, x + 1.05, .08, 1.95, 0, .6, c); m.box('lampu', x + .08, x + .97, .95, 1.85, .60, .605, (1.4, 1.45, 1.5)); [m.box('warna', x + .11 + i * .105, x + .18 + i * .105, 1.0 + j * .29, 1.2 + j * .29, .61, .64, hsv(r.random(), .85, .8)) for i in range(8) for j in range(3)]; m.box('gelap', x + .15, x + .9, .25, .5, .6, .61)
        ac(m, 4.1, .1, .1); m.box('kardus', 8.0, 8.6, 0, .45, 0, .4); m.box('kardus', 8.1, 8.55, .45, .8, .05, .4); m.tube('logam', (0, 3.3, .22), (w, 3.3, .22), .17)
    if k == 9:   # toko sepatu
        kotak('logamg', (1, 1, 1), (.03, .03, .035), (.25, .25, .26), (.16, .16, .17)); etalase(.3, 4.4, .1, nx=1); etalase(6.4, 9.3, .1, nx=1)
        for j in range(6):
            y = .35 + j * .44; m.box('lampu', .3, 9.3, y - .05, y - .03, -4.2, -4.15, (3.4, 3.6, 4)); m.box('warna', .3, 9.3, y - .03, y, -4.5, -4.1, (.8, .8, .8)); [(m.ball('warna', (.5 + i * .42, y + .07, -4.2), .13, hsv(r.random(), .8 * r.random(), .3 + .7 * r.random()), (1.1, .5, .8))) for i in range(21)]
        [m.box('warna', 1 + i * 2.3, 2.2 + i * 2.3, 0, .55, -1.8, -1.2, (.85, .85, .85)) for i in range(4)]; [m.ball('warna', (1.3 + i * .55, .65, -1.45), .16, hsv(r.random(), .8, .8), (1.2, .5, .7)) for i in range(15)]; [m.box('lampu', .5 + i * 1.1, .56 + i * 1.1, hg - .09, hg - .05, -3.6, -.4, (5, 5.2, 5.6)) for i in range(8)]; m.orang(5.2, 0, -1.4, (.08, .08, .1)); m.orang(3.0, 0, -2.6, (.7, .3, .1))
    if k == 10:  # tangga masuk gedung + papan penyewa
        m.box('keramik', 0, w, 0, h, -.25, 0, (.55, .55, .58)) if False else None; dinding(m, 'keramik2', [(3.2, 6.2, 0, 2.7)], 0, w, 0, h, c=(.6, .6, .62)); [m.box('beton', 3.2, 6.2, i * .18, i * .18 + .18, -.4 - i * .28, -.12 - i * .28, (.8, .8, .8)) for i in range(14)]; m.box('dalam', 3.1, 3.2, 0, 4, -4.5, 0, (.75, .6, .45)); m.box('dalam', 6.2, 6.3, 0, 4, -4.5, 0, (.75, .6, .45)); m.box('dalam', 3.2, 6.2, 2.7, 2.75, -4.5, 0, (.8, .8, .8)); [m.box('lampu', 4.4, 5.0, 2.62, 2.68, -.9 - i * 1.2, -.6 - i * 1.2, (6, 4.6, 3)) for i in range(3)]; m.box('dalam', 3.2, 6.2, 0, 4, -4.6, -4.5, (.7, .5, .35))
        for j in range(8): c = hsv(.02 + j * .13, .85, .95); m.box('film2', 6.75, 8.9, .55 + j * .39, .9 + j * .39, 0, .14, c); m.txt.append((['酒場 月', 'カラオケ', '焼鳥', 'BAR 夜', '麻雀', '占い', 'まんが', 'スナック'][j], 7.82, .62 + j * .39, .15, .25, (1, 1, 1) if j % 3 else (.05, .05, .05), 'teks'))
        m.box('film2', .5, 2.7, .7, 2.6, 0, .1, (.95, .9, .82)); m.box('film2', .7, 2.5, 1.5, 2.45, .1, .11, (.65, .12, .08)); m.box('neon', 3.1, 6.3, 2.78, 2.84, .02, .08, (.4, 1.6, 4))
    if k == 11:  # garasi
        m.box('beton', 0, w, 2.6, h, -.25, 0, (.8, .8, .8)); m.box('beton', 0, .5, 0, h, -.3, .05); m.box('beton', 9.1, w, 0, h, -.3, .05); m.box('dalam', 0, w, 0, h, -7, -6.9, (.5, .5, .5)); m.box('dalam', 0, w, 2.58, 2.6, -7, 0, (.5, .5, .5)); m.box('dalam', 0, w, -.02, 0, -7, 0, (.3, .3, .3)); [m.box('lampu', .8 + i * 2.2, 2.4 + i * 2.2, 2.5, 2.55, -1.5 - q * 2, -1.4 - q * 2, (4, 4.4, 4.2)) for i in range(4) for q in range(3)]; [m.box('film', i * .8, i * .8 + .4, 2.62, 2.85, .0, .02, (.95, .75, .05)) for i in range(12)]; [m.box('film', i * .8 + .4, i * .8 + .8, 2.62, 2.85, .0, .02, (.03, .03, .03)) for i in range(12)]
        for i in range(2): x = 1.5 + i * 3.6; c = [(.7, .7, .72), (.12, .14, .2)][i]; m.box('warna', x, x + 1.75, .3, .95, -4, -3.8, c); m.ball('warna', (x + .87, 1.0, -4.2), .8, c, (1, .55, 1)); [m.box('neon', x + q, x + q + .3, .7, .8, -3.8, -3.79, (3, .1, .05)) for q in (.1, 1.35)]
        m.txt.append(('P', 8.3, 3.05, .03, .8, (1, 1, 1), 'teks'))
    if k == 12:  # butik mewah: marmer hitam, bingkai emas
        kotak('marmer', (.06, .06, .065), (.02, .02, .022), (.5, .46, .4), (.86, .80, .70)); m.box('emas', .1, w - .1, hg + .10, hg + .15, -.05, .14); m.box('emas', .1, w - .1, h - .10, h - .05, -.05, .14)
        for a, b in ((.45, 3.3), (6.3, 9.15)):
            etalase(a, b, .55, nx=1, fr='emas'); m.box('marmer', a - .1, b + .1, 0, .55, -.3, .04, (.06, .06, .065)); m.box('dalam', a, b, .5, hg, -1.7, -1.6, (.95, .84, .66)); m.box('lampu', a + .1, b - .1, hg - .12, hg - .08, -1.4, -.4, (5.5, 4.4, 2.9)); m.box('emas', a + .9, a + 1.95, .55, 1.15, -1.2, -.6); m.box('warna', a + 1.05, a + 1.8, 1.15, 1.65, -1.05, -.75, (.45, .10, .06)); m.tube('emas', (a + 1.2, 1.65, -.9), (a + 1.42, 1.95, -.9), .02); m.tube('emas', (a + 1.65, 1.65, -.9), (a + 1.42, 1.95, -.9), .02); m.orang(a + 2.4, .55, -1.1, (.78, .74, .66), 1.02)
        etalase(3.9, 5.7, .05, nx=2, fr='emas'); m.orang(3.62, 0, .25, (.02, .02, .025), 1.05); lampu((3.4, 2.7, 1.8), 6, (-2.2, -3.4), .25); m.box('lampu', 3.9, 5.7, 1.4, 2.6, -4.4, -4.35, (2.2, 1.7, 1)); [m.box('emas', x - .03, x + .03, 0, hg, -.1, .10) for x in (.3, 3.45, 3.75, 5.85, 6.15, 9.3)]
    if k == 13:  # perhiasan: batu putih, etalase kecil
        kotak('marmer', (.88, .86, .82), (.55, .50, .42), (.6, .57, .52), (.10, .12, .20)); m.box('marmer', .2, 3.7, 0, hg, -.3, 0, (.88, .86, .82)); m.box('marmer', 5.9, 9.4, 0, hg, -.3, 0, (.88, .86, .82))
        for x in (.55, 1.65, 2.75, 6.25, 7.35, 8.45): m.box('emas', x - .06, x + .81, 1.0, 1.98, -.05, .06); m.box('lampu', x, x + .75, 1.06, 1.92, .055, .065, (2.6, 2.7, 2.9)); m.ball('warna', (x + .37, 1.32, .08), .17, (.05, .10, .30), (1, 1.1, .5)); m.ball('lampu', (x + .37, 1.30, .17), .035, (9, 9, 10)); m.box('emas', x + .05, x + .70, 2.12, 2.16, 0, .16); m.box('lampu', x + .1, x + .65, 2.10, 2.12, .02, .14, (7, 5.6, 3.6))
        etalase(3.95, 5.7, .05, nx=2, fr='emas'); lampu((4, 3.6, 2.9), 7, (-1, -2.6), .2); m.ball('lampu', (4.8, 2.4, -2.2), .42, (5, 4.2, 3), (1, .8, 1)); m.box('warna', 1, 8.6, 0, .95, -3.2, -2.6, (.75, .72, .66)); m.orang(6.6, 0, -3.4, (.05, .05, .07)); m.box('batu', 0, w, 0, .35, -.3, .08)
    if k == 14:  # pintu department store
        kotak('batu', (1, 1, 1), (.35, .06, .06), (.66, .62, .56), (.92, .86, .76), 6); etalase(.5, 9.1, .05, nx=8, fr='emas'); m.box('emas', .3, 9.3, 2.42, 2.5, -.16, .04)
        for q in range(3): x = 2 + q * 2.8; [m.ball('lampu', (x + math.cos(a) * .45, hg - .5 - .15 * (i % 2), -2 + math.sin(a) * .45), .075, (9, 7, 4.6)) for i, a in enumerate(np.arange(0, 6.2, .785))]; m.tube('emas', (x, hg - .1, -2), (x, hg - .6, -2), .03)
        lampu((3.6, 3.1, 2.3), 8, (-1, -3.2, -4.8), .35); [m.box('warna', .7 + i * 1.5, 1.8 + i * 1.5, 0, 1.0, -3.6, -2.9, (.88, .86, .82)) for i in range(6)]; [m.ball('warna', (.9 + i * .42, 1.12, -3.2), .11, hsv(r.random(), .6, .7), (.7, 1.3, .7)) for i in range(20)]
        for i in range(5): m.orang(1.2 + i * 1.8, 0, -1.6 - r.random() * 1.5, hsv(r.random(), .4, .5))
        for x in (.0, 9.6): m.box('kain2', x - .32, x + .32, .9, 3.6, .10, .14, (.55, .05, .06)); m.box('emas', x - .36, x + .36, 3.6, 3.66, .06, .18)
    if k == 15:  # kafe-patiseri: tenda hijau, pot tanaman
        kotak('kayu', (.10, .22, .17), (.06, .14, .11), (.5, .36, .24), (.85, .74, .58)); etalase(.4, 5.6, .75, nx=4, fr='kayu'); m.box('kayu', .3, 5.7, 0, .75, -.2, .03, (.10, .22, .17)); etalase(6.0, 7.2, .05, nx=1, fr='kayu'); etalase(7.5, 9.2, .75, nx=2, fr='kayu'); m.box('kayu', 7.4, 9.3, 0, .75, -.2, .03, (.10, .22, .17)); lampu((3.2, 2.1, 1.1), 6, g=.2)
        rak(m, .5, 5.5, .8, 3, -.5, r, .7); m.box('lampu', .5, 5.5, 1.95, 2.0, -.7, -.5, (6, 4.6, 2.8)); [m.ball('lampu', (.8 + i * .9, 2.45, -1.2), .09, (12, 8, 4)) for i in range(10)]; m.orang(3, 0, -1.8, (.9, .9, .88)); m.orang(8.4, 0, -1.1, hsv(.6, .5, .5)); m.box('kayu', .2, 9.4, 1.9, 3.0, -4.4, -4.3, (.35, .2, .1))
        for i in range(17): m.box('kain2', .3 + i * .53, .3 + (i + 1) * .53, 2.72 + .02 * (i % 2), 2.98, .1, .85, (.88, .85, .78) if i % 2 else (.07, .25, .18))
        for x in (5.85, 7.35): m.box('warna', x - .2, x + .2, 0, .42, .06, .46, (.35, .16, .09)); [m.ball('daun', (x + r.normal(0, .06), .62 + j * .2, .26 + r.normal(0, .05)), .26 - .045 * j, n=8) for j in range(4)]
    return m, w, h, 0

# ---------- bahan & pemotretan ----------
def bahan(mode):
    D = bpy.data.materials; O = {}
    def mk(n, base, rough=.6, met=0., emis=None, tex=None, sk=1., bump=0.):
        a = D.new(n + mode); a.use_nodes = True; t = a.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']; at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = (*base, 1); L.new(at.outputs[0], mx.inputs[7]); col = mx.outputs[2]; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = met; co = N.new('ShaderNodeTexCoord')
        if tex:
            if tex == 'keramik': q = N.new('ShaderNodeTexBrick'); q.offset = .5; q.inputs['Scale'].default_value = 1; q.inputs['Brick Width'].default_value = .2; q.inputs['Row Height'].default_value = .1; q.inputs['Mortar Size'].default_value = .006; q.inputs['Color1'].default_value = (1, 1, 1, 1); q.inputs['Color2'].default_value = (.80, .80, .80, 1); q.inputs['Mortar'].default_value = (.35, .35, .35, 1)
            elif tex == 'bata': q = N.new('ShaderNodeTexBrick'); q.inputs['Scale'].default_value = 1; q.inputs['Brick Width'].default_value = .2; q.inputs['Row Height'].default_value = .068; q.inputs['Mortar Size'].default_value = .007; q.inputs['Color1'].default_value = (1, 1, 1, 1); q.inputs['Color2'].default_value = (.5, .45, .45, 1); q.inputs['Mortar'].default_value = (.8, .9, 1, 1)
            else: q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sk; q.inputs['Detail'].default_value = 6
            mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(-90), 0, 0) if tex in ('keramik', 'bata') else (0, 0, 0); mp.inputs['Scale'].default_value = (1, 1, 1) if tex in ('keramik', 'bata') else (1, 1, .28); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], q.inputs['Vector']); m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1; L.new(col, m2.inputs[6])
            if tex in ('keramik', 'bata'): L.new(q.outputs['Color'], m2.inputs[7])
            else: rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .32; rp.color_ramp.elements[0].color = (.42, .40, .37, 1); rp.color_ramp.elements[1].position = .62; L.new(q.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], m2.inputs[7])
            col = m2.outputs[2]
            if tex in ('keramik', 'bata'): bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .01; L.new(q.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
        L.new(col, b.inputs['Base Color'])
        if emis is not None and mode == 'glow': L.new(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
        O[n] = a; return a, b
    mk('keramik', (.62, .63, .62), .35, tex='keramik'); mk('keramik2', (.50, .43, .36), .45, tex='keramik'); mk('keramik3', (.60, .52, .41), .4, tex='keramik'); mk('bata', (.30, .13, .09), .8, tex='bata'); mk('beton', (.46, .45, .43), .85, tex='noise', sk=1.1); mk('panel', (.95, .95, .95), .45); mk('marmer', (.9, .9, .9), .2, tex='noise', sk=2.5); mk('batu', (.66, .60, .50), .8, tex='noise', sk=1.6); mk('emas', (.80, .56, .24), .28, .9); mk('kayu', (.9, .9, .9), .55, tex='noise', sk=6)
    for n, c, q, e in (('logam', (.42, .43, .44), .4, .7), ('logamt', (.70, .71, .72), .35, .6), ('logamg', (.055, .055, .06), .35, .6), ('aluminium', (.62, .64, .66), .3, .85), ('bingkai', (.22, .22, .23), .4, .6), ('gelap', (.025, .025, .028), .5, .2), ('seng', (.40, .42, .43), .45, .5), ('pipa', (.36, .35, .33), .6, .1), ('plastik', (.70, .70, .67), .5, 0)): mk(n, c, q, e, tex='noise' if n in ('seng', 'pipa', 'logam') else None, sk=1.5)
    mk('kacag', (.03, .05, .07), .08, .3); mk('dalam', (.9, .9, .9), .8); mk('warna', (.9, .9, .9), .5); mk('kain', (.9, .9, .9), .9, emis=.42); mk('kain2', (.9, .9, .9), .9); mk('kardus', (.42, .28, .15), .9); mk('daun', (.05, .16, .04), .7); mk('noren', (1, 1, 1), .9); mk('film', (1, 1, 1), .5, emis=.35); mk('film2', (1, 1, 1), .4, emis=1.3); mk('kertas', (1, 1, 1), .8, emis=1.1); mk('lentera', (1, 1, 1), .7, emis=2.2); mk('teks', (1, 1, 1), .5, emis=1.6)
    mk('lampu', (.9, .9, .9), .5, emis=3.2); mk('neon', (.35, .35, .35), .4, emis=2.2)
    a = D.new('kaca' + mode); a.use_nodes = True; t = a.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.015, .022, .028, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = .62 if mode == 'dasar' else .0; O['kaca'] = a
    if mode == 'topeng':
        for n in O: a = D.new(n + 'tp'); a.use_nodes = True; t = a.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); v = 1 if n in ('kaca', 'kacag') else 0; e.inputs[0].default_value = (v, v, v, 1); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); O[n] = a
    if mode == 'relief':                              # R,G = arah permukaan kanan/atas, B = kedalaman -1,2..+0,4 m (untuk normal map & parallax)
        for n in O:
            src = O[n].node_tree.nodes if O[n].use_nodes else []; tex = next((q for q in src if q.type == 'TEX_BRICK'), None); a = D.new(n + 'rl'); a.use_nodes = True; t = a.node_tree; t.nodes.clear(); N, L = t.nodes, t.links; g = N.new('ShaderNodeNewGeometry'); nr = g.outputs['Normal']
            if tex or n in ('beton', 'seng', 'kain'):
                co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(-90), 0, 0) if tex else (0, 0, 0); L.new(co.outputs['Object'], mp.inputs[0]); q = N.new('ShaderNodeTexBrick' if tex else 'ShaderNodeTexNoise'); L.new(mp.outputs[0], q.inputs['Vector'])
                if tex: q.offset = tex.offset; [setattr(q.inputs[k], 'default_value', tex.inputs[k].default_value) for k in ('Scale', 'Brick Width', 'Row Height', 'Mortar Size')]
                else: q.inputs['Scale'].default_value = 7; q.inputs['Detail'].default_value = 5
                bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8 if tex else .35; bp.inputs['Distance'].default_value = .015; bp.invert = bool(tex); L.new(q.outputs[1], bp.inputs['Height']); nr = bp.outputs[0]
            sn, sp = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeSeparateXYZ'); L.new(nr, sn.inputs[0]); L.new(g.outputs['Position'], sp.inputs[0]); cb = N.new('ShaderNodeCombineXYZ')
            for i, (sk, k, m_, c_) in enumerate(((sn, 0, .5, .5), (sn, 2, .5, .5), (sp, 1, -.625, .75))): ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.use_clamp = True; L.new(sk.outputs[k], ma.inputs[0]); ma.inputs[1].default_value = m_; ma.inputs[2].default_value = c_; L.new(ma.outputs[0], cb.inputs[i])
            e = N.new('ShaderNodeEmission'); L.new(cb.outputs[0], e.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0]); O[n] = a
    return O
def potret(jenis, k, out):
    m, w, h, tilt = (upper if jenis == 'u' else toko)(k); R = (512, 512) if jenis == 'u' else (1024, 512); fnt = bpy.data.fonts.load(FONT + '/MPLUS1p-ExtraBold.ttf') if m.txt and FONT else None
    for mode in MODE:
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = {'dasar': 20, 'glow': 40, 'topeng': 4, 'relief': 10}[mode]; s.cycles.max_bounces = 3; s.cycles.use_denoising = mode in ('dasar', 'glow'); s.view_settings.view_transform = 'Raw' if mode == 'relief' else 'Standard'; s.render.film_transparent = False; O = bahan(mode); par = bpy.data.collections.new('mod'); fnt = bpy.data.fonts.load(FONT + '/MPLUS1p-ExtraBold.ttf') if m.txt and FONT else None
        for mt, v in m.v.items():
            me = bpy.data.meshes.new(mt); me.from_pydata([(x, -z, y) for x, y, z in v], [], m.f[mt]); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(m.c[mt], 'f4'), np.ones(len(v), 'f4')].ravel()); me.materials.append(O[mt]); o = bpy.data.objects.new(mt, me); par.objects.link(o)
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for tx, x, y, z, sz, c, mt in m.txt:
            cu = bpy.data.curves.new('t', 'FONT'); cu.body = tx; cu.size = sz; cu.align_x = 'CENTER'; cu.extrude = .004; cu.font = fnt or cu.font; a = O[mt].copy(); a.name = 'tx'; 
            if mode in ('dasar', 'glow'): [setattr(n, 'layer_name', '') for n in a.node_tree.nodes if n.type == 'VERTEX_COLOR']; mix = [n for n in a.node_tree.nodes if n.type == 'MIX'][0]; [a.node_tree.links.remove(l) for l in list(mix.inputs[7].links)]; mix.inputs[7].default_value = (*c, 1)
            cu.materials.append(a); o = bpy.data.objects.new('t', cu); o.location = (x, -z, y); o.rotation_euler = (math.pi / 2, 0, 0); par.objects.link(o)
        ny = (-1, 0, 1) if jenis == 'u' else (0,)
        for i in (-1, 0, 1):
            for j in ny: e = bpy.data.objects.new('i', None); e.instance_type = 'COLLECTION'; e.instance_collection = par; e.location = (i * w, 0, j * h); s.collection.objects.link(e)
        t = math.radians(tilt); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; co.rotation_euler = (math.pi / 2 + t, 0, 0); co.location = (w / 2, -40 * math.cos(t), h / 2 - 40 * math.sin(t)); s.render.resolution_x = R[0]; s.render.resolution_y = round(R[0] * h * math.cos(t) / w); cam.ortho_scale = max(w, h * math.cos(t)) if s.render.resolution_y > R[0] else w
        wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']
        if mode == 'dasar':
            N, L = wd.node_tree.nodes, wd.node_tree.links; g = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); rp = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; L.new(g.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], rp.inputs[0]); q = rp.color_ramp; q.elements[0].color = (.95, .86, .74, 1); q.elements[1].color = (.30, .36, .46, 1); e = q.elements.new(.5); e.color = (.62, .62, .64, 1); L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .95
            for p, en, c, sz in (((w * .2, -7, h * -.25), 420, (1, .88, .72), 3), ((w * 1.1, -9, h * 1.0), 260, (.8, .88, 1), 5)): l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.size = sz; l.color = c; o = bpy.data.objects.new('l', l); o.location = p; s.collection.objects.link(o); from mathutils import Vector; o.rotation_euler = (Vector((w / 2, 0, h / 2)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        else: bg.inputs[0].default_value = (0, 0, 0, 1); bg.inputs[1].default_value = 0
        s.render.image_settings.file_format = 'PNG'; s.render.filepath = f'{out}/{jenis}{k:02d}_{mode}.png'; bpy.ops.render.render(write_still=True)
    print('jadi', jenis, k, flush=True)
if __name__ == '__main__':
    out, j = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    MODE = sys.argv[4].split(',') if len(sys.argv) > 4 else ('dasar', 'glow', 'topeng', 'relief')
    for k in map(int, sys.argv[3].split(',')): potret(j, k, out)
