"""Render pratinjau: python blender/pratinjau.py <id> <folder> <a34,b34,side,front,rear,atas,foto,kokpit,...> [resolusi mesh]
Mode banding: tambahkan 'banding' -> sisi/atas/depan/belakang ortografik ditempel di bawah foto acuan ref/<id>-*.png (kalau ada)."""
import sys, os, time, numpy as np; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import studio, bagian, tekstur, mobil; t = time.time(); I, O, V = sys.argv[1], sys.argv[2], sys.argv[3].split(','); os.makedirs(O, exist_ok=True); Mb = mobil.muat(I)
B, K = Mb.rakit_mobil(float(sys.argv[4]) if len(sys.argv) > 4 else .016); print('rakit', round(time.time() - t, 1))
s = studio.fresh(); studio.studio(s); W = {}
D = dict(cat=((.3, .3, .3), .25, .30, 1), abu=((.028, .03, .033), .4, .35), alkantara=((.045, .046, .050), 0, .95), kulit=((.025, .025, .027), 0, .5), jahit=((.02, .07, .45), 0, .6), kuning=((.75, .55, .01), 0, .6), sabuk=((.02, .06, .28), 0, .8), hitam=((.012, .012, .013), 0, .45), gelap=((.004, .004, .004), 0, .6), krom=((.6, .6, .62), 1, .18), merah2=((.25, .006, .006), 0, .15, 1), oranye=((.8, .22, .01), 0, .2, 1), oranye2=((.72, .16, .01), 0, .2, 1), titanium=((.42, .37, .32), 1, .28), piano=((.006, .006, .007), 0, .06, 1), ban=((.012, .012, .012), 0, .75), velg=((.018, .045, .20), .75, .28, .6), cakram=((.16, .16, .16), .7, .4), kaliper=((.01, .01, .01), .2, .3, 1))
mats = {k: studio.mat(k, *v) for k, v in D.items()}; mats.update(kaca=studio.mat('kaca', (.02, .03, .03), 0, .03, 1, .32), mika=studio.mat('mika', (.02, .022, .025), 0, .03, 1, .28), merah=studio.mat('merah', (.5, .01, .01), 0, .3, 0, 1, (1, .03, .02), 6), drl=studio.mat('drl', (.8, .82, .85), 0, .15, 1, 1, (1, 1, 1), 1.2), spion=studio.mat('spion', (.5, .52, .55), 1, .05), spionluar=studio.mat('spionluar', (.5, .52, .55), 1, .05))
for k, c in Mb.WARNA.items(): mats[k] = studio.mat(k, c, 0, .5)
for k, b in Mb.BAHAN.items(): mats[k] = studio.mat(k, b['col'], b.get('metal', 0), b.get('rough', .4), b.get('coat', 0))
mats.update(tekstur.bahan(Mb)); T = 0
def put(k, m): tekstur.uv(studio.obj(k, m[0], m[1], mats[k], m[2]), k, m)
for k, L in Mb.rakit_kabin().items(): B.setdefault(k, []); B[k] += L
for k, L in B.items():
    if L: m = bagian.rakit(*L); T += len(m[1]); put(k, m)
for dp, (tx, y, z) in ((1, Mb.RODA['depan']), (0, Mb.RODA['belakang'])):
    R = dict(Mb.roda(dp)); R['kaliper'] = [Mb.kaliper(dp)]
    for k, L in R.items(): m = bagian.pindah(bagian.rakit(*L), (tx, y, z)); T += 2 * len(m[1]); put(k, m); put(k, bagian.cermin(m))
for k, L in Mb.setir().items(): m = bagian.pindah(bagian.rakit(*L), Mb.SETIR[:3], Mb.SETIR[3]); T += len(m[1]); put(k, m)
print('segitiga', T, round(time.time() - t, 1), flush=True); e = Mb.MATA
C = dict(a34=((-3.7, -5.6, 1.5), (0, -.15, .55), 62, (960, 504)), b34=((-4.0, 5.4, 1.7), (0, .15, .6), 62, (960, 504)), side=((-12, 0, .75), (0, 0, .66), 88, (1200, 440)), front=((0, -9, 1.0), (0, 0, .66), 125, (1000, 620)), rear=((0, 9, 1.0), (0, 0, .66), 125, (1000, 620)), foto=((-3.1, -4.4, 2.2), (.05, 0, .5), 50, (1000, 760)), kokpit=((e[0], -e[2], e[1]), (e[0] - .06, -e[2] - 1.42, e[1] - .205), 21, (1100, 620)), bumper=((-1.5, -4.2, .55), (-.35, -1.9, .36), 75, (1000, 640)), lampu=((-1.6, -3.9, 1.1), (-.35, -1.7, .55), 80, (1000, 640)), buritan=((-1.7, 4.2, 1.2), (-.2, 1.9, .65), 62, (1000, 640)), atas=((-.01, 0, 14), (0, 0, 0), 100, (1200, 560)))
for n in V:
    if n in C: l, tt, L, r = C[n]; studio.shot(s, f'{O}/{n}.png', l, tt, L, r, 14)
if 'banding' in V:
    import bpy; from PIL import Image; R0 = os.path.join(A, '..', 'ref')
    for n, l, up, w, h in (('samping', (-12, 0, .62), (np.pi / 2, 0, -np.pi / 2), 5.0, 1.67), ('atas', (0, 0, 12), (0, 0, -np.pi / 2), 5.0, 2.5), ('depan', (0, -12, .62), (np.pi / 2, 0, 0), 2.7, 1.52), ('belakang', (0, 12, .62), (np.pi / 2, 0, np.pi), 2.7, 1.52)):
        c = bpy.data.cameras.new('o'); o = bpy.data.objects.new('o', c); bpy.context.collection.objects.link(o); o.location, o.rotation_euler = l, up; c.type = 'ORTHO'; c.ortho_scale = w; s.camera = o; px = 1000 if w > 3 else 800; s.render.resolution_x, s.render.resolution_y = px, int(px * h / w); s.cycles.samples = 10; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; f = f'{O}/o-{n}.png'; s.render.filepath = f; bpy.ops.render.render(write_still=True); a = Image.open(f).convert('RGB'); r = f'{R0}/{I}-{n}.png'
        if os.path.exists(r): b = Image.open(r).convert('RGB'); b = b.resize((a.width, int(b.height * a.width / b.width))); q = Image.new('RGB', (a.width, a.height + b.height)); q.paste(b, (0, 0)); q.paste(a, (0, b.height)); q.save(f'{O}/banding-{n}.png')
print('total', round(time.time() - t, 1))
