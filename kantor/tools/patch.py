"""After a small change to the furniture: works out the light again only where it changed.
python patch.py <raw dir> <new raw dir> <dir with the office.py, things.py and geo.py that <raw dir> was made from> <light> <samples> x0 x1 y0 y1
Surfaces may be taken away but not added (that needs a new unwrap); small things may be both."""
import sys, os, hashlib, subprocess, pickle, numpy as np
RAW, NEW, OLD, STEP, SPP = sys.argv[1:6]; BOX = list(map(float, sys.argv[6:10])); os.makedirs(NEW, exist_ok=True); SPP = int(SPP)
sig = 'import sys,hashlib,pickle;sys.path.insert(0,sys.argv[1]);from office import W;pickle.dump({g:[(hashlib.md5(m.P.astype("f4").tobytes()+m.T.astype("i4").tobytes()+k.encode()).hexdigest(),len(m.T)) for m,k in W[g]] for g in ("lm","vc")},open(sys.argv[2],"wb"))'
def signs(d, f): subprocess.run([sys.executable, '-c', sig, d, f], check=True, cwd='/'); return pickle.load(open(f, 'rb'))
HERE = os.path.dirname(os.path.abspath(__file__)); A = signs(OLD, f'{NEW}/a{STEP}.pkl'); B = signs(HERE, f'{NEW}/b{STEP}.pkl')
def link(g):
    """for every new part, where its corners were in the old files (-1: nowhere)"""
    at, o = {}, 0
    for h, n in A[g]: at.setdefault(h, []).append(o); o += n
    return [at[h].pop(0) if at.get(h) else -1 for h, n in B[g]], o
from scene import *
N = 2048; inside = lambda m: m.P[:, 0].max() > BOX[0] and m.P[:, 0].min() < BOX[1] and m.P[:, 1].max() > BOX[2] and m.P[:, 1].min() < BOX[3]
s = clean(); s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = False; grey = STEP == 'lamp'; lk = {}
for g in ('lm', 'vc'):
    src, tot = link(g); assert g == 'vc' or min(src) >= 0, 'a new surface needs a new unwrap'; new = [i for i, (m, k) in enumerate(W[g]) if src[i] < 0 or (inside(m) and (g == 'vc' or np.prod(np.sort(np.ptp(m.P, axis=0))[1:]) < 9))]; lk[g] = (src, new, set(new)); print(g, len(new), 'of', len(W[g]), flush=True)
uv0 = np.load(f'{RAW}/uv.npy').reshape(-1, 3, 2); uv = np.concatenate([uv0[a:a + n] for a, (h, n) in zip(lk['lm'][0], B['lm'])]); np.save(f'{NEW}/uv.npy', uv)
def two(g): src, new, st = lk[g]; mesh(g + 'rest', [q for i, q in enumerate(W[g]) if i not in st], grey=grey); return mesh(g, [W[g][i] for i in new], grey=grey)
L, V = two('lm'), two('vc'); u = L.data.uv_layers.new(name='lm'); o_ = np.concatenate([[0], np.cumsum([n for h, n in B['lm']])]); u.data.foreach_set('uv', np.concatenate([uv[o_[i]:o_[i + 1]] for i in lk['lm'][1]]).astype('f').ravel()); L.data.uv_layers.active = u
objects(grey=grey, skip={'chair', 'item', 'trolley', 'sandals', 'mush', 'buds', 'laptop', 'apar', 'pscreen', 'umbrella'} | (set() if STEP == 'sun' else {'blind'}))
if STEP == 'sky': daylight()
if STEP == 'sun': sunlight(9)
if STEP == 'lamp': lamps([(1, 0, 0), (0, 1, 0)]); p = bpy.data.lights.new('m', 'POINT'); p.energy = 22; p.color = (0, 0, 1); p.shadow_soft_size = .07; o = bpy.data.objects.new('m', p); s.collection.objects.link(o); o.location = (SX - .35, .32, 1.03)
F = {'INDIRECT'} if STEP == 'sun' else {'DIRECT', 'INDIRECT'}
def go(o, target, clear): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter=F, target=target, margin=2, use_clear=clear)
at_ = V.data.color_attributes.new('b', 'FLOAT_COLOR', 'CORNER'); V.data.color_attributes.active_color = at_; go(V, 'VERTEX_COLORS', True); q = np.empty(len(V.data.loops) * 4, 'f'); V.data.color_attributes['b'].data.foreach_get('color', q); q = q.reshape(-1, 3, 4)[..., :3]
old = np.load(f'{RAW}/{STEP}_vc.npy').reshape(-1, 3, 3); src, new, st = lk['vc']; out = []; j = 0
for i, (h, n) in enumerate(B['vc']):
    if i in st: out.append(q[j:j + n]); j += n
    else: out.append(old[src[i]:src[i] + n])
np.save(f'{NEW}/{STEP}_vc.npy', np.concatenate(out).reshape(-1, 3)); print(STEP, 'vc', q.mean((0, 1)), flush=True)
im = bpy.data.images.new('lm', N, N, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.full(N * N * 4, -1, 'f')); im.update()
for m in L.data.materials: t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.nodes.active = n; [setattr(k, 'select', k == n) for k in t.nodes]
go(L, 'IMAGE_TEXTURES', False); q = np.empty(N * N * 4, 'f'); im.pixels.foreach_get(q); q = q.reshape(N, N, 4)[..., :3]; m = q.min(2) >= 0; a = np.load(f'{RAW}/{STEP}_lm.npy'); print(STEP, 'texels', int(m.sum()), 'before', a[m].mean(0), 'now', q[m].mean(0), flush=True); a[m] = q[m]; np.save(f'{NEW}/{STEP}_lm.npy', a)
if os.path.exists(f'{RAW}/{STEP}_probe.npy'): np.save(f'{NEW}/{STEP}_probe.npy', np.load(f'{RAW}/{STEP}_probe.npy'))
