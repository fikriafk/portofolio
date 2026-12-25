# The Drift (floating islands) and the Lantern Grotto (a hollow mountain lit by crystals). Crystal light is baked per vertex.
from sculpt import *
import json
@njit
def detail(x, y, z, a, f, sd):
    wx, wz = x+3*vnoise(x*f*.7, y*f*.5, z*f*.7, sd+1)/f*.35, z+3*vnoise(x*f*.7, y*f*.5+9, z*f*.7, sd+2)/f*.35; fl = ridged(wx*f*.8, y*f*.16, wz*f*.8, 3, sd)-.45
    yy = y*.16+1.2*vnoise(x*.05, y*.03, z*.05, sd+3); k = yy-np.floor(yy); led = min(k/.80, (1-k)/.20)-.5
    return -a*(1.25*fl+.34*led+.42*fbm(x*f*1.1, y*f*1.1, z*f*1.1, 2, sd+7))
@njit
def ss1(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)
def isle(R, D, sd, win):
    @njit
    def hill(x, z): r = np.sqrt(x*x+z*z)/R; return R*.10*vnoise(x/R*1.7, .3, z/R*1.7, sd+4)+R*.30*np.exp(-((x-.34*R)**2+(z+.30*R)**2)/(.30*R)**2)+R*.12*np.exp(-((x+.45*R)**2+(z+.35*R)**2)/(.22*R)**2)-.07*R*r**4
    @njit
    def f(x, y, z):
        a = np.arctan2(z, x); rr = np.sqrt(x*x+z*z); n1 = vnoise(np.cos(a)*1.5+5, .2, np.sin(a)*1.5, sd); t = min(max(-y/D, 0.), 1.15); w = vnoise(np.cos(a)*2.2+3, t*2.6, np.sin(a)*2.2, sd+1); u = max(1-t, 0.)
        d = (rr-R*(1+.24*n1)*(u**.85*(1-.16*np.sin(t*8+n1*3)*u)+.12*w*u))*.62
        for i in range(8):
            b = i*2.399+sd; q = R*(.22+.075*i); px, pz = q*np.cos(b), q*np.sin(b); L = D*(.55+.42*abs(np.sin(i*1.9+sd))*(1-.55*q/R)); d = sm(d, cone(x, y, z, px, -D*.18, pz, px*.86, -L, pz*.86, R*.19, R*.018), R*.10)
        h = hill(x, z); d = d+detail(x, y, z, R*.050+.5, 3.0/R+.02, sd)*ss1(0., R*.12, h-y); d = sM(d, (y-h)*.92, R*.05)
        if win: d = sM(d, -ell(x+.30*R, y+.50*R, z, 0., 0., 0., .19*R, .27*R, 3*R), R*.06)
        return d
    return f, hill
out, J = [], dict(tops={}, crystals={}, falls={})
rg = np.random.default_rng(3)
def poisson(P, r, n, order):
    k = []
    for i in order:
        if all(np.linalg.norm(P[i]-P[j]) > r for j in k): k.append(i)
        if len(k) >= n: break
    return k
def lit(m, C, k=1.):          # C rows: pos, normal, size, colour index
    g = np.zeros((len(m['v']), 3)); 
    for c in C:
        p = np.array(c[:3])+np.array(c[3:6])*c[6]*1.8; L = p-m['v']; d = np.linalg.norm(L, axis=1)+1e-6; g += PAL[int(c[7])]*(1.5*k/(1+(d/(1.1+c[6]*1.15))**2.6)*np.clip(np.einsum('ij,ij->i', L, m['n'])/d*.8+.35, 0, 1))[:, None]
    return g
PAL = np.array([[.05, .75, .85], [.55, .16, .95], [1., .42, .12], [.95, .20, .50]])
def save(name, ms, C, ins=None):
    for L, m in enumerate(ms): m['x'] = dict(_AO=np.column_stack([m['ao'], ins(m['v']) if ins else np.zeros(len(m['v']))]), _GLOW=np.clip(lit(m, C, 1. if ins else .55), 0, 3)); out.append((f'{name}_{L}', m))
    J['crystals'][name] = [[round(float(q), 2) for q in c] for c in C]
def do_isle(name, R, D, sd, win, c, tris, nt, falls):
    f, hill = isle(R, D, sd, win); F = field(f); lo, hi = (-R*1.45, -D*1.15, -R*1.45), (R*1.45, R*.55, R*1.45); ms = [mesh(F, lo, hi, c, tris, None, (1, 3, 8, 18)), mesh(F, lo, hi, c*2, int(tris*.17), None, (1, 3, 8, 18))]; m = ms[0]; v, n = m['v'], m['n']
    H = np.vectorize(lambda x, z: hill(x, z)); up = np.where((n[:, 1] > .80) & (np.abs(v[:, 1]-H(v[:, 0], v[:, 2])) < 1.2) & (np.hypot(v[:, 0]+.12*R, v[:, 2]-.30*R) > .36*R))[0]
    T = v[poisson(v, max(3.4, R*.085), nt, rg.permutation(up))]; J['tops'][name] = [[round(float(q), 2) for q in p]+[round(float(.42+.42*rg.random()), 2)] for p in T]
    b = np.where(v[:, 1] < -D*.42)[0]; b = b[np.argsort(v[b, 1])]; k = poisson(v, R*.26, 11, b); C = [[*v[i], *(n[i]*.5+np.array([0, -.5, 0])), R*.045*(1+.7*rg.random()), 0 if rg.random() < .7 else 1] for i in k]
    FL = []
    for a in falls:
        r = R*.3
        while f(r*np.cos(a), hill(r*np.cos(a), r*np.sin(a))-1.2, r*np.sin(a)) < 0: r += .3
        FL.append([round(float(q), 2) for q in (r*np.cos(a), hill(r*np.cos(a), r*np.sin(a))-.4, r*np.sin(a), a, R*.10+1.2)])
    J['falls'][name] = FL; save(name, ms, C); print(name, len(ms[0]['f']), len(ms[1]['f']), len(T), len(C))
do_isle('isleA', 62, 84, 3, 1, 1.35, 15000, 95, (1.2, 2.6, 5.4)); do_isle('isleB', 34, 54, 11, 0, .85, 9000, 46, (.6, 3.5)); do_isle('isleC', 14, 25, 23, 0, .42, 4200, 13, (2.1,))
# ---- Lantern Grotto. local +x is the great mouth
ST = np.array([[62*np.sqrt(r)*np.cos(a), 48*np.sqrt(r)*np.sin(a), 9+22*rg.random(), 2.2+3.2*rg.random()] for r, a in zip(rg.random(34)*.85, rg.random(34)*6.283)]); ST = ST[np.hypot(ST[:, 0]-10, ST[:, 1]+8) > 19]
@njit
def shell(x, y, z):
    d = ell(x, y, z, 0, 4, 0, 108, 118, 90); d = sm(d, ell(x, y, z, -48, 20, 34, 62, 88, 58), 22.); d = sm(d, ell(x, y, z, 42, 14, -52, 54, 78, 46), 22.); d = sm(d, ell(x, y, z, -70, 10, -36, 42, 60, 40), 18.); return d+detail(x, y, z, 5.4, .055, 71)
@njit
def void(x, y, z):
    v = ell(x, y, z, 0, 24, 0, 72, 60, 57)
    m = (np.sqrt(((z-6*np.sin(x*.03))/(25+.10*max(0., x-60)))**2+((y-6)/(38+.10*max(0., x-60)))**2)-1)*25; v = sm(v, max(m, 30-x), 14.)          # the great mouth
    c = 16*np.sin((x+40)*.030); m = (np.sqrt(((z-c)/19)**2+((y-5)/29)**2)-1)*19; v = sm(v, max(m, x+40), 12.)                                    # back door
    v = sm(v, max(np.sqrt((x-10)**2+(z+8)**2)-(14+2.5*vnoise(x*.1, y*.05, z*.1, 5)), 40-y), 9.); v = sm(v, max(np.sqrt((x+34)**2+(z-20)**2)-6.5, 40-y), 5.)
    v -= 2.6*fbm(x*.075, y*.075, z*.075, 4, 41); k = 60*np.sqrt(max(0., 1-(x/72)**2-(z/57)**2))+24
    for i in range(ST.shape[0]):
        h = 24+60*np.sqrt(max(0., 1-(ST[i, 0]/72)**2-(ST[i, 1]/57)**2)); v = sM(v, -cone(x, y, z, ST[i, 0], h+3, ST[i, 1], ST[i, 0], h-ST[i, 2], ST[i, 1], ST[i, 3], .25), 2.6)
    v = sM(v, -(ell(x, y, z, -8, -8, 4, 24, 13.5, 19)+1.4*fbm(x*.14, y*.14, z*.14, 3, 8)), 3.); return v
@njit
def grot(x, y, z): return sM(shell(x, y, z), -void(x, y, z), 3.)
F, SH = field(grot), field(shell); lo, hi = (-128, -14, -108), (124, 136, 108)
ms = [mesh(F, lo, hi, 1.7, 52000, None, (1.5, 4, 10, 22)), mesh(F, lo, hi, 3.4, 9000, None, (1.5, 4, 10, 22))]; m = ms[0]; v, n = m['v'], m['n']; ins = lambda p: ss(6, 26, -SH[1](p)); I_ = ins(v)
c = np.where((I_ > .55) & (v[:, 1] > 1.5))[0]; k = poisson(v, 9.5, 130, rg.permutation(c)); C = []
def col(p): q = vnoise(p[0]*.03, p[1]*.03, p[2]*.03, 17); return 0 if q < .05 else 1 if q < .32 else 3 if rg.random() < .5 else 2
for i in k: C.append([*v[i], *n[i], 1.0+1.9*rg.random()**2, col(v[i])])
for q in ((-8, 4.8, 4, 6.2, 0), (-1, 4.2, 9, 3.6, 1), (-16, 3.6, -1, 4.0, 1), (-13, 3.6, 12, 3.0, 2), (0, 3.4, -4, 3.2, 0)): C.append([q[0], q[1], q[2], (q[0]+8)*.05, 1, (q[2]-4)*.05, q[3], q[4]])      # the heart
save('grotto', ms, C, ins); q = v[(n[:, 1] > .80) & (v[:, 1] > 12) & (I_ < .2)]; J['tops']['grotto'] = [[round(float(a), 2) for a in p]+[round(float(.4+.35*rg.random()), 2)] for p in q[poisson(q, 6.0, 170, rg.permutation(len(q)))]]; J['falls']['grotto'] = []
print('grotto', len(ms[0]['f']), len(ms[1]['f']), len(C), len(J['tops']['grotto']))
write_glb('/tmp/sagara_sky.glb', out)      # tools/decimate.mjs turns this into public/baked/sky.glb
json.dump(J, open('public/baked/sky.json', 'w'), separators=(',', ':'))
