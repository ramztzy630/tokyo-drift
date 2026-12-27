"""Stiker & layar 911 Turbo S. Atlas layar memakai dasar GT3 RS, labelnya diganti."""
import numpy as np, tekstur; from PIL import Image, ImageDraw, ImageFont
def gambar(D):
    tekstur.gambar_gt3rs(D); F = tekstur._font; S = 2; A0 = Image.open(D + '/stiker.png'); lencana = A0.crop((0, 768, 216, 1024))
    A = Image.new('RGBA', (2048 * S, 1024 * S), (8, 9, 10, 0)); d = ImageDraw.Draw(A); hitam = (10, 11, 12, 255)
    for i, ch in enumerate('PORSCHE'):                      # v .75-1
        d.text(((150 + i * 291) * S, 128 * S), ch, font=F(200 * S), fill=(150, 154, 158, 255), anchor='mm')
    tekstur.HURUF.update({'9': [[(.12, .95), (.8, .95), (1.0, .78), (1.0, .25), (.82, .08), (.3, .08), (.1, .22), (.1, .42), (.28, .56), (1.0, .56)]], '1': [[(.55, .1), (.55, .95)]]})
    tekstur.logo(d, 40 * S, 330 * S, 170 * S, 40 * S, hitam, '911', lebar=1.05, jarak=1.1, miring=.12)
    m = Image.new('L', (1500 * S, 330 * S), 0); q = ImageDraw.Draw(m)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', 250 * S)
    except OSError: f = F(250 * S)
    q.text((20 * S, 165 * S), 'turbo S', font=f, fill=255, anchor='lm'); A.paste(Image.new('RGBA', m.size, hitam), (760 * S, 262 * S), m)
    A = A.resize((2048, 1024), Image.LANCZOS); A.paste(lencana, (0, 768)); A.save(D + '/stiker.png')
    L = Image.open(D + '/layar.png').convert('RGB'); d = ImageDraw.Draw(L)
    d.rectangle([258, 640, 640, 727], fill=(7, 8, 10)); d.text((449, 684), 'turbo S', font=F(58), fill=(214, 216, 220), anchor='mm'); d.rectangle([644, 640, 770, 714], fill=(7, 8, 10)); d.text((707, 677), 'turbo S', font=F(26), fill=(214, 216, 220), anchor='mm')
    for j, t in enumerate(('0', 'N', 'S', 'S+')):            # kenop mode satu buah: 0 N S S+
        x, y = 320 + j * 128, 448; d.rectangle([x - 62, y - 62, x + 62, y + 62], fill=(7, 8, 10))
    for j in range(4):
        x, y = 320 + j * 128, 448; d.ellipse([x - 60, y - 60, x + 60, y + 60], outline=(36, 38, 41), width=6)
        for k, t in enumerate(('0', 'N', 'S', 'S+')): a = np.pi * (1.0 + k / 3); d.text((x + 42 * np.cos(a), y + 42 * np.sin(a)), t, font=F(20), fill=(250, 212, 20) if t == 'S+' else (225, 229, 234), anchor='mm')
        d.ellipse([x - 15, y + 2, x + 15, y + 32], outline=(225, 229, 234), width=4)
    L.save(D + '/layar.png')
