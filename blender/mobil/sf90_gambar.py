"""Gambar SF90: lambang (kuda sederhana buatan sendiri), atlas layar kabin, contoh jam."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from tekstur import _font
KUDA = [(.43,.035),(.47,.0),(.49,.04),(.55,.065),(.60,.12),(.62,.20),(.64,.29),(.70,.35),(.78,.43),(.81,.50),(.845,.455),(.84,.36),(.87,.27),(.94,.215),(.985,.23),(.945,.27),(.93,.35),(.925,.45),(.89,.54),(.83,.58),(.835,.64),(.80,.71),(.86,.77),(.90,.84),(.96,.865),(.955,.90),(.875,.90),(.80,.82),(.71,.745),(.64,.78),(.585,.85),(.60,.925),(.655,.955),(.65,.995),(.55,.99),(.525,.92),(.51,.84),(.55,.75),(.55,.66),(.47,.60),(.415,.565),(.33,.60),(.235,.595),(.17,.655),(.115,.665),(.125,.62),(.19,.545),(.32,.535),(.37,.495),(.30,.455),(.20,.40),(.115,.425),(.075,.49),(.03,.485),(.055,.40),(.12,.345),(.225,.335),(.345,.375),(.395,.32),(.41,.25),(.375,.225),(.315,.235),(.275,.22),(.28,.185),(.335,.13),(.375,.085)]
def _halus(p):
    p = np.array(p)
    for _ in range(2): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
def kuda(d, x, y, w, h, c): d.polygon([tuple(q) for q in _halus(KUDA) * [w, h] + [x, y]], fill=c)
def gambar(D):
    S = 2; A = Image.new('RGBA', (2048 * S, 1024 * S), (60, 60, 62, 0)); d = ImageDraw.Draw(A); X = lambda u: u * 2048 * S; Y = lambda v: (1 - v) * 1024 * S; HT, KN, ME = (10, 10, 11, 255), (246, 200, 24, 255), (205, 28, 24, 255); TR = [(0, 140, 70, 255), (238, 238, 236, 255), (205, 28, 24, 255)]
    # lencana hidung: persegi panjang kuning
    x0, x1, y0, y1 = X(.503), X(.607), Y(.246), Y(.004); d.rounded_rectangle([x0, y0, x1, y1], 30 * S, fill=(150, 150, 152, 255)); e = 6 * S; d.rounded_rectangle([x0 + e, y0 + e, x1 - e, y1 - e], 25 * S, fill=KN); [d.rectangle([x0 + e * 2 + i * (x1 - x0 - 4 * e) / 3, y0 + e * 2, x0 + e * 2 + (i + 1) * (x1 - x0 - 4 * e) / 3, y0 + e * 2 + 14 * S], fill=c) for i, c in enumerate(TR)]; kuda(d, x0 + 42 * S, y0 + 40 * S, x1 - x0 - 84 * S, y1 - y0 - 66 * S, HT)
    # perisai spatbor
    x0, x1, y0, y1 = X(.623), X(.737), Y(.247), Y(.003); w, h = x1 - x0, y1 - y0; P = [(0, .05), (.25, .055), (.5, 0), (.75, .055), (1, .05), (.985, .40), (.90, .66), (.72, .86), (.5, 1), (.28, .86), (.10, .66), (.015, .40)]; q = lambda k: [(x0 + w * (.5 + (a - .5) * k), y0 + h * (.5 + (b - .5) * k)) for a, b in P]
    d.polygon(q(1), fill=HT); d.polygon(q(.955), fill=KN); [d.line([(x0 + w * (.08 + i * .28), y0 + h * .10), (x0 + w * (.36 + i * .28), y0 + h * .10)], fill=c, width=13 * S) for i, c in enumerate(TR)]; kuda(d, x0 + w * .23, y0 + h * .17, w * .56, h * .62, HT)
    kuda(d, X(.755), Y(.245), X(.855) - X(.755), Y(.005) - Y(.245), (196, 198, 202, 255))                         # kuda krom belakang
    kuda(d, X(.355), Y(.240), X(.465) - X(.355), Y(.010) - Y(.240), ME)                                          # kuda merah sandaran kepala
    # tutup velg + lambang setir: bundar kuning
    cx, cy, r = X(.93), Y(.125), 112 * S; d.ellipse([cx - r, cy - r * 1.0, cx + r, cy + r], fill=(16, 16, 17, 255)); r = 106 * S; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=KN); kuda(d, cx - r * .62, cy - r * .74, r * 1.24, r * 1.46, HT)
    # pelat mesin SF90
    d.rounded_rectangle([X(.004), Y(.622), X(.496), Y(.503)], 16 * S, fill=(22, 22, 24, 255), outline=(150, 152, 156, 255), width=4 * S); d.text((X(.25), Y(.5625)), 'SF90', font=_font(92 * S), fill=(214, 216, 220, 255), anchor='mm')
    A.resize((2048, 1024), Image.LANCZOS).save(D + '/stiker.png')
    q = 2; L = Image.new('RGB', (1024 * q, 1024 * q), (6, 6, 7)); d = ImageDraw.Draw(L); W, G, R, K = (232, 235, 238), (128, 134, 140), (226, 32, 26), (246, 200, 24)
    T = lambda x, y, t, s, c=W, a='mm': d.text((x * q, y * q), t, font=_font(int(s * q)), fill=c, anchor=a); O = lambda x, y, r, c, w: d.ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], outline=c, width=int(w * q)); N = lambda P, c, w: d.line([(x * q, y * q) for x, y in P], fill=c, width=int(w * q), joint='curve'); B = lambda x0, y0, x1, y1, r, f=None, o=None, w=1: d.rounded_rectangle([x0 * q, y0 * q, x1 * q, y1 * q], r * q, fill=f, outline=o, width=int(w * q))
    # layar penumpang 1024x190
    B(0, 0, 1024, 190, 0, (4, 5, 7)); T(330, 74, 'SF90', 58, W); T(620, 74, 'STRADALE', 58, R); N([(60, 124), (964, 124)], (52, 14, 14), 3)
    for i, t in enumerate(('MEDIA', 'NAVIGASI', 'PERFORMA', 'MOBIL')): x = 150 + i * 242; T(x, 154, t, 24, W if i != 2 else K); O(x - 92, 154, 9, W if i != 2 else K, 3)
    # bantalan sentuh setir kiri/kanan (tiap 240x240)
    for i in (0, 1):
        x = 128 + i * 256; B(x - 120, 200, x + 120, 440, 24, (9, 10, 11), (34, 36, 39), 3); O(x, 320, 62, (92, 98, 104), 4); N([(x - 16, 280), (x, 264), (x + 16, 280)], W, 5); N([(x - 16, 360), (x, 376), (x + 16, 360)], W, 5); N([(x - 40, 304), (x - 56, 320), (x - 40, 336)], W, 5); N([(x + 40, 304), (x + 56, 320), (x + 40, 336)], W, 5); T(x, 320, 'OK', 30, W); T(x - 78, 224, ('MODE', 'VOL')[i], 22, G); T(x + 74, 224, ('ACC', 'TEL')[i], 22, G); T(x - 74, 418, ('SET', 'LANE')[i], 22, G); T(x + 74, 418, ('RES', 'VOX')[i], 22, G)
    # pelat manettino bundar
    cx, cy = 640, 320; d.ellipse([(cx - 120) * q, 200 * q, (cx + 120) * q, 440 * q], fill=(20, 20, 22)); O(cx, cy, 118, (120, 124, 128), 5)
    for a, t, c in ((-1.05, 'WET', (90, 170, 235)), (-.45, 'SPORT', W), (.15, 'RACE', R), (.72, 'CT', K), (1.25, 'ESC', G)): T(cx + 88 * np.sin(a), cy - 92 * np.cos(a), t, 25 if len(t) < 5 else 21, c)
    # eManettino vertikal
    B(776, 200, 896, 440, 16, (12, 13, 14), (50, 52, 56), 3)
    for i, (t, c) in enumerate((('eD', (80, 200, 120)), ('H', W), ('P', K), ('Q', R))): T(836, 230 + i * 60, t, 32, c)
    B(910, 200, 1018, 316, 14, (150, 14, 12)); N([(964, 220), (1000, 286), (928, 286), (964, 220)], (255, 236, 230), 7)      # lampu hazard
    B(910, 326, 1018, 440, 14, (18, 19, 20)); T(964, 368, 'ENGINE', 22); T(964, 398, 'START', 22, R)
    # gerbang gigi: jalur R, A/M, L
    B(0, 460, 220, 720, 10, (150, 152, 155)); 
    for i, t in enumerate(('R', 'A/M', 'L')): x = 46 + i * 64; T(x, 492, t, 30 if t != 'A/M' else 24, (20, 20, 22)); N([(x, 540), (x, 680)], (8, 8, 9), 26)
    N([(46, 610), (174, 610)], (8, 8, 9), 12)
    # panel AC
    B(230, 460, 620, 720, 14, (8, 9, 10), (40, 42, 45), 3); T(300, 520, '21.5°', 40); T(550, 520, '21.5°', 40); T(425, 520, 'AUTO', 28, K); 
    for i in range(8): B(270 + i * 40, 590 - i * 4, 294 + i * 40, 616, 3, W if i < 5 else (40, 43, 46))
    for i, t in enumerate(('A/C', 'MONO', 'MAX', 'OFF')): T(280 + i * 97, 674, t, 24, G if i else W)
    # sakelar kaca dll
    for i in range(4): x = 660 + i * 92; B(x - 38, 462, x + 38, 560, 8, (30, 31, 33), (66, 68, 72), 2); N([(x - 16, 528), (x - 16, 502), (x + 16, 502), (x + 16, 528), (x - 16, 528)], W, 4); N([(x, 478), (x, 514)], W, 4)
    for i, c in enumerate((W, W, K, W)): x = 660 + i * 92; B(x - 38, 580, x + 38, 640, 8, (20, 21, 22), (52, 54, 58), 2); N([(x - 18, 618), (x - 10, 600), (x + 10, 600), (x + 18, 618), (x - 18, 618)], c, 4)
    T(180, 780, 'SF90', 62, W, 'rm'); T(200, 780, 'Stradale', 58, R, 'lm'); T(640, 780, 'AIRBAG', 34, (54, 56, 60))
    # jam analog kecil
    L.resize((1024, 1024), Image.LANCZOS).save(D + '/layar.png')
    # contoh jam (di game digambar js/jam/sf90.js, tata letak sama)
    G_ = Image.new('RGB', (1536, 576), (4, 4, 5)); d = ImageDraw.Draw(G_); cx, cy = 768, 276; an = lambda v: np.pi * (.70 + v * .148); d.ellipse([cx - 236, cy - 236, cx + 236, cy + 236], fill=(250, 204, 16)); d.arc([cx - 226, cy - 226, cx + 226, cy + 226], np.degrees(an(8)), np.degrees(an(10)), fill=(214, 24, 20), width=40)
    for i in range(51): a = an(i / 5); b = 186 if i % 5 == 0 else 206; d.line([(cx + b * np.cos(a), cy + b * np.sin(a)), (cx + 226 * np.cos(a), cy + 226 * np.sin(a))], fill=(14, 14, 15), width=8 if i % 5 == 0 else 4)
    for i in range(11): a = an(i); d.text((cx + 152 * np.cos(a), cy + 152 * np.sin(a)), str(i), font=_font(46), fill=(14, 14, 15), anchor='mm')
    d.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], fill=(9, 9, 10)); a = an(.9); d.line([(cx, cy), (cx + 206 * np.cos(a), cy + 206 * np.sin(a))], fill=(206, 20, 18), width=12); d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(24, 24, 26)); d.rounded_rectangle([cx + 16, cy + 36, cx + 226, cy + 236], 24, fill=(8, 8, 9), outline=(90, 92, 96), width=4); d.text((cx + 121, cy + 86), '0', font=_font(72), fill=(255, 255, 255), anchor='mm'); d.text((cx + 121, cy + 134), 'km/jam', font=_font(24), fill=(200, 204, 208), anchor='mm'); d.text((cx + 121, cy + 190), 'N', font=_font(66), fill=(255, 255, 255), anchor='mm')
    d.text((400, 250), 'SF90', font=_font(76), fill=(240, 242, 244), anchor='mm'); d.text((400, 318), 'STRADALE', font=_font(42), fill=(226, 32, 26), anchor='mm'); d.text((400, 420), '64 %', font=_font(40), fill=(120, 220, 140), anchor='mm'); d.text((1140, 420), '498 km', font=_font(40), fill=(240, 242, 244), anchor='mm'); G_.resize((768, 288), Image.LANCZOS).save(D + '/gauge.png')
