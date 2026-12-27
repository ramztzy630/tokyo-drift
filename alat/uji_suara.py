"""Periksa suara tiap mobil: orde pembakaran, sambungan loop, selisih keras antar titik putaran, dan beda warna suara antar mobil.
python alat/uji_suara.py [gambar.png] -> juga menggambar spektrogram tarikan gas tiap mobil."""
import numpy as np, json, zlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from suara import MESIN; bad = 0; warna = {}; Y = {}
def buka(id): d = zlib.decompress(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../model/suara-{id}.bin'), 'rb').read()); L = int.from_bytes(d[:4], 'little'); return json.loads(d[4:4 + L]), np.frombuffer(d[4 + L:], '<i2') / 32768
for id, M in MESIN.items():
    J, A = buka(id); SR = J['sr']; G = lambda i: A[i['o']:i['o'] + i['n']]; q = len(M['bank']) / 2; gagal = 0; low = []
    for i in J['items']:
        x = G(i)
        if np.abs(x).max() > .995 and i['k'] in ('on', 'off'): gagal += 1
        if i['k'] in ('on', 'off'):
            X = np.abs(np.fft.rfft(x)) ** 2; F = np.fft.rfftfreq(len(x), 1 / SR); rev = i['rpm'] / 60; b = lambda o: X[np.abs(F - o * rev) < rev * .12].sum() / X[1:].sum() * 100; seam = abs(x[0] - x[-1]) / np.percentile(np.abs(np.diff(x)), 99.5); s = b(q) + b(2 * q) + b(3 * q); g_ = seam > 1.6 or s + b(q / 2) + b(q * 1.5) < 5; gagal += g_
            if g_: print('   masalah', i['k'], i['rpm'], 'sambungan %.2f' % seam, 'orde %.1f' % s)
            if i['k'] == 'on': E = [X[(F >= a) & (F < c)].sum() for a, c in ((30, 120), (120, 300), (300, 700), (700, 1500), (1500, 3000), (3000, 9000))]; low.append(np.log10(np.array(E) / sum(E) + 1e-5) * 10)
            if i['k'] == 'on' and i['rpm'] in (sorted(k['rpm'] for k in J['items'] if k['k'] == 'on')[n] for n in (1, 5, 9)): print(f"  {id:6} {i['rpm']:5} rms {np.std(x):.3f} orde {q:g}/{2 * q:g}/{3 * q:g}: {b(q):4.1f} {b(2 * q):4.1f} {b(3 * q):4.1f}  setengah {b(q / 2):4.1f}  pusat {np.sum(F * X) / X.sum():4.0f} Hz")
    r = [np.std(G(i)) for i in J['items'] if i['k'] == 'on']; gagal += max(np.array(r[2:]) / np.array(r[1:-1])) > 1.4 or r[1] > 2.4 * r[0]; bad += gagal; warna[id] = np.mean(low, 0); print('OK   ' if not gagal else 'GAGAL', id, f'{len(J["items"])} potong, {gagal} masalah')
    if len(sys.argv) > 1:
        n = int(SR * 7); t = np.arange(n) / SR; T = M['limit'] - 80; rpm = np.interp(t, [0, .6, 3, 3.1, 4.8, 6.6, 7], [950, 950, T, T * .67, T, 2000, 1500]); load = np.interp(t, [0, .6, .7, 4.8, 4.9], [0, 0, 1, 1, 0]); y = np.zeros(n)
        for k, m in (('on', load), ('off', 1 - load)):
            S = [i for i in J['items'] if i['k'] == k]; R = np.array([i['rpm'] for i in S])
            for z, i in enumerate(S): x = G(i); w = np.interp(rpm, R, np.eye(len(R))[z]); y += np.interp(np.cumsum(rpm / i['rpm']) % (i['n'] - 1), np.arange(i['n']), x) * np.sin(w * np.pi / 2) * m
        Y[id] = y
K = list(warna); [print('  beda', a, c, '%.1f dB' % np.sqrt(np.mean((warna[a] - warna[c]) ** 2))) for a in K for c in K if a < c]; d = min(np.sqrt(np.mean((warna[a] - warna[b]) ** 2)) for a in K for b in K if a < b); print('OK   ' if d > 1.2 else 'GAGAL', f'beda warna suara antar mobil paling kecil {d:.1f} dB'); bad += d <= 1.2
if Y:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, ax = plt.subplots(2, 2, figsize=(14, 7))
    for a, (k, y) in zip(ax.ravel(), Y.items()): a.specgram(y, NFFT=2048, Fs= SR, noverlap=1536, cmap='magma', vmin=-110, vmax=-35); a.set_ylim(0, 6000); a.set_title(k)
    plt.tight_layout(); plt.savefig(sys.argv[1], dpi=65)
sys.exit(int(bad > 0))
