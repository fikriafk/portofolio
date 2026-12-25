import numpy as np
from numba import njit, prange
rng = np.random.default_rng(7)

@njit(cache=True)
def _h(i, j, k, s):
    n = (i*374761393 + j*668265263 + k*2147483647 + s*1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 15)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 16777215.0

@njit(cache=True)
def vnoise(x, y, z, s=0):
    """gradient-ish quintic value noise in [-1,1]"""
    ix, iy, iz = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    fx, fy, fz = x-ix, y-iy, z-iz
    u = fx*fx*fx*(fx*(fx*6-15)+10); v = fy*fy*fy*(fy*(fy*6-15)+10); w = fz*fz*fz*(fz*(fz*6-15)+10)
    r = 0.0
    for a in range(2):
        for b in range(2):
            for c in range(2):
                r += (u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)*_h(ix+a, iy+b, iz+c, s)
    return r*2-1

@njit(cache=True)
def fbm(x, y, z, o, s=0):
    a, r = 0.5, 0.0
    for i in range(o):
        r += a*vnoise(x, y, z, s+i); x = x*2.03+17.1; y = y*2.03+9.2; z = z*2.03+3.7; a *= 0.5
    return r

@njit(cache=True)
def ridged(x, y, z, o, s=0):
    a, r = 0.5, 0.0; x, z = 0.8*x-0.6*z, 0.6*x+0.8*z
    for i in range(o):
        n = 1-abs(vnoise(x, y, z, s+i)); r += a*n*n; x, z = 1.66*x-1.24*z+11.3, 1.24*x+1.66*z+1.7; y = y*2.07+5.9; a *= 0.5
    return r

@njit(parallel=True, cache=True)
def fbm_v(x, y, z, o, s):
    out = np.empty(x.shape, np.float32); X=x.ravel(); Y=y.ravel(); Z=z.ravel(); O=out.ravel()
    for i in prange(X.size): O[i] = fbm(X[i], Y[i], Z[i], o, s)
    return O.reshape(x.shape)

@njit(parallel=True, cache=True)
def ridged_v(x, y, z, o, s):
    out = np.empty(x.shape, np.float32); X=x.ravel(); Y=y.ravel(); Z=z.ravel(); O=out.ravel()
    for i in prange(X.size): O[i] = ridged(X[i], Y[i], Z[i], o, s)
    return O.reshape(x.shape)

def ss(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def smin(a, b, k):
    h = np.clip(0.5+0.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
