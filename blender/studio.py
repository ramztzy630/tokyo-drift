"""Bantuan render Blender (Cycles CPU)."""
import bpy, math, os
from mathutils import Vector
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    return s
def mat(name, col, metal=0., rough=.4, coat=0., alpha=1., emis=None, es=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04; b.inputs['Alpha'].default_value = alpha
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = es
    return m
def obj(name, v, f, m=None, n=None):
    import numpy as np
    v, f = np.asarray(v, float), np.asarray(f, int); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).ravel())   # y-atas -> z-atas
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if n is not None: me.normals_split_custom_set_from_vertices(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1).tolist())
    return o
def light(loc, size, e, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector((0, 0, .5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
def studio(s, bg=.75):
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (bg, bg, bg * 1.03, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('lantai', (.30, .30, .31), 0, .5))
    light((0, 0, 5), 1.6, 230, sy=6); light((-5, -4, 2.6), 1., 120, sy=4); light((5, -3, 2.2), 1., 90, sy=4); light((0, 6, 2.5), 4, 90, sy=1)
def shot(s, path, loc, tgt, lens=60, res=(960, 540), spp=24, ortho=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    s.camera = o; s.render.resolution_x, s.render.resolution_y = res; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.filepath = path; bpy.ops.render.render(write_still=True)
