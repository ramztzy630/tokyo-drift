import sys, time, numpy as np; sys.path.insert(0, '.'); import bodi, studio; t = time.time()
v, f, n = bodi.mesh(.02); print('mesh', len(v), round(time.time() - t, 1))
s = studio.fresh(); studio.studio(s); m = studio.mat('cat', (.23, .33, .43), .25, .3, 1.)
k = v[f].mean(1)[:, 0] > 0; f = f[k]
studio.obj('b', v, f, m, n); studio.obj('b2', v * [-1, 1, 1], f[:, ::-1], m, n * [-1, 1, 1])
O = sys.argv[1]
for name, l, t_, L, r in [('a34', (-3.7, -5.6, 1.5), (0, -.15, .55), 62, (800, 420)), ('b34', (-4.0, 5.4, 1.7), (0, .15, .55), 62, (800, 420)), ('side', (-12, 0, .75), (0, 0, .66), 88, (900, 330)), ('front', (0, -9, 1.0), (0, 0, .60), 125, (600, 400)), ('top', (0, 0, 14), (0, 0, 0), 100, (900, 400))]:
    if name == 'top':
        import bpy; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = (0, 0, 14); o.rotation_euler = (0, 0, -1.5708); c.lens = 100; s.camera = o; s.render.resolution_x, s.render.resolution_y = r; s.render.filepath = f'{O}/top.png'; bpy.ops.render.render(write_still=True); continue
    studio.shot(s, f'{O}/{name}.png', l, t_, L, r, 8)
from PIL import Image
a = [Image.open(f'{O}/{n}.png').convert('RGB') for n in ('a34', 'b34', 'side', 'front', 'top')]; c = Image.new('RGB', (1800, 1150))
for i, p in zip(a, [(0, 0), (900, 0), (0, 420), (900, 420), (0, 750)]): c.paste(i, p)
c.save(f'{O}/all.png')
print('total', round(time.time() - t, 1))
