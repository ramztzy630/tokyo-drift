"""Gambar stiker & label Zonda R (digambar sendiri)."""
import numpy as np
from PIL import Image, ImageDraw
H = dict(P=[[(.02, .95), (.02, .1), (.88, .1), (1, .22), (1, .46), (.88, .58), (.02, .58)]], A=[[(.02, .95), (.02, .28), (.2, .1), (.82, .1), (1, .28), (1, .95)], [(.02, .62), (1, .62)]], G=[[(1, .1), (.2, .1), (.02, .28), (.02, .76), (.2, .94), (1, .94), (1, .54), (.52, .54)]], N=[[(.02, .95), (.02, .1), (1, .94), (1, .1)]], I=[[(.1, .1), (.1, .95)]])
H.update(Z=[[(.02, .1), (1, .1), (.02, .94), (1, .94)]], O=[[(.18, .1), (.84, .1), (1, .28), (1, .76), (.84, .94), (.18, .94), (.02, .76), (.02, .28), (.18, .1)]], D=[[(.02, .1), (.8, .1), (1, .3), (1, .74), (.8, .94), (.02, .94), (.02, .1)]], R=H['P'] + [[(.55, .58), (1, .95)]]); H[' '] = []
def kata(d, t, x, y, h, w, c, lebar=1.25, jarak=.42):
    for ch in t:
        for g in H[ch]:
            q = [(x + a * lebar * h, y + b * h) for a, b in g]; d.line(q, fill=c, width=int(w), joint='curve')
            for p in q: d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=c)
        x += (.2 if ch == 'I' else lebar if ch != ' ' else .3) * h + jarak * h
    return x
def gambar(D):
    import tekstur; S = 2; A = Image.new('RGBA', (2048 * S, 1024 * S), (8, 9, 10, 0)); d = ImageDraw.Draw(A); W = (238, 240, 242, 255); bx = lambda *q: [k * S for k in q]
    # spanduk: oval hijau-putih-merah
    for a, b, c in ((126, 234, (24, 160, 70, 255)), (234, 306, W), (306, 414, (214, 34, 38, 255))): d.arc(bx(8, 10, 1016, 178), a, b, fill=c, width=9 * S)
    for a, b, c in ((54, 126, W),): d.arc(bx(8, 10, 1016, 178), a, b, fill=c, width=9 * S)
    kata(d, 'PAGANI', 212 * S, 52 * S, 84 * S, 15 * S, W, 1.02, .36)
    # lencana perak
    d.ellipse(bx(1044, 8, 1296, 110), fill=(186, 191, 196, 255), outline=(70, 74, 78, 255), width=5 * S); d.ellipse(bx(1056, 18, 1284, 100), outline=(238, 240, 242, 255), width=3 * S); kata(d, 'PAGANI', 1092 * S, 44 * S, 30 * S, 5.5 * S, (28, 30, 33, 255), 1.0, .22)
    for i, c in enumerate(((24, 140, 64, 255), W, (205, 32, 36, 255))): d.rectangle(bx(1322 + i * 52, 6, 1374 + i * 52, 58), fill=c)
    # sarang lebah
    r = 21; hx = r * 3 ** .5
    for j in range(1, 18):
        for i in range(-1, 30):
            cx, cy = 4 + i * hx + (j % 2) * hx / 2, 204 + j * r * 1.5
            if cx < -10 or cx > 1040 or cy > 730: continue
            q = [((cx + r * np.sin(k)) * S, (cy + r * np.cos(k)) * S) for k in np.arange(7) * np.pi / 3]; d.line(q, fill=(24, 25, 27, 255), width=8 * S, joint='curve'); d.line([(a, b - 2 * S) for a, b in q], fill=(74, 77, 81, 255), width=2 * S)
    d.rectangle(bx(0, 704, 1036, 1024), fill=(8, 9, 10, 0)); d.rectangle(bx(1021, 190, 1040, 1024), fill=(8, 9, 10, 0))
    # lubang cakram
    for k in range(40):
        for m in range(3): a = k * 2 * np.pi / 40 + m * .052; q = 256 * (.62 + m * .135); x, y = 1296 + q * np.cos(a), 460 + q * np.sin(a); d.ellipse(bx(x - 7, y - 7, x + 7, y + 7), fill=(6, 6, 7, 235))
    kata(d, 'ZONDA R', 1052 * S, 748 * S, 62 * S, 9 * S, (150, 156, 162, 255), 1.05, .30)
    # label sakelar logam
    A.resize((2048, 1024), Image.LANCZOS).save(D + '/stiker.png')
    q = 2; L = Image.new('RGB', (1024 * q, 1024 * q), (9, 10, 12)); d = ImageDraw.Draw(L); T = lambda x, y, t, s, c=(225, 229, 234): d.text((x * q, y * q), t, font=tekstur._font(int(s * q)), fill=c, anchor='mm')
    for i, t in enumerate(('BATT', 'IGN', 'FUEL', 'LIGHT', 'FIRE')): T(102 + i * 205, 64, t, 50, (255, 80, 60) if i == 4 else (225, 229, 234))
    for i, t in enumerate(('PIT', 'N', 'RADIO', 'TC')): c = ((230, 180, 30), (60, 190, 90), (70, 140, 230), (220, 60, 50))[i]; d.ellipse([(28 + i * 256) * q, 156 * q, (228 + i * 256) * q, 356 * q], fill=tuple(k // 3 for k in c), outline=c, width=14 * q); T(128 + i * 256, 256, t, 58)
    L.resize((1024, 1024), Image.LANCZOS).save(D + '/layar.png')
    G = Image.new('RGB', (768, 288), (5, 7, 9)); d = ImageDraw.Draw(G); d.rectangle([24, 52, 520, 96], fill=(40, 200, 110)); d.text((384, 190), '3', font=tekstur._font(120), fill=(255, 255, 255), anchor='mm'); d.text((140, 190), '128', font=tekstur._font(64), fill=(255, 255, 255), anchor='mm'); d.text((630, 160), 'H2O 88', font=tekstur._font(34), fill=(150, 220, 255), anchor='mm'); d.text((630, 215), 'OIL 104', font=tekstur._font(34), fill=(150, 220, 255), anchor='mm')
    for i in range(10): d.ellipse([170 + i * 44, 12, 194 + i * 44, 36], fill=(40, 200, 90) if i < 4 else (230, 180, 30) if i < 7 else (220, 40, 30))
    G.save(D + '/gauge.png')
