"""Tumpuk modul fasad & atlas papan jadi webp di model/: python kemas_tekstur.py <folder fasad>"""
import sys, numpy as np; from PIL import Image
d = sys.argv[1]; o = 'model/'
def tumpuk(j, n, m, W, H, out, q, L=False):
    im = Image.new('L' if L else 'RGB', (W, H * n))
    for k in range(n): im.paste(Image.open(f'{d}/{j}{k:02d}_{m}.png').convert('L' if L else 'RGB').resize((W, H), Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM), (0, H * k))
    im.save(o + out, quality=q, method=6)
for j, n, W, H, nm in (('u', 18, 512, 512, 'fasad'), ('s', 16, 1024, 512, 'toko')):
    tumpuk(j, n, 'dasar', W, H, nm + '-dasar.webp', 84); tumpuk(j, n, 'glow', W, H, nm + '-nyala.webp', 84); tumpuk(j, n, 'topeng', W, H, nm + '-kaca.webp', 70, True); tumpuk(j, n, 'relief', W // 2 if j == 's' else W, H, nm + '-relief.webp', 90)
Image.open(d + '/papan.png').crop((0, 0, 2048, 2048)).save(o + 'papan.webp', quality=88, method=6)
