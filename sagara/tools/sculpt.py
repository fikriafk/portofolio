import numpy as np, json, struct
from numba import njit, prange
from skimage import measure
import fast_simplification as fs
from common import *

@njit(cache=True)
def cone(px, py, pz, ax, ay, az, bx, by, bz, r1, r2):
    ex, ey, ez = bx-ax, by-ay, bz-az; t = ((px-ax)*ex+(py-ay)*ey+(pz-az)*ez)/(ex*ex+ey*ey+ez*ez); t = min(max(t, 0.), 1.)
    return np.sqrt((px-ax-ex*t)**2+(py-ay-ey*t)**2+(pz-az-ez*t)**2)-(r1+(r2-r1)*t)
@njit(cache=True)
def ell(px, py, pz, cx, cy, cz, rx, ry, rz):
    x, y, z = (px-cx)/rx, (py-cy)/ry, (pz-cz)/rz; k0 = np.sqrt(x*x+y*y+z*z); k1 = np.sqrt((x/rx)**2+(y/ry)**2+(z/rz)**2)
    return k0*(k0-1)/max(k1, 1e-9) if k0 > 1e-6 else -min(rx, ry, rz)
@njit(cache=True)
def sm(a, b, k):
    h = max(k-abs(a-b), 0.)/k; return min(a, b)-h*h*k*.25
@njit(cache=True)
def sM(a, b, k): return -sm(-a, -b, k)

def grid_eval(f, lo, hi, cell):
    n = np.ceil((np.array(hi)-lo)/cell).astype(int)+1; return f(np.array(lo, float), cell, n[0], n[1], n[2])
def field(fn):
    """fn(x,y,z)->d ; returns parallel grid evaluator and point evaluator"""
    @njit(parallel=True)
    def g(lo, c, nx, ny, nz):
        o = np.empty((nx, ny, nz), np.float32)
        for i in prange(nx):
            for j in range(ny):
                for k in range(nz): o[i, j, k] = fn(lo[0]+i*c, lo[1]+j*c, lo[2]+k*c)
        return o
    @njit(parallel=True)
    def p(P):
        o = np.empty(P.shape[0])
        for i in prange(P.shape[0]): o[i] = fn(P[i, 0], P[i, 1], P[i, 2])
        return o
    return g, p
def mesh(F, lo, hi, cell, tris=None, eps=None, ao=(.02, .06, .14, .3), aoF=None):
    g, p = F; vol = grid_eval(g, lo, hi, cell); v, f, _, _ = measure.marching_cubes(vol, 0.0); v = v*cell+lo; f = f[:, ::-1]
    if tris and len(f) > tris: v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), 1-tris/len(f), agg=3)
    v = v.astype(np.float64); e = eps or cell*.7
    def grad(v): return np.stack([p(v+[e, 0, 0])-p(v-[e, 0, 0]), p(v+[0, e, 0])-p(v-[0, e, 0]), p(v+[0, 0, e])-p(v-[0, 0, e])], 1)
    n = grad(v); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9
    # winding check
    fnm = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if (np.einsum('ij,ij->i', fnm, n[f[:, 0]]) > 0).mean() < .5: f = f[:, ::-1]
    q = (aoF or F)[1]; occ = np.zeros(len(v)); w = 1.; W = 0.
    for s in ao: occ += w*np.clip(1-q(v+n*s)/s, 0, 1); W += w; w *= .75
    return dict(v=v, f=f, n=n, ao=np.clip(1-occ/W*.95, .08, 1))

def spline(P, n):
    P = np.asarray(P, float); t = np.linspace(0, len(P)-1, n); i = np.clip(t.astype(int), 0, len(P)-2); f = (t-i)[:, None]
    g = lambda k: P[np.clip(k, 0, len(P)-1)]; a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
    return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3)
def loft(path, rad, seg=10, ridge=None, up=(0, 1, 0), cap=True):
    """tube with parallel-transport frames; ridge(t,ang)->radius multiplier"""
    P = np.asarray(path, float); n = len(P); r = np.broadcast_to(rad, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.cross(T[0], up); N = N if np.linalg.norm(N) > 1e-3 else np.cross(T[0], (1, 0, 0)); N /= np.linalg.norm(N); v, nn = [], []; a = np.arange(seg)/seg*2*np.pi
    for i in range(n):
        N = N-T[i]*(N@T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N); m = np.ones(seg) if ridge is None else ridge(i/(n-1), a)
        d = np.cos(a)[:, None]*N+np.sin(a)[:, None]*B; v.append(P[i]+d*(r[i]*m)[:, None]); nn.append(d)
    v = np.concatenate(v); f = []
    for i in range(n-1):
        for j in range(seg): A, B_, C, D = i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+j, (i+1)*seg+(j+1) % seg; f += [(A, B_, C), (B_, D, C)]
    f = np.array(f); nrm = np.concatenate(nn); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if (np.einsum('ij,ij->i', fn, nrm[f[:, 0]])).sum() < 0: f = f[:, ::-1]; fn = -fn
    acc = np.zeros_like(v); [np.add.at(acc, f[:, k], fn) for k in range(3)]; nrm = acc/(np.linalg.norm(acc, axis=1, keepdims=True)+1e-12)
    return dict(v=v, f=f, n=nrm, ao=np.ones(len(v)), t=np.repeat(np.linspace(0, 1, n), seg))
def cat(ms):
    o = {}; off = 0; F = []
    for m in ms: F.append(m['f']+off); off += len(m['v'])
    for k in ms[0]:
        if k != 'f': o[k] = np.concatenate([m[k] for m in ms])
    o['f'] = np.concatenate(F); return o
def top4(W):
    i = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, i, 1); w = np.maximum(w, 0); w /= w.sum(1, keepdims=True)+1e-12; return i.astype(np.uint8), w.astype(np.float32)

def write_glb(path, meshes, bones=None):
    """meshes: [(name, dict(v,n,f,[W],[extra attrs name->arr]))]; bones: [(name,parent|-1,(x,y,z) rest world)]"""
    buf = bytearray(); J = dict(asset=dict(version='2.0', generator='sagara-sculpt'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], buffers=[])
    def acc(a, typ, ct, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        b = a.tobytes(); J['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **({'byteStride': a.shape[1]*a.itemsize} if a.ndim > 1 and not typ.startswith('MAT') else {}))); buf.extend(b)
        d = dict(bufferView=len(J['bufferViews'])-1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        J['accessors'].append(d); return len(J['accessors'])-1
    nb = 0
    if bones:
        nb = len(bones)
        for i, (n, p, x) in enumerate(bones):
            q = np.array(x, float)-(np.array(bones[p][2], float) if p >= 0 else 0); J['nodes'].append(dict(name=n, translation=[float(k) for k in q]))
        for i, (n, p, x) in enumerate(bones):
            if p >= 0: J['nodes'][p].setdefault('children', []).append(i)
            else: J['scenes'][0]['nodes'].append(i)
        ib = np.tile(np.eye(4, dtype=np.float32), (nb, 1, 1)); 
        for i, b in enumerate(bones): ib[i, 3, :3] = -np.array(b[2])
        J['skins'] = [dict(joints=list(range(nb)), inverseBindMatrices=acc(ib.reshape(nb, 16).astype(np.float32), 'MAT4', 5126))]
    for name, m in meshes:
        at = dict(POSITION=acc(m['v'].astype(np.float32), 'VEC3', 5126, mm=True), NORMAL=acc(m['n'].astype(np.float32), 'VEC3', 5126))
        if 'W' in m: i, w = top4(m['W']); at['JOINTS_0'] = acc(i, 'VEC4', 5121); at['WEIGHTS_0'] = acc(w, 'VEC4', 5126)
        for k, a in m.get('x', {}).items(): a = a.astype(np.float32); at[k] = acc(a, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[a.shape[1]], 5126)
        idx = m['f'].astype(np.uint32).ravel(); J['materials'].append(dict(name=name))
        J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=acc(idx, 'SCALAR', 5125), material=len(J['materials'])-1)]))
        J['nodes'].append(dict(name=name, mesh=len(J['meshes'])-1, **({'skin': 0} if 'W' in m else {}))); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(buf) % 4: buf.append(0)
    J['buffers'] = [dict(byteLength=len(buf))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12+8+len(js)+8+len(buf))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(buf), 0x004E4942)+buf)
    print(path, round((len(js)+len(buf))/1e6, 2), 'MB', {n: (len(m['v']), len(m['f'])) for n, m in meshes})
