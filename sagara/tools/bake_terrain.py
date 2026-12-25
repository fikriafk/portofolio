# 2x2 km heightfield: volcano, jungle plateau, waterfall cove, karst islands. Droplet erosion, then masks.
import numpy as np, sys
from numba import njit
from scipy import ndimage as nd
from PIL import Image
from common import *
N, CELL = 1024, 2.0
c = -1024+(np.arange(N)+0.5)*CELL
X, Z = np.meshgrid(c, c)            # row = z, col = x
O = np.zeros_like(X)
wx = X+fbm_v(X/170, O, Z/170, 4, 1)*110; wz = Z+fbm_v(X/170, O+9, Z/170, 4, 5)*110
def disc(x, z, r, sx=1, sz=1): return r-np.sqrt(((wx-x)/sx)**2+((wz-z)/sz)**2)
main = disc(230, -420, 470)
for a in [(470, -40, 300), (400, 270, 190), (-10, -230, 270), (620, -300, 280)]: main = smax(main, disc(*a), 90)
karst = smax(disc(-650, 430, 170), disc(-520, 560, 95), 50)
isle = disc(-600, -560, 120)
isle2 = disc(-60, 800, 85)
inland = np.maximum.reduce([main, karst, isle, isle2])
h_f = fbm_v(X/240, O, Z/240, 6, 20); h_r = ridged_v(X/310, O, Z/310, 5, 33)
# coast profile: beaches where cliff mask is low, sea cliffs where high
cl = ss(-0.12, 0.16, fbm_v(X/260, O+3, Z/260, 3, 44))
vill = np.exp(-(((X-270)/170)**2+((Z-270)/170)**2))
cl = cl*(1-np.clip(vill*1.6, 0, 1))
beach = 0.055*inland+ss(35, 200, inland)*(26+70*h_r+45*h_f)
cliff = 58*ss(0, 24, inland)+ss(24, 260, inland)*(35+70*h_r+45*h_f)
hm = np.where(main > 0, beach*(1-cl)+cliff*cl, 0)
hk = ss(0, 16, karst)*(62+45*h_r)+ss(20, 110, karst)*35
hi = ss(0, 18, isle)*(48+60*h_r)
hi2 = ss(0, 14, isle2)*(30+30*h_r)
h = np.where(main > 0, hm, 0)+np.where(karst > 0, hk, 0)+np.where(isle > 0, hi, 0)+np.where(isle2 > 0, hi2, 0)
# volcano
vx, vz = 230, -470
r = np.hypot(X-vx, Z-vz)*(1+0.10*fbm_v(X/150, O+5, Z/150, 3, 60)); ang = np.arctan2(Z-vz, X-vx)
cone = 455*np.clip(1-r/620, 0, 1)**1.75
gul = ridged_v(np.cos(ang)*3.2, r/420, np.sin(ang)*3.2, 4, 70)
cone *= 1-0.22*gul*ss(30, 200, r)*ss(600, 250, r)
crater = 62; cone = np.where(r < crater*1.3, np.minimum(cone, 352+0.9*(r-crater*0.45)+8*fbm_v(X/20, O, Z/20, 3, 3)), cone)
h = smax(h, cone*(inland > 0)*ss(0, 60, inland)+h*0.35, 30)*(inland > 0)
# sea floor
out = np.maximum(-inland, 0)
sea = -0.4-0.05*out-0.0009*np.minimum(out, 190)**2*0.6+2.2*fbm_v(X/60, O, Z/60, 4, 80)*ss(0, 50, out)
lag = np.exp(-(((X-130)/170)**2+((Z-300)/150)**2)); sea = sea*(1-lag)+lag*np.maximum(sea, -3.2-0.4*fbm_v(X/30, O, Z/30, 3, 81))
sea = np.maximum(sea, -46)
h = np.where(inland > 0, h, sea)

@njit
def erode(h, n, seed):
    np.random.seed(seed); N = h.shape[0]; flow = np.zeros_like(h)
    for _ in range(n):
        x = np.random.random()*(N-3)+1; y = np.random.random()*(N-3)+1
        if h[int(y), int(x)] < 1: continue
        dx = dy = 0.0; v = 1.0; w = 1.0; s = 0.0
        for k in range(90):
            i, j = int(y), int(x); u, t = x-j, y-i
            a, b, c, d = h[i, j], h[i, j+1], h[i+1, j], h[i+1, j+1]
            gx = (b-a)*(1-t)+(d-c)*t; gy = (c-a)*(1-u)+(d-b)*u; h0 = a*(1-u)*(1-t)+b*u*(1-t)+c*(1-u)*t+d*u*t
            dx = dx*0.15-gx*0.85; dy = dy*0.15-gy*0.85; L = np.sqrt(dx*dx+dy*dy)
            if L < 1e-6: break
            dx /= L; dy /= L; nx, ny = x+dx, y+dy
            if nx < 1 or ny < 1 or nx > N-3 or ny > N-3: break
            ii, jj = int(ny), int(nx); uu, tt = nx-jj, ny-ii
            h1 = h[ii, jj]*(1-uu)*(1-tt)+h[ii, jj+1]*uu*(1-tt)+h[ii+1, jj]*(1-uu)*tt+h[ii+1, jj+1]*uu*tt
            dh = h1-h0; cap = max(-dh, 0.02)*v*w*5
            if s > cap or dh > 0:
                e = min(dh, s) if dh > 0 else (s-cap)*0.25
                s -= e
            else:
                e = -min((cap-s)*0.28, -dh*0.9); s -= e
            h[i, j] += e*(1-u)*(1-t); h[i, j+1] += e*u*(1-t); h[i+1, j] += e*(1-u)*t; h[i+1, j+1] += e*u*t
            flow[i, j] += w; v = np.sqrt(max(v*v-dh*0.4, 0.01)); w *= 0.985; x, y = nx, ny
            if h1 < 0.3: break
    return flow
h0 = h.copy(); h = h.astype(np.float64); flow = erode(h, 420000, 3)
k0 = ss(3, 26, h0); h = h*k0+(h0*0.7+h*0.3)*(1-k0)
h = nd.gaussian_filter(h, 0.55)
# waterfall: river on plateau -> lip -> cove open to the west
def seg(px, pz, qx, qz):
    ex, ez = qx-px, qz-pz; t = np.clip(((X-px)*ex+(Z-pz)*ez)/(ex*ex+ez*ez), 0, 1); return np.hypot(X-px-ex*t, Z-pz-ez*t), t
LIP = (-62., -128.); 
jag = 9*fbm_v(X/26, O, Z/26, 4, 90)
rim = np.hypot(X+40, Z+128)
plateau = 104+7*fbm_v(X/50, O, Z/50, 4, 91)
pm = ss(190, 105, np.hypot(X-20, Z+150)+jag)
h = h*(1-pm)+np.maximum(plateau, h*0.75+20)*pm
d1, _ = seg(-118, -118, -330, -70); cove = np.minimum(np.hypot(X+118, Z+124)-54, d1-44-0.12*np.maximum(-118-X, 0))+jag*0.9
floor = -2.4-0.018*np.maximum(-118-X, 0)-1.2*np.abs(fbm_v(X/14, O, Z/14, 3, 92))
k = ss(0, 11, cove); talus = ss(0, 30, cove+16)
h = np.where(cove < 11, floor*(1-k)+h*k, h)
h = np.where((cove < 0) & (h < 0), h+np.clip((cove+9)/9, 0, 1)**2*4.5, h)
d2, t2 = seg(LIP[0]-2, LIP[1], 95, -205); ch = ss(13, 3, d2)*(cove > 8)
h = h*(1-ch)+np.minimum(h, 99.5+t2*13)*ch
# landing meadow + village beach
def flat(h, x, z, r, y, rr):
    w = ss(rr, r, np.hypot(X-x, Z-z)); return h*(1-w)+(y+0.35*fbm_v(X/11, O, Z/11, 3, 95))*w
jb = 22*fbm_v(X/60, O, Z/60, 4, 96)
db = np.hypot((X-280)/1.0, (Z-300)/1.25)+jb                    # black-sand bay: gentle ramp out of the lagoon
ramp = np.clip((X-205+jb)*0.062, -3.2, 6.5)+0.3*fbm_v(X/9, O, Z/9, 3, 95)
wb = ss(120, 62, db); h = h*(1-wb)+ramp*wb
h = h.astype(np.float32)
# masks
gz, gx = np.gradient(h, CELL); slope = np.hypot(gx, gz)
land = h > 0
sd = nd.distance_transform_edt(~land)*CELL-nd.distance_transform_edt(land)*CELL    # + in water
fl = np.clip(np.log1p(nd.gaussian_filter(flow, 0.8))/np.log(140), 0, 1)
fl = np.maximum(fl, ch)
ao = np.zeros_like(h)
for s, w in [(3, .4), (9, .35), (28, .25)]: ao += w*np.clip((nd.gaussian_filter(h, s)-h)/(s*CELL*0.55), -1, 1)
ao = np.clip(1-0.75*np.maximum(ao, 0), 0, 1)
np.savez('/tmp/sagara_terrain.npz', h=h, sd=sd, flow=fl, ao=ao, slope=slope)
q = np.clip((h+64)/576*65535, 0, 65535).astype(np.uint16)
Image.fromarray(np.dstack([q >> 8, q & 255, np.clip(fl*255, 0, 255).astype(np.uint16)]).astype(np.uint8)).save('public/baked/height.png', optimize=True)
Image.fromarray(np.dstack([np.clip(sd+128, 0, 255), ao*255, np.clip(slope*90, 0, 255)]).astype(np.uint8)).save('public/baked/masks.png', optimize=True)
print('max', h.max(), 'land', land.mean(), 'spawn', h[int((318+1024)/2), int((262+1024)/2)])
# preview hillshade, sun WNW low
L = np.array([-.75, .42, -.5]); L /= np.linalg.norm(L)
n = np.dstack([-gx, np.ones_like(h), -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True)
sh = np.clip((n@L), 0, 1)*0.85+0.15
col = np.where((h > 0)[..., None], np.dstack([sh*200, sh*200, sh*170]), np.dstack([20+0*h, 90+h*1.5, 120+h*1.5]))
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save('/tmp/claude-0/s/983975061328/scratchpad/hill.png')
