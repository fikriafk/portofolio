# SAGARA: sculpted sea dragon. +Z forward, +Y up, origin on the ground. Rest pose: standing, wings spread.
from sculpt import *
SP = np.array([[-9.2,.62,.025,.035],[-8.,.66,.06,.075],[-6.5,.80,.115,.14],[-5.,1.02,.175,.21],[-3.6,1.32,.25,.30],[-2.4,1.58,.35,.43],[-1.2,1.76,.45,.54],[0,1.86,.47,.58],
 [1.1,1.95,.51,.68],[1.9,2.12,.39,.50],[2.6,2.42,.275,.34],[3.25,2.85,.225,.27],[3.8,3.28,.20,.235],[4.3,3.62,.185,.215],[4.72,3.80,.17,.19]])
S = spline(SP, 110); SL = np.concatenate([[0], np.cumsum(np.hypot(np.diff(S[:, 0]), np.diff(S[:, 1])))])
@njit(cache=False)
def spine(x, y, z, S, SL):
    bd = 1e9; r = (0., 0., 0., 0., 0.)
    for i in range(len(S)-1):
        ez, ey = S[i+1, 0]-S[i, 0], S[i+1, 1]-S[i, 1]; L2 = ez*ez+ey*ey; t = ((z-S[i, 0])*ez+(y-S[i, 1])*ey)/L2; t = min(max(t, 0.), 1.); qz, qy = z-S[i, 0]-ez*t, y-S[i, 1]-ey*t; d = qz*qz+qy*qy
        if d < bd:
            bd = d; L = np.sqrt(L2); r = ((qy*ez-qz*ey)/L, SL[i]+(SL[i+1]-SL[i])*t, S[i, 2]+(S[i+1, 2]-S[i, 2])*t, S[i, 3]+(S[i+1, 3]-S[i, 3])*t, np.abs(qz*ez+qy*ey)/L)
    return r   # dorsal offset, arclength, halfw, halfh, overshoot
HO = np.array([0, 3.80, 4.70]); HP = -.20                       # head frame: origin, pitch
ch, sh = np.cos(HP), np.sin(HP)
@njit
def tohead(x, y, z):
    y -= 3.80; z -= 4.70; return x, y*ch-z*sh, y*sh+z*ch
LF = np.array([[.40,1.72,1.25],[.66,1.16,.72],[.64,.50,1.06],[.66,.13,1.12]]); LFR = np.array([.29,.185,.112,.098])
LH = np.array([[.38,1.66,-1.25],[.70,1.10,-.62],[.66,.52,-1.42],[.68,.13,-1.22]]); LHR = np.array([.38,.24,.122,.104])
WG = np.array([[.36,2.36,1.12],[1.72,2.78,.42],[3.25,2.98,1.42]]); WGR = np.array([.21,.105,.075])
TO = np.array([[-.17,.30],[-.02,.38],[.14,.31],[-.04,-.20]])   # toe dx,dz
@njit
def headsdf(ax, y, z):
    d = ell(ax, y, z, 0, .05, .16, .185, .175, .30)
    w = max(min((z-.25)/.98, 1.), 0.); q = np.sqrt((ax/(.165-.082*w+.018*np.sin(w*9)))**2+((y-(.035-.05*w))/(.135-.062*w))**2)
    sn = max((q-1)*.075, z-1.25, .1-z); d = sm(d, sn, .09)
    d = sm(d, ell(ax, y, z, 0, -.012, 1.19, .082, .068, .085), .05)                         # muzzle
    d = sm(d, cone(ax, y, z, .125, .165, .20, .095, .115, .66, .055, .022), .05)            # brow ridge
    d = sm(d, cone(ax, y, z, .02, .13, .50, .0, .075, 1.12, .03, .018), .06)                # nasal keel
    d = sm(d, ell(ax, y, z, .125, -.07, .20, .085, .13, .20), .07)                          # jaw muscle
    d = sm(d, cone(ax, y, z, .135, -.0, .38, .085, -.025, .95, .035, .022), .05)            # zygomatic / lip ridge
    d = sm(d, cone(ax, y, z, .062, .04, 1.10, .055, .03, 1.20, .034, .03), .035)
    d = sM(d, -ell(ax, y, z, .082, .052, 1.185, .02, .015, .032), .02)                      # nostril
    lid = ell(ax, y, z, .128, .088, .47, .068, .068, .082); d = sm(d, lid, .035)
    d = sM(d, -ell(ax, y, z, .197, .090, .478, .042, .036, .060), .012)                     # eye opening
    # lower jaw, parted by a lip line
    w = max(min((z-.12)/1.02, 1.), 0.); q = np.sqrt((ax/(.135-.075*w))**2+((y+.148-.028*w)/(.062-.024*w))**2); lj = max((q-1)*.05, z-1.15, .05-z)
    lip = max(abs(y+.082-.012*w+.012*np.sin(z*9))-.007, .30-z)
    d = sM(d, -lip, .02); d = sm(d, lj, .028+.09*max(0., 1-z/.42))
    d = sM(d, -max(abs(y+.092-.018*w+.010*np.sin(z*9))-.006, .34-z), .014)
    return d
@njit
def body(x, y, z):
    ax = abs(x); q, s, w, h, ov = spine(ax, y, z, S, SL)
    k = 1+.10*max(0., q/h) if q > 0 else 1-.06*max(0., -q/h)
    d = (np.sqrt((ax*k/w)**2+(q/h)**2+(ov/h)**2)-1)*min(w, h)
    d -= .022*np.exp(-(ax/.05)**2)*(1. if q > 0 else 0.)*min(1., h*3)                        # vertebral keel
    # muscle masses
    d = sm(d, ell(ax, y, z, .30, 2.12, 1.0, .27, .34, .55), .16)                              # scapula / flight muscle
    d = sm(d, ell(ax, y, z, .17, 1.52, 1.15, .25, .28, .72), .18)                             # pectoral keel
    d = sm(d, ell(ax, y, z, .27, 1.72, -1.2, .27, .42, .56), .16)                             # haunch
    d += .010*np.sin(s*17)*np.exp(-((z-.1)/.75)**2)*np.exp(-((q+.05)/.3)**2)                  # ribs
    for A, R, kk in ((LF, LFR, .15), (LH, LHR, .20)):
        e = cone(ax, y, z, A[0,0], A[0,1], A[0,2], A[1,0], A[1,1], A[1,2], R[0], R[1]); mx, mz = (A[1,0]*.6+A[2,0]*.4), (A[1,2]*.6+A[2,2]*.4)
        e = sm(e, cone(ax, y, z, A[1,0], A[1,1], A[1,2], A[2,0], A[2,1], A[2,2], R[1]*.92, R[2]), .07)
        sg = -1. if kk > .18 else 1.
        e = sm(e, ell(ax, y, z, mx, A[1,1]*.72+A[2,1]*.28, mz-sg*.05, .105, .24, .13), .08)    # calf / forearm belly
        e = sm(e, cone(ax, y, z, A[2,0], A[2,1], A[2,2], A[3,0], A[3,1], A[3,2], R[2], R[3]), .05)
        for t in range(4):
            tx, tz = A[3,0]+TO[t,0], A[3,2]+TO[t,1]; mx2, mz2 = A[3,0]+TO[t,0]*.55, A[3,2]+TO[t,1]*.55
            e = sm(e, min(cone(ax, y, z, A[3,0], .12, A[3,2], mx2, .115, mz2, .062, .05), cone(ax, y, z, mx2, .115, mz2, tx, .055, tz, .052, .036)), .035)
        d = sm(d, e, kk)
    e = cone(ax, y, z, WG[0,0], WG[0,1], WG[0,2], WG[1,0], WG[1,1], WG[1,2], WGR[0], WGR[1]); e = sm(e, ell(ax, y, z, .95, 2.60, .84, .42, .15, .19), .1)
    e = sm(e, cone(ax, y, z, WG[1,0], WG[1,1], WG[1,2], WG[2,0], WG[2,1], WG[2,2], WGR[1], WGR[2]), .05); e = sm(e, ell(ax, y, z, 2.2, 2.87, .74, .42, .10, .12), .06)
    e = sm(e, ell(ax, y, z, WG[2,0], WG[2,1], WG[2,2], .11, .09, .11), .05); d = sm(d, e, .16)
    if z > 4.2 and y > 3: hx, hy, hz = tohead(ax, y, z); d = sm(d, headsdf(hx, hy, hz), .10)
    if y > .2: d += .006*fbm(x*3.1, y*3.1, z*3.1, 3, 5)
    return d
@njit
def saddle(x, y, z):    # leather pad + girths hugging the body just ahead of the wings
    ax = abs(x); d = body(ax, y, z); q, s, w, h, ov = spine(ax, y, z, S, SL)
    pad = max(abs(z-1.86-.10*(ax/.4)**2)-.36, .06-q); roll = .035*np.exp(-((z-2.18)/.06)**2)+.06*np.exp(-((z-1.52)/.07)**2)
    e = max(d-.028-roll*max(0., 1-(ax/.34)**2), pad); g = min(abs(z-1.70+.12*(y-1.9))-.05, abs(z-2.10+.05*(y-2.1))-.045); return min(max(e, -(d+.03)), max(max(d-.026, g), -(d+.03)))
FB, FS = field(body), field(saddle)
print('body');  B1 = mesh(FB, (-3.45, -.02, -9.35), (3.45, 3.9, 4.86), .032, 90000)
print('head');  H1 = mesh(FB, (-.36, 3.0, 4.80), (.36, 4.25, 6.05), .0125, 60000, ao=(.012, .03, .07, .15))
sd = mesh(FS, (-.75, 1.1, 1.3), (.75, 2.75, 2.6), .016, 22000)
# skeleton
def at(z): i = np.interp(z, S[:, 0], np.arange(len(S))); return np.array([0, np.interp(i, np.arange(len(S)), S[:, 1]), z])
bones = [('root', -1, (0, 1.86, 0)), ('hips', 0, at(-1.0)), ('chest', 0, at(.7))]
I = lambda n: [b[0] for b in bones].index(n)
nz = [1.75, 2.45, 3.1, 3.7, 4.25]; prev = 2
for i, z in enumerate(nz): bones.append((f'neck{i+1}', prev, at(z))); prev = len(bones)-1
bones.append(('head', prev, tuple(HO))); bones.append(('jaw', I('head'), (0, 3.80-.05*ch+.16*sh, 4.70+.05*sh+.16*ch)))
tz = [-1.9, -2.8, -3.7, -4.6, -5.5, -6.4, -7.3, -8.2]; prev = 1
for i, z in enumerate(tz): bones.append((f'tail{i+1}', prev, at(z))); prev = len(bones)-1
def finger(tip, sag): W = WG[2]; t = np.linspace(0, 1, 22)[:, None]; T = np.array(tip); out = W+(T-W)*t; out[:, 1] += sag*np.sin(np.pi*t[:, 0]); return out
FT = [((7.0, 2.72, .55), .22, .30), ((6.45, 2.58, -1.75), .20, .0), ((4.75, 2.50, -2.95), .18, .0), ((2.95, 2.42, -3.05), .14, .0)]
FG = []
for tip, sag, fw in FT: p = finger(tip, sag); p[:, 2] += fw*np.sin(np.pi*np.linspace(0, 1, 22))*1.2; FG.append(p)
for sd_, sx in (('L', 1), ('R', -1)):
    m = lambda p: (p[0]*sx, p[1], p[2])
    bones.append((f'wingArm{sd_}', 2, m(WG[0]))); bones.append((f'wingFore{sd_}', len(bones)-1, m(WG[1]))); bones.append((f'wingHand{sd_}', len(bones)-1, m(WG[2]))); hd = len(bones)-1
    for k, p in enumerate(FG):
        pr = hd
        for j, t in enumerate((0, 7, 14)): bones.append((f'f{k+1}{"abc"[j]}{sd_}', pr, m(p[t]))); pr = len(bones)-1
    for nm, A, par in (('fore', LF, 2), ('hind', LH, 1)):
        pr = par
        for j, sfx in enumerate(('Upper', 'Lower', 'Meta')): bones.append((f'{nm}{sfx}{sd_}', pr, m(A[j]))); pr = len(bones)-1
        bones.append((f'{nm}Foot{sd_}', pr, m(A[3])))
nb = len(bones); BN = [b[0] for b in bones]
# weights -------------------------------------------------
@njit(parallel=True)
def spn(P):
    o = np.empty((len(P), 5))
    for i in prange(len(P)): r = spine(P[i, 0], P[i, 1], P[i, 2], S, SL); o[i] = r
    return o
SJ = [('tail%d' % (8-i), tz[7-i]) for i in range(8)]+[('hips', -1.0), ('chest', .7)]+[('neck%d' % (i+1), z) for i, z in enumerate(nz)]+[('head', 4.7)]
jz = np.array([z for _, z in SJ]); ji = np.array([I(n) for n, _ in SJ]); s2z = lambda s: np.interp(s, SL, S[:, 0])
mid = np.concatenate([(jz[:8]+np.r_[jz[1:8]-0, -1.0])/2*0+jz[:8]-.45, [-1.0, .7], jz[10:]+.0])   # tail bones own the span behind their joint
own = np.r_[jz[:8]-.45, -1.2, .9, (np.array(nz)+np.r_[nz[1:], 4.7])/2, 4.95]
def spineW(z):
    W = np.zeros((len(z), nb)); k = np.clip(np.searchsorted(own, z)-1, 0, len(own)-2); t = np.clip((z-own[k])/(own[k+1]-own[k]), 0, 1); t = t*t*(3-2*t); r = np.arange(len(z)); W[r, ji[k]] += 1-t; W[r, ji[k+1]] += t; return W
def segd(P, a, b): a, b = np.array(a), np.array(b); e = b-a; t = np.clip((P-a)@e/(e@e), 0, 1); return np.linalg.norm(P-a-t[:, None]*e, axis=1), t
def chainW(P, A, names, soft):
    D = np.stack([segd(P, A[i], A[i+1])[0] for i in range(len(A)-1)], 1); w = np.exp(-(D-D.min(1, keepdims=True))/soft); w /= w.sum(1, keepdims=True); W = np.zeros((len(P), nb))
    for i in range(len(A)-1): W[:, I(names[i])] = w[:, i]
    return W, D.min(1)
def skin(P):
    r = spn(P); z = s2z(r[:, 1]); W = spineW(z); ax = np.abs(P[:, 0]); rp = np.stack([P[:, 0], r[:, 0], r[:, 1]], 1); fade = np.ones(len(P)); limb = np.zeros(len(P))
    Q = P.copy(); Q[:, 0] = ax
    for A, nm, R, y0 in ((LF, 'fore', LFR, 1.62), (LH, 'hind', LHR, 1.55), (WG, 'wing', WGR, None)):
        if nm == 'wing': t = ss(.42, .95, ax)*(P[:, 1] > 1.9)*(np.abs(P[:, 2]-.9) < 1.6); names = ('wingArm', 'wingFore'); soft = .07
        else:
            dd, _ = segd(Q, A[0], A[1]); t = ss(y0+.12, y0-.42, P[:, 1])*ss(.16, .42, ax)*(np.abs(P[:, 2]-A[1, 2]) < 1.0); names = tuple(nm+s for s in ('Upper', 'Lower', 'Meta')); soft = .05
        WL, _ = chainW(Q, A, [n+'L' for n in names], soft); WR, _ = chainW(Q, A, [n+'R' for n in names], soft); WX = np.where((P[:, 0] > 0)[:, None], WL, WR)
        if nm != 'wing':
            ft = ss(A[3, 1]+.10, A[3, 1]+.02, P[:, 1])[:, None]; F = np.zeros_like(WX); F[P[:, 0] > 0, I(nm+'FootL')] = 1; F[P[:, 0] <= 0, I(nm+'FootR')] = 1; WX = WX*(1-ft)+F*ft
        else:
            ft = ss(3.12, 3.30, ax)[:, None]; F = np.zeros_like(WX); F[P[:, 0] > 0, I('wingHandL')] = 1; F[P[:, 0] <= 0, I('wingHandR')] = 1; WX = WX*(1-ft)+F*ft
        W = W*(1-t[:, None])+WX*t[:, None]; use = t > .5
        if nm == 'wing': rp[use] = np.stack([P[use, 2], P[use, 1], -ax[use]], 1)
        else: rp[use] = np.stack([P[use, 0], P[use, 2], P[use, 1]], 1)
        fade *= 1-np.exp(-((t-.5)/.22)**2); limb = np.maximum(limb, t)
    return W, rp, fade, limb
def fin(m, mat, W=None, rp=None, fade=None, limb=None):
    if W is None: W, rp, fade, limb = skin(m['v'])
    q = spn(m['v']); fr = np.clip((q[:, 0]/np.maximum(q[:, 3], .02))*.5+.5, 0, 1) if mat < .5 else np.ones(len(m['v']))
    return dict(v=m['v'], n=m['n'], f=m['f'], W=W, x=dict(_RP=np.column_stack([rp, limb]), _MAT=np.column_stack([np.full(len(rp), mat, float), m['ao'], fade, fr])))
def rigid(m, bone, mat, t=None): W = np.zeros((len(m['v']), nb)); W[:, I(bone)] = 1; return fin(m, mat, W, m['v'].copy(), np.ones(len(m['v'])), m.get('t', np.zeros(len(m['v']))) if t is None else t)
# head group: jaw weights
def tohv(P): y = P[:, 1]-3.80; z = P[:, 2]-4.70; return np.stack([P[:, 0], y*ch-z*sh, y*sh+z*ch], 1)
def fromh(p): p = np.atleast_2d(np.asarray(p, float)); return np.stack([p[:, 0], 3.80+p[:, 1]*ch+p[:, 2]*sh, 4.70-p[:, 1]*sh+p[:, 2]*ch], 1)
def hm(m): h = tohv(m['v']); W, rp, fa, li = skin(m['v']); j = ss(.24, .40, h[:, 2])*ss(-.078, -.092, h[:, 1]+.010*np.sin(h[:, 2]*9))[...]; J_ = np.zeros_like(W); J_[:, I('jaw')] = 1; W = W*(1-j[:, None])+J_*j[:, None]; rp2 = np.stack([h[:, 0], h[:, 1], h[:, 2]+SL[-1]], 1); hz = ss(.0, .15, h[:, 2])[:, None]; return fin(m, 0, W, rp*(1-hz)+rp2*hz, fa, np.maximum(li, ss(-.1, .3, h[:, 2])))
parts = [fin(B1, 0), hm(H1)]; mm = fin(sd, 3); mm['x']['_RP'][:, :3] = sd['v']; parts.append(mm)
# claws, horns, teeth, spines
R = np.random.default_rng(4); rid = lambda n, a: (lambda t, an: 1+a*np.sin(t*n)*(1-t)+.03*np.sin(an*5+t*4))
def curve(pts, n): return spline(pts, n)
for sd_, sx in (('L', 1), ('R', -1)):
    M = lambda P: np.asarray(P, float)*[sx, 1, 1]
    for A, nm in ((LF, 'fore'), (LH, 'hind')):
        for t in range(4):
            tx, tz_ = A[3, 0]+TO[t, 0], A[3, 2]+TO[t, 1]; d = np.array([TO[t, 0], 0, TO[t, 1]]); d /= np.linalg.norm(d)
            p = curve([(tx-d[0]*.05, .062, tz_-d[2]*.05), (tx+d[0]*.05, .075, tz_+d[2]*.05), (tx+d[0]*.12, .045, tz_+d[2]*.12), (tx+d[0]*.155, .005, tz_+d[2]*.155)], 9); parts.append(rigid(loft(M(p), np.linspace(1, .08, 9)**.8*.032, 8), nm+'Foot'+sd_, 1))
    # coral horns: one long swept beam with short forward-curling tines
    main = curve([(.10, .17, .12), (.17, .30, -.05), (.25, .40, -.36), (.31, .41, -.74), (.33, .53, -1.12)], 44); parts.append(rigid(loft(fromh(M(main)), .058*(1-np.linspace(0, 1, 44)**1.4*.93), 14, rid(110, .055)), 'head', 1))
    for i0, L, up in ((9, .24, .9), (17, .30, 1.), (25, .25, 1.1), (33, .17, 1.2)):
        b = main[i0]; o = np.array([.35+.2*R.random(), up, .25]); o /= np.linalg.norm(o); p = curve([b, b+o*L*.4, b+o*L*.75+[.02, .0, -.07], b+o*L+[.03, .02, -.17*L/.25]], 16); parts.append(rigid(loft(fromh(M(p)), (.036-.0007*i0)*(1-np.linspace(0, 1, 16)*.9), 9, rid(60, .05)), 'head', 1))
    for k, (y, z, L) in enumerate(((.03, .02, .34), (-.05, .06, .28), (-.12, .14, .20))): p = curve([(.15, y, z+.1), (.21, y+.03, z-.05), (.27, y+.03, z-.05-L*.6), (.29, y+.08, z-.05-L)], 14); parts.append(rigid(loft(fromh(M(p)), .026*(1-np.linspace(0, 1, 14)*.93), 8, rid(50, .05)), 'head', 1))
    for k in range(9):
        z = .52+k*.075; w = np.clip((z-.25)/.98, 0, 1); x = .150-.082*w-.006; L = .035+.03*(k in (6, 7))+.008*R.random(); parts.append(rigid(loft(fromh(M([(x, -.055, z), (x+.004, -.055-L*.5, z), (x, -.055-L, z-.008)])), [.011, .008, .001], 6), 'head', 2))
    p = np.array(WG[2])+[[0, 0, 0], [.04, .05, .12], [.05, .02, .24], [.03, -.06, .30]]; parts.append(rigid(loft(M(curve(p, 9)), np.linspace(.04, .004, 9), 8), 'wingHand'+sd_, 1))
def ribs(P, r, wf, mat=0, seg=8, knots=()):
    n = len(P); t = np.linspace(0, 1, n); rr = r*(1-t*.82)*(1+sum(.55*np.exp(-((t-k)/.025)**2) for k in knots) if knots else 1); m = loft(P, rr, seg); W = wf(np.repeat(t, seg)); return fin(m, mat, W, np.stack([m['v'][:, 2], m['v'][:, 1], -np.abs(m['v'][:, 0])], 1), np.ones(len(m['v'])), np.ones(len(m['v'])))
def fingW(k, t, sd_):
    W = np.zeros((len(t), nb)); a, b, c = (I(f'f{k+1}{j}{sd_}') for j in 'abc'); u1 = ss(.24, .42, t); u2 = ss(.57, .75, t); W[:, a] = 1-u1; W[:, b] = u1*(1-u2); W[:, c] = u2; return W
mem = []
def gridm(P, W, uv, kind, thick):   # P [a,b,3]
    a, b = P.shape[:2]; v = P.reshape(-1, 3); i = np.arange(a*b).reshape(a, b); f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
    fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, k], fn) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9
    mem.append(dict(v=v, n=n, f=f, W=W.reshape(-1, nb), x=dict(_UV=uv.reshape(-1, 4))))
for sd_, sx in (('L', 1), ('R', -1)):
    M = np.array([sx, 1, 1])
    for k, p in enumerate(FG): parts.append(ribs(np.array(spline(p, 40))*M, .044-.005*k, lambda t, k=k: fingW(k, t, sd_), 0, 8, (.33, .66)))
    nu, nv = 15, 30; u = np.linspace(0, 1, nu); vv = np.linspace(0, 1, nv)
    HA = np.array([.30, 2.02, -2.35])
    def edge(v): return WG[2]+(HA-WG[2])*v[:, None]
    for k in range(4):
        a = FG[k]; P = np.zeros((nu, nv, 3)); W = np.zeros((nu, nv, nb)); uv = np.zeros((nu, nv, 4))
        for i, q in enumerate(u):
            v = vv*(1-.17*np.sin(np.pi*q)**.8); ip = lambda A: np.stack([np.interp(v*21, np.arange(22), A[:, c]) for c in range(3)], 1)
            B = ip(FG[k+1]) if k < 3 else edge(v); P[i] = ip(a)*(1-q)+B*q; P[i, :, 1] += .20*np.sin(np.pi*q)*np.sin(np.pi*np.clip(v, 0, 1)*.8)
            Wb = fingW(k+1, v, sd_) if k < 3 else (lambda W0: W0)(np.zeros((nv, nb)))
            if k == 3: Wb[:, I('wingFore'+sd_)] = 1-v; Wb[:, I('hips')] = v
            W[i] = fingW(k, v, sd_)*(1-q)+Wb*q; uv[i] = np.stack([np.full(nv, k+q), v, np.sin(np.pi*q)*np.ones(nv), v/(1-.17*np.sin(np.pi*q)**.8)], 1)
        gridm(P*M, W, uv, 0, 0)
    P = np.zeros((26, 16, 3)); W = np.zeros((26, 16, nb)); uv = np.zeros((26, 16, 4))
    for i, q in enumerate(np.linspace(0, 1, 26)):      # arm -> flank
        s = q*2; arm = WG[2]*(1-s)+WG[1]*s if s < 1 else WG[1]*(2-s)+WG[0]*(s-1); fl = HA*(1-ss(.25, 1, q))+np.array([.36, 2.22, .75])*ss(.25, 1, q); v = np.linspace(0, 1, 16)[:, None]; P[i] = arm*(1-v)+fl*v; P[i, :, 1] += .10*np.sin(np.pi*v[:, 0])*np.sin(np.pi*q)**.6
        fw = ss(1.15, .85, s); W[i, :, I('wingFore'+sd_)] = (1-v[:, 0])*fw; W[i, :, I('wingArm'+sd_)] = (1-v[:, 0])*(1-fw); hw = 1-ss(.25, 1, q); W[i, :, I('hips')] = v[:, 0]*hw; W[i, :, I('chest')] = v[:, 0]*(1-hw); uv[i] = np.stack([np.full(16, 4+q*2), v[:, 0], np.full(16, .6), np.full(16, .5)], 1)
    gridm(P*M, W, uv, 0, 0)
    P = np.zeros((20, 7, 3)); W = np.zeros((20, 7, nb)); uv = np.zeros((20, 7, 4))
    for i, q in enumerate(np.linspace(0, 1, 20)):      # propatagium
        s = q*2; arm = WG[0]*(1-s)+WG[1]*s if s < 1 else WG[1]*(2-s)+WG[2]*(s-1); lead = np.array([.36, 2.36, 1.62])*(1-q)+(WG[2]+[0, 0, .04])*q; lead[2] -= .22*np.sin(np.pi*q); v = np.linspace(0, 1, 7)[:, None]; P[i] = arm*(1-v)+lead*v
        fw = ss(.85, 1.15, s); W[i, :, I('wingFore'+sd_)] = fw; W[i, :, I('wingArm'+sd_)] = (1-fw)*ss(0, .25, q); W[i, :, I('chest')] = (1-fw)*(1-ss(0, .25, q)); uv[i] = np.stack([np.full(7, 7+q), v[:, 0], np.full(7, .4), np.full(7, .5)], 1)
    gridm(P*M, W, uv, 0, 0)
# sail fins: dorsal ridge + tail sail (dorsal and ventral lobes)
def sail(z0, z1, H, sweep, sign, n, m, rays, x0):
    z = np.linspace(z0, z1, n); b = np.array([at(q) for q in z]); hh = np.array([np.interp(q, S[:, 0], S[:, 3]) for q in z]); b[:, 1] += sign*hh*.85; t = np.linspace(0, 1, n); v = np.linspace(0, 1, m); Ht = H(t); ph = t*rays; sc = 1-.20*np.abs(np.sin(np.pi*ph))**.7
    P = np.zeros((n, m, 3)); W = np.zeros((n, m, nb)); uv = np.zeros((n, m, 4)); W0 = spineW(z)
    for j, q in enumerate(v): P[:, j] = b; P[:, j, 1] += sign*Ht*sc*q; P[:, j, 2] -= sweep*Ht*sc*q**1.3; W[:, j] = W0; uv[:, j] = np.stack([x0+ph, np.full(n, q), np.abs(np.sin(np.pi*ph)), np.full(n, q)], 1)
    gridm(P, W, uv, 0, 0)
    for r in range(rays+1):
        k = int(round(r/rays*(n-1))); L = Ht[k]*1.04; q = np.linspace(0, 1, 9)
        if L < .05: continue
        p = np.stack([0*q, b[k, 1]+sign*L*q, b[k, 2]-sweep*L*q**1.3], 1); parts.append(ribs(p, .010+.012*min(L, 1), lambda t, k=k: np.repeat(W0[k:k+1], len(t), 0), 0, 6))
sail(3.9, -6.0, lambda t: (.10+.17*np.sin(np.pi*np.clip(t*1.0, 0, 1))**.7)*ss(0, .05, t)*(1-.95*np.exp(-((t-.205)/.045)**2)), 1.1, 1, 241, 5, 40, 20)
sail(-5.7, -9.15, lambda t: .10+1.15*np.sin(np.pi*np.clip(t*.80+.10, 0, 1))**1.5, .95, 1, 91, 12, 9, 70)
sail(-6.3, -9.15, lambda t: .05+.72*np.sin(np.pi*np.clip(t*.80+.10, 0, 1))**1.5, 1.05, -1, 73, 9, 7, 90)
def dc(ms): o = dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']}); off = 0; F = []; [F.append(0) for _ in ()]; 
def join(ms):
    off = 0; F = []
    for m in ms: F.append(m['f']+off); off += len(m['v'])
    return dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), f=np.concatenate(F), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']})
eyes = []
for sx in (1, -1):
    t, p = np.meshgrid(np.linspace(0, np.pi, 20), np.linspace(0, 2*np.pi, 28)); d = np.stack([np.cos(t), np.sin(t)*np.cos(p), np.sin(t)*np.sin(p)], -1).reshape(-1, 3); i = np.arange(20*28).reshape(28, 20)
    f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]); dd = d*[sx, 1, 1]
    if sx > 0: f = f[:, ::-1]
    c0 = np.array([.128*sx, .088, .472]); v = fromh(c0+dd*.057); n = v-fromh(c0); n /= np.linalg.norm(n, axis=1, keepdims=True); W = np.zeros((len(v), nb)); W[:, I('head')] = 1; eyes.append(dict(v=v, n=n, f=f, W=W, x=dict(_UV=np.column_stack([d[:, 2], d[:, 1], d[:, 0]]))))
write_glb('public/baked/sagara.glb', [('SagaraBody', join(parts)), ('SagaraMembrane', join(mem)), ('SagaraEyes', join(eyes))], bones)
