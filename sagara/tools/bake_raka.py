# RAKA: young sky-courier, animated-film proportions (large head and eyes, chunky swept hair, big hands and boots). 1.76 m, +Z forward, +X = his left. A-pose. Every garment is its own closed surface.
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
    d = cone(ax, y, z, .165, 1.405, -.012, .355, 1.185, -.022, .050, .036); d = sm(d, ell(ax, y, z, .185, 1.40, -.012, .062, .062, .062), .04); d = sm(d, ell(ax, y, z, .262, 1.292, -.002, .046, .058, .040), .05)
    d = sm(d, cone(ax, y, z, .355, 1.185, -.022, .525, .985, .015, .042, .0265), .02); d = sm(d, ell(ax, y, z, .395, 1.135, -.012, .043, .055, .043), .04); return d
@njit
def hand0(ax, y, z):
    # palm frame along the forearm
    d = ell(ax, y, z, .557, .945, .024, .034, .052, .036); d = sm(d, cone(ax, y, z, .525, .985, .015, .552, .95, .022, .025, .026), .02)
    for i in range(4):
        o = (i-1.5)*.0195; c = -.010*abs(i-1.2)
        e = sm(cone(ax, y, z, .572, .915, .026+o, .592, .875+c*.4, .030+o*1.05, .0112, .0100), cone(ax, y, z, .592, .875+c*.4, .030+o*1.05, .592, .838-c, .034+o, .0098, .0078), .008); d = sm(d, e, .010)
    e = sm(cone(ax, y, z, .550, .945, .048, .562, .912, .074, .0135, .0118), cone(ax, y, z, .562, .912, .074, .574, .884, .081, .0115, .009), .01); return sm(d, e, .016)
@njit
def hand(ax, y, z): q = 1.22; return hand0(.525+(ax-.525)/q, .985+(y-.985)/q, .015+(z-.015)/q)*q
@njit
def leg(ax, y, z):
    d = cone(ax, y, z, .092, .93, 0, .115, .505, .018, .088, .056); d = sm(d, ell(ax, y, z, .10, .74, .018, .078, .16, .076), .05); d = sm(d, cone(ax, y, z, .115, .505, .018, .12, .085, -.022, .053, .036), .03); return sm(d, ell(ax, y, z, .117, .37, -.018, .051, .10, .054), .04)
HC, HY, HZ = 1.34, 1.552, .016          # head scale and pivot
EY = np.array([.0345, .078, .0640]); ER = .0215
@njit
def head0(ax, y, z):
    d = ell(ax, y, z, 0, .126, -.014, .080, .084, .092); d = sm(d, ell(ax, y, z, 0, .064, .022, .069, .076, .066), .035)
    d = sm(d, cone(ax, y, z, .040, .020, .012, .009, -.004, .056, .026, .019), .035); d = sm(d, ell(ax, y, z, .038, .044, .052, .028, .024, .026), .022)      # tapered jaw, soft cheeks
    ex, ey, ez = ax-EY[0], y-EY[1], z-EY[2]; d = sM(d, -ell(ax, y, z, EY[0], EY[1], .092, .024, .020, .016), .014)
    d = sm(d, np.sqrt(ex*ex+ey*ey+ez*ez)-ER*1.13, .010); d = sM(d, -ell(ex+.08*ey, ey-.05*ex, ez, .0005, -.0024, .021, .0180, .0128, .018), .0022)            # lids and a wide almond opening
    d = sm(d, cone(ax, y, z, 0, .076, .080, 0, .053, .094, .0055, .0085), .014); d = sm(d, ell(ax, y, z, .0075, .0485, .090, .0065, .0052, .0065), .006)       # small tipped nose
    my = .0190+9.*ax*ax; d = sm(d, ell(ax, y, z, 0, .0205, .076, .020, .011, .010), .010); d = sM(d, -max(abs(y-my)-.0011, ax-.0205), .0032); d = sm(d, ell(ax, y, z, 0, -.004, .070, .014, .010, .010), .012)
    e = ell(ax-.12*(y-.066), y, z, .084, .070, -.012, .010, .027, .019); e = sM(e, -ell(ax-.12*(y-.066), y, z, .093, .072, -.007, .008, .017, .011), .005); return sm(d, e, .010)
@njit
def head(x, y, z): return head0(abs(x)/HC, (y-HY)/HC, (z-HZ)/HC)*HC
@njit
def skinf(x, y, z):
    ax = abs(x); d = sm(torso(x, y, z), arm(ax, y, z), .045); d = sm(d, hand(ax, y, z), .012)
    if y > 1.46: d = sm(d, head(x, y, z), .022)
    d = max(d, 1.05-y) if ax < .3 else d
    return d+.014*ss1(.05, .09, ax)*(1-ss1(1.445, 1.475, y))*(1-ss1(.20, .27, ax))      # keep skin well inside the tunic
@njit
def ss1(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)
@njit
def fold(x, y, z, f, a): return a*.42*(ridged(x*f, y*f*.28+z*f*.2, z*f, 3, 9)-.45)
@njit
def tunic(x, y, z):       # indigo woven wrap: crossed front, short flared sleeves, split skirt
    ax = abs(x); d = torso(x, y, z)-.017; k = max(0., 1.0-y); an = np.arctan2(z, x)
    sk = np.sqrt((x/(1.32))**2+(z/.98)**2)-(.126+.25*k+.012*np.sin(an*7+1.5+y*5)*min(1., k*7)); sk = max(sk, max(.70+.055*np.sin(an*2+.8)-y, y-1.04)); d = sm(d, sk, .05)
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
def leather(x, y, z):     # boots, bracers, belt, crossed harness, shoulder guard, courier satchel
    ax = abs(x); t = min(tunic0(x, y, z), arm(ax, y, z)-.018)
    b = leg(ax, y, z)-.020-.012*ss1(.20, .33, y); b = max(b, y-.365); f = cone(ax, y, z, .120, .062, -.045, .139, .048, .115, .054, .050); f = sm(f, ell(ax, y, z, .130, .062, .035, .054, .064, .095), .03); b = sm(b, f, .03); b = max(b, -y)
    sole = max(sm(cone(ax, y, z, .120, .02, -.05, .139, .02, .12, .055, .052), f, .01)-.002, abs(y-.010)-.011); b = min(b, sole)
    for k in range(3): b = min(b, max(leg(ax, y, z)-.029-.012*ss1(.20, .33, y), abs(y-.15-.075*k+.10*(z))-.013))
    d = b; a = arm(ax, y, z); s = (ax-.355)*.647+(1.185-y)*.762; d = min(d, max(a-.011, max(.075-s, s-.225))); d = min(d, max(a-.015, min(abs(s-.095), abs(s-.205))-.008))
    d = min(d, max(max(t-.011, -(t+.012)), abs(y-1.015-.01*np.sin(z*8))-.027)) if ax < .30 else d
    for sg in (1., -1.):
        w = abs((y-1.23)*.60-sg*x*.80+.012*sg)-.0165; d = min(d, max(max(t-.010-.007*(sg > 0), -(t+.012)), max(w, 1.0-y))) if ax < .24 and y > .99 else d
    d = min(d, sm(max(ell(ax, y, z, .185, 1.402, -.012, .094, .088, .092), 1.372-y), 9., .01)) if x > 0 else d
    q = np.array([abs(x+.215)-.050, abs(y-.885)-.085, abs(z+.055)-.105]); bx = np.sqrt(max(q[0], 0)**2+max(q[1], 0)**2+max(q[2], 0)**2)+min(max(q[0], max(q[1], q[2])), 0.)-.018
    fl = max(bx-.007, max(.885-y, -9.)); d = min(d, min(bx+.002*np.sin(y*60)*0, fl)); d = min(d, max(bx-.011, min(abs(z+.115), abs(z-.005))-.011)); return d
# hair: broad sculpted locks, wind-swept back and to his left. root, bend, tip, radius (head units)
def lk(a, b, c, r): return [a, b, c, [r, 0, 0]]
LK = np.array([lk((.056,.142,.056),(.034,.186,.098),(-.052,.142,.116),.026), lk((.044,.160,.046),(.000,.208,.088),(-.092,.166,.092),.027), lk((.066,.134,.044),(.066,.160,.092),(.016,.116,.112),.018), lk((-.030,.165,.040),(-.074,.180,.056),(-.112,.104,.050),.022),
 lk((.050,.170,.016),(.030,.236,.034),(-.056,.256,.040),.030), lk((.055,.165,-.016),(.074,.222,-.022),(.050,.284,-.066),.027), lk((.000,.185,-.004),(-.036,.238,-.004),(-.108,.262,-.040),.029), lk((.015,.180,-.040),(.016,.240,-.066),(-.026,.286,-.132),.030),
 lk((-.045,.160,-.034),(-.084,.200,-.056),(-.138,.204,-.112),.027), lk((.050,.140,-.066),(.076,.180,-.110),(.086,.194,-.186),.027), lk((-.012,.150,-.080),(-.014,.190,-.128),(-.030,.194,-.212),.030), lk((-.050,.120,-.074),(-.078,.140,-.118),(-.100,.128,-.182),.025),
 lk((.070,.120,-.026),(.096,.110,-.044),(.108,.056,-.078),.020), lk((-.070,.120,-.026),(-.097,.110,-.044),(-.110,.052,-.080),.020), lk((.042,.085,-.082),(.062,.056,-.110),(.078,.004,-.136),.024), lk((-.042,.085,-.082),(-.062,.054,-.110),(-.078,.000,-.138),.024), lk((.0,.085,-.094),(.0,.048,-.122),(.010,-.010,-.146),.027),
 lk((.076,.124,.020),(.091,.106,.034),(.089,.056,.038),.012), lk((-.076,.124,.020),(-.091,.106,.034),(-.090,.052,.038),.012)])
@njit
def hair0(x, y, z):
    ax = abs(x); d = ell(ax, y, z, 0, .134, -.024, .087, .087, .100); cut = min(y-.128-.35*max(0., z-.03) if z > .025 else 1., y-.045 if z <= .025 else 1.); d = sM(d, -cut, .012)
    for i in range(LK.shape[0]):
        a, b, c, r = LK[i, 0], LK[i, 1], LK[i, 2], LK[i, 3, 0]; e = sm(cone(x, y, z, a[0], a[1], a[2], b[0], b[1], b[2], r, r*.80), cone(x, y, z, b[0], b[1], b[2], c[0], c[1], c[2], r*.80, r*.06), .010); d = sm(d, e, .0035)
    br = sm(cone(ax, y, z, .0165, .1075, .0895, .0370, .1140, .0850, .0044, .0050), cone(ax, y, z, .0370, .1130, .0850, .0570, .1040, .0640, .0052, .0022), .004); return min(d, br)
@njit
def hair(x, y, z): return hair0(x/HC, (y-HY)/HC, (z-HZ)/HC)*HC
@njit
def trim(x, y, z):       # copper: buckle, ring, lapel cord, headband plate
    t = tunic0(x, y, z); d = max(max(t-.018, -(t-.004)), max(abs(x)-.027, abs(y-1.015)-.021)); d = max(d, -max(abs(x)-.016, abs(y-1.015)-.011)) if z > 0 else 1.
    d = min(d, np.sqrt((np.sqrt((x)**2+(y-1.23)**2)-.024)**2+(z-.128)**2)-.0052)
    return d

@njit
def union(x, y, z):
    ax = abs(x); return min(skinf(x, y, z), min(tunic(x, y, z), min(pants(x, y, z), leather(x, y, z))))
U = field(union); lo, hi = (-.68, -.01, -.24), (.68, 1.97, .24); AO = (.006, .018, .045, .10)
A = []
def add(f, lo, hi, c, tr, mat, ao=True): m = mesh(field(f), lo, hi, c, int(tr*.28) if tr else 15000, ao=AO, aoF=U if ao else None); m['mat'] = mat; A.append(m); print(f.__name__ if hasattr(f, '__name__') else '', len(m['f']))
add(skinf, (-.68, .80, -.22), (.68, 1.50, .22), .0065, 26000, 0); add(skinf, (-.165, 1.49, -.16), (.165, 1.90, .18), .0032, 34000, 0)
add(tunic, (-.42, .60, -.30), (.42, 1.52, .30), .006, 40000, 1); add(pants, (-.30, .20, -.24), (.30, 1.08, .24), .0072, 16000, 2); add(leather, (-.62, -.01, -.24), (.62, 1.52, .24), .005, 52000, 3)
add(hair, (-.21, 1.52, -.32), (.21, 1.97, .20), .0042, 24000, 4, False); add(trim, (-.12, .95, -.13), (.12, 1.75, .16), .0028, 9000, 6, False)
bones = [('hips', -1, (0, .95, 0)), ('spine', 0, (0, 1.08, 0)), ('chest', 1, (0, 1.25, -.01)), ('neck', 2, (0, 1.46, -.02)), ('head', 3, (0, 1.555, .0))]
for sd, sx in (('L', 1), ('R', -1)):
    M = lambda p: (p[0]*sx, p[1], p[2]); n = len(bones); bones += [('upperArm'+sd, 2, M(SHO)), ('foreArm'+sd, n, M(ELB)), ('hand'+sd, n+1, M(WRI))]; n = len(bones); bones += [('thigh'+sd, 0, M(HIP)), ('shin'+sd, n, M(KNE)), ('foot'+sd, n+1, M(ANK))]
BN = [b[0] for b in bones]; I = BN.index; nb = len(bones)
def segd(P, a, b): a, b = np.array(a, float), np.array(b, float); e = b-a; t = np.clip((P-a)@e/(e@e), 0, 1); return np.linalg.norm(P-a-t[:, None]*e, axis=1)
def skin(m):
    P = m['v']; W = np.zeros((len(P), nb)); y = P[:, 1]; ax = np.abs(P[:, 0]); L = P[:, 0] > 0
    ys = [.95, 1.05, 1.22, 1.42, 1.525, 1.565]; bi = [I('hips'), I('spine'), I('chest'), I('chest'), I('neck'), I('head')]; k = np.clip(np.searchsorted(ys, y)-1, 0, 4); t = np.clip((y-np.array(ys)[k])/(np.array(ys)[k+1]-np.array(ys)[k]), 0, 1); r = np.arange(len(P)); T = np.zeros_like(W); T[r, np.array(bi)[k]] += 1-t; T[r, np.array(bi)[k+1]] += t; W += T
    if len(P) and P[:, 1].min() > 1.48:
        h = np.clip(ss(1.51, 1.56, y)+ss(.035, .07, P[:, 2]), 0, 1); H = np.zeros_like(W); H[:, I('head')] = 1; W = W*(1-h[:, None])+H*h[:, None]
        if m['mat'] == 4: W = H*0; W[:, I('head')] = 1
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
    v = d*ER*HC+[EY[0]*HC*sx, HY+EY[1]*HC, HZ+EY[2]*HC]; W = np.zeros((280, nb)); W[:, I('head')] = 1
    fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); f = f if np.einsum('ij,ij->', fn, d[f[:, 0]]) > 0 else f[:, ::-1]
    P.append(dict(v=v, n=d, f=f, W=W, x=dict(_RP=np.column_stack([d, np.zeros(280)]), _MAT=np.column_stack([np.full(280, 5.), np.ones(280), d[:, 0], d[:, 1]]))))
def join(ms):
    off = 0; F = []
    for m in ms: F.append(m['f']+off); off += len(m['v'])
    return dict(v=np.concatenate([m['v'] for m in ms]), n=np.concatenate([m['n'] for m in ms]), f=np.concatenate(F), W=np.concatenate([m['W'] for m in ms]), x={k: np.concatenate([m['x'][k] for m in ms]) for k in ms[0]['x']})
write_glb('public/baked/raka.glb', [('RakaBody', join(P))], bones)
