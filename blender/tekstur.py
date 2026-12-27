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
def buat():
    n = 128; k = n // 8; im = np.zeros((n, n, 3), np.uint8)
    for y in range(n):
        for x in range(n):
            i, j = x // k, y // k; w = (i + j) % 4 < 2; t = ((y % k) if w else (x % k)) / k; e = np.sin(np.pi * t) ** .5; v = (50 if w else 32) * (.55 + .45 * e) + ((x + y) % 3) * 2; im[y, x] = (v, v * 1.02, v * 1.05)
    Image.fromarray(im).save(D + '/karbon.png')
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
    L = Image.new('RGB', (1024, 384), (8, 10, 14)); d = ImageDraw.Draw(L); d.text((60, 28), 'Nav', font=_font(26), fill=(235, 238, 242)); d.text((930, 28), '23:42', font=_font(26), fill=(235, 238, 242))
    for i, t in enumerate(('Navigasi', 'Media', 'Telepon', 'Mobil', 'Iklim', 'Pesan', 'Perangkat', 'Drift', 'Kamera', 'Setelan')):
        x, y = 110 + (i % 5) * 200, 140 + (i // 5) * 140; d.rounded_rectangle([x - 34, y - 44, x + 34, y + 18], 14, fill=(28, 34, 44)); d.ellipse([x - 13, y - 26, x + 13, y], outline=(225, 230, 236), width=4); d.text((x, y + 42), t, font=_font(20), fill=(205, 210, 216), anchor='mm')
    L.save(D + '/layar.png')
    G = Image.new('RGB', (1024, 384), (5, 6, 8)); d = ImageDraw.Draw(G); d.ellipse([352, 12, 712, 372], outline=(120, 126, 132), width=16); d.text((532, 300), '0', font=_font(64), fill=(255, 255, 255), anchor='mm')
    for i in range(11): a = np.pi * (.75 + i * .15); d.text((532 + 128 * np.cos(a), 192 + 128 * np.sin(a)), str(i), font=_font(28), fill=(240, 240, 240), anchor='mm')
    for x in (180, 880): d.ellipse([x - 140, 52, x + 140, 332], outline=(40, 70, 130), width=5)
    G.save(D + '/gauge.png')
UVP = {'karbon': .034}
def uv(o, k, m):
    """uv pengirim dipakai kalau ada; karbon diproyeksikan menurut arah normal"""
    me = o.data; idx = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); t = m[3] if len(m) > 3 else None
    if t is None and k in UVP:
        s = UVP[k]; v, n = m[0], np.abs(m[2]); t = np.where((n[:, 1:2] > .55), v[:, [0, 2]], np.where(n[:, 0:1] > n[:, 2:3], v[:, [2, 1]], v[:, [0, 1]])) / s
    if t is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(t)[idx].ravel())
    return o
def bahan():
    import bpy, studio
    if not os.path.exists(D + '/gauge.png') or os.path.getmtime(__file__) > os.path.getmtime(D + '/gauge.png'): buat()
    def m(n, f, r, met=0., coat=0., alpha=False, emis=0.):
        a = studio.mat(n, (1, 1, 1), met, r, coat); t = a.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{D}/{f}'); b = t.nodes['Principled BSDF']; t.links.new(i.outputs['Color'], b.inputs['Base Color'])
        if alpha: t.links.new(i.outputs['Alpha'], b.inputs['Alpha'])
        if emis: t.links.new(i.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis
        return a
    return dict(karbon=m('karbon', 'karbon.png', .38, .2, .6), stiker=m('stiker', 'stiker.png', .4, alpha=True), layar=m('layar', 'layar.png', .3, emis=1.), gauge=m('gauge', 'gauge.png', .3, emis=1.2))
