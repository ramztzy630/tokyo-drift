"""Periksa loop: orde pembakaran, sambungan, selisih keras; lalu simulasikan tarikan gas dan gambar spektrogramnya."""
import numpy as np, json, zlib, sys, os
d = zlib.decompress(open(os.path.join(os.path.dirname(__file__), '../model/suara.bin'), 'rb').read()); L = int.from_bytes(d[:4], 'little'); J = json.loads(d[4:4 + L]); A = np.frombuffer(d[4 + L:], '<i2') / 32768; SR = J['sr']; G = lambda i: A[i['o']:i['o'] + i['n']]; bad = 0
for i in J['items']:
    x = G(i); seam = abs(x[0] - x[-1]); typ = np.percentile(np.abs(np.diff(x)), 99.5)
    if i['k'] in ('on', 'off'):
        X = np.abs(np.fft.rfft(x)) ** 2; F = np.fft.rfftfreq(len(x), 1 / SR); rev = i['rpm'] / 60; b = lambda o: X[np.abs(F - o * rev) < rev * .12].sum() / X[1:].sum() * 100; ok = seam <= typ * 1.6 and np.abs(x).max() < .99 and b(3) + b(6) + b(9) > 8; bad += not ok
        print('OK   ' if ok else 'GAGAL', i['k'].ljust(4), str(i['rpm']).rjust(5), 'rms %.3f' % np.std(x), 'orde 1.5/3/4.5/6/9: ' + ' '.join('%4.1f' % b(o) for o in (1.5, 3, 4.5, 6, 9)), 'pusat %4d Hz' % (np.sum(F * X) / X.sum()), 'sambungan %.2f' % (seam / typ))
if len(sys.argv) > 1:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; n = int(SR * 9); t = np.arange(n) / SR; rpm = np.interp(t, [0, .8, 3.2, 3.3, 5.0, 5.1, 6.6, 8.6, 9], [950, 950, 8900, 5900, 8900, 6700, 8900, 2000, 1500]); load = np.interp(t, [0, .75, .8, 3.2, 3.22, 3.3, 3.32, 6.6, 6.65, 9], [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]); y = np.zeros(n)
    for k, m in (('on', load), ('off', 1 - load)):
        S = [i for i in J['items'] if i['k'] == k]; R = np.array([i['rpm'] for i in S])
        for q, i in enumerate(S):
            x = G(i); w = np.interp(rpm, R, np.eye(len(R))[q]); ph = np.cumsum(rpm / i['rpm']) % (i['n'] - 1); y += np.interp(ph, np.arange(i['n']), x) * np.sin(w * np.pi / 2) * m
    plt.figure(figsize=(13, 5)); plt.specgram(y, 2048, SR, noverlap=1536, cmap='magma', vmin=-110, vmax=-35); plt.ylim(0, 6000); plt.savefig(sys.argv[1], dpi=75); import wave; w = wave.open(sys.argv[1][:-3] + 'wav', 'wb'); w.setparams((1, 2, SR, n, 'NONE', '')); w.writeframes((np.clip(y * 1.8, -1, 1) * 32767).astype('<i2').tobytes())
sys.exit(bad > 0)
