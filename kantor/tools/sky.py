"""The city outside the windows, by day and by night: public/data/kota.webp and malam.webp.
An invented city. It spans 220 degrees: left edge north-east, then east, south, and a bit short of west, and -28 to 44 degrees up.
python sky.py <work dir> [width]"""
import bpy, numpy as np, sys, os
from PIL import Image
WD = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 3072; H = round(W * 72 / 220); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'public', 'data'); os.makedirs(WD, exist_ok=True); rd = np.random.default_rng(11); EYE = 47.
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
# ---- fronts of buildings: 48 x 48 m, windows 3 m wide or bands, 3.4 m floors
def front(kind, wall, glass):
    n = 768; c = np.zeros((n, n, 3)); y, x = np.mgrid[0:n, 0:n] / n * 48; fl = 3.4286; w = [3., 1.5, 48., 4.][kind]; u = (x % w) / w; v = (y % fl) / fl; g = [(np.abs(u - .5) < .3) & (np.abs(v - .5) < .27), (np.abs(u - .5) < .42) & (np.abs(v - .52) < .40), np.abs(v - .55) < .30, (np.abs(u - .5) < .36) & (np.abs(v - .42) < .30)][kind]
    i, j = (x // (3. if kind == 2 else w)).astype(int), (y // fl).astype(int); r = rd.random((40, 16)); q = r[i % 40, j % 16]; c[:] = np.array(wall) * (1 + .06 * (rd.random((n, n, 1)) - .5)); c[g] = (np.array(glass) * (.7 + .7 * q[..., None]))[g]; on = rd.random((40, 16)) < [.42, .36, .5, .4][kind]; hue = np.array([[1., .78, .46], [1., .9, .72], [.82, .92, 1.]])[rd.integers(0, 3, (40, 16))]; k = (.35 + .65 * rd.random((40, 16))) * on; e = np.zeros((n, n, 3)); e[g] = (hue[i % 40, j % 16] * k[i % 40, j % 16][..., None])[g]; return c, e
F = [front(0, (.80, .77, .71), (.16, .20, .24)), front(1, (.34, .38, .42), (.22, .33, .40)), front(2, (.72, .73, .72), (.18, .25, .30)), front(3, (.74, .62, .50), (.17, .19, .21)), front(1, (.20, .27, .32), (.30, .42, .48)), front(0, (.90, .88, .84), (.20, .24, .28)), front(2, (.50, .42, .36), (.15, .18, .21))]
def image(n, a, lin=False): q = bpy.data.images.new(n, a.shape[1], a.shape[0], float_buffer=True); q.colorspace_settings.name = 'Non-Color'; q.pixels.foreach_set(np.float32(np.c_[a.reshape(-1, 3), np.ones(a.shape[0] * a.shape[1])]).ravel()); return q
def mat(name, col=None, img=None, em=None, rough=.8, haze=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = rough; e = N.new('ShaderNodeEmission'); e.name = 'night'; e.inputs[1].default_value = 0; h = N.new('ShaderNodeEmission'); h.name = 'haze'
    if col: b.inputs['Base Color'].default_value = (*col, 1)
    if img: i = N.new('ShaderNodeTexImage'); i.image = img; L.new(i.outputs[0], b.inputs['Base Color'])
    if em: i = N.new('ShaderNodeTexImage'); i.image = em; L.new(i.outputs[0], e.inputs[0]); e['k'] = 1.
    a = N.new('ShaderNodeAddShader'); L.new(b.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); c = N.new('ShaderNodeCameraData'); q = N.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = -1900; L.new(c.outputs['View Distance'], q.inputs[0]); x = N.new('ShaderNodeMath'); x.operation = 'EXPONENT'; L.new(q.outputs[0], x.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(x.outputs[0], mx.inputs[0]); L.new(h.outputs[0], mx.inputs[1]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
MT = [mat(f'f{i}', img=image(f'c{i}', c), em=image(f'e{i}', e), rough=.35) for i, (c, e) in enumerate(F)]; nf = len(MT); MT += [mat('roofg', (.42, .41, .39)), mat('tile', (.46, .20, .12)), mat('tile2', (.36, .17, .12)), mat('white', (.80, .78, .74)), mat('leaf', (.06, .13, .035)), mat('leaf2', (.09, .17, .045)), mat('road', (.12, .12, .125)), mat('ground', (.17, .19, .13)), mat('grass', (.10, .17, .055)), mat('paved', (.33, .32, .30))]; ix = {m.name: i for i, m in enumerate(MT)}
V, Fc, UV, MI = [], [], [], []
def quad(p, uv, m): i = len(V); V.extend(p); Fc.append((i, i + 1, i + 2, i + 3)); UV.extend(uv); MI.append(m)
def block(x, y, sx, sy, h, m, a=0, z=0, top='roofg'):
    c, s = np.cos(a), np.sin(a); q = [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2))]; o = rd.integers(0, 16) * 3
    for i in range(4):
        a_, b_ = q[i], q[(i + 1) % 4]; L = np.hypot(a_[0] - b_[0], a_[1] - b_[1]); L = max(3, round(L / 3) * 3); quad([(*a_, z), (*b_, z), (*b_, z + h), (*a_, z + h)], [(o / 48, z / 48), ((o + L) / 48, z / 48), ((o + L) / 48, (z + h) / 48), (o / 48, (z + h) / 48)], m); o += L
    quad([(*p, z + h) for p in q], [(0, 0)] * 4, ix[top])
def house(x, y, sx, sy, h, a, t):
    block(x, y, sx, sy, h, ix['white'], a); c, s = np.cos(a), np.sin(a); f = lambda dx, dy, z: (x + c * dx - s * dy, y + s * dx + c * dy, z); X, Y = sx / 2 + .6, sy / 2 + .6; r = h + sy * .32; k = max(0, X - Y); z = [(0, 0)] * 4; quad([f(-X, -Y, h), f(X, -Y, h), f(k, 0, r), f(-k, 0, r)], z, t); quad([f(X, Y, h), f(-X, Y, h), f(-k, 0, r), f(k, 0, r)], z, t); quad([f(X, -Y, h), f(X, Y, h), f(k, 0, r), f(k, 0, r)], z, t); quad([f(-X, Y, h), f(-X, -Y, h), f(-k, 0, r), f(-k, 0, r)], z, t)
quad([(-9000, -9000, 0), (9000, -9000, 0), (9000, 9000, 0), (-9000, 9000, 0)], [(0, 0)] * 4, ix['ground'])
S = 92.; trees = []; lamps = []
for i in range(-34, 35): quad([(i * S - 6, -3300, .1), (i * S + 6, -3300, .1), (i * S + 6, 3300, .1), (i * S - 6, 3300, .1)], [(0, 0)] * 4, ix['road']); quad([(-3300, i * S - 6, .12), (3300, i * S - 6, .12), (3300, i * S + 6, .12), (-3300, i * S + 6, .12)], [(0, 0)] * 4, ix['road'])
hill = lambda x, y: 1.5 * np.exp(-(((x - 60) / 300) ** 2 + ((y + 430) / 150) ** 2)) + 1.2 * np.exp(-(((x - 420) / 150) ** 2 + ((y - 60) / 260) ** 2)) + np.exp(-(((x - 420) / 420) ** 2 + ((y + 900) / 420) ** 2)) + .9 * np.exp(-(((x - 1300) / 380) ** 2 + ((y + 120) / 420) ** 2)) + .8 * np.exp(-(((x + 1100) / 420) ** 2 + ((y + 700) / 380) ** 2)) + .5 * np.exp(-(((x + 260) / 260) ** 2 + ((y + 1750) / 420) ** 2))
for i in range(-32, 32):
    for j in range(-32, 32):
        cx, cy = (i + .5) * S, (j + .5) * S; d = np.hypot(cx, cy)
        if d < 75 or d > 2900 or (cy > 60 and cx < 60): continue
        k = hill(cx, cy); r = rd.random(); g = ix['grass' if r < .07 or rd.random() < .35 else 'paved'] if (r < .5) else ix['ground']; quad([(cx - 39, cy - 39, .05), (cx + 39, cy - 39, .05), (cx + 39, cy + 39, .05), (cx - 39, cy + 39, .05)], [(0, 0)] * 4, g)
        if d < 420: trees += [(cx + rd.uniform(-38, 38), cy + rd.choice([-37, 37]) + rd.uniform(-1, 1), rd.uniform(3, 5.5)) for _ in range(9)] + [(cx + rd.choice([-37, 37]), cy + rd.uniform(-38, 38), rd.uniform(3, 5.5)) for _ in range(6)]
        if r < .07: trees += [(cx + rd.uniform(-36, 36), cy + rd.uniform(-36, 36), rd.uniform(4, 8)) for _ in range(26)]; continue
        if r < .10 + k * .80 and d > 230:
            n = rd.integers(1, 3)
            for q in range(n):
                h = (26 + 150 * k * rd.random() ** .8 + 22 * rd.random()); sx, sy = rd.uniform(20, 38), rd.uniform(18, 32); x, y = cx + (q - (n - 1) / 2) * 40, cy + rd.uniform(-14, 14); m = int(rd.integers(0, nf)); block(x, y, sx, sy, h, m)
                if h > 60 and rd.random() < .6: block(x, y, sx * .62, sy * .62, h * .13, m, z=h)
                block(x + rd.uniform(-4, 4), y, 7, 6, 4, ix['white'], z=h)
                if rd.random() < .5: block(x + sx * .2, y - 2, .8, .8, rd.uniform(8, 22), ix['roofg'], z=h)
        elif r < .5: 
            for q in range(rd.integers(3, 6)): block(cx + rd.uniform(-26, 26), cy + rd.uniform(-26, 26), rd.uniform(12, 24), rd.uniform(12, 22), rd.uniform(7, 24), int(rd.integers(0, nf)), rd.choice([0, 0, .06]))
        elif d < 1700:
            for a in range(5):
                for b in range(5):
                    if rd.random() < .82: house(cx - 34 + a * 16.6 + rd.uniform(-1.5, 1.5), cy - 34 + b * 16.6 + rd.uniform(-1.5, 1.5), rd.uniform(9, 13), rd.uniform(8, 11), rd.uniform(3.4, 7), rd.choice([0, np.pi / 2]), ix[rd.choice(['tile', 'tile', 'tile2', 'roofg'])])
        trees += [(cx + rd.uniform(-44, 44), cy + rd.choice([-41, 41]) + rd.uniform(-2, 2), rd.uniform(2.6, 5.5)) for _ in range(rd.integers(4, 12))]
me = bpy.data.meshes.new('city'); me.from_pydata(V, [], Fc); [me.materials.append(m) for m in MT]; me.polygons.foreach_set('material_index', MI); u = me.uv_layers.new(); u.data.foreach_set('uv', np.array(UV, 'f').ravel()); ob = bpy.data.objects.new('city', me); sc.collection.objects.link(ob); print('faces', len(Fc), 'trees', len(trees))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); ico = bpy.context.object.data; P0 = np.empty(len(ico.vertices) * 3); ico.vertices.foreach_get('co', P0); P0 = P0.reshape(-1, 3); F0 = np.array([p.vertices[:] for p in ico.polygons]); bpy.data.objects.remove(bpy.context.object); Q, G, mi = [], [], []; o = 0
for x, y, r in trees:
    if np.hypot(x, y) > 1900: continue
    for q in range(3 if np.hypot(x, y) < 700 else 1): e = r * rd.uniform(.6, 1); Q.append(P0 * (1 + .30 * (rd.random((len(P0), 1)) - .5)) * [e, e, e * .85] + [x + rd.uniform(-.6, .6) * r * (q > 0), y + rd.uniform(-.6, .6) * r * (q > 0), r * 1.1 + rd.uniform(0, .5) * r]); G.append(F0 + o); o += len(P0); mi += [int(rd.integers(0, 2))] * len(F0)
tm = bpy.data.meshes.new('trees'); tm.from_pydata(np.concatenate(Q).tolist(), [], np.concatenate(G).tolist()); tm.materials.append(bpy.data.materials['leaf']); tm.materials.append(bpy.data.materials['leaf2']); tm.polygons.foreach_set('material_index', mi); tm.polygons.foreach_set('use_smooth', [True] * len(mi)); sc.collection.objects.link(bpy.data.objects.new('trees', tm))
# street lights and cars, only seen at night
def dots(name, P, r, col, k):
    n = len(P); P = np.array(P, float); d = np.linalg.norm(P[:, :2], axis=1); rr = np.maximum(r, d * .0009); T = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); q = (P[:, None] + T[None] * rr[:, None, None]).reshape(-1, 3); m = bpy.data.meshes.new(name); m.from_pydata(q.tolist(), [], (f[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3).tolist()); a = bpy.data.materials.new(name); a.use_nodes = True; N = a.node_tree.nodes; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; w = N.new('ShaderNodeOutputMaterial'); a.node_tree.links.new(e.outputs[0], w.inputs[0]); m.materials.append(a); b = bpy.data.objects.new(name, m); b.hide_render = True; b.visible_diffuse = b.visible_glossy = False; sc.collection.objects.link(b); return b
road = lambda n, off, z: [((lambda a, b, s: (a * S + s, b, z) if rd.random() < .5 else (b, a * S + s, z))(rd.integers(-26, 27), rd.uniform(-2400, 2400), off)) for _ in range(n)]
ND = [dots('sl', [p for i in range(-26, 27) for t in np.arange(-2400, 2400, 34) for p in ((i * S + 5.5, t, 8), (t, i * S + 5.5, 8))], .35, (1, .66, .30), 7), dots('hl', road(1500, 2.4, 1), .4, (1, .95, .82), 9), dots('tl', road(1500, -2.4, 1), .35, (1, .08, .04), 5)]
c = bpy.data.cameras.new('c'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.latitude_min, c.latitude_max = np.radians(-28), np.radians(44); c.longitude_min, c.longitude_max = np.radians(-150), np.radians(70); c.clip_end = 20000; co = bpy.data.objects.new('c', c); co.location = (0, 0, EYE); co.rotation_euler = (np.pi / 2, 0, np.pi); sc.collection.objects.link(co); sc.camera = co
s = bpy.data.lights.new('s', 'SUN'); s.angle = .03; so = bpy.data.objects.new('s', s); from mathutils import Vector; so.rotation_euler = Vector((.36, -.55, .80)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.color_mode = 'RGBA'; sc.display_settings.display_device = 'sRGB'
def shot(name, sun, sky, k, haze, night):
    sc.cycles.max_bounces = 0 if night else 3; sc.cycles.samples = 24 if night else 40
    s.energy = sun; s.color = (1, .95, .87); bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = k
    for m in MT: N = m.node_tree.nodes; N['haze'].inputs[0].default_value = (*haze, 1); N['night'].inputs[1].default_value = .95 * night if m.name[0] == 'f' else 0
    for o in ND: o.hide_render = not night
    sc.render.filepath = f'{WD}/{name}.png'; bpy.ops.render.render(write_still=True); q = bpy.data.images.load(sc.render.filepath); q.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, 'f'); q.pixels.foreach_get(a); return a.reshape(H, W, 4)[::-1].astype(float)
def noise(x, y, oc=6):
    t = np.zeros_like(x); g = np.random.default_rng(3).random((256, 256)); a = .5; f = 1.
    for _ in range(oc): X, Y = x * f, y * f; i, j = np.floor(X).astype(int), np.floor(Y).astype(int); u, v = X - i, Y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda A, B: g[A % 256, B % 256]; t += a * ((q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v); a *= .5; f *= 2.03
    return t
el = np.radians(44 - (np.arange(H) + .5) / H * 72)[:, None] * np.ones((1, W)); az = np.radians(-150 + (np.arange(W) + .5) / W * 220)[None] * np.ones((H, 1)); up = np.clip(np.sin(el), 0, 1); k = 1 / (up + .11); X, Y = np.sin(az) * np.cos(el) * k, np.cos(az) * np.cos(el) * k; n = noise(X * 1.1 + 7, Y * 1.1 + 3); n2 = noise(X * 1.1 + 7.12, Y * 1.1 + 3.10); cl = np.clip((n - .50) / .20, 0, 1) * np.clip(up * 9, 0, 1); sh = np.clip(.5 + (n - n2) * 3.2, 0, 1); T = lambda c: np.array(c)[None, None]
def over(a, sky): return a[..., :3] * a[..., 3:] + sky * (1 - a[..., 3:])      # the file keeps colour and cover apart
def save(a, n): a = np.clip(a, 0, 1); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); Image.fromarray(np.uint8(np.clip(a * 255 + rd.random(a.shape) , 0, 255))).save(f'{OUT}/{n}.webp', quality=86, method=6)
h = np.exp(-up * 6.5)[..., None]; sky = T((.17, .33, .60)) * (1 - h) + T((.62, .72, .80)) * h; sky = sky * (1 - cl[..., None] * .92) + (T((.62, .67, .74)) * (1 - sh[..., None]) + T((.96, .95, .93)) * sh[..., None]) * cl[..., None] * .92; save(over(shot('day', 2.6, (.55, .72, 1), .62, (.60, .70, .78), 0), sky), 'kota')
h = np.exp(-up * 7)[..., None]; sky = T((.012, .020, .046)) * (1 - h) + T((.105, .080, .078)) * h; sky = sky * (1 - cl[..., None] * .6) + T((.070, .058, .062)) * cl[..., None] * .6 * (.4 + .6 * h); st = (np.random.default_rng(5).random((H, W)) > .9996) * (up > .15) * (1 - cl); a = shot('night', 0, (.10, .11, .17), .30, (.070, .056, .056), 1); g = over(a, sky + st[..., None] * .5)
b = np.clip(g - .35, 0, 3);      # a little glow around the lights
for r in (2, 5): q = np.stack([np.asarray(Image.fromarray(np.float32(b[..., i])).resize((W // r, H // r), Image.BOX).resize((W, H), Image.BICUBIC)) for i in range(3)], -1); g = g + q * .5
save(g, 'malam'); print('done')
