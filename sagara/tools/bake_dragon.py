# SAGARA: sculpted sea dragon, animated-film proportions (big head, short muzzle, large eyes, heavy paws). +Z forward, +Y up, origin on the ground. Rest pose: standing, wings spread.
from sculpt import *
SP = np.array([[-7.4,.55,.03,.04],[-6.4,.60,.09,.10],[-5.2,.80,.16,.17],[-4.0,1.10,.24,.27],[-2.9,1.40,.36,.40],[-1.9,1.60,.52,.57],[-1.0,1.74,.63,.67],[0,1.82,.66,.72],
 [1.0,1.90,.70,.79],[1.75,2.04,.55,.60],[2.3,2.30,.42,.46],[2.8,2.70,.36,.40],[3.2,3.10,.34,.37],[3.6,3.44,.33,.35],[3.95,3.62,.28,.29]])
S = spline(SP, 110); SL = np.concatenate([[0], np.cumsum(np.hypot(np.diff(S[:, 0]), np.diff(S[:, 1])))])
@njit(cache=False)
def spine(x, y, z, S, SL):
    bd = 1e9; r = (0., 0., 0., 0., 0.)
    for i in range(len(S)-1):
        ez, ey = S[i+1, 0]-S[i, 0], S[i+1, 1]-S[i, 1]; L2 = ez*ez+ey*ey; t = ((z-S[i, 0])*ez+(y-S[i, 1])*ey)/L2; t = min(max(t, 0.), 1.); qz, qy = z-S[i, 0]-ez*t, y-S[i, 1]-ey*t; d = qz*qz+qy*qy
        if d < bd:
            bd = d; L = np.sqrt(L2); r = ((qy*ez-qz*ey)/L, SL[i]+(SL[i+1]-SL[i])*t, S[i, 2]+(S[i+1, 2]-S[i, 2])*t, S[i, 3]+(S[i+1, 3]-S[i, 3])*t, np.abs(qz*ez+qy*ey)/L)
    return r   # dorsal offset, arclength, halfw, halfh, overshoot
HO = np.array([0, 3.62, 3.95]); HP = -.13; HS = 1.62            # head frame: origin, pitch, scale
ch, sh = np.cos(HP), np.sin(HP)
@njit
def tohead(x, y, z):
    y -= 3.62; z -= 3.95; return x, y*ch-z*sh, y*sh+z*ch
LF = np.array([[.40,1.72,1.25],[.66,1.16,.72],[.64,.50,1.06],[.66,.13,1.12]]); LFR = np.array([.35,.235,.170,.150])
LH = np.array([[.38,1.66,-1.25],[.70,1.10,-.62],[.66,.52,-1.42],[.68,.13,-1.22]]); LHR = np.array([.47,.33,.180,.155])
WG = np.array([[.36,2.36,1.12],[1.72,2.78,.42],[3.25,2.98,1.42]]); WGR = np.array([.25,.135,.10])
TO = np.array([[-.17,.30],[-.02,.38],[.14,.31],[-.04,-.20]])   # toe dx,dz
EC = np.array([.198, .105, .375]); GZ = np.array([.66, .10, .75]); GZ /= np.linalg.norm(GZ); GU = np.cross([0, 1., 0], GZ); GU /= np.linalg.norm(GU); GV = np.cross(GZ, GU); ER = .118
@njit
def lipy(ax, z): return -.092+.055*max(0., .52-z)+.018*np.sin(max(0., z-.40)*7.5)      # gentle smile: dips mid-muzzle, lifts at the cheek
@njit
def headn(ax, y, z):
    d = ell(ax, y, z, 0, .075, .10, .285, .245, .33)
    d = sm(d, ell(ax, y, z, .15, -.045, .20, .150, .150, .22), .10)                      # cheeks
    d = sm(d, ell(ax, y, z, 0, -.015, .52, .205, .130, .33), .12); d = sm(d, ell(ax, y, z, 0, .012, .755, .150, .098, .125), .09)      # broad short muzzle, tipped-up nose
    d = sm(d, ell(ax, y, z, .062, .068, .775, .046, .032, .058), .05); d = sM(d, -ell(ax, y, z, .080, .066, .838, .017, .010, .030), .012)      # nostrils
    ex, ey, ez = ax-EC[0], y-EC[1], z-EC[2]; u = ex*GU[0]+ey*GU[1]+ez*GU[2]; v = ex*GV[0]+ey*GV[1]+ez*GV[2]; w = ex*GZ[0]+ey*GZ[1]+ez*GZ[2]
    d = sm(d, np.sqrt(ex*ex+ey*ey+ez*ez)-ER*1.14, .045)
    d = sm(d, cone(ax, y, z, .265, .262, .20, .110, .200, .52, .052, .026), .045)         # brow
    d = sM(d, -ell(u, v+.10*u, w, 0, -.002, .115, .112, .096, .095), .010)                # eye opening
    lj = ell(ax, y, z, 0, -.135, .38, .175, .085, .385); lj = max(lj, z-.735)
    lp = lipy(ax, z); d = sM(d, -max(abs(y-lp)-.008, .235-z), .012); d = sm(d, max(lj, y-lp+.008) if z > .235 else lj, .012+.10*max(0., 1-z/.30)); return d
@njit
def headsdf(ax, y, z): return headn(ax/1.62, y/1.62, z/1.62)*1.62
@njit
def body(x, y, z):
    ax = abs(x); q, s, w, h, ov = spine(ax, y, z, S, SL)
    k = 1+.10*max(0., q/h) if q > 0 else 1-.06*max(0., -q/h)
    d = (np.sqrt((ax*k/w)**2+(q/h)**2+(ov/h)**2)-1)*min(w, h)
    d -= .010*np.exp(-(ax/.07)**2)*(1. if q > 0 else 0.)*min(1., h*3)                        # vertebral keel
    # muscle masses
    d = sm(d, ell(ax, y, z, .30, 2.12, 1.0, .27, .34, .55), .16)                              # scapula / flight muscle
    d = sm(d, ell(ax, y, z, .17, 1.52, 1.15, .25, .28, .72), .18)                             # pectoral keel
    d = sm(d, ell(ax, y, z, .27, 1.72, -1.2, .27, .42, .56), .16)                             # haunch
    for A, R, kk in ((LF, LFR, .15), (LH, LHR, .20)):
        e = cone(ax, y, z, A[0,0], A[0,1], A[0,2], A[1,0], A[1,1], A[1,2], R[0], R[1]); mx, mz = (A[1,0]*.6+A[2,0]*.4), (A[1,2]*.6+A[2,2]*.4)
        e = sm(e, cone(ax, y, z, A[1,0], A[1,1], A[1,2], A[2,0], A[2,1], A[2,2], R[1]*.92, R[2]), .07)
        sg = -1. if kk > .18 else 1.
        e = sm(e, ell(ax, y, z, mx, A[1,1]*.72+A[2,1]*.28, mz-sg*.04, .165, .27, .185), .12)    # calf / forearm belly
        e = sm(e, cone(ax, y, z, A[2,0], A[2,1], A[2,2], A[3,0], A[3,1], A[3,2], R[2], R[3]), .05)
        e = sm(e, ell(ax, y, z, A[3,0], .135, A[3,2]+.09, .205, .135, .25), .09)
        for t in range(3):
            tx, tz = A[3,0]+TO[t,0], A[3,2]+TO[t,1]; mx2, mz2 = A[3,0]+TO[t,0]*.55, A[3,2]+TO[t,1]*.55
            e = sm(e, min(cone(ax, y, z, A[3,0], .12, A[3,2], mx2, .115, mz2, .09, .088), cone(ax, y, z, mx2, .115, mz2, tx, .078, tz, .088, .080)), .045)
        d = sm(d, e, kk)
    e = cone(ax, y, z, WG[0,0], WG[0,1], WG[0,2], WG[1,0], WG[1,1], WG[1,2], WGR[0], WGR[1]); e = sm(e, ell(ax, y, z, .95, 2.60, .84, .42, .15, .19), .1)
    e = sm(e, cone(ax, y, z, WG[1,0], WG[1,1], WG[1,2], WG[2,0], WG[2,1], WG[2,2], WGR[1], WGR[2]), .05); e = sm(e, ell(ax, y, z, 2.2, 2.87, .74, .42, .10, .12), .06)
    e = sm(e, ell(ax, y, z, WG[2,0], WG[2,1], WG[2,2], .11, .09, .11), .05); d = sm(d, e, .16)
    if z > 3.0 and y > 2.5: hx, hy, hz = tohead(ax, y, z); d = sm(d, headsdf(hx, hy, hz), .16)
    return d
@njit
def saddle(x, y, z):    # leather pad + girths hugging the body just ahead of the wings
    ax = abs(x); d = body(ax, y, z); q, s, w, h, ov = spine(ax, y, z, S, SL)
    pad = max(abs(z-1.86-.10*(ax/.4)**2)-.36, .06-q); roll = .035*np.exp(-((z-2.18)/.06)**2)+.06*np.exp(-((z-1.52)/.07)**2)
    e = max(d-.028-roll*max(0., 1-(ax/.34)**2), pad); g = min(abs(z-1.70+.12*(y-1.9))-.05, abs(z-2.10+.05*(y-2.1))-.045); return min(max(e, -(d+.03)), max(max(d-.026, g), -(d+.03)))
FB, FS = field(body), field(saddle)
print('body');  B1 = mesh(FB, (-3.45, -.02, -7.5), (3.45, 3.95, 3.88), .032, 44000)
print('head');  H1 = mesh(FB, (-.62, 2.85, 3.80), (.62, 4.55, 5.55), .0155, 30000, ao=(.012, .03, .07, .15))
sd = mesh(FS, (-.90, 1.0, 1.3), (.90, 2.95, 2.6), .016, 9000)
# skeleton
def at(z): i = np.interp(z, S[:, 0], np.arange(len(S))); return np.array([0, np.interp(i, np.arange(len(S)), S[:, 1]), z])
bones = [('root', -1, (0, 1.86, 0)), ('hips', 0, at(-1.0)), ('chest', 0, at(.7))]
I = lambda n: [b[0] for b in bones].index(n)
nz = [1.75, 2.2, 2.65, 3.1, 3.5]; prev = 2
for i, z in enumerate(nz): bones.append((f'neck{i+1}', prev, at(z))); prev = len(bones)-1
bones.append(('head', prev, tuple(HO))); bones.append(('jaw', I('head'), (0, 3.62+HS*(-.08*ch+.16*sh), 3.95+HS*(.08*sh+.16*ch))))
tz = [-1.7, -2.4, -3.1, -3.8, -4.5, -5.2, -5.9, -6.6]; prev = 1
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
SJ = [('tail%d' % (8-i), tz[7-i]) for i in range(8)]+[('hips', -1.0), ('chest', .7)]+[('neck%d' % (i+1), z) for i, z in enumerate(nz)]+[('head', 3.95)]
jz = np.array([z for _, z in SJ]); ji = np.array([I(n) for n, _ in SJ]); s2z = lambda s: np.interp(s, SL, S[:, 0])
mid = np.concatenate([(jz[:8]+np.r_[jz[1:8]-0, -1.0])/2*0+jz[:8]-.45, [-1.0, .7], jz[10:]+.0])   # tail bones own the span behind their joint
own = np.r_[jz[:8]-.35, -1.1, .9, (np.array(nz)+np.r_[nz[1:], 3.95])/2, 4.02]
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
def paint(P, q, limb, s):       # smooth film palette: deep teal back, bright flank, cream belly, coral extremities
    n3 = fbm_v(P[:, 0]*1.1, P[:, 1]*1.1, P[:, 2]*1.1, 2, 5); u = q[:, 0]/np.maximum(q[:, 3], .02); z = P[:, 2]; M = lambda a, b, t: a*(1-t[:, None])+b*t[:, None]; C = lambda *c: np.tile(np.array(c, float), (len(P), 1))
    c = M(C(.013, .135, .150), C(.0035, .030, .048), ss(.15, .95, u+n3*.35)); spots = ss(.16, .26, fbm_v(P[:, 0]*2.3, P[:, 1]*2.3, P[:, 2]*2.3, 1, 9))*ss(.1, .5, u)*ss(1.05, .7, u); c = M(c, C(.035, .25, .235), spots*.55*(1-limb))
    c = M(c, C(.44, .105, .034), np.clip(ss(-2.6, -6.2, z+n3)*.95, 0, 1)*(1-limb)); c = M(c, C(.56, .36, .19), ss(-.30, -.62, u+n3*.10)*(1-limb)); c = M(c, C(.36, .085, .030), limb*ss(1.05, .20, P[:, 1]+n3*.3)*(np.abs(P[:, 0]) < 1.3)); return c
HORN = np.array([.62, .27, .17]); 
def fin(m, mat, W=None, rp=None, fade=None, limb=None):
    if W is None: W, rp, fade, limb = skin(m['v'])
    q = spn(m['v']); fr = np.clip((q[:, 0]/np.maximum(q[:, 3], .02))*.5+.5, 0, 1) if mat < .5 else np.ones(len(m['v']))
    return dict(v=m['v'], n=m['n'], f=m['f'], W=W, x=dict(_COL=paint(m['v'], q, limb, q[:, 1]) if mat < .5 else np.ones((len(rp), 3)), _RP=np.column_stack([rp, limb]), _MAT=np.column_stack([np.full(len(rp), mat, float), m['ao'], fade, fr])))
def rigid(m, bone, mat, t=None): W = np.zeros((len(m['v']), nb)); W[:, I(bone)] = 1; return fin(m, mat, W, m['v'].copy(), np.ones(len(m['v'])), m.get('t', np.zeros(len(m['v']))) if t is None else t)
# head group: jaw weights
def tohv(P): y = P[:, 1]-3.62; z = P[:, 2]-3.95; return np.stack([P[:, 0], y*ch-z*sh, y*sh+z*ch], 1)
def fromh(p): p = np.atleast_2d(np.asarray(p, float)); return np.stack([p[:, 0], 3.62+p[:, 1]*ch+p[:, 2]*sh, 3.95-p[:, 1]*sh+p[:, 2]*ch], 1)
LIP = np.vectorize(lambda z: lipy(0., z))
def hm(m):
    h = tohv(m['v']); k = h/HS; W, rp, fa, li = skin(m['v']); j = ss(.17, .30, k[:, 2])*ss(.004, -.004, k[:, 1]-LIP(k[:, 2])); J_ = np.zeros_like(W); J_[:, I('jaw')] = 1; W = W*(1-j[:, None])+J_*j[:, None]
    f0 = ss(-.25, .05, k[:, 2])[:, None]; H_ = np.zeros_like(W); H_[:, I('head')] = 1; W = np.where(j[:, None] > 0, W, W*(1-f0)+H_*f0)
    rp2 = np.stack([h[:, 0], h[:, 1], h[:, 2]+SL[-1]], 1); hz = ss(.0, .15, h[:, 2])[:, None]; o = fin(m, 0, W, rp*(1-hz)+rp2*hz, fa, li); c = o['x']['_COL']
    cream = ss(-.01, -.09, k[:, 1]-.10*ss(.30, .85, k[:, 2])+.0*k[:, 0])[:, None]; t = np.array([.010, .110, .130])*(1-ss(.0, .30, k[:, 1])[:, None]*.55); c2 = t*(1-cream)+np.array([.56, .36, .19])*cream
    nose = ss(.66, .86, k[:, 2])[:, None]*ss(.0, .06, k[:, 1])[:, None]; c2 = c2*(1-nose*.6)+np.array([.006, .045, .06])*nose*.6
    mask = np.exp(-((k[:, 0].__abs__()-.255)**2+(k[:, 1]-.10)**2+(k[:, 2]-.35)**2)/.0155)[:, None]; c2 = c2*(1-mask*.75)+np.array([.003, .022, .034])*mask*.75        # darker mask makes the eyes read
    lip = (np.abs(k[:, 1]-LIP(k[:, 2])) < .0125)&(k[:, 2] > .24)&(np.abs(m['n'][:, 1]) > .8); c2[lip] = [.10, .012, .014]
    g = ss(-.15, .10, k[:, 2])[:, None]; nst = ((np.abs(k[:, 0])-.080)**2+(k[:, 1]-.066)**2+(k[:, 2]-.838)**2 < .022**2); c2[nst] = [.002, .010, .014]; o['x']['_COL'] = c*(1-g)+c2*g; o['x']['_MAT'][:, 3] = o['x']['_MAT'][:, 3]*(1-g[:, 0])+.45*g[:, 0]; return o
parts = [fin(B1, 0), hm(H1)]; mm = fin(sd, 3); mm['x']['_RP'][:, :3] = sd['v']; parts.append(mm)
# claws, horns, teeth, spines
R = np.random.default_rng(4); rid = lambda n, a: (lambda t, an: 1+a*np.sin(t*n)*(1-t)+.03*np.sin(an*5+t*4))
def curve(pts, n): return spline(pts, n)
for sd_, sx in (('L', 1), ('R', -1)):
    M = lambda P: np.asarray(P, float)*[sx, 1, 1]
    for A, nm in ((LF, 'fore'), (LH, 'hind')):
        for t in range(3):
            tx, tz_ = A[3, 0]+TO[t, 0], A[3, 2]+TO[t, 1]; d = np.array([TO[t, 0], 0, TO[t, 1]]); d /= np.linalg.norm(d)
            p = curve([(tx+d[0]*.02, .085, tz_+d[2]*.02), (tx+d[0]*.08, .095, tz_+d[2]*.08), (tx+d[0]*.15, .060, tz_+d[2]*.15), (tx+d[0]*.19, .010, tz_+d[2]*.19)], 9); parts.append(rigid(loft(M(p), np.linspace(1, .10, 9)**.7*.046, 8), nm+'Foot'+sd_, 1))
    # coral antlers: thick, blunt, two tines
    main = curve([(.150, .235, .07), (.215, .37, -.05), (.300, .45, -.23), (.335, .57, -.42), (.330, .70, -.52)], 30); hr = lambda n: (1-np.linspace(0, 1, n)**2.2*.72)*np.sqrt(np.clip(1-np.linspace(0, 1, n)**9, .0004, 1)); parts.append(rigid(loft(fromh(M(main*HS)), .066*HS*hr(30), 14), 'head', 1))
    for i0, L, o in ((10, .19, (.42, .86, .28)), (19, .15, (.62, .66, .20))):
        b = main[i0]; o = np.array(o)/np.linalg.norm(o); p = curve([b, b+o*L*.4, b+o*L*.75+[0, .012, -.02], b+o*L+[-.01, .035, -.045]], 14); parts.append(rigid(loft(fromh(M(p*HS)), (.046-.0006*i0)*HS*hr(14), 12), 'head', 1))
    for x_, z_, L, up in ((.150, .60, .050, -1), (.128, .69, .036, -1), (.155, .52, .034, -1), (.120, .655, .040, 1)): y_ = lipy(0., z_)-up*.012; parts.append(rigid(loft(fromh(M(np.array([(x_-.012, y_-up*.02, z_), (x_-.004, y_+up*L*.45, z_), (x_-.006, y_+up*L, z_-.006)])*HS)), np.array([.017, .012, .002])*HS, 8), 'jaw' if up > 0 else 'head', 2))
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
    for k, p in enumerate(FG): parts.append(ribs(np.array(spline(p, 40))*M, .044-.005*k, lambda t, k=k: fingW(k, t, sd_), 4, 8, (.33, .66)))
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
sail(3.45, -4.9, lambda t: (.13+.22*np.sin(np.pi*np.clip(t*1.0, 0, 1))**.7)*ss(0, .05, t)*(1-ss(.10, .14, t)*ss(.285, .25, t)*.97), 1.0, 1, 161, 5, 23, 20)
sail(-4.7, -7.35, lambda t: .10+1.15*np.sin(np.pi*np.clip(t*.80+.10, 0, 1))**1.5, .95, 1, 91, 12, 9, 70)
sail(-5.2, -7.35, lambda t: .05+.72*np.sin(np.pi*np.clip(t*.80+.10, 0, 1))**1.5, 1.05, -1, 73, 9, 7, 90)
for sx in (1, -1):       # ear frills: a webbed fan behind each cheek
    A_ = np.array([.235, .06, .02])*HS; n, m_, R_ = 33, 10, 4; P = np.zeros((n, m_, 3)); W = np.zeros((n, m_, nb)); W[:, :, I('head')] = 1; uv = np.zeros((n, m_, 4)); th = np.linspace(0, 1, n)
    for i, t in enumerate(th):
        a = np.radians(48-104*t); L = HS*(.40+.10*np.sin(np.pi*min(t*1.25, 1)))*(1-.22*abs(np.sin(np.pi*t*R_))**.8); d_ = np.array([.62*np.cos(a)+.10, np.sin(a), -.80*np.cos(a)]); d_ /= np.linalg.norm(d_); v = np.linspace(0, 1, m_)[:, None]; q_ = A_+np.array([0, .07*np.cos(np.pi*t), 0])*HS+d_*L*v; q_[:, 0] += .05*np.sin(np.pi*v[:, 0]); P[i] = fromh(q_*[sx, 1, 1]); uv[i] = np.stack([np.full(m_, 40+t*R_), v[:, 0], np.full(m_, .5), v[:, 0]], 1)
        if i % 8 == 0: parts.append(rigid(loft(P[i], np.linspace(.040, .012, m_), 6), 'head', 4))
    gridm(P, W, uv, 0, 0)
def dc(ms): o = dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']}); off = 0; F = []; [F.append(0) for _ in ()]; 
def join(ms):
    off = 0; F = []
    for m in ms: F.append(m['f']+off); off += len(m['v'])
    return dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), f=np.concatenate(F), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']})
eyes = []
for sx in (1, -1):
    t, p = np.meshgrid(np.linspace(0, np.pi*.62, 18), np.linspace(0, 2*np.pi, 28)); d = np.stack([np.sin(t)*np.cos(p), np.sin(t)*np.sin(p), np.cos(t)], -1).reshape(-1, 3); i = np.arange(18*28).reshape(28, 18)
    f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
    dd = (d[:, :1]*GU+d[:, 1:2]*GV+d[:, 2:]*GZ)*[sx, 1, 1]; c0 = EC*[sx, 1, 1]*HS; v = fromh(c0+dd*ER*HS); n = v-fromh(c0); n /= np.linalg.norm(n, axis=1, keepdims=True); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if np.einsum('ij,ij->', fn, n[f[:, 0]]) < 0: f = f[:, ::-1]
    W = np.zeros((len(v), nb)); W[:, I('head')] = 1; eyes.append(dict(v=v, n=n, f=f, W=W, x=dict(_UV=np.column_stack([d[:, 0]*sx, d[:, 1], d[:, 2]]))))
wild = [fin(mesh(FB, (-3.45, -.02, -7.5), (3.45, 3.95, 3.88), .05, 20000), 0)]+[p for i, p in enumerate(parts) if i not in (0, 2)]      # the others carry no saddle
write_glb('/tmp/sagara_wild.glb', [('SagaraBody', join(wild)), ('SagaraMembrane', join(mem)), ('SagaraEyes', join(eyes))], bones)
write_glb('public/baked/sagara.glb', [('SagaraBody', join(parts)), ('SagaraMembrane', join(mem)), ('SagaraEyes', join(eyes))], bones)
