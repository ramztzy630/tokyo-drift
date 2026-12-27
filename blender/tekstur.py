"""Tekstur yang digambar sendiri: serat karbon, stiker, layar. Disimpan di blender/tekstur/."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tekstur'); os.makedirs(D, exist_ok=True)
def _font(s, w=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default(s)
HURUF = dict(G=[[(1.12, .1), (.32, .1), (.1, .32), (.1, .68), (.32, .9), (1.02, .9), (1.06, .5), (.62, .5)]], T=[[(0, .1), (1.15, .1)], [(.58, .1), (.58, .95)]], R=[[(.1, .95), (.1, .1), (.9, .1), (1.04, .22), (1.04, .42), (.9, .56), (.1, .56)], [(.6, .56), (1.02, .95)]], S=[[(1.1, .1), (.28, .1), (.12, .22), (.12, .4), (.28, .5), (.92, .5), (1.06, .62), (1.06, .78), (.9, .9), (0, .9)]])
HURUF['3'] = [[(.05, .1), (.88, .1), (1.02, .2), (1.02, .38), (.88, .5), (.35, .5)], [(.88, .5), (1.02, .62), (1.02, .8), (.88, .9), (0, .9)]]
def logo(d, x, y, h, w, warna, teks='GT3RS', miring=.42, lebar=1.0, jarak=1.32):
    for ch in teks:
        for g in HURUF[ch]:
            q = [(x + (a * lebar + (1 - b) * miring) * h, y + b * h) for a, b in g]; d.line(q, fill=warna, width=int(w), joint='curve')
            for p in q: d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=warna)
        x += jarak * lebar * h
def karbon():
    n = 128; k = n // 8; im = np.zeros((n, n, 3), np.uint8)
    for y in range(n):
        for x in range(n):
            i, j = x // k, y // k; w = (i + j) % 4 < 2; t = ((y % k) if w else (x % k)) / k; e = np.sin(np.pi * t) ** .5; v = (50 if w else 32) * (.55 + .45 * e) + ((x + y) % 3) * 2; im[y, x] = (v, v * 1.02, v * 1.05)
    Image.fromarray(im).save(D + '/karbon.png')
def gambar_gt3rs(D):
    S = 2; A = Image.new('RGBA', (2048 * S, 1024 * S), (8, 9, 10, 0)); d = ImageDraw.Draw(A); biru = (137, 158, 178, 255); H = (9, 10, 11, 255)
    # stiker samping: baris v .5-.75 = piksel y 256..512 (dari atas)
    y0, y1 = 256 * S, 512 * S; Y = lambda m: y1 - (m - .280) / .180 * (y1 - y0); X = lambda z: (z + .775) / 1.44 * 2048 * S
    d.polygon([(X(-.768), Y(.405)), (X(.655), Y(.385)), (X(.655), Y(.292)), (X(-.768), Y(.307))], fill=H); h = Y(.325) - Y(.430); px = X(-.545)
    # samping: px/m mendatar dan tegak hampir sama
    for w, c in ((.34, H), (.235, biru), (.115, H)): logo(d, X(-.60), Y(.428), h, w * h, c, lebar=1.72, jarak=1.20)
    # PORSCHE & GT3 RS belakang: v .25-.375 = y 640..768
    f = _font(108 * S); x = 40 * S
    for ch in 'PORSCHE': d.text((x + 80 * S, 704 * S), ch, font=f, fill=(196, 200, 204, 255), anchor='mm'); x += 186 * S
    for w, c in ((.2, H),): logo(d, 1370 * S, 655 * S, 92 * S, w * 92 * S, c, lebar=1.12, jarak=1.2)
    # lencana sederhana: u 0-.105, v 0-.25
    cx, t, b, r = 107 * S, 780 * S, 1012 * S, 92 * S; P = [(cx - r, t), (cx + r, t), (cx + r, t + 120 * S), (cx + r * .7, t + 185 * S), (cx, b), (cx - r * .7, t + 185 * S), (cx - r, t + 120 * S)]; M = Image.new('L', A.size, 0); ImageDraw.Draw(M).polygon(P, fill=255); C = Image.new('RGBA', A.size, (205, 164, 74, 255)); q = ImageDraw.Draw(C)
    for i in range(3): q.rectangle([cx - r, t + (62 + i * 24) * S, cx, t + (74 + i * 24) * S], fill=(150, 20, 22, 255)); q.rectangle([cx, t + (128 + i * 26) * S, cx + r, t + (141 + i * 26) * S], fill=(150, 20, 22, 255))
    q.rectangle([cx - r, t, cx + r, t + 44 * S], fill=(205, 164, 74, 255)); q.polygon([(cx - 32 * S, t + 84 * S), (cx + 32 * S, t + 84 * S), (cx + 32 * S, t + 125 * S), (cx, t + 160 * S), (cx - 32 * S, t + 125 * S)], fill=(228, 190, 92, 255)); q.line([(cx - 8 * S, t + 142 * S), (cx - 4 * S, t + 112 * S), (cx + 12 * S, t + 96 * S)], fill=(16, 14, 12, 255), width=9 * S); A.paste(C, (0, 0), M); ImageDraw.Draw(A).line(P + [P[0]], fill=(120, 88, 32, 255), width=5 * S, joint='curve')
    # tulisan jok: u .15-.45, v 0-.2
    logo(d, 330 * S, 850 * S, 90 * S, 14 * S, (190, 194, 198, 255), lebar=1.12, jarak=1.2)
    A.resize((2048, 1024), Image.LANCZOS).save(D + '/stiker.png')
    # atlas layar & label kabin 1024x1024 (digambar 2x lalu diperkecil)
    q = 2; L = Image.new('RGB', (1024 * q, 1024 * q), (7, 8, 10)); d = ImageDraw.Draw(L); T = lambda x, y, t, s, c=(225, 229, 234), a='mm': d.text((x * q, y * q), t, font=_font(int(s * q)), fill=c, anchor=a); O = lambda x, y, r, c, w: d.ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], outline=c, width=int(w * q)); G_ = lambda P, c, w: d.line([(x * q, y * q) for x, y in P], fill=c, width=int(w * q), joint='curve'); R_ = lambda x0, y0, x1, y1, r, f=None, o=None, w=1: d.rounded_rectangle([x0 * q, y0 * q, x1 * q, y1 * q], r * q, fill=f, outline=o, width=int(w * q)); W = (225, 229, 234)
    R_(0, 0, 1024, 384, 0, (6, 7, 9)); R_(100, 14, 1012, 370, 10, (13, 16, 21)); G_([(34, 40), (54, 22), (74, 40)], W, 4); R_(40, 40, 68, 60, 2, W); T(160, 44, 'Cari', 24, W, 'lm'); O(134, 42, 9, W, 3); G_([(140, 49), (148, 57)], W, 3); T(990, 44, '23:42', 25, W, 'rm'); G_([(100, 78), (1012, 78)], (34, 40, 48), 2)
    for i, t in enumerate(('Navigasi', 'Media', 'Telepon', 'Mobil', 'Iklim', 'Pesan', 'Perangkat', 'Drift', 'Kamera', 'Setelan')):
        x, y = 196 + (i % 5) * 180, 150 + (i // 5) * 146; R_(x - 42, y - 44, x + 42, y + 34, 9, (18, 22, 29), (38, 44, 54), 2); T(x, y + 58, t, 20)
        if i == 0: d.polygon([(a * q, b * q) for a, b in ((x, y - 28), (x + 18, y + 16), (x, y + 6), (x - 18, y + 16))], outline=W, width=8)
        elif i == 1: G_([(x - 10, y + 10), (x - 10, y - 22), (x + 14, y - 26), (x + 14, y + 6)], W, 4); O(x - 15, y + 10, 7, W, 5); O(x + 9, y + 6, 7, W, 5)
        elif i == 2: G_([(x - 18, y - 20), (x - 12, y - 2), (x + 4, y + 12), (x + 18, y + 16)], W, 8)
        elif i == 3: G_([(x - 26, y + 6), (x - 20, y - 6), (x - 8, y - 18), (x + 10, y - 18), (x + 22, y - 6), (x + 28, y + 6), (x - 26, y + 6)], W, 4); O(x - 14, y + 8, 6, W, 4); O(x + 15, y + 8, 6, W, 4)
        elif i == 4: G_([(x, y - 26), (x, y + 6)], W, 5); O(x, y + 10, 8, W, 5)
        elif i == 5: R_(x - 22, y - 22, x + 22, y + 8, 5, None, W, 4); G_([(x - 8, y + 8), (x - 14, y + 20)], W, 4)
        elif i == 6: R_(x - 13, y - 28, x + 13, y + 20, 5, None, W, 4)
        elif i == 7: G_([(x - 24, y + 16), (x - 14, y - 6), (x + 2, y - 16), (x + 22, y - 18)], (255, 196, 40), 5); G_([(x - 8, y + 18), (x, y + 4), (x + 12, y - 4), (x + 26, y - 6)], (255, 196, 40), 5)
        elif i == 8: R_(x - 24, y - 16, x + 24, y + 16, 5, None, W, 4); O(x, y, 9, W, 4)
        else: O(x, y - 4, 13, W, 6); [G_([(x + 14 * np.cos(k), y - 4 + 14 * np.sin(k)), (x + 23 * np.cos(k), y - 4 + 23 * np.sin(k))], W, 6) for k in np.arange(8) * .785]
    cx, cy = 128, 512; d.ellipse([0, 384 * q, 256 * q, 640 * q], fill=(9, 10, 12)); O(cx, cy, 122, (90, 94, 98), 5)     # jam sprint
    for k in range(60): a = k / 60 * 2 * np.pi; r = 96 if k % 5 == 0 else 105; G_([(cx + 113 * np.sin(a), cy - 113 * np.cos(a)), (cx + r * np.sin(a), cy - r * np.cos(a))], (245, 205, 20) if k % 5 == 0 else (190, 194, 198), 5 if k % 5 == 0 else 2)
    [T(cx + 74 * np.sin(k * .5236), cy - 74 * np.cos(k * .5236), str(k * 5 or 60), 21) for k in range(0, 12, 3)]; T(cx, cy + 34, 'SPRINT', 13, (170, 174, 178)); a = 3.93; G_([(cx - 20 * np.sin(a), cy + 20 * np.cos(a)), (cx + 92 * np.sin(a), cy - 92 * np.cos(a))], (250, 212, 20), 6); O(cx, cy, 11, (30, 32, 34), 11)
    for i, t in enumerate(('DRS', 'PASM', '', 'ESC')):       # kenop setir: label + busur kuning
        x, y = 320 + i * 128, 448; O(x, y, 60, (34, 36, 38), 8); a = (150, 210) if i in (0, 1) else (-30, 30); d.arc([(x - 50) * q, (y - 50) * q, (x + 50) * q, (y + 50) * q], a[0] - 25, a[1] + 25, fill=(250, 212, 20), width=6 * q)
        if t: T(x, y - (13 if t == 'ESC' else 0), t, 27 if len(t) < 4 else 23)
        if t == 'ESC': G_([(x - 24, y + 3), (x + 24, y + 3)], W, 2); T(x, y + 19, 'TC', 25)
        if not t: [R_(x - 24 + a * 12, y - 18 + b * 12, x - 12 + a * 12, y - 6 + b * 12, 0, W if (a + b) % 2 else (20, 20, 22)) for a in range(4) for b in range(3)]
    G_([(812, 448), (852, 448)], W, 8); G_([(940, 448), (980, 448)], W, 8); G_([(960, 428), (960, 468)], W, 8)
    for i in range(5):                                       # deretan sakelar
        x, y = 304 + i * 96, 560; c = (255, 60, 40) if i == 2 else W; R_(x - 46, y - 46, x + 46, y + 46, 0, (42, 44, 47))
        if i == 2: G_([(x, y - 26), (x + 27, y + 20), (x - 27, y + 20), (x, y - 26)], c, 6)
        else: G_([(x - 24, y + 10), (x - 14, y - 10), (x + 14, y - 10), (x + 24, y + 10), (x - 24, y + 10)], c, 4); G_([(x - 8 + i * 4, y - 26), (x - 8 + i * 4, y - 14)], c, 4)
    logo(d, 268 * q, 656 * q, 50 * q, 8.5 * q, (238, 196, 20), lebar=1.12, jarak=1.2); logo(d, 660 * q, 656 * q, 44 * q, 8 * q, (235, 238, 240), 'RS', lebar=1.05, jarak=1.2)
    [T(832, 540 + i * 56, c, 40, (255, 255, 255) if c != 'D' else (90, 220, 130)) for i, c in enumerate('PRND')]; O(960, 576, 58, (60, 62, 65), 5); T(960, 536, 'AUTO', 17); G_([(960, 560), (960, 604)], W, 7)
    for i in range(4): x = 32 + i * 64; R_(x - 28, 656, x + 28, 752, 5, (24, 26, 28), (50, 52, 55), 2); G_([(x - 12, 716), (x - 12, 694), (x + 12, 694), (x + 12, 716), (x - 12, 716)], W, 3); G_([(x, 680), (x, 706)], W, 3)
    T(150, 830, 'AIRBAG', 40, (58, 60, 63)); L.resize((1024, 1024), Image.LANCZOS).save(D + '/layar.png')
    G = Image.new('RGB', (1024, 384), (5, 6, 8)); d = ImageDraw.Draw(G); d.ellipse([352, 12, 712, 372], outline=(120, 126, 132), width=16); d.text((532, 300), '0', font=_font(64), fill=(255, 255, 255), anchor='mm')
    for i in range(11): a = np.pi * (.75 + i * .15); d.text((532 + 128 * np.cos(a), 192 + 128 * np.sin(a)), str(i), font=_font(28), fill=(240, 240, 240), anchor='mm')
    for x in (180, 880): d.ellipse([x - 140, 52, x + 140, 332], outline=(40, 70, 130), width=5)
    G.save(D + '/gauge.png')
UVP = {'karbon': .034, 'alkantara': .10, 'kulit': .042}
def uv(o, k, m):
    """uv pengirim dipakai kalau ada; karbon diproyeksikan menurut arah normal"""
    me = o.data; idx = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); t = m[3] if len(m) > 3 else None
    if t is None and k in UVP:
        s = UVP[k]; v, n = m[0], np.abs(m[2]); t = np.where((n[:, 1:2] > .55), v[:, [0, 2]], np.where(n[:, 0:1] > n[:, 2:3], v[:, [2, 1]], v[:, [0, 1]])) / s
    if t is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(t)[idx].ravel())
    return o
def bahan(mob):
    import bpy, studio; E = D + '/' + mob.__name__.split('.')[-1]; os.makedirs(E, exist_ok=True); karbon(); mob.gambar(E)
    def m(n, f, r, met=0., coat=0., alpha=False, emis=0.):
        a = studio.mat(n, (1, 1, 1), met, r, coat); t = a.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f if f[0] == '/' else f'{D}/{f}'); b = t.nodes['Principled BSDF']; t.links.new(i.outputs['Color'], b.inputs['Base Color'])
        if alpha: t.links.new(i.outputs['Alpha'], b.inputs['Alpha'])
        if emis: t.links.new(i.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
        return a
    return dict(karbon=m('karbon', 'karbon.png', .38, .2, .6), stiker=m('stiker', E + '/stiker.png', .4, alpha=True), layar=m('layar', E + '/layar.png', .3, emis=1.), gauge=m('gauge', E + '/gauge.png', .3, emis=1.2))
