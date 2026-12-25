# The outer realms: one volcano, one storm crown, one leviathan skeleton, and tower stones for the Splinter.
# python3 tools/bake_giants.py NAME writes /tmp/giant_NAME.npz ; python3 tools/bake_giants.py pack joins them into /tmp/sagara_giants.glb + public/baked/giants.json; tools/decimate_giants.mjs writes public/baked/giants.glb
import sys, json
from sculpt import *
_mesh = mesh
def mesh(F, lo, hi, *a):
    global BOX; BOX = (F, lo, hi); return _mesh(F, lo, hi, *a)
@njit
def detail(x, y, z, a, f, sd, lw=.34):
    wx, wz = x+3*vnoise(x*f*.7, y*f*.5, z*f*.7, sd+1)/f*.35, z+3*vnoise(x*f*.7, y*f*.5+9, z*f*.7, sd+2)/f*.35; fl = ridged(wx*f*.8, y*f*.16, wz*f*.8, 3, sd)-.45
    yy = y*.07+1.2*vnoise(x*.03, y*.02, z*.03, sd+3); k = yy-np.floor(yy); led = min(k/.80, (1-k)/.20)-.5
    return -a*(1.25*fl+lw*led+.42*fbm(x*f*1.1, y*f*1.1, z*f*1.1, 2, sd+7))
@njit
def ss1(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)
@njit
def chain(x, y, z, P, R, k):      # smooth union of tapered capsules along a curve
    d = 1e9
    for i in range(P.shape[0]-1): d = sm(d, cone(x, y, z, P[i, 0], P[i, 1], P[i, 2], P[i+1, 0], P[i+1, 1], P[i+1, 2], R[i], R[i+1]), k) if d < 1e8 else cone(x, y, z, P[i, 0], P[i, 1], P[i, 2], P[i+1, 0], P[i+1, 1], P[i+1, 2], R[i], R[i+1])
    return d
@njit
def shelf(x, y, z, cx, cz, top, r, k): return sM(np.sqrt((x-cx)**2+(z-cz)**2)-r-(top-y)*.35, y-top-1.2*vnoise(x*.03, .5, z*.03, 9), k)
def curve(P, r0, r1, n=9, p=1.): return spline(P, n), r0+(r1-r0)*np.linspace(0, 1, n)**p
# ---- Emberfang
LV = np.array([[.3, 1.1, .4], [1.45, .8, 2.1], [2.7, 1.2, 4.0], [3.9, .7, 1.3], [5.1, 1.0, 5.2]])
FG = [curve([(np.cos(a)*r, -20, np.sin(a)*r), (np.cos(a)*(r+34), h*.4, np.sin(a)*(r+34)), (np.cos(a)*(r+8), h*.8, np.sin(a)*(r+8)), (np.cos(a)*(r-48), h, np.sin(a)*(r-48))], w, 1.5) for a, r, h, w in ((.85, 292, 235, 44), (2.05, 300, 190, 38), (3.3, 286, 270, 48), (4.45, 300, 205, 40), (5.7, 290, 250, 44))]
FP, FR = np.array([p for p, _ in FG]), np.array([r for _, r in FG])
@njit
def river(x, y, z):
    r = np.sqrt(x*x+z*z)+1e-6; a = np.arctan2(z, x); m = 1e9
    for i in range(LV.shape[0]):
        q = LV[i, 0]+.34*LV[i, 1]*np.sin(y*.016+LV[i, 2])+.10*np.sin(y*.05+i); e = np.arctan2(np.sin(a-q), np.cos(a-q)); m = min(m, abs(e)*r)
    return m
@njit
def fang(x, y, z):
    r = np.sqrt(x*x+z*z); a = np.arctan2(z, x); n = vnoise(np.cos(a)*1.7+4, .4, np.sin(a)*1.7, 5); t = min(max(y/432, 0.), 1.); R = (222*(1-t)**1.6+84)*(1+.20*n*(1-t*.8))+26*ridged(np.cos(a)*2.6, y*.003, np.sin(a)*2.6, 3, 8)*(1-t*.75)-10
    d = (r-R)*(.80-.12*t)
    for i in range(FP.shape[0]): d = sm(d, chain(x, y, z, FP[i], FR[i], 10.), 26.)
    d = sm(d, shelf(x, y, z, 262., 60., 26., 46., 10.), 14.); d = sm(d, shelf(x, y, z, -150., -238., 38., 50., 10.), 14.); d = sm(d, shelf(x, y, z, -96., 262., 20., 54., 10.), 14.)
    lv = river(x, y, z); sh = min(min(np.hypot(x-262, z-60)-50, np.hypot(x+150, z+238)-54), np.hypot(x+96, z-262)-58); d += detail(x, y, z, 9.5, .034, 31)*ss1(-8, 14, sh)
    d += 7.5*ss1(17, 5, lv)*ss1(420, 330, y)*ss1(-10, 10, y)*ss1(0, 12, sh)*(r < R+34); d = sM(d, y-424-9*vnoise(x*.03, .3, z*.03, 12), 9.); d = sM(d, -ell(x, y, z, 6, 440, 0, 70, 92, 66), 10.); return sm(d, sM(r-74., y-376., 3.), 4.)
def g_fang():
    F = field(fang); lo, hi = (-372, -14, -372), (372, 452, 372); AO = (3, 9, 22, 50); ms = [mesh(F, lo, hi, 4.0, 26000, None, AO), mesh(F, lo, hi, 7.0, 4200, None, AO)]
    for m in ms:
        v = m['v']; lv = np.array([river(*p) for p in v]); r = np.hypot(v[:, 0], v[:, 2]); k = np.clip((15-lv)/9, 0, 1)*np.clip((430-v[:, 1])/60, 0, 1)*(np.abs(r-(222*(1-np.clip(v[:, 1]/432, 0, 1))**1.6+84)) < 90); lake = (r < 72) & (v[:, 1] > 366) & (v[:, 1] < 384); k = np.maximum(k, lake*1.); near = np.clip(1-np.maximum(lv-9, 0)/46, 0, 1)**3*.16
        m['x'] = dict(_AO=np.column_stack([m['ao'], k]), _GLOW=np.column_stack([k+near, (k+near)*.22, (k+near)*.03]))
    return ms, [], []
# ---- Stormcrown: a high round court inside nine leaning horns
NH = 9
HN = [curve([(np.cos(a)*150, -24, np.sin(a)*150), (np.cos(a)*(196+j), 70, np.sin(a)*(196+j)), (np.cos(a+.10)*(204+j), 170, np.sin(a+.10)*(204+j)), (np.cos(a+.26)*(150+j*.6), 262+h*.6, np.sin(a+.26)*(150+j*.6)), (np.cos(a+.42)*78, 318+h, np.sin(a+.42)*78)], 38, 2., 10) for a, j, h in [(i*2*np.pi/NH+.12*np.sin(i*2.1), 10*np.sin(i*1.7), 42*np.sin(i*2.9)) for i in range(NH)]]
HP, HR = np.array([p for p, _ in HN]), np.array([r for _, r in HN])
@njit
def crown(x, y, z):
    r = np.sqrt(x*x+z*z); a = np.arctan2(z, x); n = vnoise(np.cos(a)*2.1+7, y*.012, np.sin(a)*2.1, 3); R = 118+22*n+34*ss1(48, 4, y)-20*ss1(20, 56, y); d = sM((r-R)*.8, y-62-1.6*vnoise(x*.035, .1, z*.035, 6), 7.)
    for i in range(HP.shape[0]): d = sm(d, chain(x, y, z, HP[i], HR[i], 9.), 20.)
    crt = ss1(104, 128, r); d += detail(x, y, z, 8.0, .042, 77, .16)*max(crt, ss1(50, 40, y));
    for i in range(4):
        q = i*1.571+.4; d = sM(d, -(np.sqrt((x*np.sin(q)-z*np.cos(q))**2/(20*20)+(y-10)**2/(34*34))-1)*20, 9.)      # sea gates under the court
    return d
PAL = np.array([[.30, .35, 1.2], [.75, .22, 1.1], [.10, .75, .95]])
def lit(v, n, C):
    g = np.zeros((len(v), 3))
    for c in C: p = np.array(c[:3])+np.array(c[3:6])*c[6]*1.8; L = p-v; d = np.linalg.norm(L, axis=1)+1e-6; g += PAL[int(c[7]) % 3]*(1.3/(1+(d/(1.5+c[6]*1.5))**2.4)*np.clip(np.einsum('ij,ij->i', L, n)/d*.8+.35, 0, 1))[:, None]
    return np.clip(g, 0, 3)
rg = np.random.default_rng(5)
def poisson(P, r, n, order):
    k = []
    for i in order:
        if all(np.linalg.norm(P[i]-P[j]) > r for j in k): k.append(i)
        if len(k) >= n: break
    return k
def finish(ms, C):
    for m in ms: m['x'] = dict(_AO=np.column_stack([m['ao'], np.zeros(len(m['v']))]), _GLOW=lit(m['v'], m['n'], C) if C else np.zeros((len(m['v']), 3)))
def crystals(m, sel, r, n, s0, s1, col): v, nn = m['v'], m['n']; k = poisson(v, r, n, rg.permutation(np.where(sel(v, nn))[0])); return [[*v[i], *nn[i], s0+(s1-s0)*rg.random()**2, col()] for i in k]
def g_crown():
    F = field(crown); lo, hi = (-268, -14, -268), (268, 372, 268); AO = (3, 8, 20, 44); ms = [mesh(F, lo, hi, 3.4, 27000, None, AO), mesh(F, lo, hi, 6.0, 4600, None, AO)]
    C = crystals(ms[0], lambda v, n: ((v[:, 1] > 66) & (v[:, 1] < 300)) | ((v[:, 1] > 3) & (v[:, 1] < 40) & (np.hypot(v[:, 0], v[:, 2]) < 110)), 26, 84, 1.8, 5.5, lambda: int(rg.random()*2.4)); finish(ms, C); return ms, [], C
# ---- the leviathan: ribs to fly through, a skull with an open mouth. spine along z
sp = lambda z: 96+26*np.cos(z/300*1.3)-34*max(0, (-z-120)/200)**1.6
RB = []
for i, z in enumerate(np.linspace(-190, 170, 10)):
    w, h = 74*(1-.45*max(0, (-z-40)/150)**1.4), sp(z)
    for s in (1, -1): RB.append(curve([(s*4, h, z), (s*w*.72, h+4, z-6), (s*w*1.12, h*.55, z-14), (s*w*1.0, h*.12, z-10+4*np.sin(i*2.)), (s*w*.74, -26, z+2)], 9.5, 4.2, 9))
RP, RR = np.array([p for p, _ in RB]), np.array([r for _, r in RB]); SP = np.array([(0, sp(z), z) for z in np.linspace(-330, 250, 30)]); SR = np.array([3+9.5*min(1, (z+335)/150) for z in np.linspace(-330, 250, 30)])
@njit
def levi(x, y, z):
    d = chain(x, y, z, SP, SR, 3.); q = (z+400)/19.; k = q-np.floor(q)-.5; i = int(np.floor(q)); zz = (i+.5)*19.-400
    if -330 < zz < 240: h = 96+26*np.cos(zz/300*1.3)-34*max(0., (-zz-120)/200)**1.6; w = 3+9.5*min(1., (zz+335)/150); d = sm(d, ell(x, y, z, 0, h, zz, w*1.55, w*1.35, 6.5), 3.); d = sm(d, cone(x, y, z, 0, h, zz, 0, h+w*3.6, zz-9, w*.42, .8), 4.)
    for i in range(RP.shape[0]):
        if abs(z-RP[i, 0, 2]) < 42: d = sm(d, chain(x, y, z, RP[i], RR[i], 3.), 6.)
    s = ell(x, y, z, 0, 92, 300, 62, 50, 74); s = sm(s, ell(x, y, z, 0, 70, 372, 42, 30, 84), 26.); ax = abs(x)
    s = sm(s, chain(ax, y, z, HNK, HNR, 6.), 14.); s = sM(s, -ell(ax, y, z, 40, 98, 326, 26, 20, 24), 7.); s = sM(s, -ell(ax, y, z, 13, 84, 446, 8, 7, 14), 4.); s = sM(s, -ell(x, y, z, 0, 40, 330, 44, 40, 150), 12.)
    j = sm(cone(ax, y, z, 54, 52, 268, 34, 4, 366, 13, 10), cone(ax, y, z, 34, 4, 366, 6, -3, 440, 10, 8), 9.); s = sm(s, j, 5.)
    for t in range(7): zt = 336+t*17.; xt = 38-(t*.95)**1.75*1.05; s = sm(s, cone(ax, y, z, xt, 60, zt, xt+1, 33-5*(t % 2), zt+3, 5.4, .7), 3.)
    d = sm(d, s, 12.); return d+1.5*fbm(x*.045, y*.045, z*.045, 3, 4)-.6*ridged(x*.09, y*.02, z*.09, 2, 9)+.3
HNK, HNR = curve([(34, 120, 268), (62, 150, 230), (84, 170, 170), (92, 214, 120)], 14, 1.2, 8)
def g_levi():
    F = field(levi); lo, hi = (-126, -14, -345), (126, 226, 470); AO = (2, 6, 14, 30); ms = [mesh(F, lo, hi, 2.7, 26000, None, AO), mesh(F, lo, hi, 4.4, 5200, None, AO)]
    C = crystals(ms[0], lambda v, n: (v[:, 2] > 255) & (np.abs(v[:, 0]) < 44) & (v[:, 1] > 34) & (v[:, 1] < 120) & (n[:, 1] < .3), 15, 30, 1.6, 4.2, lambda: 2 if rg.random() < .8 else 0)+crystals(ms[0], lambda v, n: (v[:, 2] < 200) & (v[:, 1] > 60) & (n[:, 1] < -.2), 34, 24, 1.4, 3., lambda: 2); finish(ms, C); return ms, [], C
# ---- tower stones
def spire(H, R, sd, lean, eye):
    P, Q = curve([(0, -24, 0), (lean*.2, H*.3, lean*.1), (lean*.9, H*.68, -lean*.2), (lean*.7, H-R*.7, lean*.2)], R*1.25, R*.80, 8); Q = Q*np.array([1.18, 1.04, .90, .82, .80, .92, 1.04, .92])
    q = np.random.default_rng(sd); SP = []       # lesser towers that split from the flank
    for i in range(3):
        a, h, w = q.random()*2+i*2.1, H*(.36+.40*q.random()), R*(.36+.20*q.random()); SP.append(curve([(np.cos(a)*R*.7, -24, np.sin(a)*R*.7), (np.cos(a)*R*1.05, h*.5, np.sin(a)*R*1.05), (np.cos(a)*R*(1.15+.3*q.random()), h, np.sin(a)*R*1.2)], w*1.5, w*.62, 6))
    SA, SR = np.array([p for p, _ in SP]), np.array([r for _, r in SP]); ST = SA[:, -1, 1]
    @njit
    def f(x, y, z):
        d = chain(x, y, z, P, Q, R*.4); d = sm(d, ell(x, y, z, lean*.75, H-R*.7, lean*.15, R*1.22, R*.62, R*1.12), R*.35); cap = ss1(H+R*.1, H-R*.55, y)
        for i in range(3): d = sm(d, sM(chain(x, y, z, SA[i], SR[i], 4.), y-ST[i]-R*.22*vnoise(x/R*2.2, i*1., z/R*2.2, sd+3), R*.12), R*.16)
        fr = ridged(x*2.6/R+.3*vnoise(x/R, y/R*.7, z/R, sd), y*.34/R, z*2.6/R, 3, sd+5)-.42; d += (detail(x, y, z, R*.17, 2.1/R, sd, .30)-R*.24*max(fr, 0.))*cap; d = sM(d, y-H-R*.16*vnoise(x/R*1.6, .2, z/R*1.6, sd), R*.10)
        if eye > 0: d = sM(d, -(np.sqrt((y-H*eye)**2/(R*1.15)**2+(x-lean*.7)**2/(R*.44)**2)-1)*R*.44, R*.16)
        return d
    return f
def g_spire(H, R, sd, lean, eye, tris, nt):
    F = field(spire(H, R, sd, lean, eye)); w = R*2.6+abs(lean)*1.2; AO = (2, 6, 14, 30); ms = [mesh(F, (-w, -14, -w), (w, H+R*.6, w), R/17, tris, None, AO), mesh(F, (-w, -14, -w), (w, H+R*.6, w), R/9, tris//7, None, AO)]; finish(ms, []); v, n = ms[0]['v'], ms[0]['n']
    q = np.where((n[:, 1] > .84) & (v[:, 1] > H*.55) & (np.hypot(v[:, 0]-lean*.75, v[:, 2]) > R*.42))[0]; return ms, [[*v[i], .55+.45*rg.random()] for i in poisson(v, max(4.5, R*.16), nt, rg.permutation(q))], []
def g_gate():
    P, Q = curve([(-150, -26, 4), (-146, 60, 0), (-104, 146, -8), (-10, 188, 0), (96, 158, 10), (142, 66, 4), (148, -26, 0)], 40, 40, 15); Q = Q*np.interp(np.linspace(0, 1, 15), [0, .2, .5, .8, 1], [1.15, .84, .52, .80, 1.2])
    @njit
    def f(x, y, z): return chain(x, y, z, P, Q, 14.)+detail(x, y, z, 7.0, .055, 13, .28)-9*max(ridged(x*.07, y*.03, z*.07, 3, 18)-.42, 0.)
    F = field(f); lo, hi = (-212, -14, -62), (212, 226, 66); AO = (2, 6, 14, 30); ms = [mesh(F, lo, hi, 2.8, 12000, None, AO), mesh(F, lo, hi, 5.4, 1700, None, AO)]; finish(ms, []); v, n = ms[0]['v'], ms[0]['n']; q = np.where((n[:, 1] > .84) & (v[:, 1] > 60))[0]; return ms, [[*v[i], .5+.4*rg.random()] for i in poisson(v, 8, 60, rg.permutation(q))], []
def shore(F, lo, hi, c=2., k=3):
    from scipy.ndimage import distance_transform_edt as edt
    pad = 48; x = np.arange(lo[0]-pad, hi[0]+pad, c); z = np.arange(lo[2]-pad, hi[2]+pad, c); X, Z = np.meshgrid(x, z); d = F[1](np.column_stack([X.ravel(), np.full(X.size, .2), Z.ravel()])).reshape(X.shape); D = np.where(d < 0, 0, edt(d >= 0)*c)[::k, ::k]
    import base64; return dict(x=float(x[0]), z=float(z[0]), c=c*k, w=D.shape[1], d=base64.b64encode(np.clip(D*4, 0, 255).astype(np.uint8).tobytes()).decode())
G = dict(fang=g_fang, crown=g_crown, levi=g_levi, spireA=lambda: g_spire(236, 40, 3, 16, .52, 9000, 34), spireB=lambda: g_spire(310, 52, 21, -30, 0, 10000, 46), spireC=lambda: g_spire(120, 30, 44, 8, 0, 6000, 26), gate=g_gate)
if __name__ == '__main__':
    n = sys.argv[1]
    if n != 'pack': import pickle; ms, T, C = G[n](); pickle.dump((ms, T, C, shore(*BOX)), open(f'/tmp/giant_{n}.pkl', 'wb')); print(n, [len(m['f']) for m in ms], len(T), len(C))
    else:
        import pickle; out, J = [], dict(tops={}, crystals={}, shore={}); rd = lambda q: [round(float(c), 2) for c in q]
        for n in G: ms, T, C, sh = pickle.load(open(f'/tmp/giant_{n}.pkl', 'rb')); J['shore'][n] = sh; out += [(f'{n}_{i}', m) for i, m in enumerate(ms)]; J['tops'][n] = [rd(t) for t in T]; J['crystals'][n] = [rd(c) for c in C]
        write_glb('/tmp/sagara_giants.glb', out); json.dump(J, open('public/baked/giants.json', 'w'), separators=(',', ':'))
