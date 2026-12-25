# RAKA: young sky-courier. 1.76 m, +Z forward, +X = his left. A-pose. Every garment is its own closed surface.
from sculpt import *
SHO, ELB, WRI = np.array([.165,1.405,-.012]), np.array([.355,1.185,-.022]), np.array([.525,.985,.015])
HIP, KNE, ANK, TOE = np.array([.092,.93,0.]), np.array([.115,.505,.018]), np.array([.120,.085,-.022]), np.array([.137,.032,.125])
@njit
def torso(x, y, z):
    ax = abs(x); d = ell(ax, y, z, 0, 1.285, -.012, .150, .175, .102); d = sm(d, ell(ax, y, z, 0, 1.09, .0, .124, .15, .088), .10); d = sm(d, ell(ax, y, z, .0, .955, -.006, .150, .105, .105), .09)
    d = sm(d, ell(ax, y, z, .068, 1.315, .058, .072, .062, .04), .05); d = sm(d, cone(ax, y, z, .03, 1.455, -.03, .155, 1.415, -.018, .052, .056), .06); d = sm(d, ell(ax, y, z, .058, .93, -.062, .076, .085, .066), .05)
    d = sm(d, cone(ax, y, z, 0, 1.42, -.028, 0, 1.545, .002, .058, .052), .045); return d
@njit
def arm(ax, y, z):
    d = cone(ax, y, z, .165, 1.405, -.012, .355, 1.185, -.022, .057, .040); d = sm(d, ell(ax, y, z, .185, 1.40, -.012, .062, .062, .062), .04); d = sm(d, ell(ax, y, z, .262, 1.292, -.002, .055, .062, .044), .05)
    d = sm(d, cone(ax, y, z, .355, 1.185, -.022, .525, .985, .015, .042, .0265), .02); d = sm(d, ell(ax, y, z, .395, 1.135, -.012, .043, .055, .043), .04); return d
@njit
def hand(ax, y, z):
    # palm frame along the forearm
    d = ell(ax, y, z, .557, .945, .024, .034, .052, .036); d = sm(d, cone(ax, y, z, .525, .985, .015, .552, .95, .022, .025, .026), .02)
    for i in range(4):
        o = (i-1.5)*.0195; c = -.010*abs(i-1.2)
        e = sm(cone(ax, y, z, .572, .915, .026+o, .592, .875+c*.4, .030+o*1.05, .0112, .0100), cone(ax, y, z, .592, .875+c*.4, .030+o*1.05, .592, .838-c, .034+o, .0098, .0078), .008); d = sm(d, e, .010)
    e = sm(cone(ax, y, z, .550, .945, .048, .562, .912, .074, .0135, .0118), cone(ax, y, z, .562, .912, .074, .574, .884, .081, .0115, .009), .01); return sm(d, e, .016)
@njit
def leg(ax, y, z):
    d = cone(ax, y, z, .092, .93, 0, .115, .505, .018, .088, .056); d = sm(d, ell(ax, y, z, .10, .74, .018, .078, .16, .076), .05); d = sm(d, cone(ax, y, z, .115, .505, .018, .12, .085, -.022, .053, .036), .03); return sm(d, ell(ax, y, z, .117, .37, -.018, .051, .10, .054), .04)
@njit
def head(x, y, z):
    ax = abs(x); y -= 1.55; z -= .012
    d = ell(ax, y, z, 0, .118, -.012, .073, .092, .094); d = sm(d, ell(ax, y, z, 0, .062, .030, .059, .078, .062), .035)
    d = sm(d, cone(ax, y, z, .047, .028, .0, .012, -.012, .066, .022, .017), .028); d = sm(d, ell(ax, y, z, .040, .058, .062, .022, .018, .020), .025)           # jaw, cheekbone
    d = sm(d, ell(ax, y, z, .0, .098, .078, .050, .012, .012), .020); d = sM(d, -ell(ax, y, z, .029, .079, .100, .019, .013, .018), .016)                           # brow, orbit
    d = sm(d, cone(ax, y, z, 0, .086, .084, 0, .047, .104, .0075, .0115), .014); d = sm(d, ell(ax, y, z, .0105, .043, .095, .0085, .0068, .010), .008)              # nose
    d = sM(d, -ell(ax, y, z, .0065, .0365, .101, .0036, .003, .005), .003)
    d = sm(d, ell(ax, y, z, 0, .0185, .083, .0225, .0062, .0105), .007); d = sm(d, ell(ax, y, z, 0, .0085, .082, .019, .0068, .0105), .007); d = sM(d, -ell(ax, y, z, 0, .0138, .095, .024, .0014, .010), .003); d = sm(d, ell(ax, y, z, 0, -.016, .075, .016, .012, .013), .014)
    d = sm(d, ell(ax, y, z, .0305, .0775, .076, .0165, .0125, .0125), .006); d = sM(d, -ell(ax, y, z, .0315, .0775, .0895, .0128, .0048, .006), .003)              # lids
    e = ell(ax, y, z, .077, .066, -.012, .009, .029, .019); e = sM(e, -ell(ax, y, z, .086, .068, -.008, .007, .019, .011), .005); d = sm(d, e, .008); return d
@njit
def skinf(x, y, z):
    ax = abs(x); d = sm(torso(x, y, z), arm(ax, y, z), .045); d = sm(d, hand(ax, y, z), .012)
    if y > 1.44: d = sm(d, head(x, y, z), .03)
    d = max(d, 1.05-y) if ax < .3 else d
    return d
@njit
def fold(x, y, z, f, a): return a*(ridged(x*f, y*f*.28+z*f*.2, z*f, 3, 9)-.45)
@njit
def tunic(x, y, z):       # indigo woven wrap: crossed front, short flared sleeves, split skirt
    ax = abs(x); d = torso(x, y, z)-.017; k = max(0., 1.0-y); an = np.arctan2(z, x)
    sk = np.sqrt((x/(1.32))**2+(z/.98)**2)-(.128+.20*k+.012*np.sin(an*7+1.5+y*5)*min(1., k*7)); sk = max(sk, max(.70+.055*np.sin(an*2+.8)-y, y-1.04)); d = sm(d, sk, .05)
    sl = cone(ax, y, z, .165, 1.405, -.012, .30, 1.249, -.018, .070, .083); sl = max(sl, (ax-.292)*.65-(y-1.258)*.75); d = sm(d, sl, .045)
    L = (y-1.10)*.62+(x)*.95-.052; ov = max(d-.008, L if z > -.01 else 1.) if True else d; d = min(d, ov)                    # overlapping lapel
    d += fold(x, y, z, 13., .012)*(1.0 if y < 1.36 else .5)
    v = max(abs(x+.008)-(.052*max(0., (y-1.33)/.12)), 1.33-y); d = sM(d, -max(v, -z+.0), .012); d = max(d, y-1.462-.02*(z < -.02))
    return max(d, -(min(torso(x, y, z), 9.)+.012))
@njit
def tunic0(x, y, z):      # smooth outer envelope for belts and straps
    k = max(0., 1.0-y); sk = np.sqrt((x/1.32)**2+(z/.98)**2)-(.128+.20*k); return sm(torso(x, y, z)-.022, max(sk, y-1.04), .05)
@njit
def pants(x, y, z):
    ax = abs(x); d = leg(ax, y, z)-.014-.010*ss1(.95, .5, y)*ss1(.20, .34, y); d = sm(d, ell(ax, y, z, 0, .955, -.006, .158, .10, .112), .05); d += fold(x*1.1, y*1.6, z, 11., .013); return max(d, .245-y)
@njit
def ss1(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)
@njit
def leather(x, y, z):     # boots, bracers, belt, crossed harness, shoulder guard, courier satchel
    ax = abs(x); t = min(tunic0(x, y, z), arm(ax, y, z)-.018)
    b = leg(ax, y, z)-.013; b = max(b, y-.335); f = cone(ax, y, z, .120, .062, -.045, .137, .040, .105, .046, .036); f = sm(f, ell(ax, y, z, .130, .055, .035, .046, .055, .085), .03); b = sm(b, f, .03); b = max(b, -y)
    sole = max(sm(cone(ax, y, z, .120, .02, -.05, .137, .02, .11, .047, .040), f, .01)-.002, abs(y-.010)-.011); b = min(b, sole)
    for k in range(4): b = min(b, max(leg(ax, y, z)-.019, abs(y-.13-.058*k+.10*(z))-.009))
    d = b; a = arm(ax, y, z); s = (ax-.355)*.647+(1.185-y)*.762; d = min(d, max(a-.011, max(.075-s, s-.225))); d = min(d, max(a-.015, min(abs(s-.095), abs(s-.205))-.008))
    d = min(d, max(max(t-.011, -(t+.012)), abs(y-1.015-.01*np.sin(z*8))-.027)) if ax < .30 else d
    for sg in (1., -1.):
        w = abs((y-1.23)*.60-sg*x*.80+.012*sg)-.0165; d = min(d, max(max(t-.010-.007*(sg > 0), -(t+.012)), max(w, 1.0-y))) if ax < .24 and y > .99 else d
    d = min(d, sm(max(ell(ax, y, z, .185, 1.402, -.012, .094, .088, .092), 1.372-y), 9., .01)) if x > 0 else d
    q = np.array([abs(x+.215)-.050, abs(y-.885)-.085, abs(z+.055)-.105]); bx = np.sqrt(max(q[0], 0)**2+max(q[1], 0)**2+max(q[2], 0)**2)+min(max(q[0], max(q[1], q[2])), 0.)-.018
    fl = max(bx-.007, max(.885-y, -9.)); d = min(d, min(bx+.002*np.sin(y*60)*0, fl)); d = min(d, max(bx-.011, min(abs(z+.115), abs(z-.005))-.011)); return d
@njit
def hair(x, y, z):
    ax = abs(x); Y, Z = y-1.55, z-.012; d = ell(ax, Y, Z, 0, .128, -.022, .082, .096, .098); hl = .108+.030*ss1(.02, .075, Z)+.012*np.sin(x*70); nape = .035+.05*ss1(-.06, .02, Z)
    cut = min(Y-hl if Z > .03 else 1., Y-nape if Z <= .03 else 1.); d = sM(d, -cut, .012)
    for i in range(7): t = i/6.-.5; d = sm(d, cone(x, Y, Z, t*.085, .200-.03*abs(t), .035, t*.128+.012, .152-.02*np.cos(i*2.4), .092, .020, .005), .018)      # swept fringe
    d = sm(d, ell(ax, Y, Z, 0, .205, -.075, .037, .034, .038), .018)
    for i in range(5): a = i*1.257+.4; d = sm(d, cone(x, Y, Z, .012*np.cos(a), .225, -.085, .030*np.cos(a), .238+.018*np.sin(a), -.142, .012, .003), .012)
    return d+.0065*(ridged(x*62, Y*16+Z*8, Z*30, 2, 4)-.5)
@njit
def trim(x, y, z):       # copper: buckle, ring, lapel cord, headband plate
    t = tunic0(x, y, z); d = max(max(t-.018, -(t-.004)), max(abs(x)-.027, abs(y-1.015)-.021)); d = max(d, -max(abs(x)-.016, abs(y-1.015)-.011)) if z > 0 else 1.
    d = min(d, np.sqrt((np.sqrt((x)**2+(y-1.23)**2)-.024)**2+(z-.128)**2)-.0052); hb = ell(abs(x), y-1.55, z-.012, 0, .118, -.012, .0775, .097, .099)
    return min(d, max(max(hb, -(hb+.006)), abs(y-1.55-.123-.10*(z-.0))-.0075))

@njit
def union(x, y, z):
    ax = abs(x); return min(skinf(x, y, z), min(tunic(x, y, z), min(pants(x, y, z), leather(x, y, z))))
U = field(union); lo, hi = (-.68, -.01, -.24), (.68, 1.84, .24); AO = (.006, .018, .045, .10)
A = []
def add(f, lo, hi, c, tr, mat, ao=True): m = mesh(field(f), lo, hi, c, int(tr*.28) if tr else 15000, ao=AO, aoF=U if ao else None); m['mat'] = mat; A.append(m); print(f.__name__ if hasattr(f, '__name__') else '', len(m['f']))
add(skinf, (-.68, .80, -.22), (.68, 1.50, .22), .0065, 26000, 0); add(skinf, (-.11, 1.49, -.13), (.11, 1.80, .15), .0026, 36000, 0)
add(tunic, (-.42, .60, -.30), (.42, 1.52, .30), .006, 40000, 1); add(pants, (-.30, .20, -.24), (.30, 1.08, .24), .0072, 16000, 2); add(leather, (-.62, -.01, -.24), (.62, 1.52, .24), .005, 52000, 3)
add(hair, (-.13, 1.55, -.20), (.13, 1.86, .15), .0032, 26000, 4, False); add(trim, (-.12, .95, -.13), (.12, 1.75, .16), .0028, 9000, 6, False)
bones = [('hips', -1, (0, .95, 0)), ('spine', 0, (0, 1.08, 0)), ('chest', 1, (0, 1.25, -.01)), ('neck', 2, (0, 1.46, -.02)), ('head', 3, (0, 1.555, .0))]
for sd, sx in (('L', 1), ('R', -1)):
    M = lambda p: (p[0]*sx, p[1], p[2]); n = len(bones); bones += [('upperArm'+sd, 2, M(SHO)), ('foreArm'+sd, n, M(ELB)), ('hand'+sd, n+1, M(WRI))]; n = len(bones); bones += [('thigh'+sd, 0, M(HIP)), ('shin'+sd, n, M(KNE)), ('foot'+sd, n+1, M(ANK))]
BN = [b[0] for b in bones]; I = BN.index; nb = len(bones)
def segd(P, a, b): a, b = np.array(a, float), np.array(b, float); e = b-a; t = np.clip((P-a)@e/(e@e), 0, 1); return np.linalg.norm(P-a-t[:, None]*e, axis=1)
def skin(m):
    P = m['v']; W = np.zeros((len(P), nb)); y = P[:, 1]; ax = np.abs(P[:, 0]); L = P[:, 0] > 0
    ys = [.95, 1.05, 1.22, 1.42, 1.525, 1.565]; bi = [I('hips'), I('spine'), I('chest'), I('chest'), I('neck'), I('head')]; k = np.clip(np.searchsorted(ys, y)-1, 0, 4); t = np.clip((y-np.array(ys)[k])/(np.array(ys)[k+1]-np.array(ys)[k]), 0, 1); r = np.arange(len(P)); T = np.zeros_like(W); T[r, np.array(bi)[k]] += 1-t; T[r, np.array(bi)[k+1]] += t; W += T
    Q = P*[1, 1, 1]; Q[:, 0] = ax
    if m['mat'] in (0, 1, 3):
        s = (ax-SHO[0])*.65+(SHO[1]-y)*.76; out = ss(-.02, .075, s)*ss(.135, .185, ax+.0*(y))*(y > .8); 
        if m['mat'] == 3: out = out*(1-(P[:, 0] < -.12)*(y < 1.02))
        D = np.stack([segd(Q, SHO, ELB), segd(Q, ELB, WRI), segd(Q, WRI, (.6, .86, .035))], 1); w = np.exp(-(D-D.min(1, keepdims=True))/.012); w /= w.sum(1, keepdims=True); X = np.zeros_like(W)
        for j, nm in enumerate(('upperArm', 'foreArm', 'hand')): X[L, I(nm+'L')] = w[L, j]; X[~L, I(nm+'R')] = w[~L, j]
        W = W*(1-out[:, None])+X*out[:, None]
    if m['mat'] in (1, 2, 3):
        D = np.stack([segd(Q, HIP, KNE), segd(Q, KNE, ANK), segd(Q, ANK, TOE)], 1); w = np.exp(-(D-D.min(1, keepdims=True))/.013); w /= w.sum(1, keepdims=True); lr = ss(-.05, .05, P[:, 0]); X = np.zeros_like(W)
        for j, nm in enumerate(('thigh', 'shin', 'foot')): X[:, I(nm+'L')] = w[:, j]*lr; X[:, I(nm+'R')] = w[:, j]*(1-lr)
        dn = ss(.97, .82, y)*(ax < .30); 
        if m['mat'] == 1: dn = dn*.72; X[:, I('shinL')] = X[:, I('shinR')] = 0; X[:, I('thighL')] = lr; X[:, I('thighR')] = 1-lr
        if m['mat'] == 3: dn = np.where((P[:, 0] < -.14) & (y > .72), .25, dn)
        W = W*(1-dn[:, None])+X*dn[:, None]
    return W
def pack(m): a = np.arctan2(m['v'][:, 2], m['v'][:, 0]); return dict(v=m['v'], n=m['n'], f=m['f'], W=skin(m), x=dict(_RP=np.column_stack([m['v'], np.zeros(len(m['v']))]), _MAT=np.column_stack([np.full(len(m['v']), m['mat'], float), m['ao'], a, m['v'][:, 1]])))
P = [pack(m) for m in A]
for sx in (1, -1):
    t, p = np.meshgrid(np.linspace(0, np.pi, 14), np.linspace(0, 2*np.pi, 20)); d = np.stack([np.sin(t)*np.cos(p), np.sin(t)*np.sin(p), np.cos(t)], -1).reshape(-1, 3); i = np.arange(280).reshape(20, 14); f = np.concatenate([np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, :-1]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 3)])
    v = d*.0122+[.0305*sx, 1.6275, .0868]; W = np.zeros((280, nb)); W[:, I('head')] = 1
    fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f if np.einsum('ij,ij->', fn, d[f[:, 0]]) > 0 else f[:, ::-1]
    P.append(dict(v=v, n=d, f=f, W=W, x=dict(_RP=np.column_stack([d, np.zeros(280)]), _MAT=np.column_stack([np.full(280, 5.), np.ones(280), d[:, 0], d[:, 1]]))))
def join(ms):
    off = 0; F = []
    for m in ms: F.append(m['f']+off); off += len(m['v'])
    return dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), f=np.concatenate(F), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']})
write_glb('public/baked/raka.glb', [('RakaBody', join(P))], bones)
