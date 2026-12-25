import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from numba import njit, prange
S = 512; OUT = 'public/baked/'
R = np.random.default_rng(11)
u, v = np.meshgrid(np.arange(S)/S, np.arange(S)/S)
def spec(beta, lo=1, hi=256, sx=1, sy=1):
    f = np.fft.fftfreq(S)*S; fx, fy = np.meshgrid(f, f); k = np.hypot(fx*sx, fy*sy); k[0, 0] = 1
    A = k**-beta*(k >= lo)*(k <= hi); n = np.fft.ifft2(np.fft.fft2(R.normal(size=(S, S)))*A).real
    n -= n.mean(); return n/n.std()
def n01(x): return np.clip(x*0.22+0.5, 0, 1)
def worley(n, sx=1, sy=1, wu=0, wv=0):
    P = R.random((n, 2)); T = np.concatenate([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    q = np.stack([(u+wu)*sx, (v+wv)*sy], -1).reshape(-1, 2); d, i = cKDTree(T*[sx, sy]).query(q, k=2)
    return d[:, 0].reshape(S, S)*np.sqrt(n), d[:, 1].reshape(S, S)*np.sqrt(n), (i[:, 0] % n).reshape(S, S)
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a)*(1-t)+np.asarray(b)*t
C = lambda *c: np.ones((S, S, 1))*np.array(c)
cols, nrms = [], []
def add(c, h, k):   # c = display-referred sRGB 0..1, h in 0..1, k = relief
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cav = np.clip(1+(h-nd.gaussian_filter(h, 6, mode='wrap'))*1.6, .55, 1.25)[..., None]
    cols.append(np.clip(c*cav, 0, 1)); nrms.append(np.dstack([n[..., 0]*.5+.5, n[..., 1]*.5+.5, np.clip(h, 0, 1)]))
# 0 black sand
g = spec(0.1, 60); r = n01(spec(1.6, 2, 40, 0.35, 1.6)); d1, d2, i = worley(260); peb = ss(.42, .2, d1)*(R.random(260)[i] > .72)
h = 0.35*r+0.12*n01(g)+0.4*peb
c = mix(C(.17, .16, .155), C(.27, .25, .235), n01(spec(1.2))); c = mix(c, C(.36, .34, .31), peb*.7); c += (g > 2.6)[..., None]*.25; add(c, h, 7)
# 1 jungle floor
d1, d2, i = worley(900, 1, 1.7, spec(1.5)*.006, spec(1.5)*.006); t = R.random(900)[i]; leaf = ss(.75, .3, d1)
c = mix(C(.20, .165, .11), C(.33, .25, .14), t); c = mix(c, C(.24, .30, .12), (t > .55)*leaf); c = mix(c, C(.19, .27, .10), ss(-.2, 1.1, spec(1.5)))
h = .45*leaf*(.5+.5*t)+.35*n01(spec(1.1)); add(c, h, 8)
# 2 basalt cliff
wv = spec(1.7)*.02; d1, d2, i = worley(46, 1.6, .8, wv, spec(1.7)*.02); e1, e2, _ = worley(260, 1.4, .9, wv, 0*wv)
cr = ss(0, .16, d2-d1); cr2 = ss(0, .12, e2-e1); f = n01(spec(1.25))
h = .42*cr*(.45+.55*R.random(46)[i])+.16*cr2+.42*f
c = mix(C(.20, .185, .17), C(.40, .37, .33), f); c = mix(c, C(.42, .33, .23), ss(.4, 2, spec(1.5))*.5); c *= (.55+.45*cr)[..., None]; add(c, h, 11)
# 3 limestone: strata, solution pits, tidal streaks
wv = spec(1.8, 1, 60)*.028; st = np.abs(np.sin((v+wv)*np.pi*9))**.45; st2 = np.abs(np.sin((v+wv*1.3)*np.pi*31))**.6
d1, d2, _ = worley(420, 1, 1.5, spec(1.5)*.01, 0*u); pit = ss(.12, .5, d1); f = n01(spec(1.2)); streak = n01(spec(1.1, 2, 200, 3, .25))
h = .3*st+.12*st2+.22*pit+.36*f
c = mix(C(.50, .46, .40), C(.76, .71, .62), f); c = mix(c, C(.35, .32, .28), ss(.5, .85, streak)*.65); c = mix(c, C(.62, .49, .34), ss(.6, 2.2, spec(1.6))*.55); add(c, h, 10)
# 4 moss / ground cover
d1, d2, i = worley(1500, 1, 1, spec(1.4)*.008, spec(1.4)*.008); t = R.random(1500)[i]; cl = 1-np.clip(d1, 0, 1)
h = .5*cl+.4*n01(spec(1.4)); c = mix(C(.13, .20, .06), C(.34, .42, .14), np.clip(cl*.7+t*.3, 0, 1)); c = mix(c, C(.40, .38, .16), ss(.7, 2.2, spec(1.5))*.6); add(c, h, 8)
# 5 scoria
d1, d2, i = worley(1100, 1, 1, spec(1.4)*.01, spec(1.4)*.01); t = R.random(1100)[i]; cl = ss(.8, .15, d1)
h = .55*cl*(.4+.6*t)+.35*n01(spec(1.1)); c = mix(C(.17, .15, .145), C(.33, .23, .18), t); c = mix(c, C(.42, .25, .17), ss(.6, 2, spec(1.6))*.5); add(c, h, 10)
# 6 weathered timber (grain along v)
pl = np.floor(u*4); off = R.random(4)[pl.astype(int)]; gap = ss(0, .035, np.minimum((u*4) % 1, 1-(u*4) % 1)); gr = n01(spec(1.0, 2, 256, 1, 14))
h = .5*gap+.4*gr; c = mix(C(.25, .185, .13), C(.50, .40, .30), gr*.7+off*.3); c = mix(c, C(.44, .42, .39), ss(0, 2, spec(1.5))*.5); c *= (.4+.6*gap)[..., None]; add(c, h, 7)
# 7 bark
wv = spec(1.6)*.02; d1, d2, i = worley(170, 2.6, .7, wv, wv); cr = ss(0, .3, d2-d1); f = n01(spec(1.1, 1, 256, 1, 3))
h = .55*cr+.4*f; c = mix(C(.20, .16, .12), C(.43, .37, .29), f*.6+cr*.4); c = mix(c, C(.38, .42, .30), ss(.7, 2, spec(1.4))*.5); add(c, h, 10)
# 8 dragon scales: imbricated, keeled (tip toward +v)
nx, ny = 16, 16; best = np.zeros((S, S)); idx = np.zeros((S, S)); ex = u*nx; ey = v*ny
for dy in range(-1, 3):
    row = np.floor(ey)-dy; sh = (row % 2)*.5; cx = np.floor(ex-sh)
    for dx in (0, 1):
        lx = (ex-sh-cx-dx+.0); lx = lx-.0; px = lx-(.5 if dx == 0 else -.5); py = ey-row          # 0..~2 along the scale
        w = .62*np.sqrt(np.clip(1-((py-.35)/1.35)**2, 0, 1)); q = np.abs(px)/np.maximum(w, 1e-4)
        dome = np.clip(1-q**3, 0, 1)*(.32+.5*np.clip(py/1.7, 0, 1))+.10*np.exp(-(px/.05)**2)*(q < .9)
        ok = (py >= 0) & (py < 1.7) & (q < 1) & (dome > best); best = np.where(ok, dome, best); idx = np.where(ok, (row % ny)*nx+(cx+dx) % nx, idx)
t = R.random(nx*ny)[idx.astype(int)]; f = n01(spec(1.0)); h = best*.85+.1*f
c = np.ones((S, S, 3))*(.55+.25*t+.18*best+.08*(f-.5))[..., None]; add(c, h, 9)
# 9 timber shingles (courses run along v, down = +v)
nx, ny = 10, 8; row = np.floor(v*ny); ox = (R.random(ny)[row.astype(int) % ny]); cx = np.floor(u*nx+ox); lx = (u*nx+ox) % 1; ly = (v*ny) % 1
t = R.random((ny, nx+1))[row.astype(int) % ny, cx.astype(int) % nx]; gap = ss(0, .06, np.minimum(lx, 1-lx)); gr = n01(spec(.9, 2, 256, 1, 10))
h = gap*(.25+.5*ly)+.2*gr+.08*t; c = mix(C(.20, .165, .135), C(.43, .36, .29), t*.6+gr*.4); c = mix(c, C(.30, .34, .22), ss(.5, 1.8, spec(1.6))*.55); c *= (.45+.55*gap*(ss(0, .1, ly)*.5+.5))[..., None]; add(c, h, 9)
# 10 cloth weave
wv = np.sin(u*np.pi*2*64)*np.sin(v*np.pi*2*64); h = .5+.35*wv+.1*spec(1.2); c = np.ones((S, S, 3))*np.clip(.72+.12*wv+.05*spec(1.3), 0, 1)[..., None]; add(c, h, 3)
# 11 skin
d1, d2, _ = worley(3000); h = .5+.3*np.clip(d2-d1, 0, 1)+.12*spec(1.2)*.5; c = mix(C(.80, .76, .72), C(.92, .90, .88), n01(spec(1.5))); add(c, h, 2)
Image.fromarray((np.concatenate(cols)*255).astype(np.uint8)).save(OUT+'mat_color.webp', quality=90)
Image.fromarray((np.concatenate(nrms)*255).astype(np.uint8)).save(OUT+'mat_nrh.webp', quality=93)
print(len(cols), 'layers')

# --- cloud volume 64^3: R perlin-worley base, G worley detail fbm, B smooth noise
@njit(parallel=True)
def wor3(N, n, P):
    o = np.empty((N, N, N), np.float32)
    for a in prange(N):
        for b in range(N):
            for c in range(N):
                x, y, z = a/N*n, b/N*n, c/N*n; ix, iy, iz = int(x), int(y), int(z); m = 9.
                for i in range(-1, 2):
                    for j in range(-1, 2):
                        for k in range(-1, 2):
                            q = P[(ix+i) % n, (iy+j) % n, (iz+k) % n]; d = (ix+i+q[0]-x)**2+(iy+j+q[1]-y)**2+(iz+k+q[2]-z)**2
                            if d < m: m = d
                o[a, b, c] = 1-min(np.sqrt(m), 1)
    return o
N = 64; W = lambda n: wor3(N, n, R.random((n, n, n, 3)))
f = np.fft.fftfreq(N)*N; K = np.sqrt(f[:, None, None]**2+f[None, :, None]**2+f[None, None]**2); K[0, 0, 0] = 1
def p3(lo, hi, b): n = np.fft.ifftn(np.fft.fftn(R.normal(size=(N,)*3))*K**-b*(K >= lo)*(K <= hi)).real; return np.clip(n/n.std()*.2+.5, 0, 1)
w = .625*W(4)+.25*W(8)+.125*W(16); p = p3(2, 24, 2.2); base = np.clip(p*.62+w*.62-.1, 0, 1); base = (base-base.min())/np.ptp(base)
det = .6*W(6)+.27*W(12)+.13*W(24); vol = np.stack([base, det, p3(1, 6, 1.6)], -1)
Image.fromarray((vol.reshape(8, 8, N, N, 3).transpose(0, 2, 1, 3, 4).reshape(512, 512, 3)*255).astype(np.uint8)).save(OUT+'cloud.png', optimize=True)

# --- foliage atlas 2x2 (1024): broadleaf spray, fern, monstera-like bush leaf, grass tuft
SS = 2; T = 512*SS; atlas = Image.new('RGBA', (1024, 1024))
def leaf(d, x, y, a, L, w, col, rib=True, notch=0):
    t = np.linspace(0, 1, 26); wd = w*np.sin(np.pi*t**.75)**.9*(1-.25*t); dx, dy = np.cos(a), np.sin(a); bend = .12*L*np.sin(t*2)*R.choice([-1, 1])
    if notch: wd = wd*(1-.55*(np.sin(t*notch*np.pi)**8))
    cx = x+dx*L*t-dy*bend*t; cy = y+dy*L*t+dx*bend*t
    p = [(cx[i]-dy*wd[i], cy[i]+dx*wd[i]) for i in range(26)]; q = [(cx[i]+dy*wd[i], cy[i]-dx*wd[i]) for i in range(26)][::-1]; c2 = tuple(int(k*.83) for k in col)
    d.polygon(p+q, fill=col+(255,)); d.polygon(p+list(zip(cx, cy))[::-1], fill=c2+(255,))
    if rib:
        d.line(list(zip(cx, cy)), fill=tuple(min(255, int(k*1.35)) for k in col)+(255,), width=max(2, int(w*.09)))
        for i in range(4, 23, 3):
            for s in (-1, 1): d.line([(cx[i], cy[i]), (cx[i]+dx*w*.6+s*-dy*wd[i]*.85, cy[i]+dy*w*.6+s*dx*wd[i]*.85)], fill=tuple(min(255, int(k*1.13)) for k in col)+(255,), width=2)
def G(lo=.75, hi=1.2, base=(72, 98, 36)): k = R.uniform(lo, hi); y = R.uniform(-12, 14); return (int(base[0]*k+y), int(base[1]*k+y*.4), int(base[2]*k))
def tile(): im = Image.new('RGBA', (T, T), (60, 82, 30, 0)); return im, ImageDraw.Draw(im)
im, d = tile()
for k in range(7):
    a = -np.pi/2+(k-3)*.42+R.uniform(-.1, .1); L = T*R.uniform(.34, .5); x0, y0 = T/2, T*.93; pts = [(x0+np.cos(a)*L*t+R.normal()*3, y0+np.sin(a)*L*t*1.25) for t in np.linspace(0, 1, 9)]
    d.line(pts, fill=(74, 60, 38, 255), width=8)
    for j, (x, y) in enumerate(pts[2:]):
        for s in (-1, 1): leaf(d, x, y, a+s*R.uniform(.5, 1.1), T*R.uniform(.09, .15), T*R.uniform(.022, .034), G())
    leaf(d, *pts[-1], a, T*.14, T*.032, G(.95, 1.25))
A = [im]
im, d = tile()
for k in range(5):
    a0 = -np.pi/2+(k-2)*.5; x, y = T/2, T*.97; a = a0; n = 30; step = T*.031*(1-.08*abs(k-2))
    for j in range(n):
        a += (k-2)*.016; x += np.cos(a)*step; y += np.sin(a)*step; l = T*.15*np.sin(np.pi*min(1, (j+4)/(n+4)))**.8
        for s in (-1, 1): leaf(d, x, y, a+s*1.15, l, l*.11, G(.8, 1.25, (74, 108, 38)), False)
A.append(im); im, d = tile()
for k in range(9):
    a = -np.pi/2+(k-4)*.33+R.uniform(-.1, .1); L = T*R.uniform(.3, .5); x, y = T/2+np.cos(a)*L*.35, T*.97+np.sin(a)*L*.5; d.line([(T/2, T*.98), (x, y)], fill=(70, 88, 40, 255), width=7)
    leaf(d, x, y, a, L, L*.2, G(.8, 1.2, (62, 100, 40)), True, 7)
A.append(im); im, d = tile()
for k in range(70):
    x = T*(.5+R.normal()*.17); H = T*R.uniform(.45, .92); lean = R.normal()*T*.16; w = T*.007; t = np.linspace(0, 1, 12); g = R.uniform(0, 1); col = tuple(int(q) for q in np.array([92, 108, 42])*(1-g)+np.array([158, 138, 76])*g)
    xs = x+lean*t**2; ys = T-H*t; d.polygon([(xs[i]-w*(1-t[i]), ys[i]) for i in range(12)]+[(xs[i]+w*(1-t[i]), ys[i]) for i in range(12)][::-1], fill=col+(255,))
A.append(im)
for i, im in enumerate(A): atlas.paste(im.resize((512, 512), Image.LANCZOS), ((i % 2)*512, (i//2)*512))
a = np.array(atlas).astype(float); al = a[..., 3]; idx = nd.distance_transform_edt(al < 200, return_distances=False, return_indices=True); a[..., :3] = a[idx[0], idx[1], :3]   # bleed colour under alpha
Image.fromarray(a.astype(np.uint8)).save(OUT+'foliage.webp', lossless=True, exact=True)
p = np.concatenate([np.concatenate(cols[i:i+4], 1) for i in (0, 4, 8)]); Image.fromarray((p*255).astype(np.uint8)).resize((1024, 768)).save('/tmp/claude-0/s/983975061328/scratchpad/mats.png')
b = Image.new('RGB', (1024, 1024), (140, 160, 190)); b.paste(atlas, mask=atlas); b.resize((768, 768)).save('/tmp/claude-0/s/983975061328/scratchpad/leaf.png')
