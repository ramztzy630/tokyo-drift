"""McLaren Senna."""
import os, numpy as np
from mobil.senna_luar import rakit_mobil, roda, kaliper
try: from mobil.senna_kabin import rakit_kabin, setir, SETIR, MATA
except ImportError:
    rakit_kabin = setir = lambda: {}; SETIR, MATA = (.37, .74, .30, .36), (.37, 1., -.32)
RODA = dict(depan=(.829, .327, 1.335), belakang=(.802, .349, -1.335))
WARNA = dict(jahit=(.80, .22, .02), velg=(.012, .012, .013), titanium=(.40, .31, .24), oranye2=(.62, .17, .015))
GRUP = {'piano': 'piano'}
BAHAN = {'cat': dict(col=(.36, .53, .44), metal=.10, rough=.22, coat=1), 'velg': dict(col=(.012, .012, .013), metal=.5, rough=.35), 'titanium': dict(col=(.40, .31, .24), metal=1, rough=.28), 'oranye2': dict(col=(.62, .17, .015), rough=.3, coat=.6), 'jahit': dict(col=(.8, .22, .02), rough=.6), 'piano': dict(col=(.006, .006, .007), rough=.06, coat=1)}
def _swoosh(d, x, y, w, c):
    """sapuan melengkung sederhana dalam kotak lebar w (tinggi w/2)"""
    t = np.linspace(0, 1, 40); q = lambda a, b, e: (1 - t)[:, None] ** 2 * np.array(a) + 2 * (t * (1 - t))[:, None] * np.array(b) + t[:, None] ** 2 * np.array(e)
    P = np.vstack([q((.02, .33), (.55, .02), (.98, .06)), q((.98, .06), (.90, .32), (.56, .46)), q((.56, .46), (.74, .28), (.70, .20)), q((.70, .20), (.42, .20), (.02, .33))]); d.polygon([(x + a * w, y + b * w) for a, b in P], fill=c)
def _smark(d, x, y, h, c):
    for i in (0, 1): o = i * h * .16; w = int(h * .10); d.line([(x + h * .95 + o, y + h * .12 + o * .9), (x + h * .30 + o, y + h * .12 + o * .9), (x + h * .12 + o * .6, y + h * .30 + o * .7), (x + h * .30 + o, y + h * .46 + o * .5), (x + h * .74 - o * .2, y + h * .46 + o * .5), (x + h * .86 - o * .4, y + h * .62), (x + h * .70 - o, y + h * .80 - o * .3), (x + h * .02, y + h * .80 - o * .3)], fill=c, width=w, joint='curve')
def gambar(D):
    from PIL import Image, ImageDraw; from tekstur import _font
    S = 2; A = Image.new('RGBA', (2048 * S, 1024 * S), (9, 10, 11, 0)); d = ImageDraw.Draw(A); W = (232, 236, 238, 255)
    _swoosh(d, 16 * S, 4 * S, 480 * S, W); _smark(d, 540 * S, 40 * S, 176 * S, W); f = _font(170 * S); x = 760 * S
    for ch in 'SENNA': d.text((x, 132 * S), ch, font=f, fill=W, anchor='lm'); x += (d.textlength(ch, font=f) + 22 * S) * 1.0
    # sarang lebah: baris v .25-.5 (y 512..768) penuh lebar; dan u 0-.25 v .5-.75 (y 256..512)
    def heks(x0, y0, x1, y1, r, w):
        dy = r * 1.5; dx = r * np.sqrt(3)
        for j in range(int((y1 - y0) / dy) + 2):
            for i in range(int((x1 - x0) / dx) + 2):
                cx, cy = x0 + i * dx + (j % 2) * dx / 2, y0 + j * dy; P = [(cx + r * np.sin(k * np.pi / 3), cy + r * np.cos(k * np.pi / 3)) for k in range(7)]
                if all(x0 <= a <= x1 and y0 <= b <= y1 for a, b in P): d.line(P, fill=(30, 32, 34, 255), width=w); d.line([(a, b - w * .3) for a, b in P[2:5]], fill=(74, 78, 82, 255), width=max(1, w // 4))
    heks(0, 512 * S, 2048 * S, 768 * S, 11 * S, 5 * S); heks(0, 256 * S, 512 * S, 512 * S, 12 * S, 5 * S); A.resize((2048, 1024), Image.LANCZOS).save(D + '/stiker.png')
    # layar.png: layar sentuh tegak 0,0-512,896; label & ikon di kanan
    q = 2; L = Image.new('RGB', (1024 * q, 1024 * q), (7, 8, 10)); d = ImageDraw.Draw(L); T = lambda x, y, t, s, c=(226, 230, 234), a='mm': d.text((x * q, y * q), t, font=_font(int(s * q)), fill=c, anchor=a); G = lambda P, c=(226, 230, 234), w=4: d.line([(x * q, y * q) for x, y in P], fill=c, width=int(w * q), joint='curve'); O = lambda x, y, r, c=(226, 230, 234), w=4: d.ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], outline=c, width=int(w * q)); RR = lambda x0, y0, x1, y1, r, f=None, o=None, w=2: d.rounded_rectangle([x0 * q, y0 * q, x1 * q, y1 * q], r * q, fill=f, outline=o, width=int(w * q))
    for y in range(896): k = 1 - abs(y / 896 - .35); d.rectangle([0, y * q, 512 * q, y * q + q], fill=(int(9 + 6 * k), int(12 + 9 * k), int(19 + 14 * k)))
    T(486, 44, '23:42', 30, a='rm'); _swoosh(d, 196 * q, 78 * q, 120 * q, (230, 234, 238))
    for i, t in enumerate(('Media', 'Navigasi', 'Telepon', 'Kendaraan', 'Setelan')):
        y = 248 + i * 112; T(140, y, t, 34, a='lm'); G([(452, y - 12), (466, y), (452, y + 12)], w=4); G([(36, y + 56), (476, y + 56)], (52, 60, 72), 2); x = 80
        if i == 0: G([(x - 8, y + 14), (x - 8, y - 20), (x + 16, y - 25), (x + 16, y + 8)]); O(x - 14, y + 14, 6, w=6); O(x + 10, y + 9, 6, w=6)
        elif i == 1: d.polygon([(a * q, b * q) for a, b in ((x + 22, y - 24), (x + 4, y + 22), (x - 2, y + 4), (x - 22, y - 2))], fill=(226, 230, 234))
        elif i == 2: G([(x - 18, y - 20), (x - 12, y - 2), (x + 4, y + 12), (x + 18, y + 16)], w=8)
        elif i == 3: G([(x - 26, y + 6), (x - 18, y - 8), (x - 8, y - 18), (x + 10, y - 18), (x + 20, y - 8), (x + 28, y + 6), (x - 26, y + 6)]); O(x - 14, y + 10, 5, w=5); O(x + 15, y + 10, 5, w=5)
        else: O(x, y, 13, w=6); [G([(x + 14 * np.cos(k), y + 14 * np.sin(k)), (x + 23 * np.cos(k), y + 23 * np.sin(k))], w=6) for k in np.arange(8) * .785]
    T(80, 852, '20.0°C', 28); T(432, 852, '20.0°C', 28); [G([(256, 852), (256 + 22 * np.cos(k), 852 + 22 * np.sin(k))], w=8) for k in np.arange(4) * 1.571 + .5]
    RR(528, 0, 1024, 180, 0, (17, 18, 20)); _smark(d, 556 * q, 44 * q, 88 * q, (190, 194, 198)); T(672, 86, 'SENNA', 74, (190, 194, 198), 'lm')
    RR(528, 196, 640, 308, 0, (22, 23, 25)); G([(560, 252), (608, 252)], w=10); RR(656, 196, 768, 308, 0, (22, 23, 25)); G([(688, 252), (736, 252)], w=10); G([(712, 228), (712, 276)], w=10)
    for i, t in enumerate(('D', 'N', 'R', 'START')): x = 592 + i * 128 - (0 if i < 3 else 0); O(min(x, 960), 392, 52, (70, 74, 78), 5); T(min(x, 960), 392, t, 44 if i < 3 else 24, (240, 150, 40) if i == 3 else (226, 230, 234))
    for i in range(4): x = 584 + i * 116; RR(x - 48, 480, x + 48, 576, 8, (22, 23, 25), (48, 50, 54), 2); G([(x - 20, 548), (x - 20, 516), (x + 20, 516), (x + 20, 548), (x - 20, 548)], w=4); G([(x, 496 + (i % 2) * 24), (x, 530)], w=4)
    RR(528, 640, 1024, 896, 0, (10, 11, 13)); _swoosh(d, 588 * q, 660 * q, 380 * q, (205, 209, 214)); L.resize((1024, 1024), Image.LANCZOS).save(D + '/layar.png')
    # contoh jam untuk pratinjau Blender
    g = Image.new('RGB', (768, 288), (6, 7, 10)); d = ImageDraw.Draw(g); f = lambda s: _font(s)
    for i in range(9): a = np.radians(180 - i * 22.5); x, y = 384 + 122 * np.cos(a), 190 - 122 * np.sin(a); c = (225, 60, 40) if i > 6 else (235, 238, 240); d.text((x, y), str(i + 1), font=f(24), fill=c, anchor='mm'); d.line([(384 + 146 * np.cos(a), 190 - 146 * np.sin(a)), (384 + 158 * np.cos(a), 190 - 158 * np.sin(a))], fill=c, width=5)
    d.arc([226, 32, 542, 348], 180, 315, fill=(120, 126, 132), width=3); d.arc([226, 32, 542, 348], 315, 360, fill=(225, 60, 40), width=6); d.text((384, 158), '0', font=f(84), fill=(255, 255, 255), anchor='mm'); d.text((384, 220), 'km/jam', font=f(20), fill=(170, 178, 186), anchor='mm'); d.text((500, 236), 'N', font=f(56), fill=(240, 140, 30), anchor='mm'); d.text((110, 60), 'SENNA', font=f(32), fill=(235, 238, 240), anchor='mm'); d.text((660, 60), 'TRACK', font=f(30), fill=(235, 238, 240), anchor='mm'); g.save(D + '/gauge.png')
