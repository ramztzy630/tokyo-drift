"""Sintesis flat-six 4.0 NA: ledakan per silinder -> header -> peredam -> ujung knalpot, plus intake, turbulensi, dan mekanis.
Tiap titik putaran jadi loop mulus (gas dan lepas gas). Hasil: model/suara.bin = [u32 panjang json][json][int16...] di-deflate."""
import numpy as np, json, zlib, sys, os
from scipy.signal import lfilter, butter, sosfilt
SR = 30000; R = np.random.default_rng(911); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = [0, 1, 0, 1, 0, 1]; AMP = np.array([1, .93, 1.05, .97, .95, 1.06]); PIPA = np.array([.62, .66, .58, .71, .64, .60])   # urutan nyala selang-seling antar bank
def res(x, f, q, g=1.):
    w = 2 * np.pi * f / SR; r = np.exp(-w / (2 * q)); return lfilter([g * (1 - r)], [1, -2 * r * np.cos(w), r * r], x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, min(b, SR * .47)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * .47), fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def comb(x, D, g, damp):      # pantulan ujung pipa: tunda + redam nada tinggi
    D = max(2, int(round(D))); b = np.zeros(D + 2); a = np.zeros(D + 2); b[0] = 1; b[1] = -damp; a[0] = 1; a[1] = -damp; a[D] += g * (1 - damp); return lfilter(b, a, x)
def loop(rpm, load, dur):
    cyc = 120 / rpm; nc = max(4, round(dur / cyc)); n = int(round(nc * cyc * SR)); t = np.arange(n) / n * nc            # fase dalam siklus (720 derajat)
    jit = np.interp(t, np.arange(nc + 1), np.r_[(j := R.normal(0, .0016 + .004 * (rpm < 1500), nc)), j[:1]]); t2 = t + jit; ex = np.zeros((2, n)); tur = np.zeros(n); inn = np.zeros(n)
    for c in range(6):
        ph = (t2 - c / 6) % nc; k = ph.astype(int) % nc; f = (ph % 1) * 720; var = 1 + R.normal(0, .035 + .10 * (1 - load), nc)[k]
        w = 34 + 26 * load; p = (np.exp(-f / w) - np.exp(-f / (5 + 9 * (1 - load)))) * (f < 420); p2 = .32 * np.exp(-((f - 150) / 46) ** 2)          # letupan awal lalu dorongan piston
        s = (p + p2) * AMP[c] * var * (.30 + .70 * load); D = 2 * PIPA[c] / 520 * SR; s3 = np.tile(s, 3); s3 = comb(s3, D, .52, .35); ex[BANK[c]] += s3[2 * n:]
        tur += s * np.exp(-f / 70); inn += -np.exp(-((f - 250) / 62) ** 2) * AMP[(c + 2) % 6] * var * (.12 + .88 * load)
    T3 = lambda x: np.tile(x, 3); N = lambda: T3(R.normal(0, 1, n)); hi = rpm / 9000
    e = T3(ex[0]) * 1.0 + np.roll(T3(ex[1]), int(.0003 * SR)) * .95; e -= e.mean(); e = comb(e, 2 * 1.55 / 480 * SR, .38, .5)                          # kolektor ke peredam
    drv = 1.1 + 1.9 * load + 1.2 * hi; e = np.tanh(e / (np.std(e) + 1e-9) * drv * .55); e -= e.mean()
    b = .75 * e + 1.25 * res(e, 118, 1.8) * 6 + 1.0 * res(e, 265, 2.4) * 8 + .8 * res(e, 560, 2.6) * 9 + (.35 + .65 * hi) * res(e, 1180, 3) * 10 + (.2 + .9 * hi) * load * res(e, 2350, 3) * 10
    f3 = res(T3(ex[0] + ex[1]) - np.mean(ex[0] + ex[1]), rpm / 20, 9); b = b / np.std(b) + f3 / np.std(f3) * (.25 + .65 * hi)                              # nada pembakaran tidak boleh hilang di garis merah
    m = b / np.std(b); jerit = hp(np.tanh((m + .35) * (1.5 + 2.2 * load)), 600); jerit = jerit + .9 * res(jerit, 1450 + 500 * hi, 2.2) * 6 + .7 * res(jerit, 2900, 2.5) * 6; b = m + jerit / np.std(jerit) * (.16 + .46 * load) * (.35 + .75 * hi)      # harmonik logam di putaran tinggi
    i = T3(inn); i -= i.mean(); i = np.tanh(i / (np.std(i) + 1e-9) * .9); i = .5 * res(i, 210, 3) * 9 + .8 * res(i, 430, 3.2) * 10 + (.3 + hi) * res(i, 870, 3.5) * 11 + hi * res(i, 1750, 4) * 10
    env = T3(tur / (tur.max() + 1e-9)); tb = bp(N(), 700, 7000) * env ** .8 * (.25 + .9 * load) * (.4 + .8 * hi)
    me = bp(N(), 2500, 9000) * (T3(np.sin(2 * np.pi * t * 12) > .72) * 1.) * .10 * (1 + 1.2 * hi) + .035 * hi * np.sin(2 * np.pi * T3(t) * 0) ; tt = np.arange(3 * n) / n * nc
    wh = .055 * hi ** 1.5 * (np.sin(2 * np.pi * tt * 27) + .6 * np.sin(2 * np.pi * tt * 54 + 1)) * (1 + .3 * np.sin(2 * np.pi * tt * 2))                # dengung roda gigi
    x = b / np.std(b) * (.62 + .38 * load) + i / np.std(i) * (.10 + .42 * load) * (.55 + .6 * hi) + tb / (np.std(tb) + 1e-9) * (.035 + .055 * load) * (.6 + hi) + .6 * me + wh
    if load < .5: x = x + res(e, 78, 2) * 6 * .5 * max(0, 1 - hi * 2.2)
    x = hp(lp(x, 5200 + 5200 * load * (.4 + hi)), 42); x = x[2 * n:]; x /= np.std(x); x = np.tanh(x * .62) / .62                                       # kompresi halus
    return x * (.40 + .60 * load) * (.62 + .38 * hi ** .7)
def letup(k):                 # letupan saat gas dilepas / pindah gigi
    n = int(.22 * SR); t = np.arange(n) / SR; x = R.normal(0, 1, n) * np.exp(-t * (70 + 25 * k)) + np.sin(2 * np.pi * (92 + 22 * k) * t) * np.exp(-t * 30) * 1.4; x = res(x, 190 + 70 * k, 2.5) * 8 + res(x, 720 + 160 * k, 3) * 9 + .25 * hp(x, 900); return np.tanh(x / np.std(x) * .8) * np.minimum(1, t * 4000) * np.exp(-t * 9)
def periodik(f, dur, seed):   # derau yang ujungnya menyambung
    n = int(dur * SR); F = np.fft.rfftfreq(n, 1 / SR); r = np.random.default_rng(seed); X = f(F) * np.exp(2j * np.pi * r.random(len(F))); x = np.fft.irfft(X, n); return x / np.std(x)
def decit():                  # ban kering: beberapa nada gesek yang bergetar + serak
    n = int(2.4 * SR); t = np.arange(n) / n; o = np.zeros(n)
    for f0, a, m in ((742, 1, 11), (1010, .75, 14), (1385, .5, 9), (1890, .28, 17), (2420, .16, 12)):
        w = periodik(lambda F: (F < 26) * (F > .3), 2.4, int(f0)); c = round(f0 * 2.4); ph = 2 * np.pi * (c * t) + np.cumsum(w - w.mean()) * 2 * np.pi * f0 * .022 / SR; o += a * np.tanh(1.6 * np.sin(ph)) * (1 + .45 * periodik(lambda F: (F < 40) * (F > 1), 2.4, int(f0) + 1))
    return o / np.std(o) + .55 * periodik(lambda F: np.exp(-((F - 1500) / 900) ** 2), 2.4, 5)
if __name__ == '__main__':
    ON = [950, 1700, 2600, 3500, 4400, 5300, 6200, 7100, 8000, 8900]; OFF = [950, 2200, 3600, 5000, 6400, 7800, 8900]; items, raw, off = [], [], 0
    def put(k, x, **a):
        global off; q = np.clip(x * 32767, -32767, 32767).astype('<i2'); items.append(dict(k=k, o=off, n=len(q), **a)); raw.append(q.tobytes()); off += len(q)
    for k, L in (('on', ON), ('off', OFF)):
        for r in L: x = loop(r, (1. if k == 'on' else .12) if r > 1000 else (.35 if k == 'on' else .10), 1.5 if r < 1500 else 1.05); put(k, x * .22, rpm=r)
    for i in range(4): put('pop', letup(i) * .22)
    put('decit', decit() * .16); put('basah', periodik(lambda F: (F > 300) / (1 + (F / 2600) ** 2) * (1 + 1.5 * np.exp(-((F - 1100) / 500) ** 2)), 2., 9) * .2); put('gulir', periodik(lambda F: (F > 25) / (1 + (F / 210) ** 1.6), 2., 10) * .22); put('angin', periodik(lambda F: (F > 60) / (1 + (F / 520) ** 2.2), 2.3, 11) * .22)
    n = int(.6 * SR); t = np.arange(n) / SR; h = R.normal(0, 1, n) * np.exp(-t * 16); h = res(h, 85, 2) * 8 + res(h, 310, 5) * 8 + res(h, 1240, 9) * 7 + res(h, 2900, 12) * 5 + .3 * h; put('tabrak', h / np.abs(h).max() * .9)
    js = json.dumps(dict(sr=SR, items=items)).encode(); js += b' ' * (-(len(js) + 4) % 4); out = len(js).to_bytes(4, 'little') + js + b''.join(raw); z = zlib.compress(out, 9); open(ROOT + '/model/suara.bin', 'wb').write(z); print(len(items), 'potong', len(out) // 1024, 'KB ->', len(z) // 1024, 'KB')
