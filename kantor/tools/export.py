"""Turns the office and its raw light into what the game loads: public/data/office.bin.gz, day.webp, lamp.webp.
python export.py <raw dir> <dir of the oidn package>"""
from office import *
import sys, os, gzip, ctypes, bpy
from PIL import Image
RAW, OIDN = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'public', 'data')
MD, ML = 2.4, .8      # brightest value a map can hold; stored as a square root
def raw(n): 
    p = f'{RAW}/{n}.npy'; return np.load(p) if os.path.exists(p) else None
# ---- denoise (Open Image Denoise, lightmap filter)
def denoise(img):
    L = ctypes.CDLL(f'{OIDN}/oidn/lib.linux.x64/libOpenImageDenoise.so.1.4.3'); vp = ctypes.c_void_p; sz = ctypes.c_size_t
    for f, r, a in (('oidnNewDevice', vp, [ctypes.c_int]), ('oidnCommitDevice', None, [vp]), ('oidnNewFilter', vp, [vp, ctypes.c_char_p]), ('oidnSetSharedFilterImage', None, [vp, ctypes.c_char_p, vp, ctypes.c_int, sz, sz, sz, sz, sz]), ('oidnSetFilter1b', None, [vp, ctypes.c_char_p, ctypes.c_bool]), ('oidnCommitFilter', None, [vp]), ('oidnExecuteFilter', None, [vp]), ('oidnGetDeviceError', ctypes.c_int, [vp, ctypes.POINTER(ctypes.c_char_p)])): getattr(L, f).restype = r; getattr(L, f).argtypes = a
    d = L.oidnNewDevice(0); L.oidnCommitDevice(d); f = L.oidnNewFilter(d, b'RTLightmap'); a = np.ascontiguousarray(img, 'f'); o = np.zeros_like(a); h, w = a.shape[:2]
    for n, b in ((b'color', a), (b'output', o)): L.oidnSetSharedFilterImage(f, n, b.ctypes.data, 3, w, h, 0, 0, 0)
    L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = ctypes.c_char_p(); c = L.oidnGetDeviceError(d, ctypes.byref(e)); assert c == 0, e.value; return o
def fill(img, it=14):
    """grow colour into the unused gaps, so neither the denoiser nor the texture filter sees black"""
    m = img.sum(2) > 0; a = img.copy()
    for _ in range(it):
        s = np.zeros_like(a); n = np.zeros(m.shape)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(m, d, ax); s += np.roll(a, d, ax) * q[..., None]; n += q
        g = ~m & (n > 0); a[g] = s[g] / n[g][:, None]; m |= g
    return a
SKY, SUNB, LMP = .16, .62, np.array([.115, .15, .5])
def day(k): a, b = raw('sky_' + k), raw('sun_' + k); return (a if a is not None else np.full_like(b, .5)) * SKY + (b * SUNB if b is not None else 0)
def lamp(k): a = raw('lamp_' + k); return a * LMP if a is not None else np.zeros_like(raw('sky_' + k))
enc = lambda v, m, s=0: np.uint8(np.clip(np.sqrt(np.clip(v / m, 0, 1)) * 255 + .5 + s, 0, 255))
rd = np.random.default_rng(0)
def calm(a, m):
    """flatten grain smaller than a few steps of the 8 bit file: smoother walls and half the size"""
    q = np.sqrt(np.clip(a / m, 0, 1)) * 255
    for r in (1, 3):
        k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum(); g = q
        for ax in (0, 1): g = sum(np.roll(g, i - 3 * r, ax) * w for i, w in enumerate(k))
        q = q + (g - q) * np.clip(1.6 - np.abs(q - g).max(2, keepdims=True) / 3, 0, 1)
    return (q / 255) ** 2 * m
for n, f, m in (('day', day, MD), ('lamp', lamp, ML)):
    a = denoise(fill(f('lm'))); a = np.maximum(a, 0); print(n, 'mean', a.mean((0, 1)), 'p99', np.percentile(a, 99), flush=True)
    im = Image.fromarray(enc(calm(a, m), m)); im.save(f'{OUT}/{n}.webp', lossless=True, quality=70, method=5)      # lossy files leave square patches on plain walls
# ---- buffers
buf = bytearray(); LI = {k: i for i, k in enumerate(LAY)}
def push(a): 
    while len(buf) % 4: buf.append(0)
    o = len(buf); buf.extend(a.tobytes()); return [o, a.size]
def zone(p):
    for i, z in enumerate(ZONES):
        if z[0] - .1 <= p[0] <= z[1] + .1 and z[2] - .1 <= p[1] <= z[3] + .1: return i
    return 2
def to3(v): return v[:, [0, 2, 1]] * [1, 1, -1]        # to y up
SEE = list(ALPHA)
def attrs(part, zn=None):
    """per part arrays, joined"""
    P, N, U, C, X, T, G, S = [], [], [], [], [], [], [], []; o = 0
    for m, k in part:
        lay, h, rg, me, sc, gl = MAT[k]; n = len(m.P); uv = m.UV * sc; uv = uv - np.floor(uv.mean(0)); P.append(m.P); N.append(m.N); U.append(uv); t = [int(h[i:i + 2], 16) for i in (1, 3, 5)] + [min(255, int(rg / 1.6 * 255 + .5))]; C.append(np.tile(np.array(t, 'u1'), (n, 1)))
        X.append(np.tile(np.array([LI[lay], int((ALPHA[k] if k in ALPHA else me) * 255), gl, zone(m.P.mean(0)) if zn is None else zn], 'u1'), (n, 1))); T.append(m.T + o); G.append(np.full(len(m.T), k in ALPHA)); S.append(np.full(n, len(S))); o += n
    return [np.concatenate(q) for q in (P, N, U, C, X, T, G)]
def pack(P, N, U, C, X, T, extra=None):
    """drop doubles, scale into 16 bits. returns the json entry"""
    P = to3(P); N = to3(N); lo = P.min(0); s = max((P.max(0) - lo).max(), 1e-3); q = np.uint16(np.clip((P - lo) / s * 65535 + .5, 0, 65535)); n = np.int8(np.clip(np.round(N * 127), -127, 127)); u = np.int16(np.clip(np.round(U / 16 * 32767), -32767, 32767))
    R = [q, n, u, C, X] + ([] if extra is None else list(extra)); rec = np.concatenate([np.ascontiguousarray(a).view('u1').reshape(len(P), -1) for a in R], 1); v = np.ascontiguousarray(rec).view(np.dtype((np.void, rec.shape[1]))).ravel(); _, i, inv = np.unique(v, return_index=True, return_inverse=True)
    order = np.full(len(i), -1); tt = inv[T.ravel()]; f = np.unique(tt, return_index=True); od = f[0][np.argsort(f[1])]; order[od] = np.arange(len(od)); i = i[od]; t = order[tt]; pad = lambda a: np.c_[a, np.zeros(len(a), a.dtype)]
    e = dict(o=[round(float(x), 5) for x in lo], s=round(float(s), 6), n=len(i), i=push(np.asarray(t, 'u4' if len(i) > 65535 else 'u2')), w=4 if len(i) > 65535 else 2, p=push(pad(q[i])), nn=push(pad(n[i])), u=push(u[i]), c=push(C[i]), x=push(X[i]))
    if extra is not None: e['e'] = [push(a[i]) for a in extra]
    return e
def cells(P, T): c = P[T].mean(1); return np.where(c[:, 1] < 6.45, np.minimum(c[:, 0] // 4.4, 1) + (c[:, 0] > 8.6) * (1 + (c[:, 0] > 14)), np.where(c[:, 1] > 29.95, 40 + (c[:, 0] > 13.6), np.where((c[:, 1] > 17.25) & (c[:, 0] < 11.75), 30, np.where((c[:, 1] > 22) , 31, 10 + (c[:, 1] - 6.45) // 5.3 * 2 + (c[:, 0] > 13.2))))).astype(int)
J = dict(static=[], dyn={}); 
uv1 = np.load(f'{RAW}/uv.npy').reshape(-1, 2); a = attrs(W['lm']); T = a[5]; c = cells(a[0], T); L1 = np.uint16(np.clip(np.round(uv1 * 65535), 0, 65535))
for q in np.unique(c): f = np.where(c == q)[0]; t = T[f].ravel(); li = (f[:, None] * 3 + [0, 1, 2]).ravel(); J['static'].append(dict(k='lm', **pack(a[0][t], a[1][t], a[2][t], a[3][t], a[4][t], np.arange(len(t)).reshape(-1, 3), [L1[li]])))
vc = W['vc']; a = attrs(vc); T = a[5]; nv = len(a[0]); ar = np.repeat(np.linalg.norm(np.cross(a[0][T[:, 1]] - a[0][T[:, 0]], a[0][T[:, 2]] - a[0][T[:, 0]]), axis=1) + 1e-9, 3); cnt = np.bincount(T.ravel(), ar, nv); V = []      # big faces count for more: the tiny ones on a rounded edge often sit in a dark crack
ax_ = np.argmax(np.abs(a[1]), 1); mt_ = np.concatenate([np.full(len(m.P), list(MAT).index(k)) for m, k in vc]); key = [np.unique(np.c_[mt_, np.floor(a[0] / c).astype(int), ax_ * 2 + (a[1][np.arange(nv), ax_] > 0)], axis=0, return_inverse=True)[1].ravel() for c in (.3, .8)]
def lift(s):
    """corners that stick inside another part come out black. Compare with the same material facing the same way nearby, and never go far below that"""
    for k, least in zip(key, (.45, .34)): o = np.lexsort((s.mean(1), k)); st = np.searchsorted(k[o], np.arange(k.max() + 2)); ref = s[o[np.minimum(st[:-1] + ((st[1:] - st[:-1]) * .72).astype(int), st[1:] - 1)]][k]; s = np.maximum(s, ref * least)
    return s
for f, m in ((day, MD), (lamp, ML)): r = f('vc'); s = np.stack([np.bincount(T.ravel(), r[:, i] * ar, nv) for i in range(3)], 1) / np.maximum(cnt, 1e-12)[:, None]; s = lift(s); V.append(np.c_[enc(s, m), np.zeros(nv, 'u1')])
# smooth the vertex light a little between vertices that sit on the same spot and look the same way
c = cells(a[0], T); fixed = np.isin(a[4][:, 2], [1, 2])[T[:, 0]] | (a[0][T].mean(1)[:, 2] > 2.6)
for gl in (0, 1):
    for q in np.unique(c):
        for up in (0, 1):
            f = (c == q) & (a[6] == bool(gl)) & (fixed == bool(up)); 
            if not f.any(): continue
            t = T[f]; u, inv = np.unique(t.ravel(), return_inverse=True); J['static'].append(dict(k='glass' if gl else 'vc', up=up, **pack(*[z[u] for z in a[:5]], inv.reshape(-1, 3), [v[u] for v in V])))
def lighter(m, ratio):
    """the same shape with fewer triangles, for chairs far away"""
    K = np.round(m.P * 5000).astype(int); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); t = inv[m.T]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; me = bpy.data.meshes.new('l'); me.from_pydata(m.P[i].tolist(), [], t.tolist()); ob = bpy.data.objects.new('l', me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P = np.array([v.co[:] for v in e.vertices]); T = np.array([q.vertices[:] for q in e.loop_triangles]); bpy.data.objects.remove(ob)
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); un = c / np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-12); at = [[] for _ in P]; [at[v].append(f) for f, q in enumerate(T) for v in q]; Q, N, I = [], [], []
    for f, q in enumerate(T):
        for v in q: w = [g for g in at[v] if un[g] @ un[f] > .62]; n = c[w].sum(0); I.append(len(Q)); Q.append(P[v]); N.append(n / max(np.linalg.norm(n), 1e-12))
    Q = np.array(Q); near = np.concatenate([np.argmin(((Q[a:a + 400, None] - m.P[None]) ** 2).sum(2), 1) for a in range(0, len(Q), 400)]); return M(Q, np.array(N), m.UV[near], np.array(I).reshape(-1, 3))
for k in sorted({o['m'] for o in W['obj'] if o['t'] == 'chair'}):
    p = W['dyn'][k]; n = sum(len(m.T) for m, _ in p); W['dyn'][k + '_lo'] = q = [(lighter(m, max(.12, min(1, 1150 / n * (1 if len(m.T) > 300 else 1.6)))), c) for m, c in p]; print(k, n, '->', sum(len(m.T) for m, _ in q))
for k, part in W['dyn'].items():
    a = attrs(part, 255); T = a[5]; e = {}
    for gl in (0, 1):
        f = a[6] == bool(gl)
        if f.any(): u, inv = np.unique(T[f].ravel(), return_inverse=True); e['g' if gl else 'm'] = pack(*[z[u] for z in a[:5]], inv.reshape(-1, 3))
    J['dyn'][k] = e
# ---- probes: 6 directions of light at every grid point
gx, gy, gz = 19, 38, 4; PB = []; nrm = box(.05, .05, .05, 0); fd = [int(np.argmax(np.abs(nrm.N[nrm.T[i, 0]])) * 2 + (nrm.N[nrm.T[i, 0]].sum() > 0)) for i in range(12)]
for f, m in ((day, MD), (lamp, ML)):
    r = f('probe').reshape(gx * gy * gz, 12, 3, 3).mean(2); g = np.zeros((gx * gy * gz, 6, 3)); [np.add.at(g, (slice(None), fd[i]), r[:, i] / 2) for i in range(12)]; PB.append(g)
lum = PB[0].mean((1, 2)) + PB[1].mean((1, 2)); G = np.stack(np.meshgrid(np.arange(gx) + .5, np.arange(gy) + .5, [.25, .85, 1.45, 2.15], indexing='ij'), -1).reshape(-1, 3); ok = np.zeros(len(G), bool)
for z in ZONES: ok |= (G[:, 0] > z[0]) & (G[:, 0] < z[1]) & (G[:, 1] > z[2]) & (G[:, 1] < z[3])
for cx, cy, hx, hy, an, z0, z1, _ in W['col']:
    d = G[:, :2] - [cx, cy]; x = d[:, 0] * cos(an) + d[:, 1] * sin(an); y = -d[:, 0] * sin(an) + d[:, 1] * cos(an); ok &= ~((np.abs(x) < hx + .03) & (np.abs(y) < hy + .03) & (G[:, 2] > z0 - .03) & (G[:, 2] < z1 + .03))
ok &= lum > .02; ok3 = ok.reshape(gx, gy, gz); vol = [g.reshape(gx, gy, gz, 6, 3) for g in PB]
for _ in range(12):
    n = np.zeros(ok3.shape); s = [np.zeros_like(v) for v in vol]
    for ax, d in ((2, 1), (2, -1), (0, 1), (0, -1), (1, 1), (1, -1)):
        q = np.roll(ok3, d, ax).copy(); e = [slice(None)] * 3; e[ax] = 0 if d > 0 else -1; q[tuple(e)] = False; n += q
        for i in (0, 1): s[i] += np.roll(vol[i], d, ax) * q[..., None, None]
    g = ~ok3 & (n > 0)
    for i in (0, 1): vol[i][g] = s[i][g] / n[g][:, None, None]
    ok3 = ok3 | g
J['probe'] = dict(size=[gx, gy, gz], z=[.25, .85, 1.45, 2.15], d=[push(np.concatenate([enc(v, m), np.full(v.shape[:-1] + (1,), 255, 'u1')], -1).transpose(3, 2, 1, 0, 4).copy()) for v, m in zip(vol, (MD, ML))])
def mz(z): f = (G[:, 0] > z[0]) & (G[:, 0] < z[1]) & (G[:, 1] > z[2]) & (G[:, 1] < z[3]) & ok; return [round(float(PB[0][f].mean()), 4)] + [round(float(PB[1][f][..., i].mean()), 4) for i in range(3)]
J['zones'] = [dict(b=z[:6], c=z[6:], l=mz(z)) for z in ZONES]; J['max'] = [MD, ML]
for k in ('obj', 'col', 'seat', 'use', 'bin', 'sky'): J[k] = W[k]
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); full = len(js).to_bytes(4, 'little') + js + bytes(buf); gz = gzip.compress(full, 9, mtime=0); open(f'{OUT}/office.bin', 'wb').write(gz)
print('json', len(js) // 1024, 'KB  buffers', len(buf) // 1024, 'KB  packed', len(gz) // 1024, 'KB  static', len(J['static']), 'tris', sum(e['i'][1] for e in J['static']) // 3, 'verts', sum(e['n'] for e in J['static'])); print('zones', [z['l'] for z in J['zones']]); os.system(f'ls -la {OUT}')
