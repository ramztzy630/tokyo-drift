"""Sintesis mesin per mobil: ledakan per silinder -> header -> peredam -> ujung knalpot, plus intake, turbulensi, dan mekanis.
python alat/suara.py [umum|gt3rs|sf90|senna|zonda|turbos|p1 ...]. Tiap titik putaran jadi loop mulus (gas dan lepas gas).
Berkas model/suara-<id>.bin = [u32 panjang json][json][int16...] di-deflate."""
import numpy as np, json, zlib, sys, os
from scipy.signal import lfilter, butter, sosfilt
SR = 30000; R = np.random.default_rng(911); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# bank: urutan nyala selang-seling; pipa: panjang header (m); reso: (Hz, Q, kuat, kuat tambahan di putaran tinggi)
MESIN = {
  # flat-six 4.0 tanpa turbo: serak, kasar, menjerit di 9000
  'gt3rs': dict(bank=[0, 1, 0, 1, 0, 1], pipa=[.62, .66, .58, .71, .64, .60], beda=.09, jarak=.0003, limit=9000, dorong=1.55, sub=1.5, reso=[(96, 1.6, 1.1, -.5), (128, 1.8, 1.5, 0), (265, 2.4, .7, 0), (620, 2.6, 1.1, .3), (1280, 3, .9, 1.1), (2450, 3, .5, 1.4)], jerit=(1750, 3400, 1.7), garang=1.25, hisap=.46, desis=.055, gir=.055, setengah=.35),
  # V8 flat-plane twin-turbo: padat, menggeram di bawah, melengking bersih di atas, turbo meredam desis
  'sf90': dict(bank=[0, 1, 0, 1, 1, 0, 1, 0], pipa=[.70, .74, .66, .78, .72, .68, .76, .71], beda=.05, jarak=.0005, limit=8000, dorong=1.7, sub=1.8, reso=[(82, 1.6, 1.5, -.5), (150, 2, 1.3, 0), (330, 2.4, 1.9, .3), (690, 3, .7, .4), (1350, 3, .2, .4), (2500, 3.2, .12, .5)], jerit=(800, 1500, .7), garang=.35, hisap=.22, desis=.075, gir=.03, setengah=.22),
  # V8 flat-plane balap: knalpot pendek ke atas, sangat kasar dan metalik, isapan atap keras
  'senna': dict(bank=[0, 0, 1, 1, 0, 0, 1, 1], pipa=[.48, .55, .44, .58, .51, .46, .57, .50], beda=.16, jarak=.0009, limit=8300, dorong=2.3, sub=1.6, reso=[(74, 1.5, 1.2, -.4), (118, 1.8, .8, 0), (240, 2.2, 1.4, 0), (480, 2.2, 2.4, .5), (980, 2.4, 1.9, 1.2), (1900, 2.8, .7, 1.3)], jerit=(1050, 2300, 1.7), garang=1.35, hisap=.62, desis=.09, gir=.05, setengah=.60),
  # V12 6.0 balap tanpa peredam: jeritan tinggi berlapis
  'zonda': dict(bank=[0, 1] * 6, pipa=[.55, .58, .52, .60, .56, .53, .59, .57, .54, .61, .55, .58], beda=.05, jarak=.0004, limit=8000, dorong=1.9, sub=1.1, reso=[(105, 1.6, .9, -.4), (210, 2, 1.1, 0), (420, 2.6, 1.1, .2), (860, 3, 1.0, .6), (1700, 3, .7, 1.1), (3100, 3.2, .4, 1.2)], jerit=(2100, 4000, 1.9), garang=1.5, hisap=.50, desis=.05, gir=.13, setengah=.18),
  # 911 Turbo S: flat-6 twin-turbo, pipa pendek & knalpot teredam turbo: dengung rendah tebal, desis udara turbo kuat, sedikit jerit
  'turbos': dict(bank=[0, 1, 0, 1, 0, 1], pipa=[.86, .92, .82, .96, .88, .84], beda=.06, jarak=.0011, limit=7200, dorong=1.35, sub=2.3, reso=[(66, 1.6, 1.9, -.5), (108, 1.8, 2.0, -.2), (190, 2.2, 1.6, 0), (410, 2.6, .8, .2), (900, 3, .3, .5), (2100, 3, .22, .7)], jerit=(620, 1250, .5), garang=.62, hisap=.34, desis=.15, gir=.025, setengah=.42),
  # P1: V8 3.8 flat-plane twin-turbo, satu knalpot titanium pendek di tengah: gonggongan tengah berongga, sengau di atas, dengung motor listrik
  'p1': dict(bank=[0, 1, 0, 1, 1, 0, 1, 0], pipa=[.60, .66, .57, .69, .62, .59, .67, .63], beda=.11, jarak=.0007, limit=8300, dorong=2.0, sub=1.9, reso=[(88, 1.6, 1.3, -.4), (172, 2.2, 1.5, .1), (360, 2.8, .7, .1), (780, 2.8, 2.3, .8), (1500, 2.8, 1.3, .9), (2700, 3, .5, 1.0)], jerit=(1400, 2750, 1.2), garang=.85, hisap=.40, desis=.12, gir=.09, setengah=.40),
}
def res(x, f, q, g=1.):
    w = 2 * np.pi * f / SR; r = np.exp(-w / (2 * q)); return lfilter([g * (1 - r)], [1, -2 * r * np.cos(w), r * r], x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, min(b, SR * .47)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * .47), fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def comb(x, D, g, damp):      # pantulan ujung pipa: tunda + redam nada tinggi
    D = max(2, int(round(D))); b = np.zeros(D + 2); a = np.zeros(D + 2); b[0] = 1; b[1] = -damp; a[0] = 1; a[1] = -damp; a[D] += g * (1 - damp); return lfilter(b, a, x)
def loop(M, rpm, load, dur):
    nc_, pipa, L0 = len(M['bank']), M['pipa'], np.random.default_rng(3); amp = 1 + L0.normal(0, M['beda'], nc_)
    cyc = 120 / rpm; nc = max(4, round(dur / cyc)); n = int(round(nc * cyc * SR)); t = np.arange(n) / n * nc            # fase dalam siklus (720 derajat)
    jit = np.interp(t, np.arange(nc + 1), np.r_[(j := R.normal(0, .0016 + .004 * (rpm < 1500), nc)), j[:1]]); t2 = t + jit; ex = np.zeros((2, n)); tur = np.zeros(n); inn = np.zeros(n); sq = 6 / nc_
    for c in range(nc_):
        ph = (t2 - c / nc_) % nc; k = ph.astype(int) % nc; f = (ph % 1) * 720; var = 1 + R.normal(0, .035 + .10 * (1 - load), nc)[k]
        w = (34 + 26 * load) * (.55 + .45 * sq); p = (np.exp(-f / w) - np.exp(-f / (5 + 9 * (1 - load)))) * (f < 420); p2 = .32 * np.exp(-((f - 150) / 46) ** 2)          # letupan awal lalu dorongan piston
        s = (p + p2) * amp[c] * var * (.30 + .70 * load); D = 2 * pipa[c] / 520 * SR; s3 = np.tile(s, 3); s3 = comb(s3, D, .52, .35); ex[M['bank'][c]] += s3[2 * n:]
        tur += s * np.exp(-f / 70); inn += -np.exp(-((f - 250) / 62) ** 2) * amp[(c + 2) % nc_] * var * (.12 + .88 * load)
    T3 = lambda x: np.tile(x, 3); N = lambda: T3(R.normal(0, 1, n)); hi = rpm / M['limit']; tt = np.arange(3 * n) / n * nc
    e = T3(ex[0]) + np.roll(T3(ex[1]), int(M['jarak'] * SR)) * .95; e -= e.mean(); e = comb(e, 2 * 1.55 / 480 * SR, .38, .5)                          # kolektor ke peredam
    drv = (1.1 + 1.9 * load + 1.2 * hi) * M['dorong']; e = np.tanh(e / (np.std(e) + 1e-9) * drv * .55); e -= e.mean()
    b = .75 * e + sum((g + gh * hi) * (load if q > 2000 else 1) * res(e, q, Q) * (5 + Q * 1.6) for q, Q, g, gh in M['reso'])
    f3 = res(T3(ex[0] + ex[1]) - np.mean(ex[0] + ex[1]), rpm / 120 * nc_, 9); b = b / np.std(b) + f3 / np.std(f3) * (.18 + .30 * hi)                    # nada pembakaran tidak boleh hilang di garis merah
    h = res(T3(ex[0] - ex[1]), rpm / 240 * nc_, 7); b = b + h / (np.std(h) + 1e-9) * M['setengah'] * (1.1 - .6 * hi)                                       # selisih antar bank: geraman orde setengah
    m = b / np.std(b); jf, jg, jk = M['jerit']; jr = hp(np.tanh((m + .35) * (1.5 + 2.6 * load)), 600); jr = jr + .9 * res(jr, jf + 500 * hi, 2.2) * 6 + .7 * res(jr, jg, 2.5) * 6; b = m + jr / np.std(jr) * (.22 + jk * load) * (.55 + .75 * hi); b = b + bp(np.tanh(b / np.std(b) * 2.2), 1100, 4200) * M['garang'] * (.35 + .65 * load)      # serak logam + gigitan tengah (terdengar di speaker HP)
    i = T3(inn); i -= i.mean(); i = np.tanh(i / (np.std(i) + 1e-9) * .9); i = .5 * res(i, 210, 3) * 9 + .8 * res(i, 430, 3.2) * 10 + (.3 + hi) * res(i, 870, 3.5) * 11 + hi * res(i, 1750, 4) * 10
    env = T3(tur / (tur.max() + 1e-9)); tb = bp(N(), 700, 7000) * env ** .8 * (.25 + .9 * load) * (.4 + .8 * hi)
    me = bp(N(), 2500, 9000) * (T3(np.sin(2 * np.pi * t * 12) > .72) * 1.) * .10 * (1 + 1.2 * hi)
    wh = M['gir'] * hi ** 1.5 * (np.sin(2 * np.pi * tt * 27) + .6 * np.sin(2 * np.pi * tt * 54 + 1)) * (1 + .3 * np.sin(2 * np.pi * tt * 2))                # dengung roda gigi
    lo = lp(b, 140); x = b / np.std(b) * (.62 + .38 * load) + lo / np.std(lo) * .28 * M['sub'] * (1.1 - .55 * hi) + i / np.std(i) * (.10 + M['hisap'] * load) * (.55 + .6 * hi) + tb / (np.std(tb) + 1e-9) * (.035 + M['desis'] * load) * (.6 + hi) + .6 * me + wh
    if load < .5: x = x + res(e, 78, 2) * 6 * .5 * max(0, 1 - hi * 2.2)
    x = hp(lp(x, 6000 + 6500 * load * (.4 + hi)), 38); x = x[2 * n:]; x /= np.std(x); x = np.tanh(x * .80) / .80                                       # kompresi: badan suara lebih padat
    return x * (.42 + .58 * load) * (.66 + .34 * hi ** .7)
def ledak(k, f0, kasar):      # satu letupan knalpot
    n = int(.26 * SR); t = np.arange(n) / SR; x = R.normal(0, 1, n) * np.exp(-t * (60 + 22 * k)) + np.sin(2 * np.pi * f0 * (1 + .5 * np.exp(-t * 60)) * t) * np.exp(-t * 26) * 1.7
    x = res(x, f0 * 2.1, 2.5) * 8 + res(x, f0 * 7.5 + 90 * k, 3) * 9 + kasar * hp(x, 900); return np.tanh(x / np.std(x) * 1.1) * np.minimum(1, t * 6000) * np.exp(-t * 8)
def dar(f0, kasar):           # oper gigi: hentakan pengapian putus lalu dentuman
    n = int(.42 * SR); t = np.arange(n) / SR; o = np.zeros(n); x = ledak(.2, f0 * .72, kasar * 1.4); o[:len(x)] += x * 1.25
    for q, g in ((.028, .7), (.061, .45), (.105, .25)): y = ledak(R.random() * 2, f0 * (1.1 + R.random() * .4), kasar) * g; i = int(q * SR); m = min(len(y), n - i); o[i:i + m] += y[:m]
    o += np.sin(2 * np.pi * f0 * .55 * t) * np.exp(-t * 14) * .8; return np.tanh(o * 1.3) * np.minimum(1, t * 5000)
def berondong(f0, kasar):     # lepas gas / ngerem dari putaran tinggi: letupan beruntun yang mereda
    n = int(1.25 * SR); o = np.zeros(n); t = .0
    while t < .95: y = ledak(R.random() * 3, f0 * (.8 + R.random() * .8), kasar) * (.35 + .75 * R.random()) * (1 - t * .75); i = int(t * SR); m = min(len(y), n - i); o[i:i + m] += y[:m]; t += .022 + R.exponential(.05)
    return np.tanh(o * 1.1)
def periodik(f, dur, seed):   # derau yang ujungnya menyambung
    n = int(dur * SR); F = np.fft.rfftfreq(n, 1 / SR); r = np.random.default_rng(seed); X = f(F) * np.exp(2j * np.pi * r.random(len(F))); x = np.fft.irfft(X, n); return x / np.std(x)
def decit():                  # ban kering: beberapa nada gesek yang bergetar + serak
    n = int(2.4 * SR); t = np.arange(n) / n; o = np.zeros(n)
    for f0, a, m in ((742, 1, 11), (1010, .75, 14), (1385, .5, 9), (1890, .28, 17), (2420, .16, 12)):
        w = periodik(lambda F: (F < 26) * (F > .3), 2.4, int(f0)); c = round(f0 * 2.4); ph = 2 * np.pi * (c * t) + np.cumsum(w - w.mean()) * 2 * np.pi * f0 * .022 / SR; o += a * np.tanh(1.6 * np.sin(ph)) * (1 + .45 * periodik(lambda F: (F < 40) * (F > 1), 2.4, int(f0) + 1))
    return o / np.std(o) + .55 * periodik(lambda F: np.exp(-((F - 1500) / 900) ** 2), 2.4, 5)
def simpan(id, items):
    J, raw, off = [], [], 0
    for k, x, a in items: q = np.clip(x * 32767, -32767, 32767).astype('<i2'); J.append(dict(k=k, o=off, n=len(q), **a)); raw.append(q.tobytes()); off += len(q)
    js = json.dumps(dict(sr=SR, items=J)).encode(); js += b' ' * (-(len(js) + 4) % 4); out = len(js).to_bytes(4, 'little') + js + b''.join(raw); z = zlib.compress(out, 9); open(f'{ROOT}/model/suara-{id}.bin', 'wb').write(z); print(id, len(J), 'potong', len(z) // 1024, 'KB', flush=True)
if __name__ == '__main__':
    for id in sys.argv[1:] or ['umum', *MESIN]:
        I = []; put = lambda k, x, **a: I.append((k, x, a))
        if id == 'umum':
            put('decit', decit() * .16); put('basah', periodik(lambda F: (F > 300) / (1 + (F / 2600) ** 2) * (1 + 1.5 * np.exp(-((F - 1100) / 500) ** 2)), 2., 9) * .2); put('gulir', periodik(lambda F: (F > 25) / (1 + (F / 210) ** 1.6), 2., 10) * .22); put('angin', periodik(lambda F: (F > 60) / (1 + (F / 520) ** 2.2), 2.3, 11) * .22)
            n = int(.6 * SR); t = np.arange(n) / SR; h = R.normal(0, 1, n) * np.exp(-t * 16); h = res(h, 85, 2) * 8 + res(h, 310, 5) * 8 + res(h, 1240, 9) * 7 + res(h, 2900, 12) * 5 + .3 * h; put('tabrak', h / np.abs(h).max() * .9)
            put('desis', periodik(lambda F: (F > 1800) / (1 + (F / 7000) ** 4), 1.2, 21) * .2); n = int(.10 * SR); t = np.arange(n) / SR; q = R.normal(0, 1, n) * np.exp(-t * 90); q = res(q, 420, 4) * 8 + res(q, 1650, 7) * 8 + res(q, 3300, 9) * 5; put('klik', q / np.abs(q).max() * .6)
        else:
            M = MESIN[id]; T = M['limit']; r0 = 950; ON = [r0, *np.round(np.linspace(1700, T - 80, 9), -1).astype(int).tolist()]; OFF = [r0, *np.round(np.linspace(2200, T - 80, 6), -1).astype(int).tolist()]; f0, ks = dict(gt3rs=(92, .30), sf90=(78, .24), senna=(70, .45), zonda=(104, .40), turbos=(64, .34), p1=(84, .36))[id]
            for k, L in (('on', ON), ('off', OFF)):
                for r in L: x = loop(M, r, (1. if k == 'on' else .12) if r > 1000 else (.35 if k == 'on' else .10), 1.5 if r < 1500 else 1.05); put(k, x * .22, rpm=r)
            [put('pop', ledak(i, f0, ks) * .5) for i in range(4)]; [put('dar', dar(f0, ks) * .6) for i in range(2)]; [put('beruntun', berondong(f0, ks) * .5) for i in range(3)]
        simpan(id, I)
