"""Heads for the people of the office. The base is the ICT Face Model Light (USC Institute for Creative Technologies, MIT licence): a
scanned head with a hundred ways to vary and a set of expressions. Each head is that model with its own numbers, painted here.
The numbers themselves come from FITS/<name>.npz and are not in the repository. No photograph is used as a texture anywhere.
Usage: python heads.py name ...  ->  CACHE/<name>.head.pkl and public/data/orang/<name>.webp"""
import numpy as np, os, sys, pickle
from numba import njit
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import RBFInterpolator
HERE = os.path.dirname(os.path.abspath(__file__)); ICT = os.environ.get('ICT', '/tmp/ict'); FITS = os.environ.get('FITS', ICT); CACHE = os.environ.get('CACHE', '/tmp/orang')
D = np.load(f'{ICT}/ict.npz'); V0, F, FT, VT, I, E, EN = D['V0'], D['F'], D['FT'], D['vt'], D['I'], D['E'], list(D['en']); VI = np.load(f'{ICT}/corr.npy'); NI = 70
tri = lambda F: np.concatenate([F[F[:, 3] >= 0][:, [0, 1, 2]], F[F[:, 3] >= 0][:, [0, 2, 3]], F[F[:, 3] < 0][:, :3]])
SK = (0, 11144); T, TT = tri(F[:SK[1]]), tri(FT[:SK[1]]); X = lambda n: E[EN.index(n)]; both = lambda n: X(n+'_L')+X(n+'_R')
OUT = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
UP, LO = [78,191,80,81,82,13,312,311,310,415,308], [78,95,88,178,87,14,317,402,318,324,308]
LID = dict(R=([33,246,161,160,159,158,157,173,133], [33,7,163,144,145,153,154,155,133]), L=([263,466,388,387,386,385,384,398,362], [263,249,390,373,374,380,381,382,362]))
LIPS = [61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]; BROW = dict(R=([70,63,105,66,107], [46,53,52,65,55]), L=([300,293,334,296,336], [276,283,282,295,285]))
def normals(V, T): n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); o = np.zeros_like(V); [np.add.at(o, T[:, k], n) for k in range(3)]; return o/(np.linalg.norm(o, axis=1, keepdims=True)+1e-12)
MIR = None; RAW = bool(os.environ.get('RAW'))
def mirror():
    global MIR
    if MIR is None:
        from scipy.spatial import cKDTree
        MIR = cKDTree(V0).query(V0*[-1, 1, 1])[1]
    return MIR
def fitted(name, calm=None, lips=(1, 1, 1)):
    """the scanned head with one person's numbers, then the last millimetre by bending it onto the measured points"""
    from scipy.spatial.transform import Rotation as Ro
    d = np.load(f'{FITS}/{name}.npz'); c, e, x, f = d['c'], d['e'].copy(), d['x'], float(d['f']); w, h = d['size']; P = d['P'][:468, :2]; m = mirror(); lr = {k: k[:-2]+('_R' if k.endswith('_L') else '_L') for k in EN if k[-2:] in ('_L', '_R')}
    V = V0+np.tensordot(c, I[:NI], 1)+np.tensordot(e, E, 1); R = Ro.from_euler('yxz', x[[1, 0, 2]]).as_matrix(); Q = V[VI]; q = Q@R.T+x[3:6]*[1, 1, 0]; z = x[5]-q[:, 2]; t = np.c_[(P[:, 0]-w/2)/f*z-x[3], -(P[:, 1]-h/2)/f*z-x[4], q[:, 2]]@R; dl = t-Q; dl[:, 2] *= .3
    o = Q[OUT]; tg = np.roll(o, -1, 0)-np.roll(o, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); dl[OUT] -= tg*(dl[OUT]*tg).sum(1, keepdims=True); hid = V0[VI][:, 1] > 8.6; dl[hid] = 0; dl[np.abs(V0[VI][:, 0]) > 5.6] *= [1, .25, .1]
    if calm is not None: lp = Q[[61, 291, 0, 17, 13, 14]].mean(0); w_ = np.exp(-(((Q-lp)/[4.0, 2.3, 9])**2).sum(1)**2); dl *= (1-w_)[:, None]      # where the lips are in a laugh says nothing about where they rest
    k = np.unique(VI, return_index=True)[1]; k = k[~np.isin(k, np.where(hid)[0])]; dl[OUT] += np.sign(o[:, :1])*[[.34, 0, 0]]*np.exp(-((o[:, 1:2]+2.2)/4)**2); A = [[np.sin(a)*8, y, np.cos(a)*9-1] for y in (-9, -2, 5, 11) for a in np.linspace(1.9, 4.38, 8)]+[[0, 14, 1], [4, 12.6, 3], [-4, 12.6, 3], [0, 12.5, 6]]
    rb = RBFInterpolator(np.r_[Q[k], A], np.r_[dl[k], np.zeros((len(A), 3))], kernel='thin_plate_spline', smoothing=np.r_[np.where(np.isin(k, OUT), 9., 1.2), np.full(len(A), 1.2)]); far = np.exp(-np.maximum(-V[:, 1]-9, 0)/2.5); V = V+rb(V)*far[:, None]
    if 'dz' in d.files and not RAW: q = V[VI]; u, i = np.unique(np.round(q, 3), axis=0, return_index=True); dz = d['dz'][i]; ok = ~np.isin(i, np.where(hid)[0]); rb = RBFInterpolator(np.r_[u[ok], A], np.r_[dz[ok], np.zeros(len(A))], kernel='thin_plate_spline', smoothing=6.); V = V.copy(); V[:, 2] += rb(V)*far*np.exp(-np.maximum(6-V[:, 2], 0)**2/8)
    if calm is not None: k = np.array([(1-calm if 'mouthSmile' in n else 1) if n.startswith(('mouth', 'jaw', 'cheek')) else .5 if n.startswith(('eyeSquint', 'eyeBlink')) else 0 for n in EN]); V = V-np.tensordot(e*k, E, 1)      # a laugh in the picture, a quiet smile in the game
    if calm is not None:      # the lips themselves come from the average head, put where this one has them
        P1, P0_ = V[VI], V0[VI]; at = lambda P: np.r_[0, P[[13, 14], 1].mean(), P[[2, 199], 2].mean()]; c1, c0 = at(P1), at(P0_); kx = np.ptp(P1[[129, 358], 0])/np.ptp(P0_[[129, 358], 0]); D_ = V0-c0; fy, fx = 1-np.exp(-(D_[:, 1]/1.6)**4)*(1-np.where(D_[:, 1] > 0, lips[0], lips[1])), 1-np.exp(-(D_[:, 0]/3.4)**6)*(1-lips[2]); L_ = D_*np.c_[(.5+.5*kx)*fx, fy, np.ones(len(V0))]+c1; dy = V[:, 1]-c1[1]; w_ = (np.exp(-(dy/1.75)**4-(np.abs(V[:, 0])/3.7)**4)*(V[:, 2] > P1[61, 2]-3.0)*(np.arange(len(V)) < 13294))[:, None]; V = V*(1-w_)+L_*w_
    return .30*(V[m]*[-1, 1, 1])+.70*V      # most of what makes a face lopsided in one picture is the picture
def soften(V, L):
    """a front picture says little about depth: how far the nose stands out and how full the cheeks are is set by hand per person"""
    V = V.copy(); f = np.arange(len(V)) < 9409; g = lambda c, s: np.exp(-(((V-c)/s)**2).sum(1)); p = lambda i: V[VI[i]]; br, tip, sub = p(168), p(4), p(2); ax = np.abs(V[:, 0]); n = normals(V, T); n = np.r_[n, np.zeros((len(V)-len(n), 3))]
    y0, y1 = br[1]+.4, sub[1]-.5; wy = np.clip((V[:, 1]-y1)/.8, 0, 1)*np.clip((y0-V[:, 1])/2.2+.25, 0, 1); w = np.exp(-(ax/1.75)**4)*np.where(f, 1, 0)*wy; base = p(50)[2]*.35+p(280)[2]*.35+br[2]*.3-.35; V[:, 2] -= w*np.maximum(V[:, 2]-base, 0)*(1-L.get('nose', .82))
    tip = V[VI[4]]; V += n*(g(tip+[0, -.05, -.15], [.85, .62, .9])*L.get('ball', .10))[:, None]
    for sg in (1, -1):
        a = V[VI[129 if sg < 0 else 358]]; V += n*(g(a+[-.05*sg, 0, .1], [.55, .6, .8])*L.get('ala', .05))[:, None]; c = V[VI[205 if sg < 0 else 425]]; V += n*(g(c+[.55*sg, -.3, 0], [1.9, 2.0, 2.4])*L.get('cheek', .30))[:, None]; c = V[VI[214 if sg < 0 else 434]]; V += n*(g(c+[.2*sg, 0, 0], [1.7, 1.7, 2.2])*L.get('jowl', .18))[:, None]
        c = V[VI[230 if sg < 0 else 450]]; V += n*(g(c, [1.1, .45, 1.2])*L.get('pouch', .05))[:, None]
    # what a flat light does not show in a picture but a strong relief would: heavy brows, deep sockets and hard folds. Relax them, more on the softer faces
    k = L.get('relax', .8); ec = V[VI[[33, 133, 159, 145]]].mean(0); ex, ey = abs(ec[0]), ec[1]; ax = np.abs(V[:, 0]); g2 = lambda px, py, sx, sy: np.exp(-((ax-px)/sx)**2-((V[:, 1]-py)/sy)**2)*(V[:, 2] > 2)*f
    V = V+n*(g2(ex-.1, ey+1.15, 1.7, .50)*.20*k+g2(ex-1.6, ey+.75, .7, .7)*.16*k-g2(1.0, ey+2.3, 1.5, .55)*.16*k-g2(ex+1.0, ey+2.0, 1.2, .5)*.10*k)[:, None]
    if 'NB_' not in globals():
        e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]; from scipy.sparse import coo_matrix; A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V0), len(V0))).tocsr(); A.data[:] = 1; d_ = np.asarray(A.sum(1)).ravel(); globals()['NB_'] = (A, np.maximum(d_, 1), d_ > 0)
    A, d_, has = NB_; my = V[VI[13], 1]; keep = np.maximum.reduce([g2(0, my, 2.9, 1.15), g2(ex, ey, 1.75, .62), g2(0, V[VI[4], 1]+.2, 1.9, 1.5), 1.3*g2(9, 1, 2.0, 5)]); w = np.clip(1-1.25*keep, 0, 1)*f*has*(V[:, 2] > 3)*(V[:, 1] > -8.5)*(V[:, 1] < 9)*k
    for _ in range(26): V = V+(np.asarray(A@V)/d_[:, None]-V)*(w*.6)[:, None]
    if L.get('ears'): e = (np.abs(V0[:, 0]) > 7.2) & (V0[:, 2] < 3.6) & (V0[:, 1] > -3.4) & (V0[:, 1] < 6.2) & (np.arange(len(V0)) < 11248); q = np.clip((np.abs(V[e, 0])-7.0)/2., 0, 1); V[e, 0] += np.sign(V[e, 0])*q*L['ears']; V[e, 2] += q*L['ears']*.55
    return V
def invented(seed, base):
    R = np.random.default_rng(seed); c = np.mean([np.load(f'{FITS}/{n}.npz')['c'] for n in base], 0)*.55+R.normal(size=NI)*np.where(np.arange(NI) < 4, .45, .60); V = V0+np.tensordot(c, I[:NI], 1)+both('mouthSmile')*.22; return .5*(V+V[mirror()]*[-1, 1, 1])
def shut(V, more=0.):
    """lips that meet: along the mouth, look how far the lower edge of the upper lip is from the upper edge of the lower one"""
    V = V.copy(); f = np.arange(6706); jw = np.linalg.norm(X('jawOpen'), axis=1); c = V[VI[[13, 14]]].mean(0); hw = (V[VI[291], 0]-V[VI[61], 0])/2; low = jw/jw[VI[17]]; xs = np.linspace(-1, 1, 25)*hw*.97; q = V[f]; near = (np.abs(q[:, 1]-c[1]) < 1.6) & (q[:, 2] > c[2]-2.2-1.2*np.abs(q[:, 0]/hw)**2); up, lo = f[near & (low[f] < .42)], f[near & (low[f] >= .42)]; gu, gl = [], []
    for x in xs:
        for S_, out, fn in ((up, gu, np.min), (lo, gl, np.max)):
            d = np.abs(V[S_, 0]-x) < .16; z = V[S_, 2]; k = d & (z > (z[d].max()-.75 if d.any() else 0)); out.append(fn(V[S_[k], 1]) if k.any() else np.nan)
    gap = np.array(gu)-np.array(gl); gap = np.interp(xs, xs[~np.isnan(gap)], gap[~np.isnan(gap)]); gap = np.convolve(np.pad(gap, 2, mode='edge'), np.ones(5)/5, 'valid')+.035+more; g = np.interp(V[:, 0], xs, gap)*np.clip((1.12-np.abs(V[:, 0]/hw))/.25, 0, 1); dy = (V[:, 1]-c[1]); body = np.arange(len(V)) < 13294; w = np.exp(-(dy/1.5)**2)*np.exp(-np.maximum(c[2]-1.2-V[:, 2], 0)**2/1.5)*body; s_ = np.clip((low-.30)/.24, 0, 1); V[:, 1] += g*w*(s_-.5)*1.0; return V
# ------------------------------------------------------------------ paint
@njit(cache=True)
def ras(P, F, A, S):
    O = np.zeros((S, S, A.shape[1])); H = np.zeros((S, S))
    for t in range(len(F)):
        a, b, c = F[t]; x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; d = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d) < 1e-12: continue
        for y in range(max(0, int(min(y0, y1, y2)-1)), min(S-1, int(max(y0, y1, y2)+1))+1):
            for x in range(max(0, int(min(x0, x1, x2)-1)), min(S-1, int(max(x0, x1, x2)+1))+1):
                X_, Y_ = x+.5, y+.5; v = ((X_-x0)*(y2-y0)-(x2-x0)*(Y_-y0))/d; u = ((x1-x0)*(Y_-y0)-(X_-x0)*(y1-y0))/d; q = 1-u-v; m = min(q, u, v)
                if m < -.6 or (H[y, x] == 1) or (m < 0 and H[y, x] > .5): continue
                H[y, x] = 1. if m >= 0 else .6
                for k in range(A.shape[1]): O[y, x, k] = q*A[a, k]+v*A[b, k]+u*A[c, k]
    return O, H
UV = np.zeros((11248, 2)); UV[T.ravel()] = VT[TT.ravel()]; TILE = VT[TT][:, :, 0].min(1) >= 1; lm = lambda i: np.array([UV[VI[j]] for j in i])*[1, -1]+[0, 1]
def through(V, d):
    """from picture coordinates to sheet coordinates, through the camera the head was fitted with"""
    from scipy.spatial.transform import Rotation as Ro; from scipy.interpolate import LinearNDInterpolator
    x, f = d['x'], float(d['f']); w, h = d['size']; R = Ro.from_euler('yxz', x[[1, 0, 2]]).as_matrix(); Q = V@R.T+x[3:6]*[1, 1, 0]; z = x[5]-Q[:, 2]; P = np.c_[w/2+Q[:, 0]/z*f, h/2-Q[:, 1]/z*f]; n = normals(V, T)@R.T; k = np.where((np.arange(len(V)) < 6706) & (n[:, 2] > .30))[0]; it = LinearNDInterpolator(P[k], UV[k]*[1, -1]+[0, 1]); return lambda p: it(np.asarray(p, float).reshape(-1, 2)).reshape(np.shape(p))
@njit(cache=True)
def shadow(P, F, V, S):
    Z = np.full((S, S), -1e9)
    for t in range(len(F)):
        a, b, c = F[t]; x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; d = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d) < 1e-9: continue
        for y in range(max(0, int(min(y0, y1, y2))), min(S-1, int(max(y0, y1, y2))+1)+1):
            for x in range(max(0, int(min(x0, x1, x2))), min(S-1, int(max(x0, x1, x2))+1)+1):
                v = ((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/d; u = ((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/d; q = 1-u-v
                if min(q, u, v) < 0: continue
                z = q*P[a, 2]+v*P[b, 2]+u*P[c, 2]
                if z > Z[y, x]: Z[y, x] = z
    o = np.zeros(len(V))
    for i in range(len(V)): o[i] = 1. if P[i, 2] > Z[min(S-1, max(0, int(P[i, 1]+.5))), min(S-1, max(0, int(P[i, 0]+.5)))]-.10 else 0.
    return o
def openness(V, n, F_):
    """how much of the light around reaches each place"""
    k = np.arange(90)+.5; ph = np.arccos(1-2*k/90); th = np.pi*(1+5**.5)*k; D_ = np.stack([np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)], 1); D_ = D_[D_[:, 2] > -.45]; o = np.zeros(len(V)); w = np.zeros(len(V))
    for d in D_: a = np.cross(d, [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(d, a); Q = V+n*.03; P = np.stack([(Q@a)*22+400, (Q@b)*22+400, Q@d], 1); c = np.maximum(n@d, 0)*(1+.6*max(0, d[1])); o += shadow(P, F_, V, 800)*c; w += c
    return o/(w+1e-6)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); lin = lambda s: np.array([((int(s[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (1, 3, 5)])
def curve(P, n=60):
    P = np.asarray(P, float); m = len(P); t = np.linspace(0, m-1, n); k = np.clip(t.astype(int), 0, m-2); f = (t-k)[:, None]; G = lambda j: P[np.clip(j, 0, m-1)]; a, b, c, d = G(k-1), G(k), G(k+1), G(k+2); return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3)
def noise(S, n, seed): R = np.random.default_rng(seed); return np.asarray(Image.fromarray(R.random((n, n)).astype(np.float32)).resize((S, S), 3))-.5
def paint(L, S=1024, seed=1, M=None, V=None, cam=None, ao=None):
    """L: skin, lip and brow colours and a few strengths"""
    A = np.zeros((11248, 3)); A[:] = V0[:11248]; P = np.c_[VT[:, 0]*S, (1-VT[:, 1])*S]; B = np.zeros((len(VT), 3)); B[TT.ravel()] = A[T.ravel()]; O, H = ras(P, TT[~TILE], B, S); x, y, z = O[..., 0], O[..., 1], O[..., 2]; ax = np.abs(x); g = lambda px, py, sx, sy: np.exp(-((ax-px)/sx)**2-((y-py)/sy)**2); G = lambda im, r: np.asarray(Image.fromarray(np.uint8(np.clip(im, 0, 1)*255)).filter(ImageFilter.GaussianBlur(r*S/1024)), float)/255; p3 = lambda i: V0[VI[i]]; fr = sm(3, 6, z)
    c = np.ones((S, S, 3))*lin(L['skin']); n = noise(S, 12, seed)*.5+noise(S, 40, seed+1)*.35+noise(S, 150, seed+2)*.25+noise(S, 420, seed+3)*.22; c *= 1+n[..., None]*np.array([.10, .13, .14]); mul = lambda m, k: c.__imul__(1-m[..., None]*(1-np.array(k)))
    ck, nt = p3(50), p3(4); mul(g(abs(ck[0])-.2, ck[1]-.2, 2.0, 1.7)*fr*L.get('blush', .8), (1.01, .90, .88)); mul(g(0, nt[1], 1.3, 1.1)*fr, (1.0, .88, .86)); mul(sm(7.4, 8.4, ax)*sm(-4, -2, y)*(y < 5), (1.02, .84, .80)); mul(g(0, 8, 5, 3)*.6, (1.03, 1.02, .97))
    ec = V0[VI[[33, 133, 159, 145]]].mean(0); ex, ey = abs(ec[0]), ec[1]; mul(g(ex, ey+.35, 2.0, .95)*fr*L.get('lid', .75)*.45, (.82, .73, .70)); mul(g(ex-.3, ey-.95, 1.5, .45)*fr*L.get('bag', .5)*.7, (.86, .78, .78)); mul(g(ex-1.75, ey+.1, .5, .7)*fr*.5, (.86, .74, .72)); my = p3(13)[1]; mul(g(2.65, my, .55, .5)*fr*.5, (.82, .72, .70)); mul(g(0, my-1.35, 1.2, .32)*fr*.35, (.86, .80, .80)); mul(g(1.35, p3(98)[1]+.35, .35, .55)*fr*.4, (.85, .72, .70))
    if L.get('male'): mul(np.clip(g(0, my-1.9, 3.2, 1.6)+g(0, my+.95, 2.2, .45), 0, 1)*fr*.55*(.8+noise(S, 420, 9)*1.2), (.80, .82, .86))
    # how the zones of this face differ from its cheeks: colour more than light
    if M is not None:
        k = np.array([i for i, (p, q) in enumerate(M['site']) if not ((L.get('glasses') or L.get('lens')) and p in (230, 119, 223, 27, 126, 117)) and p not in (101, 103)]); si = M['site'][k]; r = M['zone'][k]; lu = r.mean(1, keepdims=True); r = np.log(np.clip(r/lu, .7, 1.4))*.55+np.log(np.clip(lu, .45, 1.5))*.22; P_ = np.r_[UV[VI[si[:, 0]]], UV[VI[si[:, 1]]]]*[1, -1]+[0, 1]; Q_ = np.r_[r, r]; u_, i_ = np.unique(np.round(P_, 4), axis=0, return_index=True); far = np.array([[a, b] for a in (.02, .98) for b in (.02, .3, .6, .98)]+[[.3, .02], [.7, .02], [.3, .98], [.7, .98]]); rb = RBFInterpolator(np.r_[u_, far], np.r_[Q_[i_], np.zeros((len(far), 3))], kernel='linear', smoothing=.004); q = (np.stack(np.meshgrid(np.arange(64), np.arange(64)), -1).reshape(-1, 2)+.5)/64; z_ = rb(q).reshape(64, 64, 3); z_ = np.stack([np.asarray(Image.fromarray(z_[..., j].astype(np.float32)).resize((S, S), 3)) for j in range(3)], -1); c *= np.exp(np.clip(z_, -.55, .3)*L.get('zone', 1.))
    if L.get('nostril'): gx, gy = np.meshgrid((np.arange(S)+.5)/S, (np.arange(S)+.5)/S); mul(L['nostril']*np.exp(-((np.abs(gx-.499)-.043)/.019)**2-((gy-.4424)/.012)**2), (.30, .20, .20))
    lips, inner = lm(LIPS), None
    if cam is not None and L.get('calm') is None:      # the outline of a laugh does not fit lips at rest
        q = through(V, cam)(cam['P'][LIPS, :2]); m_ = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 19, 18, 17, 16, 15, 14, 13, 12, 11]; ok = ~np.isnan(q).any(1); q[~ok] = lips[~ok]; lips = q*.62+(q[m_]*[-1, 1]+[1, 0])*.38
    # lips
    K = 2; big = Image.new('L', (S*K, S*K), 0); d = ImageDraw.Draw(big); d.polygon([tuple(v) for v in curve(np.r_[lips, lips[:1]], 260)*S*K], fill=255); m = G(np.asarray(big.resize((S, S), 1), float)/255, 5.5); mm = sm(.18, .82, m); my_ = (lm([13])+lm([14]))[0, 1]/2*S; up = sm(my_+6, my_-6, np.arange(S)+.5)[:, None]*np.ones((1, S)); lc = lin(L['lip'])
    if M is not None: sk = lin(L['skin']); q = M['lip']**.80*sk; cu, cl = q[0]*.55+lc*.40, q[1]*.52+lc*.48
    else: cu, cl = lc*.84, lc
    lc = (cu*up[..., None]+cl*(1-up[..., None]))*(1+(noise(S, 200, 5)*.16+noise(S, 60, 6)*.18)[..., None]); c[:] = c*(1-mm[..., None]*.94)+lc*mm[..., None]*.94; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); a, b = lm(UP)*S, lm(LO)*S; lo_x = min(a[:, 0].min(), b[:, 0].min()); d.polygon([tuple(v) for v in np.r_[a, b[::-1]]], fill=255); inn = G(np.asarray(im, float)/255, 5.); mul(sm(.05, .85, inn), (.42, .27, .27))
    if L.get('beard'):      # a light moustache and a little on the chin: (corners, middle, chin, under the lip), each hair on its own
        k1, k2, k3, k4 = L['beard']; ym = p3(0)[1]+.62; yb = ym-.30*sm(1.2, 2.9, ax); d_ = k1*np.exp(-((ax-2.05)/.75)**2-((y-yb)/.34)**2)+k2*np.exp(-(ax/1.6)**4-((y-ym)/.30)**2)*(1-.75*np.exp(-(ax/.32)**2))+k3*np.exp(-(ax/L.get('chinw', 1.75))**4-((y-(my-L.get('chiny', 3.05)+.10*ax*ax*(L.get('chinw', 1.75) > 2)))/.70)**2)+k4*np.exp(-(ax/.42)**2-((y-(my-1.40))/.30)**2); d_ = d_*(z > 3)
        if L.get('jawline'): q = np.array([[abs(p3(i)[0]), p3(i)[1]] for i in (127, 234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152)]); dj = np.min([np.hypot(ax-(u[0]+(v-u)[0]*t_), y-(u[1]+(v-u)[1]*t_)) for u, v in zip(q[:-1], q[1:]) for t_ in [np.clip(((ax-u[0])*(v-u)[0]+(y-u[1])*(v-u)[1])/((v-u)**2).sum(), 0, 1)]], 0); d_ = np.maximum(d_, L['jawline']*np.exp(-(dj/np.where(y > -2.2, .42, .62))**2)*(z > -1)*(ax < 8.2)*sm(3.4, 1.6, y))
        d_ = d_*(H > 0)*(1-mm); mul(np.clip(d_, 0, 1)*.42, (.62, .60, .62)); W_ = 3; big = Image.new('L', (S*W_, S*W_), 0); d = ImageDraw.Draw(big); R = np.random.default_rng(seed+31); pr = d_.ravel()**1.15; n_ = int(3000*pr.sum()/(pr.size*.012)); n_ = min(n_, 4600 if L.get('jawline') else 2600)
        for j in R.choice(pr.size, n_, p=pr/pr.sum()):
            v_, u_ = divmod(j, S); sd = np.sign(x[v_, u_]) or 1; dr = np.array([sd*(.55 if y[v_, u_] > my else .10), 1.])+R.normal(size=2)*.22; dr /= np.linalg.norm(dr); L_ = R.uniform(5, 12)*W_; a_ = np.array([u_, v_])*W_+R.uniform(0, W_, 2); d.line([tuple(a_), tuple(a_+dr*L_)], fill=int(R.uniform(120, 235)), width=3)
        hb = np.asarray(big.resize((S, S), 1), float)/255; hb *= np.clip(G(np.clip(d_, 0, 1), 3)*2.2, 0, 1); c[:] = c*(1-hb[..., None]*.78)+lin(L['bc'])*hb[..., None]*.78
    # brows: where and how dark comes from the measured map, the grain is drawn hair by hair
    W = 3; big = Image.new('L', (S*W, S*W), 0); d = ImageDraw.Draw(big); R = np.random.default_rng(seed+7); mk = np.zeros((S, S)); NT, NV = 48, 28
    if M is not None:
        mp = M['brow'].copy(); tt, vv = np.meshgrid(np.linspace(0, 1, NT), np.linspace(-2.2, 2.2, NV), indexing='ij')
        if L.get('glasses'): q = mp[1]; q = np.where(vv < .15+1.0*np.clip(tt-.55, 0, 1), 0, np.minimum(q, .66)); q = np.maximum(q, .62*np.exp(-((vv-(.95-.35*tt))/(.95-.5*tt))**4)*sm(-.02, .10, tt)*sm(1.02, .8, tt)); mp = np.stack([q, q])
        mp = mp*.55+mp[::-1]*.45
        if L.get('even'): q = L.get('brow', .8)*.85*np.exp(-(np.abs(vv+.12)/(1.02*L.get('thick', 1)*(1-.38*tt)))**4)*sm(-.02, L.get('fade', .14), tt)*sm(1.04, .85, tt); ke = np.exp(-(np.arange(-8, 9)/4.)**2); ke /= ke.sum(); bl_ = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 8, mode='edge'), ke, 'valid'), 1, mp); mp = np.stack([q, q])*L['even']+bl_*(1-L['even'])      # hair or a frame lies across these: rely on the shape
        mp = np.stack([np.asarray(Image.fromarray(np.uint8(q*255)).filter(ImageFilter.GaussianBlur(.9)), float)/255 for q in mp]); base_ = np.percentile(mp, 25); mp = np.clip((mp-base_-.02)*1.35, 0, 1)**.72*.92*sm(2.2, 1.55, np.abs(vv))*sm(1.0, .90, tt)*sm(-.03, .17, tt)
        mp *= np.where(vv < -.9, sm(-1.9, -.9, vv), 1)
        pk = np.convolve(np.pad(mp.max((0, 2)), 5, mode='edge'), np.ones(11)/11, 'valid'); mid_ = np.median(pk[8:36]); mp = np.clip(mp*(np.clip(mid_/np.maximum(pk, .12), .6, 1.9)**.7)[None, :, None], 0, .95)      # a brow is about as dark at its tail as at its head: the light of one picture says otherwise
    else:
        tt, vv = np.meshgrid(np.linspace(0, 1, NT), np.linspace(-2.2, 2.2, NV), indexing='ij'); q = L.get('brow', .8)*.85*np.exp(-(np.abs(vv)/(1.05*L.get('thick', 1)*(1-.55*tt)))**4)*sm(0, .16, tt)*sm(1, .85, tt); mp = np.stack([q, q])
    if cam is not None:
        th_ = through(V, cam); grids = []
        for s in 'RL':
            a, b = curve(cam['P'][BROW[s][0]][::-1, :2], NT), curve(cam['P'][BROW[s][1]][::-1, :2], NT); h2 = (a-b)/2
            if L.get('blunt'): ln_ = np.linalg.norm(h2, axis=1, keepdims=True); full_ = np.percentile(ln_, 70); u_ = h2[NT//3]/ln_[NT//3]; t_ = np.linspace(0, 1, NT)[:, None]; k_ = L['blunt']*sm(.42, .12, t_); h2 = h2*(1-k_)+u_*full_*k_      # the head of this brow is as high as its middle
            g_ = th_(((a+b)/2)[:, None]+h2[:, None]*np.linspace(-2.2, 2.2, NV)[None, :, None])
            grids.append(g_)
        f_ = grids[0]*[-1, 1]+[1, 0]; w0 = np.isnan(f_); w1 = np.isnan(grids[1]); f_ = np.where(w0, grids[1], f_); g_ = np.where(w1, f_, grids[1]); g_ = f_*.45+g_*.55; g_ = np.nan_to_num(g_); pad = lambda q, k: np.concatenate([2*q[:1]-q[k:0:-1], q, 2*q[-1:]-q[-2:-k-2:-1]]); ke = np.exp(-(np.arange(-9, 10)/4.5)**2); ke /= ke.sum(); g_ = np.stack([[np.convolve(pad(g_[:, j, k_], 9), ke, 'valid') for j in range(NV)] for k_ in (0, 1)], -1).transpose(1, 0, 2); g_ = g_-[0, L.get('up', 0)]; grids = [g_*[-1, 1]+[1, 0], g_]
    for w_, s in enumerate('RL'):
        a, b = lm(BROW[s][0])[::-1], lm(BROW[s][1])[::-1]; a, b = curve(a, NT), curve(b, NT); mid = (a+b)/2; hf = (a-b)/2; v = np.linspace(-2.2, 2.2, NV); Gd = grids[w_] if cam is not None else mid[:, None]+hf[:, None]*v[None, :, None]; id_ = np.arange(NT*NV).reshape(NT, NV); fc = np.concatenate([np.stack([id_[:-1, :-1], id_[1:, :-1], id_[:-1, 1:]], -1).reshape(-1, 3), np.stack([id_[1:, :-1], id_[1:, 1:], id_[:-1, 1:]], -1).reshape(-1, 3)]); o_, h_ = ras(Gd.reshape(-1, 2)*S, fc, mp[w_].reshape(-1, 1), S); mk = np.maximum(mk, o_[..., 0])
        pr = np.maximum(mp[w_], 0)**1.2; pr = pr.ravel()/pr.sum(); 
        for j in R.choice(len(pr), int(760*L.get('hairs', 1.)), p=pr):
            t = tt.ravel()[j]; i = min(NT-2, j//NV); p = Gd.reshape(-1, 2)[j]+R.normal(size=2)*.0022; al = mid[i+1]-mid[i]; al = al/(np.linalg.norm(al)+1e-9); up_ = np.array([0, -1.]); k = sm(.0, .5, t); vv_ = vv.ravel()[j]; dr = al*(.40+.75*k)+up_*(.95-.75*k-.28*np.clip(vv_, -.5, 1.5))+R.normal(size=2)*.12; dr /= np.linalg.norm(dr); L_ = .026*R.uniform(.6, 1.15); p = p-dr*L_*.5; e = p+dr*L_; h = (p+e)/2+up_*L_*.05; r = [tuple(p*S*W), tuple(h*S*W), tuple(e*S*W)]; d.line(r[:2], fill=int(R.uniform(140, 255)), width=5); d.line(r[1:], fill=int(R.uniform(110, 220)), width=3)
    hb = np.asarray(big.resize((S, S), 1), float)/255; hb = hb/(np.percentile(hb[hb > .05], 85)+1e-6); mk = np.clip(mk*(.86+.62*np.clip(hb, 0, 1.2)), 0, .97); c[:] = c*(1-mk[..., None])+lin(L['bc'])*mk[..., None]
    # the edge of the lids
    im = Image.new('L', (S*2, S*2), 0); d = ImageDraw.Draw(im); lo_ = Image.new('L', (S*2, S*2), 0); dl = ImageDraw.Draw(lo_)
    ev = lambda i: (lambda r, l: (r, (r*[-1, 1]+[1, 0])))((lm(i['R'])*.5+(lm(i['L'])*[-1, 1]+[1, 0])*.5), 0); LU_ = dict(zip('RL', ev({s: LID[s][0] for s in 'RL'}))); LL_ = dict(zip('RL', ev({s: LID[s][1] for s in 'RL'})))
    for s in 'RL': d.line([tuple(v*S*2) for v in curve(LU_[s], 60)], fill=255, width=int(S*.0125*L.get('liner', 1.)), joint='curve'); dl.line([tuple(v*S*2) for v in curve(LL_[s], 60)], fill=255, width=int(S*.0075), joint='curve')
    cr = Image.new('L', (S*2, S*2), 0); dc = ImageDraw.Draw(cr); fold = dict(R=[247, 30, 29, 27, 28, 56, 190], L=[467, 260, 259, 257, 258, 286, 414]); fw_ = L.get('fold', .36)
    FO_ = dict(zip('RL', ev(fold)))
    for s in 'RL': u_ = curve(LU_[s], 60); r_ = curve(FO_[s], 60); q = u_*(1-fw_)+r_*fw_; q[:6] = q[:6]*.5+u_[:6]*.5; dc.line([tuple(v*S*2) for v in q[3:57]], fill=255, width=int(S*.0085), joint='curve')
    mul(np.clip(G(np.asarray(cr.resize((S, S), 1), float)/255, 1.7)*1.25, 0, 1)*L.get('crease', .85), (.40, .28, .25))
    a = G(np.asarray(im.resize((S, S), 1), float)/255, 1.6); b = G(np.asarray(lo_.resize((S, S), 1), float)/255, 2.2); c[:] = c*(1-a[..., None]*.93)+np.array([.010, .007, .006])*a[..., None]*.93; mul(b*.75, (.52, .34, .32))
    if ao is not None: q = np.zeros((len(VT), 1)); q[TT.ravel(), 0] = ao[T.ravel()]; o_, _ = ras(P, TT[~TILE], q, S); o_ = G(o_[..., 0], 2.5); o_ = np.clip(o_/.80, 0, 1); o_ = 1-(1-o_)*(1-.55*np.clip(g(ex, ey+.8, 2.4, 1.3)*fr*sm(ey-.1, ey+.35, y), 0, 1)); o_ = o_[..., None]; c[:] = c*(o_**np.array([.75, 1.02, 1.08]))
    # towards the edge of the sheet the plain skin colour takes over, so the scalp and the neck join without a seam
    e = np.clip(np.minimum(np.minimum(np.arange(S)[None], S-1-np.arange(S)[None]), np.minimum(np.arange(S)[:, None], S-1-np.arange(S)[:, None]))/S, 0, 1); k = sm(.0, .07, e)[..., None]; k = np.where((ax > 7.6)[..., None] & (y < 5)[..., None], 1, k); c[:] = c*k+lin(L['skin'])*(1-k); c[H == 0] = lin(L['skin']); return np.uint8(np.clip(np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, 1)**(1/2.4)-.055), 0, 1)*255+.5)
# ------------------------------------------------------------------ the pieces a figure needs, in centimetres of the model
def make(name, V, look):
    f_ = f'{FITS}/{name}.npz'; xx = np.load(f_)['x'] if name in MAIN and os.path.exists(f_) else None; pt = float(np.clip(xx[0]-np.arctan2(xx[4]+3.6, xx[5]-8), -.13, .02)) if xx is not None else -.03; c_, s_ = np.cos(pt), np.sin(pt); R_ = np.array([[1, 0, 0], [0, c_, s_], [0, -s_, c_]]); ec_ = np.array([0, 3.6144, 7.9948]); mv = lambda v: (np.asarray(v)-ec_)@R_+ec_
    V = V+both('mouthSmile')*look.get('smile', 0)-(X('mouthRollLower')+X('mouthRollUpper')*.8)*look.get('full', 0); V = shut(soften(V, look), look.get('seal', 0)); ax_ = np.abs(V[:, 0]); V = V.copy(); V[:, 0] *= 1-look.get('taper', 0)*sm(-1.5, -6.5, V[:, 1]); V[:, 0] *= 1+look.get('wide', 0)*sm(3.6, 7.2, ax_)*np.exp(-np.maximum(np.abs(V[:, 1]+1)-5.5, 0)**2/6)*(V[:, 2] > -3); up_ = both('eyeBlink')*look.get('wake', 0); V -= up_; n = normals(V, T); eyes = []
    for a, b in ((21451, 22221), (23021, 23791)): q = V[a:b]; c = (q.min(0)+q.max(0))/2; eyes.append((c, (np.ptp(q[:, 0])+np.ptp(q[:, 1]))/4))
    bl = both('eyeBlink')[:11248].copy(); 
    for s, sg in (('R', -1), ('L', 1)):       # a blink that just closes these eyes
        u, l = VI[LID[s][0][4]], VI[LID[s][1][4]]; gap = V[u, 1]-V[l, 1]; go = bl[l, 1]-bl[u, 1]; k = (V0[:11248, 0]*sg > 0); bl[k] *= np.clip(gap/max(go, 1e-3)*1.04, .3, 1.3)
    seams = {}; vv, uu, ti = [], [], []      # one vertex per place and sheet position
    for t, tt, far in zip(T, TT, TILE):
        r = []
        for a, b in zip(t, tt):
            k = (int(a), -1 if far else int(b))
            if k not in seams: seams[k] = len(vv); vv.append(a); uu.append([-1., -1.] if far else [VT[b, 0], 1-VT[b, 1]])
            r.append(seams[k])
        ti.append(r)
    vv, uu, ti = np.array(vv), np.array(uu), np.array(ti); teeth = np.concatenate([tri(F[a:b]) for a, b in ((17593, 18663), (19832, 20913))]); mouth = tri(F[11144:13226]); pick = lambda t: (np.unique(t), np.unique(t, return_inverse=True)[1].reshape(-1, 3)); q = {}
    for k, t in (('teeth', teeth), ('mouth', mouth)): i, r = pick(t); q[k] = dict(v=V[i], n=normals(V, t)[i], f=r, jaw=X('jawOpen')[i])
    lid = {s: [V[VI[j]] for j in LID[s]] for s in 'RL'}; lb = {s: [bl[VI[j]] for j in LID[s]] for s in 'RL'}
    for k in q: q[k]['v'] = mv(q[k]['v']); q[k]['n'] = q[k]['n']@R_; q[k]['jaw'] = q[k]['jaw']@R_
    Vp = V.copy(); V = mv(V); n = n@R_; bl = bl@R_; jo = X('jawOpen')@R_; eyes = [(mv(c), r) for c, r in eyes]; lid = {s: [mv(a) for a in lid[s]] for s in lid}; lb = {s: [np.asarray(a)@R_ for a in lb[s]] for s in lb}
    r = dict(v=V[vv], n=n[vv], f=ti, uv=uu, blink=bl[vv], jaw=jo[vv], eyes=eyes, lid=lid, lidb=lb, top=V[:11248, 1].max(), chin=V[VI[152]], **q); pickle.dump(r, open(f'{CACHE}/{name}.head.pkl', 'wb')); os.makedirs(f'{HERE}/../public/data/orang', exist_ok=True); d_ = lambda k: np.load(f'{FITS}/{name}{k}.npz') if os.path.exists(f'{FITS}/{name}{k}.npz') and name in MAIN else None; ao = openness(V, np.r_[n[:11248], np.tile([0, 0, 1.], (len(V)-11248, 1))], np.concatenate([tri(F[:13226]), tri(F[21496:22296]), tri(F[23094:23894])])); Image.fromarray(paint(look, 1024, sum(map(ord, name)), d_('.tone'), Vp, d_(''), ao)).save(f'{HERE}/../public/data/orang/{name}.webp', quality=88, method=6); return r
MAIN = ['shafa', 'aca', 'vanessa', 'anjani', 'fikri', 'tiara', 'deni', 'dimas', 'adiba', 'ayu', 'ziya']
LOOK = {      # colours by eye; brow: how dense, thick: how high, hairs: how many
 'shafa': dict(wide=0.05, wake=0.16, glasses=1, nose=.74, ball=.13, skin='#a0745b', lip='#b06a66', bc='#1a1210', brow=.90, thick=1.0, blush=.7, lid=.9), 'aca': dict(wide=0, wake=0.19, nose=.90, ball=.07, cheek=.30, skin='#bd937a', lip='#b8706e', bc='#241915', brow=.72, thick=.85, blush=.7, lid=.8, bag=.7),
 'vanessa': dict(wide=0.05, wake=0.1, nose=.70, ball=.15, ala=.08, cheek=.42, jowl=.26, skin='#b48a6f', lip='#b06a64', bc='#120d0c', brow=.96, thick=1.12, hairs=1.25, blush=.9, liner=1.25), 'anjani': dict(wide=0.07, wake=0.08, nose=.80, ball=.10, cheek=.34, skin='#b4896f', lip='#b87068', bc='#2b1e18', brow=.78, thick=.95, blush=.9),
 'fikri': dict(wide=0.08, wake=0.05, ears=.55, relax=.45, nose=.84, ball=.12, cheek=.12, jowl=.10, skin='#a97e66', lip='#a06a62', bc='#0f0b0a', brow=.97, thick=1.2, hairs=1.4, male=1, blush=.6, lid=.9, liner=.65), 'tiara': dict(wide=0.06, wake=0.17, nose=.74, ball=.15, ala=.08, cheek=.40, jowl=.22, skin='#af846c', lip='#a8625c', bc='#251a15', brow=.68, thick=.85, blush=.8, lid=.8),
 'deni': dict(even=.80, seal=.07, wide=.01, wake=.02, ears=.30, relax=.5, nose=.86, ball=.12, ala=.07, cheek=.10, jowl=.08, skin='#a9826b', lip='#94625c', bc='#1d1512', brow=.78, thick=1.6, hairs=1.5, male=1, blush=.6, lid=.9, bag=.7, liner=.6, beard=(.42, .30, .10, .0)), 'dimas': dict(even=.80, up=.013, wide=.09, wake=.04, ears=.05, relax=.6, lens=1, nose=.82, ball=.14, ala=.08, cheek=.30, jowl=.24, skin='#b2886f', lip='#a86c66', bc='#120d0c', brow=.90, thick=1.6, hairs=1.5, male=1, blush=.8, lid=.8, liner=.6, beard=(1.0, .50, .80, .35)),
 'adiba': dict(even=.75, seal=.07, smile=.34, full=.75, taper=.07, wide=.02, wake=.0, glasses=1, relax=.7, nose=1.0, ball=.16, ala=.13, cheek=.30, jowl=.02, skin='#ba8f77', lip='#b5645f', bc='#33261f', brow=.74, thick=1.25, hairs=1.3, blush=.7, lid=.9, liner=.6), 'ayu': dict(even=.75, seal=.07, smile=.30, full=.30, wide=.04, wake=.08, lens=1, nose=.80, ball=.13, ala=.06, cheek=.42, jowl=.12, skin='#c39a80', lip='#bd7470', bc='#32251e', brow=.66, thick=1.2, hairs=1.2, blush=.9, lid=.9, liner=.7),
 'ziya': dict(calm=.70, lips=(.84, .88, .92), even=.82, blunt=.9, fade=.15, up=-.010, nostril=.8, taper=.085, chinw=2.7, chiny=4.0, smile=.52, seal=.07, wide=.02, wake=-.11, ears=.35, relax=.55, nose=.86, ball=.13, ala=.08, cheek=.16, jowl=.06, skin='#9f765b', lip='#975f55', bc='#120e0c', brow=.84, thick=2.5, hairs=1.5, male=1, blush=.6, lid=.9, liner=.65, beard=(.70, .62, .80, .15), jawline=.40),
 'a1': dict(relax=.5, skin='#ad8265', lip='#93605a', bc='#120d0c', brow=.92, thick=1.1, male=1, liner=.6), 'a2': dict(skin='#c29b7f', lip='#a8686a', bc='#241915', brow=.75), 'a3': dict(skin='#cca68e', lip='#b06c68', bc='#33231b', brow=.7), 'a4': dict(skin='#b99176', lip='#a0605a', bc='#1a1210', brow=.8)}
if __name__ == '__main__':
    for k in sys.argv[1:] or LOOK: make(k, fitted(k, LOOK[k].get('calm'), LOOK[k].get('lips', (1, 1, 1))) if k in MAIN else invented(sum(map(ord, k))*7, MAIN[:6]), LOOK[k]); print(k, 'ok', flush=True)
