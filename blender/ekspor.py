"""Bangun -> sederhanakan -> bake AO ke warna titik -> GLB untuk game."""
import sys, os, json, subprocess, tempfile, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, studio, bagian, tekstur, mobil; t0 = time.time(); M = mobil.muat(sys.argv[1]); OUT = sys.argv[2]
WARNA = dict(hitam=(.013, .013, .014), gelap=(.004, .004, .0045), abu=(.028, .03, .033), alkantara=(.085, .087, .094), kulit=(.055, .056, .060), jahit=(.02, .07, .45), kuning=(.75, .55, .01), sabuk=(.02, .06, .28), oranye=(.8, .22, .01), merah2=(.30, .008, .008), ban=(.012, .012, .0125), kaliper=(.012, .012, .012), krom=(.62, .62, .64), velg=(.022, .055, .25), cakram=(.17, .17, .175))
WARNA.update(oranye2=(.72, .16, .01), titanium=(.42, .37, .32), piano=(.006, .006, .007)); WARNA.update(M.WARNA)
GRUP = {'spion': 'spion', 'spionluar': 'spionluar', **{k: 'polos' for k in ('hitam', 'gelap', 'abu', 'jahit', 'kuning', 'sabuk', 'oranye', 'merah2', 'ban', 'kaliper')}, **{k: 'kilap' for k in ('krom', 'velg', 'cakram')}, 'gauge': 'gauge', 'oranye2': 'polos', 'titanium': 'kilap'}; GRUP.update(M.GRUP)
B, K = M.rakit_mobil(.013); print('rakit', round(time.time() - t0, 1), flush=True)
N = {'bodi': (B, (0, 0, 0)), 'kabin': (M.rakit_kabin(), (0, 0, 0)), 'setir': (M.setir(), (0, 0, 0)), 'roda_depan': (M.roda(1), (0, 0, 0)), 'roda_belakang': (M.roda(0), (0, 0, 0)), 'kaliper_depan': ({'kaliper': [M.kaliper(1)]}, (0, 0, 0)), 'kaliper_belakang': ({'kaliper': [M.kaliper(0)]}, (0, 0, 0))}
KUNCI = {'cat', 'piano', 'karbon', 'kaca', 'hitam', 'krom', 'mika', 'abu', 'drl'}; tmp = tempfile.mkdtemp(); jobs = []; P = []
def las(v, f, n, u): # gabungkan titik kembar
    k = np.round(np.hstack([v / 1e-4, n * 40, u * 2000])).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; return v[i], f, n[i], u[i]
for node, (D, _) in N.items():
    for k, L in D.items():
        m = bagian.rakit(*L); v, f, n = m[:3]; u = m[3] if len(m) > 3 else None
        if u is None: a = np.abs(n); u = np.where(a[:, 1:2] > .55, v[:, [0, 2]], np.where(a[:, 0:1] > a[:, 2:3], v[:, [2, 1]], v[:, [0, 1]])) / tekstur.UVP[k] if k in tekstur.UVP else np.zeros((len(v), 2))
        v, f, n, u = las(v, f, n, u)
        for lod in ((0, 1) if node in ('bodi', 'roda_depan', 'roda_belakang') else (0,)):
            i = len(P); err = (0 if k in ('stiker', 'gauge', 'layar', 'spion', 'spionluar', 'jahit') else .0009 if node == 'bodi' else .0006) if lod == 0 else .012 if node == 'bodi' else .006; P.append((node + ('_jauh' if lod else ''), k, v, f, n, u)); jobs.append(dict(id=i, err=err, kunci=lod == 0 and k in KUNCI and node == 'bodi'))
            v.astype('f4').tofile(f'{tmp}/{i}.v'); np.hstack([n, u * .05]).astype('f4').tofile(f'{tmp}/{i}.a'); f.astype('u4').tofile(f'{tmp}/{i}.f')
json.dump(jobs, open(tmp + '/masuk.json', 'w')); print(subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sederhana.mjs'), tmp], capture_output=True, text=True, check=True).stdout.strip(), flush=True)
s = studio.fresh(); s.world = bpy.data.worlds.new('w'); s.world.light_settings.distance = .35; bah = tekstur.bahan(M); MT = lambda g: bah.get(g) or bpy.data.materials.get(g) or studio.mat(g, (1, 1, 1)); gab = {}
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
    s.cycles.samples = 48; bpy.ops.object.select_all(action='DESELECT'); a = [o for (nd, g), (o, c) in OB.items() if nd in kel and g in ('cat', 'karbon', 'polos', 'kilap', 'alkantara', 'kulit', 'piano', 'cahaya')]
    for o in a: at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
# cat dibake 5 mm di atas permukaannya: titik yang tertutup pita garis panel (naik 2 mm) tidak jadi hitam
def geser_cat(j):
    if ('bodi', 'cat') not in OB: return
    o = OB[('bodi', 'cat')][0]; n = len(o.data.vertices); p, q = np.zeros(n * 3, 'f4'), np.zeros(n * 3, 'f4'); o.data.vertices.foreach_get('co', p); q = geser_cat.n if j < 0 else (o.data.vertices.foreach_get('normal', q), q)[1]; geser_cat.n = q; o.data.vertices.foreach_set('co', p + q * j); o.data.update()
geser_cat(.005); bake(('bodi',), ('bodi',)); geser_cat(-.005)
# kabin & setir: cahaya langit lewat kaca (langsung + pantulan), bukan AO rata
def bake_langit():
    w = s.world; w.use_nodes = True; t = w.node_tree; g, sp, mr = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.15; mr.inputs[2].default_value = .55; mr.inputs[3].default_value = .16; mr.inputs[4].default_value = 1.15; t.links.new(g.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], t.nodes['Background'].inputs[1]); t.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
    for (nd, g), (o, c) in OB.items():
        o.hide_render = nd not in ('bodi', 'kabin', 'setir') or g in ('kaca', 'mika', 'stiker', 'layar', 'gauge')
        if nd == 'setir': o.location = (M.SETIR[0], -M.SETIR[2], M.SETIR[1]); o.rotation_euler = (M.SETIR[3], 0, 0)
    for g in {g for _, g in OB}:
        b = MT(g).node_tree.nodes['Principled BSDF'].inputs['Base Color']; [MT(g).node_tree.links.remove(l) for l in list(b.links) if g not in ('layar', 'gauge', 'stiker', 'karbon')]; b.default_value = (.32, .32, .33, 1)
    s.cycles.samples = 40; s.cycles.max_bounces = 3; s.render.bake.use_pass_color = False; bpy.ops.object.select_all(action='DESELECT')
    for (nd, g), (o, c) in OB.items():
        if nd in ('kabin', 'setir') and g in ('karbon', 'polos', 'kilap', 'alkantara', 'kulit'): at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    for (nd, g), (o, c) in OB.items():
        if nd == 'setir': o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
def saring(o, a, r=.055, k=28):
    """AO cat: titik yang kebetulan tertutup garis panel/celah tipis jangan menggelapkan segitiga lebar di sekitarnya (ambil median tetangga searah)"""
    from scipy.spatial import cKDTree; n = len(o.data.vertices); p, q = np.zeros(n * 3, 'f4'), np.zeros(n * 3, 'f4'); o.data.vertices.foreach_get('co', p); o.data.vertices.foreach_get('normal', q); p, q = p.reshape(-1, 3), q.reshape(-1, 3); a = a.reshape(-1, 4).copy()
    d, i = cKDTree(p).query(p, k); ok = (d < r) & (np.einsum('ij,ikj->ik', q, q[i]) > .80); v = np.where(ok, a[i, 0], np.nan); a[:, 0] = np.maximum(np.nanpercentile(v, 60, axis=1), a[:, 0] * .5 + .5 * np.nanmean(v, 1)); return a.ravel()
bake_langit(); bake(('roda_depan',), ('roda_depan',)); bake(('roda_belakang',), ('roda_belakang',)); print('AO', round(time.time() - t0, 1), flush=True)
for (nd, g), (o, c) in OB.items():
    o.hide_render = False; at = o.data.color_attributes.get('Col'); ao = np.ones(len(c))
    if at: a = np.zeros(len(c) * 4, 'f4'); at.data.foreach_get('color', a); a = saring(o, a) if (nd, g) == ('bodi', 'cat') else a; ao = a.reshape(-1, 4)[:, 0]; ao = np.clip((ao - .08) / .80, 0, 1); ao = .22 + .78 * ao if g != 'cat' else .45 + .55 * ao; ao = np.clip(a.reshape(-1, 4)[:, 0] * 2.4, 0, 1.6) ** .64 + .05 if nd in ('kabin', 'setir') else ao
    else: at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.hstack([c * ao[:, None], np.ones((len(c), 1))]).astype('f4').ravel()); o.data.color_attributes.active_color = at; o.data.color_attributes.render_color_index = 0
tri = {}
for (nd, g), (o, c) in OB.items(): tri[nd] = tri.get(nd, 0) + len(o.data.polygons)
print(tri); bpy.ops.export_scene.gltf(filepath=OUT, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_image_format='NONE' if False else 'AUTO', export_apply=False, export_tangents=False); print('GLB', os.path.getsize(OUT) // 1024, 'KB', round(time.time() - t0, 1))
