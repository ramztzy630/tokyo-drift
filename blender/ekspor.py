"""Bangun -> sederhanakan -> bake AO ke warna titik -> GLB untuk game."""
import sys, os, json, subprocess, tempfile, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, studio, gt3rs, bagian, kabin, tekstur; t0 = time.time(); OUT = sys.argv[1]
WARNA = dict(hitam=(.013, .013, .014), gelap=(.004, .004, .0045), abu=(.028, .03, .033), alkantara=(.045, .046, .05), kulit=(.025, .025, .027), jahit=(.02, .07, .45), kuning=(.75, .55, .01), sabuk=(.02, .06, .28), oranye=(.8, .22, .01), merah2=(.30, .008, .008), ban=(.012, .012, .0125), kaliper=(.012, .012, .012), krom=(.62, .62, .64), velg=(.022, .055, .25), cakram=(.17, .17, .175))
GRUP = {**{k: 'polos' for k in ('hitam', 'gelap', 'abu', 'alkantara', 'kulit', 'jahit', 'kuning', 'sabuk', 'oranye', 'merah2', 'ban', 'kaliper')}, **{k: 'kilap' for k in ('krom', 'velg', 'cakram')}, 'gauge': 'gauge'}
B, K = gt3rs.rakit_mobil(.013); print('rakit', round(time.time() - t0, 1), flush=True)
N = {'bodi': (B, (0, 0, 0)), 'kabin': (kabin.rakit_kabin(), (0, 0, 0)), 'setir': (kabin.setir(), (0, 0, 0)), 'roda_depan': (gt3rs.roda(1), (0, 0, 0)), 'roda_belakang': (gt3rs.roda(0), (0, 0, 0)), 'kaliper_depan': ({'kaliper': [gt3rs.kaliper(1)]}, (0, 0, 0)), 'kaliper_belakang': ({'kaliper': [gt3rs.kaliper(0)]}, (0, 0, 0))}
KUNCI = {'cat', 'karbon', 'kaca', 'hitam', 'krom', 'mika', 'abu', 'drl'}; tmp = tempfile.mkdtemp(); jobs = []; P = []
def las(v, f, n, u): # gabungkan titik kembar
    k = np.round(np.hstack([v / 1e-4, n * 40, u * 2000])).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return v[i], f, n[i], u[i]
for node, (D, _) in N.items():
    for k, L in D.items():
        m = bagian.rakit(*L); v, f, n = m[:3]; u = m[3] if len(m) > 3 else None
        if u is None: a = np.abs(n); u = np.where(a[:, 1:2] > .55, v[:, [0, 2]], np.where(a[:, 0:1] > a[:, 2:3], v[:, [2, 1]], v[:, [0, 1]])) / tekstur.UVP['karbon'] if k == 'karbon' else np.zeros((len(v), 2))
        v, f, n, u = las(v, f, n, u)
        for lod in ((0, 1) if node == 'bodi' else (0,)):
            i = len(P); err = (0 if k in ('stiker', 'gauge', 'layar') else .0009 if node == 'bodi' else .0006) if lod == 0 else .012; P.append((node + ('_jauh' if lod else ''), k, v, f, n, u)); jobs.append(dict(id=i, err=err, kunci=lod == 0 and k in KUNCI and node == 'bodi'))
            v.astype('f4').tofile(f'{tmp}/{i}.v'); np.hstack([n, u * .05]).astype('f4').tofile(f'{tmp}/{i}.a'); f.astype('u4').tofile(f'{tmp}/{i}.f')
json.dump(jobs, open(tmp + '/masuk.json', 'w')); print(subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sederhana.mjs'), tmp], capture_output=True, text=True, check=True).stdout.strip(), flush=True)
s = studio.fresh(); s.world = bpy.data.worlds.new('w'); s.world.light_settings.distance = .35; bah = tekstur.bahan(); MT = lambda g: bah.get(g) or bpy.data.materials.get(g) or studio.mat(g, (1, 1, 1)); gab = {}
for i, (node, k, v, f, n, u) in enumerate(P):
    o = np.fromfile(f'{tmp}/{i}.o', 'u4').reshape(-1, 3)
    if not len(o): continue
    q, inv = np.unique(o, return_inverse=True); c = np.tile(WARNA.get(k, (1, 1, 1)), (len(q), 1)); gab.setdefault((node, GRUP.get(k, k)), []).append((v[q], inv.reshape(-1, 3), n[q], u[q], c))
OB = {}
for (node, g), L in gab.items():
    m = bagian.rakit(*[x[:4] for x in L]); c = np.vstack([x[4] for x in L]); o = studio.obj(f'{node}__{g}', m[0], m[1], MT(g), m[2]); l = o.data.uv_layers.new(name='UVMap'); idx = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', m[3][idx].ravel()); OB[(node, g)] = (o, c)
# AO: roda dan setir dibake di tempatnya sendiri; bodi+kabin bersama
def bake(kel, tampak):
    for (nd, g), (o, c) in OB.items(): o.hide_render = nd not in tampak or g in ('kaca', 'mika', 'stiker')
    s.cycles.samples = 24; bpy.ops.object.select_all(action='DESELECT'); a = [o for (nd, g), (o, c) in OB.items() if nd in kel and g in ('cat', 'karbon', 'polos', 'kilap')]
    for o in a: at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
bake(('bodi',), ('bodi',)); bake(('kabin',), ('bodi', 'kabin')); bake(('setir',), ('setir',)); bake(('roda_depan',), ('roda_depan',)); bake(('roda_belakang',), ('roda_belakang',)); print('AO', round(time.time() - t0, 1), flush=True)
for (nd, g), (o, c) in OB.items():
    o.hide_render = False; at = o.data.color_attributes.get('Col'); ao = np.ones(len(c))
    if at: a = np.zeros(len(c) * 4, 'f4'); at.data.foreach_get('color', a); ao = a.reshape(-1, 4)[:, 0]; ao = np.clip((ao - .08) / .80, 0, 1); ao = .22 + .78 * ao if g != 'cat' else .45 + .55 * ao
    else: at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.hstack([c * ao[:, None], np.ones((len(c), 1))]).astype('f4').ravel()); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
tri = {}
for (nd, g), (o, c) in OB.items(): tri[nd] = tri.get(nd, 0) + len(o.data.polygons)
print(tri); bpy.ops.export_scene.gltf(filepath=OUT, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_image_format='NONE' if False else 'AUTO', export_apply=False, export_tangents=False); print('GLB', os.path.getsize(OUT) // 1024, 'KB', round(time.time() - t0, 1))
