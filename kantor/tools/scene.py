"""The office as a Blender scene: used to look at it and to work out the light."""
import bpy, sys, os, numpy as np
from PIL import Image
from office import *
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, '..', 'public', 'tex')
SUN = np.array([.36, -.55, .80]); SUN = SUN / np.linalg.norm(SUN)
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
mean = {k: lin(np.asarray(Image.open(f'{TEX}/{k}_c.webp').resize((64, 64)), float) / 255).mean((0, 1)) for k in LAY}
def albedo(k): m = MAT[k]; return np.clip(lin(hexc(m[1])) * mean[m[0]], 0, .92)

def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.max_bounces = 10; c.diffuse_bounces = 8; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; return s
_m = {}
def mat(k, look=False, grey=False):
    key = (k, look, grey)
    if key in _m: return _m[key]
    m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = albedo(k); L, h, rg, me, sc, gl = MAT[k]
    if grey: a = np.full(3, a.mean())
    if k in ALPHA:
        tr = t.nodes.new('ShaderNodeBsdfTransparent'); c = 1 - (1 - lin(hexc(h))) * ALPHA[k]; tr.inputs[0].default_value = (*(c if k != 'microglass' else c * .2), 1); t.links.new(tr.outputs[0], o.inputs[0])
    elif look and gl:
        e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*a, 1); e.inputs[1].default_value = {1: 6, 2: 5, 3: 6, 4: 1.7}.get(gl, 1); t.links.new(e.outputs[0], o.inputs[0])
    elif look:
        p = t.nodes.new('ShaderNodeBsdfPrincipled'); im = t.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{TEX}/{L}_c.webp', check_existing=True); mx = t.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = lin(hexc(h)); uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'uv'; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs[3].default_value = (sc, sc, sc)
        t.links.new(uv.outputs[0], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0]); t.links.new(im.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = min(1, {'floor': .42, 'quartz': .24, 'leather': .47, 'teak': .36, 'walnut': .44, 'oak': .44}.get(L, .5 if L == 'flat' else .9) * rg); p.inputs['Metallic'].default_value = me; t.links.new(p.outputs[0], o.inputs[0])
    else:
        d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*a, 1); t.links.new(d.outputs[0], o.inputs[0])
    _m[key] = m; return m

def mesh(name, part, look=False, grey=False, xf=None):
    ks = list(dict.fromkeys(k for m, k in part)); J = join([m for m, k in part]); me = bpy.data.meshes.new(name); me.vertices.add(len(J.P)); me.vertices.foreach_set('co', J.P.astype('f').ravel()); n = len(J.T); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', J.T.astype('i').ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype='i')); me.polygons.foreach_set('loop_total', np.full(n, 3, 'i')) if 0 else None
    for k in ks: me.materials.append(mat(k, look, grey))
    me.polygons.foreach_set('material_index', np.concatenate([np.full(len(m.T), ks.index(k)) for m, k in part]).astype('i')); me.update(calc_edges=True); me.normals_split_custom_set(J.N[J.T.ravel()].astype('f')); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', J.UV[J.T.ravel()].astype('f').ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if xf is not None:
        import mathutils; o.matrix_world = mathutils.Matrix(xf.tolist())
    return o
def objects(look=False, grey=False, only=None, skip=()):
    out = []; ch = {}
    for o in W['obj']:
        if (only and o['t'] not in only) or o['t'] in skip: continue
        A = Tr(o['x'], o['y'], o['z']) @ Rz(o['a']); A = A @ Sc(1, 1, o['h']) if 'h' in o else A; b = mesh(o['m'], W['dyn'][o['m']], look, grey, A) if o['m'] not in ch else None
        if b is None:
            import mathutils; b = bpy.data.objects.new(o['m'], ch[o['m']].data); bpy.context.scene.collection.objects.link(b); b.matrix_world = mathutils.Matrix(A.tolist())
        ch.setdefault(o['m'], b); out.append(b)
        if 'lid' in o: out.append(mesh('lid', W['dyn'][o['lid']], look, grey, A @ Tr(0, .108, .013) @ Rx(-.35)))
    return out
def area(x, y, z, sx, sy, d, col, w, cam=False):
    import mathutils; l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = w; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = mathutils.Vector(d).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; o.visible_glossy = False; return o
def daylight(sky=1):
    """sky through the clear south windows, soft light from every blind"""
    for ax, a, b, z0, z1 in W['sky']:
        w = b - a; h = z1 - z0; blind = ax == 'e' or a > 11; q = (46 if not blind else 17) * w * h * sky; 
        if ax == 's' and a < 2.8: q *= .62
        if ax == 's': area((a + b) / 2, -.03 if not blind else .02, (z0 + z1) / 2, w, h, (0, 1, -.12), (.86, .94, 1.0) if not blind else (1, .985, .95), q)
        else: area(18.96, (a + b) / 2, (z0 + z1) / 2, w, h, (-1, 0, 0), (1, .985, .95), q)
def sunlight(e=9):
    import mathutils; l = bpy.data.lights.new('sun', 'SUN'); l.energy = e; l.angle = .009; l.color = (1, .95, .86); o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = mathutils.Vector((-SUN).tolist()).to_track_quat('-Z', 'Y').to_euler(); return o
def lamps(cols, k=1):
    for x, y, z, sx, sy, g, p in W['lamp']: area(x, y, z, sx, sy, (0, 0, -1), cols[0 if g == 'o' else 1], p * k)
def camera(p, to, fov=75, roll=0):
    import mathutils; c = bpy.data.cameras.new('c'); c.angle = fov * D; c.clip_start = .02; o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = p; q = (mathutils.Vector(to) - mathutils.Vector(p)).to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); bpy.context.scene.camera = o; return o
VIEWS = dict(sofa=((6.6, 2.2, 1.5), (0, 4.6, .95)), pantry=((5.6, 3.0, 1.55), (.6, 5.6, 1.1)), wide=((1.9, 4.9, 1.6), (9.2, 2.2, 1.1)), east=((6.2, 4.6, 1.55), (16, 3.6, 1.1)), north=((13.3, 5.2, 1.55), (12.8, 17, 1.25)), aisle=((13.2, 13.0, 1.55), (12.1, 21, 1.2)), door=((13.2, 17.6, 1.55), (12.2, 24, 1.15)), booth=((12.6, 22.6, 1.5), (13.4, 30, 1.0)), room=((12.7, 29.6, 1.5), (13.6, 37, 1.1)), meet=((11.3, 17.8, 1.55), (9, 20.6, 1.0)), window=((9.5, 5.6, 1.6), (4.5, .2, 1.1)), inb=((14.0, 22.5, 1.25), (15.2, 23.4, .7)), kitchen=((4.6, 4.3, 1.55), (5.6, 6.3, 1.25)))
def render(name, w=768, h=432, spp=40, ev=0):
    s = bpy.context.scene; r = s.render; r.resolution_x = w; r.resolution_y = h; s.cycles.samples = spp; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = ev; r.filepath = name; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    A = sys.argv[1:]; out = A[0]; clean(); mesh('lm', W['lm'], True); mesh('vc', W['vc'], True); objects(True); daylight(); sunlight(); lamps([(1, .93, .82), (1, .90, .76)])
    b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .75, 1, 1); b.inputs[1].default_value = 1.6
    for v in A[1:]: camera(*VIEWS[v], fov=82); render(f'{out}/{v}.png')
