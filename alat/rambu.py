"""Atlas rambu tol hijau (tulisan buatan sendiri): python alat/rambu.py <folder font> <keluar.png>; posisi ke blender/kota/rambu.json"""
import sys, json, glob; from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1]; cari = lambda *k: next(f for f in sorted(glob.glob(F + '/**/*.*tf', recursive=True) + glob.glob('/usr/share/fonts/**/*.*t[tc]*', recursive=True)) if all(x.lower() in f.lower() for x in k)); S = 1024; im = Image.new('RGB', (S, S), (8, 74, 48)); d = ImageDraw.Draw(im); J = {}
jp = cari('plus') if glob.glob(F + '/*lus*') else cari('ipagp'); la = cari('overpass') if glob.glob(F + '/*verpass*') else jp; x = y = 0
def panel(n, j, l, no, w=500, h=200, bg=(0, 92, 58), panah=True):
    global x, y
    if x + w > S: x = 0; y += h + 6
    d.rounded_rectangle((x + 2, y + 2, x + w - 3, y + h - 3), 16, bg, (245, 245, 245), 6); f = ImageFont.truetype(jp, 84 if len(j) < 6 else 62); d.text((x + 34, y + 20), j, 'white', f); d.text((x + 36, y + 128), l, 'white', ImageFont.truetype(la, 44))
    if no: d.rounded_rectangle((x + w - 118, y + 26, x + w - 28, y + 92), 14, (245, 245, 245)); d.text((x + w - 73, y + 59), no, bg, ImageFont.truetype(la, 46), anchor='mm')
    if panah: cx, cy = x + w - 73, y + 144; d.polygon([(cx, cy - 34), (cx + 30, cy + 2), (cx + 11, cy + 2), (cx + 11, cy + 32), (cx - 11, cy + 32), (cx - 11, cy + 2), (cx - 30, cy + 2)], 'white')
    J[n] = [x, y, w, h]; x += w + 6
panel('shibuya', '渋谷', 'Shibuya', '3'); panel('ginza', '銀座', 'Ginza', 'C1'); panel('odaiba', 'お台場', 'Odaiba', '11'); panel('wangan', '湾岸線', 'Wangan Route', 'B'); panel('arena', '埠頭', 'Futo parking', 'P'); panel('terowongan', 'トンネル', 'Tunnel 500 m', '', bg=(20, 60, 140), panah=False)
im.save(sys.argv[2]); json.dump(J, open('blender/kota/rambu.json', 'w'))
