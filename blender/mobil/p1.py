"""McLaren P1."""
import os, numpy as np
from mobil.p1_luar import rakit_mobil, roda, kaliper
try: from mobil.p1_kabin import rakit_kabin, setir, SETIR, MATA
except ImportError:
    rakit_kabin = setir = lambda: {}; SETIR, MATA = (.37, .74, .30, .36), (.37, 1., -.32)
RODA = dict(depan=(.829, .327, 1.335), belakang=(.802, .3485, -1.335))
WARNA = dict(jahit=(.80, .20, .015), velg=(.042, .043, .046), titanium=(.42, .37, .32), kaliper=(.75, .17, .008), perak=(.46, .45, .43), alkantara=(.040, .041, .044), kulit=(.030, .031, .033), oranye2=(.75, .19, .010))
GRUP = {'piano': 'piano', 'perak': 'kilap'}
BAHAN = {'perak': dict(col=(.46, .45, .43), metal=.9, rough=.30), 'cat': dict(col=(.80, .205, .008), metal=.05, rough=.20, coat=1), 'velg': dict(col=(.042, .043, .046), metal=.6, rough=.32), 'titanium': dict(col=(.42, .37, .32), metal=1, rough=.28), 'oranye2': dict(col=(.75, .19, .010), rough=.3, coat=.6), 'kaliper': dict(col=(.75, .17, .008), rough=.35, coat=.5), 'jahit': dict(col=(.8, .20, .015), rough=.6), 'piano': dict(col=(.006, .006, .007), rough=.06, coat=1)}
def _lambang(d, x, y, w, c):
    """sapuan runcing melengkung (gambar sendiri) dalam kotak lebar w, tinggi w/2"""
    t = np.linspace(0, 1, 40)[:, None]; q = lambda a, b, e: (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t ** 2 * np.array(e)
    P = np.vstack([q((.02, .33), (.55, .02), (.98, .06)), q((.98, .06), (.90, .32), (.56, .46)), q((.56, .46), (.74, .28), (.70, .20)), q((.70, .20), (.42, .20), (.02, .33))]); d.polygon([(x + a * w, y + b * w) for a, b in P], fill=c)
def gambar(D):
    from PIL import Image, ImageDraw; from tekstur import _font
    S = 2; A = Image.new('RGBA', (2048 * S, 1024 * S), (9, 10, 11, 0)); d = ImageDraw.Draw(A); W = (232, 236, 238, 255)
    _lambang(d, 16 * S, 4 * S, 480 * S, (235, 96, 20, 255)); f = _font(150 * S); wd = d.textlength('McLaren', font=f); T = Image.new('RGBA', (int(wd) + 20, 250 * S), (0, 0, 0, 0)); ImageDraw.Draw(T).text((10, 128 * S), 'McLaren', font=f, fill=W, anchor='lm'); T = T.resize((960 * S, 250 * S), Image.LANCZOS); A.paste(T, (544 * S, 0), T)
    d.text((1792 * S, 132 * S), 'P1', font=_font(230 * S), fill=W, anchor='mm')
    # sarang lebah: baris v .25-.5 (y 512..768) penuh lebar
    r, w = 15 * S, 4 * S; dy = r * 1.5; dx = r * np.sqrt(3)
    for j in range(int(256 * S / dy) + 3):
        for i in range(int(2048 * S / dx) + 3):
            cx, cy = i * dx + (j % 2) * dx / 2, 512 * S + j * dy; P = [(cx + r * np.sin(k * np.pi / 3), cy + r * np.cos(k * np.pi / 3)) for k in range(7)]
            if all(0 <= a <= 2048 * S and 512 * S <= b <= 768 * S for a, b in P): d.line(P, fill=(24, 25, 27, 255), width=w); d.line([(a, b - w * .3) for a, b in P[2:5]], fill=(44, 46, 49, 255), width=max(1, w // 2))
    A.resize((2048, 1024), Image.LANCZOS).save(D + '/stiker.png')
    # layar.png: layar sentuh tegak 0,0-512,896; label & tombol di kanan
    q = 2; L = Image.new('RGB', (1024 * q, 1024 * q), (7, 8, 10)); d = ImageDraw.Draw(L); PT = (226, 230, 234); OR = (240, 120, 24); T = lambda x, y, t, s, c=PT, a='mm': d.text((x * q, y * q), t, font=_font(int(s * q)), fill=c, anchor=a); G = lambda P, c=PT, w=4: d.line([(x * q, y * q) for x, y in P], fill=c, width=int(w * q), joint='curve'); O = lambda x, y, r, c=PT, w=4, f=None: d.ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], outline=c, width=int(w * q), fill=f); RR = lambda x0, y0, x1, y1, r, f=None, o=None, w=2: d.rounded_rectangle([x0 * q, y0 * q, x1 * q, y1 * q], r * q, fill=f, outline=o, width=int(w * q))
    for y in range(896): k = 1 - abs(y / 896 - .4); d.rectangle([0, y * q, 512 * q, y * q + q], fill=(int(10 + 7 * k), int(11 + 7 * k), int(13 + 9 * k)))
    T(486, 42, '23:42', 28, a='rm'); T(26, 42, 'HIBRIDA', 24, OR, 'lm'); G([(20, 78), (492, 78)], (70, 74, 80), 2)
    # aliran tenaga: siluet mobil dari atas, mesin, motor, baterai
    RR(166, 120, 346, 480, 70, None, (120, 126, 132), 3); [RR(x, y, x + 26, y + 66, 8, (44, 48, 52)) for x, y in ((140, 158), (346, 158), (136, 372), (350, 372))]; RR(206, 214, 306, 290, 10, (20, 40, 30), (70, 200, 120), 3); T(256, 252, '4.7 kWh', 20, (110, 230, 150)); RR(206, 322, 306, 398, 10, (52, 30, 10), OR, 3); T(256, 360, 'V8', 34, OR); G([(256, 292), (256, 320)], (110, 230, 150), 6); G([(256, 400), (256, 430), (180, 430), (180, 410)], OR, 5); G([(256, 430), (332, 430), (332, 410)], OR, 5)
    T(120, 540, '737', 54); T(120, 580, 'PS mesin', 20, (160, 166, 172)); T(392, 540, '179', 54); T(392, 580, 'PS listrik', 20, (160, 166, 172)); G([(30, 616), (482, 616)], (60, 64, 70), 2)
    for i, t in enumerate(('Navigasi', 'Media', 'Telemetri')): y = 660 + i * 58; T(60, y, t, 28, a='lm'); G([(452, y - 10), (464, y), (452, y + 10)], w=4)
    T(80, 858, '20.0', 28); T(432, 858, '20.0', 28); [G([(256, 858), (256 + 20 * np.cos(k), 858 + 20 * np.sin(k))], w=7) for k in np.arange(4) * 1.571 + .5]
    RR(528, 0, 1024, 180, 0, (17, 18, 20)); _lambang(d, 548 * q, 50 * q, 120 * q, OR); T(690, 92, 'P1', 96, (200, 204, 208), 'lm')
    RR(528, 196, 640, 308, 0, (120, 14, 10)); T(584, 252, 'IPAS', 30); RR(656, 196, 768, 308, 0, (24, 40, 120)); T(712, 252, 'DRS', 32)
    for i, t in enumerate(('NORMAL', 'TRACK', 'E', 'START')): x = 592 + i * 124; O(min(x, 960), 392, 52, (70, 74, 78), 5); T(min(x, 960), 392, t, (20, 24, 46, 26)[i], OR if i == 3 else PT)
    for i, t in enumerate(('AERO', 'BOOST', 'LAUNCH', 'WARM')): x = 584 + i * 116; RR(x - 48, 480, x + 48, 576, 8, (22, 23, 25), (48, 50, 54), 2); T(x, 528, t, 19)
    RR(528, 640, 1024, 896, 0, (10, 11, 13)); _lambang(d, 588 * q, 660 * q, 380 * q, OR); L.resize((1024, 1024), Image.LANCZOS).save(D + '/layar.png')
    # contoh jam untuk pratinjau Blender
    g = Image.new('RGB', (768, 288), (6, 7, 9)); d = ImageDraw.Draw(g); f = _font
    for i in range(10): a = np.radians(205 - i * 230 / 9); x, y = 384 + 100 * np.cos(a), 156 - 100 * np.sin(a); c = (240, 70, 30) if i > 7 else (235, 238, 240); d.text((x, y), str(i), font=f(22), fill=c, anchor='mm'); d.line([(384 + 120 * np.cos(a), 156 - 120 * np.sin(a)), (384 + 132 * np.cos(a), 156 - 132 * np.sin(a))], fill=c, width=5)
    d.arc([250, 22, 518, 290], 155, 385, fill=(240, 120, 24), width=4); d.text((384, 146), '0', font=f(80), fill=(255, 255, 255), anchor='mm'); d.text((384, 200), 'km/jam', font=f(18), fill=(170, 178, 186), anchor='mm'); d.text((384, 252), 'N', font=f(46), fill=(240, 120, 24), anchor='mm'); d.text((110, 50), 'P1', font=f(36), fill=(235, 238, 240), anchor='mm'); g.save(D + '/gauge.png')
