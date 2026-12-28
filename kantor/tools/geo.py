"""Small mesh kit. A mesh is (P, N, UV, T): split vertices with their own normals, uv in metres with v along the
wood grain. x east, y north, z up."""
import numpy as np
from math import pi, cos, sin

class M:
    def __init__(s, P, N, UV, T): s.P = np.asarray(P, float); s.N = np.asarray(N, float); s.UV = np.asarray(UV, float); s.T = np.asarray(T, int).reshape(-1, 3)
    def xf(s, A):
        R = A[:3, :3]; P = s.P @ R.T + A[:3, 3]; N = s.N @ np.linalg.inv(R); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        return M(P, N, s.UV, s.T[:, ::-1] if np.linalg.det(R) < 0 else s.T)
    def off(s, u, v): return M(s.P, s.N, s.UV + [u, v], s.T)

def join(L):
    o = 0; P, N, U, T = [], [], [], []
    for m in L: P.append(m.P); N.append(m.N); U.append(m.UV); T.append(m.T + o); o += len(m.P)
    return M(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T))

def Tr(x=0, y=0, z=0): A = np.eye(4); A[:3, 3] = [x, y, z]; return A
def Rz(a): A = np.eye(4); c, s = cos(a), sin(a); A[:2, :2] = [[c, -s], [s, c]]; return A
def Rx(a): A = np.eye(4); c, s = cos(a), sin(a); A[1:3, 1:3] = [[c, -s], [s, c]]; return A
def Ry(a): A = np.eye(4); c, s = cos(a), sin(a); A[0, 0] = c; A[0, 2] = s; A[2, 0] = -s; A[2, 2] = c; return A
def Sc(x, y=None, z=None): A = np.eye(4); A[0, 0] = x; A[1, 1] = x if y is None else y; A[2, 2] = x if z is None else z; return A
D = pi / 180

def _quads(nu, nv, flip=False):
    i = np.arange(nu * nv).reshape(nv, nu); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    t = np.stack([a, b, c, a, c, d], -1).reshape(-1, 3); return t[:, ::-1] if flip else t

def box(sx, sy, sz, r=.004, k=1, g='z', faces='xXyYzZ'):
    """rounded box about the origin. faces: which sides to keep (lower case is the minus side)"""
    h = np.array([sx, sy, sz]) / 2; r = min(r, h.min() * .98); out = []
    for ax in range(3):
        p, q = [(1, 2), (2, 0), (0, 1)][ax]
        for s in (-1, 1):
            if 'xyz'[ax] not in faces and s < 0 or 'XYZ'[ax] not in faces and s > 0: continue
            def line(H):
                if r <= 0: return np.array([-H, H])
                a = np.tan(np.linspace(0, 45 * D, k + 1)); return np.concatenate([-(H - r) - r * a[::-1], (H - r) + r * a])
            lp, lq = line(h[p]), line(h[q]); A, B = np.meshgrid(lp, lq); C = np.zeros((A.size, 3)); C[:, p] = A.ravel(); C[:, q] = B.ravel(); C[:, ax] = s * h[ax]
            if r > 0:
                I = np.clip(C, -(h - r), h - r); n = C - I; n /= np.linalg.norm(n, axis=1, keepdims=True); P = I + n * r
            else: n = np.zeros_like(C); n[:, ax] = s; P = C
            gi = 'xyz'.index(g)
            if gi == ax: gi = p if h[p] >= h[q] else q
            o = q if gi == p else p
            out.append(M(P, n, np.stack([P[:, o] + P[:, ax] * .31, P[:, gi]], -1), _quads(len(lp), len(lq), s < 0)))
    return join(out)

def _split(P2, close, ang=38):
    """normals of a 2d outline, sharp corners doubled. returns points, normals, arc length"""
    P2 = np.asarray(P2, float); n = len(P2); seg = (np.roll(P2, -1, 0) - P2) if close else P2[1:] - P2[:-1]
    L = np.linalg.norm(seg, axis=1); d = seg / np.maximum(L[:, None], 1e-9); nn = np.stack([d[:, 1], -d[:, 0]], -1); o = []; run = []; arc = 0; cur = []
    m = len(seg)
    for i in range(n + (1 if close else 0)):
        j = i % n; a = nn[(i - 1) % m] if (close or i > 0) else None; b = nn[i % m] if (close or i < n - 1) else None
        if a is None or b is None or float(a @ b) > cos(ang * D):
            v = (0 if a is None else a) + (0 if b is None else b); v = v / np.linalg.norm(v)
            if close and i == 0 or i == 0: cur = [(P2[j], v, arc)]
            else: cur.append((P2[j], v, arc))
        else:
            if i > 0: cur.append((P2[j], a, arc)); run.append(cur)
            cur = [(P2[j], b, arc)]
        if i < m: arc += L[i]
    if len(cur) > 1: run.append(cur)
    return run

def lathe(prof, seg=24, a0=0, a1=2 * pi, ang=38):
    """prof: (r, z) from the bottom up on the outside"""
    out = []; A = np.linspace(a0, a1, seg + 1)
    for run in _split(prof, False, ang):
        p = np.array([q[0] for q in run]); n = np.array([q[1] for q in run]); s = np.array([q[2] for q in run]); R = max(p[:, 0].max(), .001)
        P = np.stack([np.outer(p[:, 0], np.cos(A)), np.outer(p[:, 0], np.sin(A)), np.outer(p[:, 1], np.ones(seg + 1))], -1).reshape(-1, 3)
        Nn = np.stack([np.outer(n[:, 0], np.cos(A)), np.outer(n[:, 0], np.sin(A)), np.outer(n[:, 1], np.ones(seg + 1))], -1).reshape(-1, 3)
        flat = abs(n[:, 1]).mean() > .8; UV = P[:, :2].copy() if flat else np.stack([np.outer(np.ones(len(p)), A * R), np.outer(s, np.ones(seg + 1))], -1).reshape(-1, 2)
        out.append(M(P, Nn, UV, _quads(seg + 1, len(p))))
    m = join(out); a, b, c = (m.P[m.T[:, i]] for i in range(3)); ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10; m.T = m.T[ok]; return m

def cyl(r, h, seg=20, r2=None, b=.002):
    r2 = r if r2 is None else r2; b = min(b, r * .45, r2 * .45, h * .45)
    return lathe([(0, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (0, h)] if b > 0 else [(0, 0), (r, 0), (r2, h), (0, h)], seg)

def prism(out, h, b=.003, g='x'):
    """2d outline (counter clockwise) raised to h, edges eased"""
    O = np.asarray(out, float); n = len(O); d = np.roll(O, -1, 0) - O; L = np.linalg.norm(d, axis=1); d = d / L[:, None]; nn = np.stack([d[:, 1], -d[:, 0]], -1); v = nn + np.roll(nn, 1, 0); v /= np.linalg.norm(v, axis=1, keepdims=True)
    I = O - v * b; s = np.concatenate([[0], np.cumsum(L)]); parts = []; c = O.mean(0)
    for z, up in ((0, -1), (h, 1)):
        P = np.concatenate([[[*c, z]], np.c_[I, np.full(n, z)]]); i = np.arange(n); T = np.stack([np.zeros(n, int), 1 + i, 1 + (i + 1) % n], -1); T = T if up > 0 else T[:, ::-1]
        parts.append(M(P, np.tile([0, 0, up], (n + 1, 1)), P[:, [1, 0]] if g == 'x' else P[:, :2], T))
    sharp = (nn * np.roll(nn, 1, 0)).sum(1) < cos(38 * D); w = np.array([[0, -1.], [.7, -.7], [.7, .7], [0, 1]]); zz = [0, b, h - b, h]
    for i in range(n):
        j = (i + 1) % n; na = nn[i] if sharp[i] else v[i]; nb = nn[i] if sharp[j] else v[j]; P, N, U = [], [], []
        for q in range(4):
            A, B = (I, I) if q in (0, 3) else (O, O)
            P += [[*A[i], zz[q]], [*B[j], zz[q]]]; k, z = [(.35, -.94), (.97, -.25), (.97, .25), (.35, .94)][q]; N += [[*(na * k), z], [*(nb * k), z]]; U += [[zz[q], s[i]], [zz[q], s[i + 1]]]
        parts.append(M(P, N, U, _quads(2, 4)))
    return join(parts)

def rrect(sx, sy, r, k=6):
    o = []
    for cx, cy, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for t in np.linspace(0, 90, k + 1): o.append((cx * (sx / 2 - r) + r * cos((a + t) * D), cy * (sy / 2 - r) + r * sin((a + t) * D)))
    return o
def disc(r, k=64): a = np.arange(k) * 2 * pi / k; return np.c_[r * np.cos(a), r * np.sin(a)]

def spline(pts, n, closed=False):
    p = np.asarray(pts, float); m = len(p); q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    S = m if closed else m - 1; t = np.linspace(0, S, n + 1)[:n if closed else None]; i = np.minimum(t.astype(int), S - 1); f = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

def tube(pts, r, seg=8, n=None, closed=False, up=None, sec=None, taper=None):
    """sweep. r: radius or (width, height). up fixes the roll. sec: own 2d section (counter clockwise)"""
    p = np.asarray(pts, float) if n is None else spline(pts, n, closed); m = len(p)
    d = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    if sec is None: a = np.arange(seg) * 2 * pi / seg; w, h = (r if np.ndim(r) else (r, r)); sec = np.c_[w * np.cos(a), h * np.sin(a)]; nor = np.c_[np.cos(a) / w, np.sin(a) / h]
    else: sec = np.asarray(sec, float); e = np.roll(sec, -1, 0) - np.roll(sec, 1, 0); nor = np.c_[e[:, 1], -e[:, 0]]
    nor /= np.linalg.norm(nor, axis=1, keepdims=True); K = len(sec); U = np.zeros_like(p); u = np.array(up if up is not None else ([0, 0, 1] if abs(d[0, 2]) < .9 else [1, 0, 0]), float)
    for i in range(m):
        if up is not None: u = np.array(up, float)
        u = u - d[i] * (u @ d[i]); u /= max(np.linalg.norm(u), 1e-9); U[i] = u
    S = np.cross(d, U); k = np.ones(m) if taper is None else np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(taper)), taper)
    idx = np.arange(K + 1) % K; P = (p[:, None] + S[:, None] * (sec[idx, 0] * k[:, None])[..., None] + U[:, None] * (sec[idx, 1] * k[:, None])[..., None]); Nn = S[:, None] * nor[idx, 0][None, :, None] + U[:, None] * nor[idx, 1][None, :, None]
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(p[1:] - p[:-1], axis=1))]); al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(sec, -1, 0) - sec, axis=1))])
    if closed: P = np.concatenate([P, P[:1]]); Nn = np.concatenate([Nn, Nn[:1]]); sl = np.append(sl, sl[-1] + np.linalg.norm(p[0] - p[-1])); m += 1
    UV = np.stack(np.broadcast_arrays(al[None], sl[:, None]), -1); out = [M(P.reshape(-1, 3), Nn.reshape(-1, 3), UV.reshape(-1, 2), _quads(K + 1, m, True))]
    if not closed:
        for i, s in ((0, -1), (m - 1, 1)):
            c = P[i, :K]; q = np.concatenate([[p[i]], c]); j = np.arange(K); T = np.stack([np.zeros(K, int), 1 + j, 1 + (j + 1) % K], -1); out.append(M(q, np.tile(d[i] * s, (K + 1, 1)), q[:, :2], T if s < 0 else T[:, ::-1]))
    return fix(join(out))

def fix(m):
    """turn every triangle the way its normals point"""
    a, b, c = (m.P[m.T[:, i]] for i in range(3)); f = np.cross(b - a, c - a); w = (f * (m.N[m.T].sum(1))).sum(1) < 0; m.T[w] = m.T[w][:, ::-1]; ok = np.linalg.norm(f, axis=1) > 1e-11; m.T = m.T[ok]; return m

def sheet(f, nu, nv, t=0):
    """surface f(u, v) -> xyz over 0..1, with thickness t behind it"""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = np.stack(np.broadcast_arrays(*f(u, v)), -1).astype(float)
    du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    lu = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); lv = np.concatenate([np.zeros((1, nu)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0); UV = np.stack([lu, lv], -1).reshape(-1, 2)
    A = M(P.reshape(-1, 3), n.reshape(-1, 3), UV, _quads(nu, nv)); 
    if not t: return fix(A)
    B = P - n * t; out = [A, M(B.reshape(-1, 3), -n.reshape(-1, 3), UV, _quads(nu, nv, True))]
    for e, g in ((P[0], B[0]), (P[-1], B[-1]), (P[:, 0], B[:, 0]), (P[:, -1], B[:, -1])):
        inn = P[nv // 2, nu // 2]; q = np.stack([e, g], 0); du = np.gradient(q, axis=1); nn = np.cross(du, (g - e)[None]); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9)
        if ((q - inn) * nn).sum() < 0: nn = -nn
        L = len(e); out.append(fix(M(q.reshape(-1, 3), nn.reshape(-1, 3), np.zeros((2 * L, 2)), _quads(L, 2))))
    return fix(join(out))

def cushion(sx, sy, sz, r=.05, puff=.015, k=4, sub=6, g='x'):
    """soft box, swollen on top and at the front"""
    m = box(sx, sy, sz, r, k, g); P = m.P
    # finer faces, so the swelling is smooth
    h = np.array([sx, sy, sz]) / 2; out = []
    for ax in range(3):
        p, q = [(1, 2), (2, 0), (0, 1)][ax]
        for s in (-1, 1):
            def line(H): a = np.tan(np.linspace(0, 45 * D, k + 1)); mid = np.linspace(-(H - r), H - r, sub + 1)[1:-1]; return np.concatenate([-(H - r) - r * a[::-1], mid, (H - r) + r * a])
            lp, lq = line(h[p]), line(h[q]); A, B = np.meshgrid(lp, lq); C = np.zeros((A.size, 3)); C[:, p] = A.ravel(); C[:, q] = B.ravel(); C[:, ax] = s * h[ax]
            I = np.clip(C, -(h - r), h - r); n = C - I; n /= np.linalg.norm(n, axis=1, keepdims=True); W = I + n * r
            f = np.prod([1 - np.abs(np.clip(W[:, i] / h[i], -1, 1)) ** 3 for i in (0, 1, 2) if i != ax], axis=0); W2 = W.copy(); W2[:, ax] += s * puff * f * (1 if ax != 2 or s > 0 else .2)
            G = W2.reshape(len(lq), len(lp), 3); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); nn = np.cross(du, dv) * s; nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9); nn = nn.reshape(-1, 3)
            e = (np.abs(C) >= h - r - 1e-6).sum(1) > 1; nn[e] = n[e]
            out.append(fix(M(W2, nn, np.stack([W[:, q], W[:, p]], -1) if 'xyz'[p] == g else np.stack([W[:, p], W[:, q]], -1), _quads(len(lp), len(lq), s < 0))))
    return join(out)

def fine(m, L):
    """cut every edge longer than L in half until none is left, so light kept per vertex has enough places to live.
    The rule looks only at the length of an edge, so neighbours always agree and no gaps open"""
    P, N, U, T = m.P, m.N, m.UV, m.T
    for _ in range(8):
        e = np.stack([np.linalg.norm(P[T[:, i]] - P[T[:, (i + 1) % 3]], axis=1) for i in range(3)], 1) > L
        if not e.any(): break
        k = e.sum(1); out = [T[k == 0]]; ed = np.sort(np.stack([T, np.roll(T, -1, 1)], -1)[e], 1); u, inv = np.unique(ed, axis=0, return_inverse=True); inv = inv.ravel(); mid = np.full(e.shape, -1); mid[e] = inv + len(P)
        n = N[u].sum(1); P = np.concatenate([P, P[u].mean(1)]); N = np.concatenate([N, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)]); U = np.concatenate([U, U[u].mean(1)])
        for i in range(3):
            j, l = (i + 1) % 3, (i + 2) % 3; f = (k == 1) & e[:, i]; a, b, c, q = T[f, i], T[f, j], T[f, l], mid[f, i]; out += [np.stack([a, q, c], 1), np.stack([q, b, c], 1)]
            f = (k == 2) & ~e[:, i]; a, b, c, q, r = T[f, i], T[f, j], T[f, l], mid[f, j], mid[f, l]; out += [np.stack([q, c, r], 1), np.stack([a, b, q], 1), np.stack([a, q, r], 1)]
        f = k == 3; a, b, c = T[f].T; q, r, s = mid[f].T; out += [np.stack(z, 1) for z in ((a, q, s), (q, b, r), (s, r, c), (q, r, s))]; T = np.concatenate(out)
    return M(P, N, U, T)
