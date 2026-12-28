"""Works out the light with Cycles. python bake.py <raw dir> uv | sky | sun | lamp
uv: unwraps the big surfaces. The others write light per texel (2048 map), per vertex, and per probe, as raw floats."""
from scene import *
RAW = sys.argv[1]; STEP = sys.argv[2]; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 64; SMALL = 'small' in sys.argv; N = 2048      # small: only the vertices and the probes
J = join([m for m, k in W['lm']]); KT = np.concatenate([np.full(len(m.T), i) for i, (m, k) in enumerate(W['lm'])])
# probe grid: six small faces at every point, for everything that moves
GX_, GY_, GZ_ = np.arange(.5, 19, 1.0), np.arange(.5, 38, 1.0), np.array([.25, .85, 1.45, 2.15])
if STEP == 'uv':
    clean(); o = mesh('lm', W['lm']); bpy.context.view_layer.objects.active = o; o.select_set(True); u = o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = u
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5, use_sharp_edge_from_normals=False) if 0 else None
    bpy.ops.uv.smart_project(angle_limit=66 * D, island_margin=0, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    n = len(o.data.loops); uv = np.empty(n * 2, 'f'); o.data.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
    # less room for ceilings, walls and undersides, more for floors and table tops
    a, b, c = (J.P[J.T[:, i]] for i in range(3)); nz = np.cross(b - a, c - a); nz = nz[:, 2] / np.maximum(np.linalg.norm(nz, axis=1), 1e-12); names = np.array([W['lm'][i][1] for i in KT]); f = np.ones(len(J.T)); f[np.isin(names, ['ceil', 'ceilp'])] = .34; f[np.isin(names, ['wall', 'warm', 'pier', 'pink', 'bluegrey', 'beige', 'dgrey'])] = .58; f[(nz < -.7) & (f == 1)] = .3; f[np.isin(names, ['panel', 'dark', 'black', 'white', 'fridge'])] *= .6
    uv *= f[:, None, None]; o.data.uv_layers['lm'].data.foreach_set('uv', uv.astype('f').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', margin_method='ADD', margin=1.6 / N, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(n * 2, 'f'); o.data.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); np.save(f'{RAW}/uv.npy', uv); cr = lambda p, q: np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]) / 2; ta = cr(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]); ar = ta.sum(); wa = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; fl = names == 'floor'; print('uv max', uv.max(), 'filled', ar, 'floor px/m', ta[fl].sum() ** .5 * N / wa[fl].sum() ** .5); sys.exit()
s = clean(); s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = False; grey = STEP == 'lamp'
L = mesh('lm', W['lm'], grey=grey); V = mesh('vc', [q for q in W['vc']], grey=grey); uv = np.load(f'{RAW}/uv.npy'); u = L.data.uv_layers.new(name='lm'); u.data.foreach_set('uv', uv.ravel()); L.data.uv_layers.active = u
skip = {'chair', 'item', 'trolley', 'sandals', 'mush', 'buds', 'laptop', 'apar', 'pscreen', 'umbrella'} | (set() if STEP == 'sun' else {'blind'}); objects(grey=grey, skip=skip)
g = np.stack(np.meshgrid(GX_, GY_, GZ_, indexing='ij'), -1).reshape(-1, 3); c = box(.05, .05, .05, 0); PR = M((c.P[None] + g[:, None]).reshape(-1, 3), np.tile(c.N, (len(g), 1)), np.tile(c.UV, (len(g), 1)), (c.T[None] + 24 * np.arange(len(g))[:, None, None]).reshape(-1, 3)); B = mesh('probe', [(PR, 'white')])
for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(B, 'visible_' + a, False)
if STEP == 'sky': daylight()
if STEP == 'sun': sunlight(9)
if STEP == 'lamp':
    lamps([(1, 0, 0), (0, 1, 0)]); p = bpy.data.lights.new('m', 'POINT'); p.energy = 22; p.color = (0, 0, 1); p.shadow_soft_size = .07; o = bpy.data.objects.new('m', p); s.collection.objects.link(o); o.location = (SX - .35, .32, 1.03)
F = {'INDIRECT'} if STEP == 'sun' else {'DIRECT', 'INDIRECT'}
def go(o, target):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter=F, target=target, margin=3, use_clear=True)
for o, n in ((V, 'vc'),) if SMALL else ((V, 'vc'), (B, 'probe')):
    at_ = o.data.color_attributes.new('b', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = at_; go(o, 'VERTEX_COLORS'); q = np.empty(len(o.data.loops) * 4, 'f'); o.data.color_attributes['b'].data.foreach_get('color', q); np.save(f'{RAW}/{STEP}_{n}.npy', q.reshape(-1, 4)[:, :3]); print(STEP, n, q.reshape(-1, 4)[:, :3].mean(0), flush=True)
if SMALL: sys.exit()
im = bpy.data.images.new('lm', N, N, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
for m in L.data.materials: t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.nodes.active = n; [setattr(q, 'select', q == n) for q in t.nodes]
go(L, 'IMAGE_TEXTURES'); q = np.empty(N * N * 4, 'f'); im.pixels.foreach_get(q); np.save(f'{RAW}/{STEP}_lm.npy', q.reshape(N, N, 4)[..., :3]); print(STEP, 'lm', q.reshape(-1, 4)[:, :3].mean(0), flush=True)
