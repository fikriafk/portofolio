"""Tiling surface textures, all generated. Writes public/tex/<layer>_c.webp (colour, around neutral so the
game can tint it) and _n.webp (normal x, normal y, roughness)."""
import numpy as np, sys, os
from PIL import Image
N = 1024
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'tex')
fx = np.fft.fftfreq(N)[None, :] * N; fy = np.fft.fftfreq(N)[:, None] * N

def noise(seed, lo, hi, ax=1.0, ay=1.0, slope=1.0):
    """tiling noise between lo and hi cycles per tile; ax, ay > 1 stretch it along that axis"""
    r = np.random.default_rng(seed); f = np.hypot(fx * ax, fy * ay); f[0, 0] = 1e-6
    a = np.where((f >= lo) & (f <= hi), f ** -slope, 0); a[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real
    return n / n.std()

def at(img, x, y):
    """bilinear, wrapping"""
    x = np.mod(x, N); y = np.mod(y, N); i = np.floor(x).astype(int); j = np.floor(y).astype(int); u = x - i; v = y - j
    i %= N; j %= N; a = (i + 1) % N; b = (j + 1) % N
    return img[j, i] * (1 - u) * (1 - v) + img[j, a] * u * (1 - v) + img[b, i] * (1 - u) * v + img[b, a] * u * v

def save(name, col, h, rough, strength):
    col = np.clip(col, 0, 1); d = np.random.default_rng(1).random((N, N, 3)) - .5
    Image.fromarray(np.uint8(np.clip(col * 255 + d + .5, 0, 255))).save(f'{OUT}/{name}_c.webp', quality=88, method=6)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    l = np.sqrt(dx * dx + dy * dy + 1); n = np.stack([-dx / l * .5 + .5, -dy / l * .5 + .5, np.broadcast_to(rough, h.shape)], -1)
    Image.fromarray(np.uint8(np.clip(n * 255 + .5, 0, 255))).save(f'{OUT}/{name}_n.webp', quality=90, method=6)
    os.makedirs(f'{OUT}/s', exist_ok=True)      # half size, for phones
    for s in 'cn': Image.open(f'{OUT}/{name}_{s}.webp').resize((N // 2, N // 2), Image.BOX).save(f'{OUT}/s/{name}_{s}.webp', quality=88, method=6)

rgb = lambda *c: np.array(c, float)[None, None, :] / 255
X, Y = np.meshgrid(np.arange(N), np.arange(N)); U = X / N; V = Y / N
S = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

def grain(seed, rings, wav, fine=1.0):
    """long grain along y. returns tone about 0 and pores 0..1"""
    w = noise(seed, 1, 14, 1.6, 14, 1.4) * wav; t = (U * rings + w) * 2 * np.pi
    ring = (np.sin(t) * .5 + .5) ** 1.7 + .35 * np.sin(t * 2.0 + noise(seed + 3, 1, 9, 1, 10) * .8)
    streak = noise(seed + 1, 8, 260, 1, 34, .55); pore = noise(seed + 2, 40, 500, 1, 16, .1)
    fleck = noise(seed + 4, 2, 40, 1, 7, 1.0)
    return (ring - .45) * .5 + streak * .22 * fine + fleck * .16, S(.9, 2.4, pore)

def flat():
    n = noise(1, 60, 500, slope=.2); save('flat', np.ones((N, N, 3)) * (.985 + .006 * n[..., None]), n, .5 + n * .02, .12)

def floor():
    # planks run along y: 12 across, each two long, staggered. 2.4 m a tile
    P = 12; pw = N / P; col = np.zeros((N, N, 3)); h = np.zeros((N, N)); r = np.random.default_rng(5); rough = np.zeros((N, N))
    g, p = grain(11, 5, 1.5); g2, p2 = grain(17, 3, 2.2); base = rgb(229, 212, 186)
    for i in range(P):
        x0 = int(round(i * pw)); x1 = int(round((i + 1) * pw)); off = [0, .52, .24, .76][i % 4] * N + r.uniform(-30, 30)
        for k in range(2):
            y = np.mod(Y[:, x0:x1] - off, N); m = (y >= k * N / 2) & (y < (k + 1) * N / 2); sx, sy = r.uniform(0, N, 2)
            src, por = (g, p) if r.random() < .6 else (g2, p2)
            t = at(src, X[:, x0:x1] * .55 + sx, Y[:, x0:x1] + sy); q = at(por, X[:, x0:x1] + sx, Y[:, x0:x1] + sy)
            tone = 1 + r.normal(0, .024); warm = r.normal(0, .012)
            c = base * tone * (1 + np.array([warm, 0, -warm * 1.6])[None, None]) * (1 - t[..., None] * np.array([.040, .056, .082])) * (1 - .07 * q[..., None])
            ex = np.minimum(X[:, x0:x1] - x0, x1 - 1 - X[:, x0:x1]); yy = y - k * N / 2; ey = np.minimum(yy, N / 2 - 1 - yy)
            gap = np.maximum(1 - S(0, 1.6, ex), 1 - S(0, 1.4, ey)); c = c * (1 - .20 * gap[..., None])
            hh = -1.6 * gap - .10 * q + t * .05; ro = .40 + .05 * q + .03 * t + .3 * gap
            col[:, x0:x1][m] = c[m]; h[:, x0:x1][m] = hh[m]; rough[:, x0:x1][m] = ro[m]
    col *= (1 + .018 * noise(23, 1, 5)[..., None]); save('floor', col, h, rough + .025 * noise(24, 2, 30), 1.0)

def wood(name, seed, rings, wav, dark, gl):
    g, p = grain(seed, rings, wav); c = np.ones((N, N, 3)) * .80
    c = c * (1 - g[..., None] * np.array([.15, .20, .25]) * dark) * (1 - .20 * p[..., None] * dark)
    c *= (1 + .03 * noise(seed + 9, 1, 4, 1, 3)[..., None]); save(name, c, g * .12 - p * .3, gl + .07 * p + .04 * g, .9)

def leather():
    # pebbles: cells from many points, distance to the nearest edge
    r = np.random.default_rng(31); K = 74; pts = (np.stack(np.meshgrid(np.arange(K), np.arange(K)), -1).reshape(-1, 2) + r.uniform(.08, .92, (K * K, 2))) * N / K
    from collections import defaultdict
    d1 = np.full((N, N), 1e9); d2 = np.full((N, N), 1e9); cs = N / K; gi = (X / cs).astype(int); gj = (Y / cs).astype(int); P = pts.reshape(K, K, 2)
    for dj in range(-2, 3):
        for di in range(-2, 3):
            q = P[(gj + dj) % K, (gi + di) % K]; ddx = np.abs(X - q[..., 0]); ddx = np.minimum(ddx, N - ddx); ddy = np.abs(Y - q[..., 1]); ddy = np.minimum(ddy, N - ddy)
            d = np.hypot(ddx, ddy); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    e = S(0, 5.5, d2 - d1); mott = noise(33, 1, 12, slope=1.1) * .34; fold = noise(34, 2, 20, 3, 1, 1.3)
    t = .80 + .085 * mott + .05 * fold; c = t[..., None] * np.array([1, .985 - .02, .95]) * (1 - .16 * (1 - e[..., None]))
    c = c + np.clip(mott, 0, 3)[..., None] * np.array([.035, .016, .004]); save('leather', c, e * 1.0 + fold * .25, .47 + .06 * mott + .12 * (1 - e), .75)

def fabric():
    a = noise(41, 90, 420, slope=.1); b = noise(42, 2, 30, slope=1); f = noise(43, 60, 500, 1, 5, .2) + noise(44, 60, 500, 5, 1, .2)
    t = .80 + .035 * a + .018 * b + .022 * f; save('fabric', t[..., None] * np.ones(3), a * .5 + f * .35, .93 + .02 * a, .7)

def mesh():
    k = 64; u = np.mod(X, N // k) / (N // k); v = np.mod(Y + (X // (N // k) % 2) * (N // k) / 2, N // k) / (N // k)
    hole = 1 - S(.18, .36, np.hypot(u - .5, v - .5)); t = .86 - .62 * hole; save('mesh', t[..., None] * np.ones(3), -hole, .72 + .2 * hole, .9)

def quartz():
    a = noise(51, 1, 8, slope=1.6); s = S(1.9, 2.6, noise(52, 90, 420, slope=0)); s2 = S(2.1, 2.7, noise(53, 90, 420, slope=0))
    t = .925 + .010 * a - .07 * s + .05 * s2; save('quartz', t[..., None] * np.array([1, .995, .98]), a * .02, .24 + .02 * a, .2)

def plaster():
    a = noise(61, 12, 120, slope=.7); b = noise(62, 1, 6, slope=1.5); t = .97 + .006 * b + .004 * a
    save('plaster', t[..., None] * np.ones(3), a * .5, .82 + .02 * a, .28)

def ceiling():
    # panels 0.6 m wide, 2.4 m long, small fissures
    a = noise(71, 60, 400, slope=.25); pit = S(1.8, 2.8, noise(72, 40, 260, slope=.2)); w = N / 4
    ex = np.minimum(np.mod(X, w), w - np.mod(X, w)); yy = np.mod(Y + (X // w % 2) * N / 2, N); ey = np.minimum(yy, N - yy); g = np.maximum(1 - S(.4, 2.6, ex), 1 - S(.4, 2.6, ey))
    t = (.97 + .008 * a - .05 * pit) * (1 - .34 * g); save('ceiling', t[..., None] * np.ones(3), -g * 1.5 - pit * .4 + a * .1, .93, .6)

def carpet():
    a = noise(81, 120, 480, slope=0); b = noise(82, 2, 40, slope=.9); k = noise(83, 20, 200, 1, 3, .4)
    t = .74 + .13 * a * .8 + .06 * b + .04 * k; save('carpet', t[..., None] * np.array([1, 1, 1.01]), a * .9, .97, .9)

def rug():
    # rag rug: chunky weft rows across x in mixed scraps
    r = np.random.default_rng(91); rows = 46; rh = N / rows; j = (Y / rh).astype(int); c = np.zeros((N, N, 3)); h = np.zeros((N, N))
    pal = np.array([[26, 24, 23], [38, 35, 33], [58, 52, 47], [172, 164, 152], [205, 198, 186], [96, 86, 76]]) / 255; pr = [.32, .24, .12, .13, .10, .09]
    wob = noise(92, 2, 30, slope=.8) * 1.6; v = np.mod(Y + wob, rh) / rh; jj = np.floor((Y + wob) / rh).astype(int) % rows
    seg = np.zeros((rows, N), int)
    for q in range(rows):
        x = r.integers(0, N); left = N
        while left > 0:
            L = int(r.uniform(90, 420)); L = min(L, left); i = r.choice(6, p=pr); seg[q, np.arange(x, x + L) % N] = i; x += L; left -= L
    c = pal[seg[jj, X]]; bump = np.sin(v * np.pi) ** .6; tw = noise(93, 30, 300, 2, 1, .3)
    c = c * (.45 + .6 * bump[..., None]) * (1 + .10 * tw[..., None]); save('rug', c, bump * 3 + tw * .4, .95, 1.1)

def linen():
    a = noise(95, 100, 500, 1, 22, .1); b = noise(96, 100, 500, 22, 1, .1); t = .955 + .022 * a + .022 * b
    save('linen', t[..., None] * np.ones(3), a * .5 + b * .5, .92, .4)

JOBS = dict(flat=flat, floor=floor, walnut=lambda: wood('walnut', 101, 9, .9, 1.15, .42), teak=lambda: wood('teak', 121, 4.0, 1.6, 1.0, .34), oak=lambda: wood('oak', 143, 6.0, 1.3, .62, .42),
    leather=leather, fabric=fabric, mesh=mesh, quartz=quartz, plaster=plaster, ceiling=ceiling, carpet=carpet, rug=rug, linen=linen)
for k in (sys.argv[1:] or JOBS): JOBS[k]()
