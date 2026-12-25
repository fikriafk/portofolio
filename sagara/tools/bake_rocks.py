# Karst sea stacks, a sea arch, a fly-through cave island and boulders. Real overhangs, tidal notch, fluting.
from sculpt import *
@njit
def detail(x, y, z, a, f, sd):
    wx, wz = x+3*vnoise(x*f*.7, y*f*.5, z*f*.7, sd+1)/f*.35, z+3*vnoise(x*f*.7, y*f*.5+9, z*f*.7, sd+2)/f*.35
    fl = ridged(wx*f*.8, y*f*.10, wz*f*.8, 3, sd)-.45                       # tall buttresses and rain flutes
    yy = y+2.2*fbm(x*.045, y*.02, z*.045, 2, sd+3)*3; b = yy*.115; k = b-np.floor(b); led = min(k/.82, (1-k)/.18)-.5     # uneven ledges, sharp undersides
    fr = max(0., .10-abs(vnoise(wx*f*.55, y*f*.22, wz*f*.55, sd+5)))*10       # deep fractures
    return -a*(1.25*fl+.30*led*(.4+.6*vnoise(x*.09, y*.05, z*.09, sd+6))+.42*fbm(x*f*1.1, y*f*1.1, z*f*1.1, 2, sd+7))+a*.55*fr
@njit
def notch(y, k): return k*np.exp(-((y-1.2)/2.6)**2)
def stack(R, H, lean, sd, tw):
    @njit
    def f(x, y, z):
        t = min(max(y/H, -.3), 1.2); cx, cz = lean*H*.12*t*t, tw*np.sin(t*2.2)*R*.3; a = np.arctan2(z-cz, x-cx); w = vnoise(np.cos(a)*1.3+5, t*1.6, np.sin(a)*1.3, sd)
        r = R*(1.0+.34*w+.16*np.sin(t*3.4+sd)-.42*max(t-.55, 0)**1.3)*(1-.10*min(max((y+4)/9, 0.), 1.)); d = np.sqrt((x-cx)**2+(z-cz)**2)-r; d = sM(d, y-H*(1+.13*w), R*.45)*.8
        return d+notch(y, R*.17)+detail(x, y, z, R*.17, 2.6/R, sd)
    return f, (-R*1.9, -9, -R*1.9), (R*1.9+lean*H*.13, H*1.25, R*1.9)
@njit
def arch(x, y, z):
    d = np.sqrt((x/46)**2+(z/17)**2+((y-12)/47)**2)-1; d *= 17; d = sm(d, ell(x, y, z, 40, 24, 3, 20, 46, 20), 12.)
    a = max(np.sqrt(((x+6)/19)**2+((y-6)/25)**2)-1, 0)*19 if True else 0; a = (np.sqrt(((x+6+.12*z)/19)**2+((y-5)/26)**2)-1)*19
    d = sM(d, -a, 6.); return d+notch(y, 2.4)+detail(x, y, z, 2.7, .15, 21)
@njit
def cave(x, y, z):       # cave island: a tunnel wide enough for a 14 m wingspan, with a skylight
    d = (np.sqrt((x/62)**2+(z/48)**2+((y-8)/58)**2)-1)*48; d = sm(d, ell(x, y, z, -30, 26, 12, 32, 50, 30), 16.); d = sM(d, y-54-7*vnoise(x*.04, 0, z*.04, 9), 12.)
    cz = 13*np.sin(x*.035); h = (np.sqrt(((z-cz)/(17+3*np.sin(x*.09)))**2+((y-5)/(23+3*np.sin(x*.07+1)))**2)-1)*17; ch = (np.sqrt(((x-6)/20)**2+((z-cz)/18)**2)-1)*18 if y < 34 else 99.
    sk = max(np.sqrt((x-9)**2+(z-cz-2)**2)-(7.5+2*vnoise(x*.2, y*.1, z*.2, 5)), 10-y); v = sm(sm(h, max(ch, y-31), 7.), sk, 5.); v -= 1.5*fbm(x*.13, y*.13, z*.13, 4, 41)
    return sM(d+notch(y, 2.8)+detail(x, y, z, 3.0, .12, 31), -v, 2.5)
def boulder(sd):
    @njit
    def f(x, y, z):
        d = np.sqrt(x*x+(y*1.35)**2+z*z)-1.
        for i in range(7): a = sd*2.1+i*2.399; e = np.sin(i*1.7+sd)*.8; nx, ny, nz = np.cos(a)*np.cos(e), np.sin(e), np.sin(a)*np.cos(e); d = sM(d, x*nx+y*ny+z*nz-(.62+.16*np.sin(i*3.1+sd)), .12)
        return d+.10*(ridged(x*1.7, y*1.7, z*1.7, 4, sd)-.45)
    return f, (-1.4,)*3, (1.4,)*3
out = []; tops = {}
def add(name, f, lo, hi, c, tris, eps=None, a=(1, 3, 8, 18), low=None):
    F = field(f)
    for L, k in ((0, 1), (1, 2.1)):
        m = mesh(F, lo, hi, c*k, tris if L == 0 else int(tris*.16), eps, a); m['x'] = dict(_AO=np.column_stack([m['ao'], np.zeros(len(m['v']))])); out.append((f'{name}_{L}', m))
        if L == 0 and name[0] != 'b':           # vegetated ledges: up-facing, dry points
            q = m['v'][(m['n'][:, 1] > .80) & (m['v'][:, 1] > 7)]; g = np.random.default_rng(1).permutation(len(q)); keep = []
            for i in g:
                if all(np.hypot(*(q[i]-q[j])[[0, 2]]) > (2.0) for j in keep[-60:]): keep.append(i)
                if len(keep) >= 160: break
            tops[name] = np.round(q[keep], 2).tolist()
add('stackA', *stack(13, 58, 1., 3, 1.), .85, 42000); add('stackB', *stack(9, 74, -1., 8, .8), .8, 38000); add('stackC', *stack(17, 36, .6, 14, -1.), .85, 40000)
add('arch', arch, (-60, -9, -34), (72, 82, 36), 1.05, 60000); add('cave', cave, (-84, -9, -66), (84, 80, 66), 1.25, 90000)
for i in range(3): add(f'boulder{i}', *boulder(i+2), .05, 5000, .04, (.05, .15, .3))
write_glb('public/baked/rocks.glb', out); import json; json.dump(tops, open('public/baked/rocktops.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in tops.items()})
