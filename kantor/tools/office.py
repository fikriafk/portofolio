"""The plan. x east, y north, z up, metres. Fills W with everything that stands in the office."""
from things import *
import json
W = dict(lm=[], vc=[], dyn={}, obj=[], col=[], seat=[], use=[], lamp=[], sky=[])
def put(part, kind='vc'): W[kind].extend(part)
def lm(*L): W['lm'].extend(L)
def vc(*L): W['vc'].extend(L)
def col(x, y, sx, sy, z0=0, z1=3, a=0, sit=0): W['col'].append([round(float(v), 3) for v in (x, y, sx / 2, sy / 2, a, z0, z1)] + [sit])
def mesh_(name, part):
    if name not in W['dyn']: W['dyn'][name] = part
    return name
def obj(t, m, x, y, z=0, a=0, **k): W['obj'].append(dict(t=t, m=m, x=round(float(x), 3), y=round(float(y), 3), z=round(float(z), 3), a=round(float(a), 4), **k)); return W['obj'][-1]
def seat(x, y, z, a, t='seat', **k): W['seat'].append(dict(x=round(x, 3), y=round(y, 3), z=z, a=round(a, 4), t=t, **k))
def use(t, x, y, z, r=.35, **k): W['use'].append(dict(t=t, x=round(x, 3), y=round(y, 3), z=round(z, 3), r=r, **k))
def slab(x0, x1, y0, y1, z0, z1, k, faces, g='y', r=0): return (box(x1 - x0, y1 - y0, z1 - z0, r, 1, g, faces).xf(Tr((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), k)
# flat surfaces that carry a laid pattern keep world coordinates, so that planks and panels run on from room to room
def world(m, sx=1): return M(m.P, m.N, m.P[:, :2] * [sx, 1], m.T)
def flo(x0, x1, y0, y1, k='floor'): lm((world(slab(x0, x1, y0, y1, -.1, 0, k, 'Z')[0]), k))
def cei(x0, x1, y0, y1, z, k='ceil'): lm((world(slab(x0, x1, y0, y1, z, z + .1, k, 'z')[0]), k))
def wall(x0, x1, y0, y1, k, faces, z0=0, z1=3.3, c=True):
    lm(slab(x0, x1, y0, y1, z0, z1, k, faces, 'z'))
    if c: col((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z0, z1)
R = np.random.default_rng(20)
H, HP = 2.85, 3.25       # ceiling, and the higher strip along the windows
E = pi / 2; N0 = 0.0     # facing: angle a turns +y

# ================================================================== shell
flo(0, 8.6, 0, 6.4); flo(8.6, 19, 0, 17.2); flo(11.8, 19, 17.2, 22); flo(8.7, 11.7, 17.3, 21.9); flo(11.8, 13.6, 22, 30); flo(13.65, 15.5, 22.1, 30, 'carpet'); flo(8.8, 19, 30, 38, 'carpet')
cei(0, 8.6, 1.5, 6.4, H); cei(8.6, 17.7, 1.5, 17.2, H); cei(11.8, 17.7, 17.2, 22, H); cei(8.7, 11.7, 17.3, 21.9, 2.7); cei(11.8, 13.6, 22, 30, 2.65); cei(13.65, 15.5, 22.1, 30, 2.4); cei(8.8, 19, 30, 38, 2.8)
cei(0, 19, 0, 1.5, HP, 'ceilp'); cei(17.7, 19, 1.5, 22, HP, 'ceilp'); lm(slab(0, 17.7, 1.5, 1.6, H, HP, 'ceilp', 'y')); lm(slab(17.7, 17.8, 1.5, 22, H, HP, 'ceilp', 'X'))
wall(-.2, 0, 0, 6.4, 'warm', 'X'); wall(0, 8.6, 6.4, 6.6, 'wall', 'y'); lm(slab(8.5, 8.6, 6.4, 6.6, 0, 3.3, 'wall', 'X', 'z')); wall(8.4, 8.6, 6.6, 17.2, 'wall', 'X')
wall(8.6, 11.8, 17.2, 17.3, 'wall', 'yY'); wall(11.7, 11.8, 17.2, 17.62, 'wall', 'xXy'); wall(11.7, 11.8, 18.58, 23.4, 'wall', 'xX'); lm(slab(11.7, 11.8, 17.62, 18.58, 2.2, 3.3, 'wall', 'xXz', 'z'))   # the room behind the first door
wall(8.6, 8.7, 17.3, 21.9, 'wall', 'X'); wall(8.6, 11.7, 21.9, 22, 'wall', 'y'); lm(slab(11.7, 11.8, 23.4, 24.36, 2.2, 2.7, 'wall', 'X', 'z')); wall(11.7, 11.8, 24.36, 30, 'wall', 'X', z1=2.7); wall(8.8, 11.8, 29.9, 30, 'wall', 'Y'); lm(slab(11.7, 11.8, 29.9, 30, 0, 2.7, 'wall', 'XY', 'z'))
wall(13.6, 16.4, 21.9, 22.05, 'beige', 'xXy'); wall(16.4, 16.55, 21.9, 22.05, 'wall', 'y'); wall(17.55, 19, 21.9, 22.05, 'wall', 'y'); lm(slab(16.55, 17.55, 21.9, 22.05, 2.2, 3.3, 'wall', 'yz', 'z')); lm(slab(11.8, 13.6, 21.95, 22.05, 2.65, 3.3, 'wall', 'yz', 'z'))
wall(8.7, 8.8, 30, 38, 'wall', 'X'); wall(15.5, 15.65, 22, 30, 'olive', 'x', z1=2.45); wall(15.5, 19, 29.9, 30, 'wall', 'Y'); wall(13.6, 15.5, 29.9, 30, 'beech', 'Y', z1=2.8)
wall(8.8, 19, 38, 38.1, 'wall', 'y'); 
# skirting
for a in ((.0, 0, 0, 1.2, .012, 6.4 - 1.2, 1), ): pass
for x0, x1, y0, y1 in ((8.6, 8.612, 6.6, 17.2), (8.6, 11.8, 17.188, 17.2), (11.8, 11.812, 18.6, 23.38), (11.8, 11.812, 24.38, 30), (0, 2.7, .0, .012), (13.6, 16.4, 21.888, 21.9), (17.6, 19, 21.888, 21.9)): vc(slab(x0, x1, y0, y1, 0, .07, 'blackm' if x0 > 8.65 and y0 > 17 else 'white', 'xXyYZ'))

# ------------------------------------------------------------------ window walls
def windows(axis, spans, piers, z0=.42, z1=3.2, tr=.98):
    """axis s: the south wall at y = 0, axis e: the east wall at x = 19"""
    def T(x0, x1, d0, d1, a, b, k, f='xXyYzZ', r=0, fn=lm):
        if axis == 's': fn(slab(x0, x1, -d1, -d0, a, b, k, f, 'z', r))
        else: fn(slab(19 + d0, 19 + d1, x0, x1, a, b, k, f, 'z', r))
    for a, b, k in piers:
        T(a, b, 0, .25, 0, 3.3, k, 'xXY' if axis == 's' else 'yYx')
        if axis == 's': col((a + b) / 2, -.12, b - a, .25)
        else: col(19.12, (a + b) / 2, .25, b - a)
    for a, b in spans:
        T(a, b, 0, .25, 0, z0, 'pier', 'YZ' if axis == 's' else 'xZ'); T(a, b, 0, .25, z1, 3.3, 'pier', 'Yz' if axis == 's' else 'xz')
        for u, v, c, d in ((a, a + .05, z0, z1), (b - .05, b, z0, z1), (a, b, z0, z0 + .05), (a, b, z1 - .05, z1), (a, b, tr, tr + .05)): T(u, v, .08, .16, c, d, 'alu', 'xXyYzZ', .004, vc)
        T(a, b, .115, .121, z0, z1, 'glass', 'Y' if axis == 's' else 'x', fn=vc)
        if axis == 's': col((a + b) / 2, -.12, b - a, .25); W['sky'].append(['s', a, b, z0, z1])
        else: col(19.12, (a + b) / 2, .25, b - a); W['sky'].append(['e', a, b, z0, z1])
S = [(.35, 1.55), (1.6, 2.75), (4.1, 5.0), (5.4, 6.7), (6.75, 8.5), (8.55, 10.4), (11.55, 13.2), (13.45, 15.1), (15.35, 17.0), (17.25, 18.75)]
windows('s', S, [(0, .35, 'wall'), (1.55, 1.6, 'pier'), (2.75, 4.1, 'pink'), (5.0, 5.4, 'bluegrey'), (6.7, 6.75, 'alu'), (8.5, 8.55, 'alu'), (10.4, 11.55, 'greencab'), (13.2, 13.45, 'pier'), (15.1, 15.35, 'pier'), (17.0, 17.25, 'pier'), (18.75, 19, 'pier')])
EW = [(.3 + i * 1.8, .3 + i * 1.8 + 1.5) for i in range(12)]; EB = [(30.5 + i * 1.9, 30.5 + i * 1.9 + 1.6) for i in range(4)]
windows('e', EW, [(0, .3, 'pier')] + [(b, b + .3, 'pier') for a, b in EW]); windows('e', EB, [(30, 30.5, 'pier')] + [(b, b + .3, 'pier') for a, b in EB])
wall(2.75, 4.1, 0, .42, 'pink', 'xXY'); wall(10.4, 11.55, 0, .55, 'greencab', 'xXY')
# blinds: rolled cloth, moved by the player. drawn 1 m tall and stretched
def blind(w): return P((flip2(sheet(lambda u, v: ((u - .5) * w, 0 * u + .0, -v), 2, 9)), 'blind'), bx(0, 0, -1.012, w, .014, .024, 'white', .004))
for i, (a, b) in enumerate(S):
    if a > 11: obj('blind', mesh_(f'blind{round(b - a, 2)}', blind(b - a - .02)), (a + b) / 2, -.045, 3.19, 0, h=2.72 if i != 7 else 1.5, H=2.72); vc(bx((a + b) / 2, -.045, 3.17, b - a - .01, .07, .07, 'white', .01, g='x')); use('blind', (a + b) / 2, .02, 1.5, .8, i=len(W['obj']) - 1)
for i, (a, b) in enumerate(EW + EB):
    obj('blind', mesh_(f'blind{round(b - a, 2)}', blind(b - a - .02)), 19.045, (a + b) / 2, 3.19, E, h=2.72 if i not in (2, 14) else 1.35, H=2.72); vc((box(b - a - .01, .07, .07, .01).xf(Tr(19.045, (a + b) / 2, 3.2) @ Rz(E)), 'white')); use('blind', 18.98, (a + b) / 2, 1.5, .8, i=len(W['obj']) - 1)
def drape(w, amp=.055, folds=9, seed=0):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6, 3)
    def f(u, v): k = .6 + .4 * v; s = np.sin(u * folds * 2 * pi + ph[0] + .5 * np.sin(u * 7 + ph[1])); return (u - .5) * w * (1 - .02 * np.sin(v * 3)), amp * k * s + .02 * np.sin(u * 5 + v * 2 + ph[2]), 3.17 - 3.12 * v
    return (flip2(sheet(f, folds * 9 + 1, 10)), 'curtain')
for x, w, f, sd in ((.42, .78, 7, 1), (2.13, 1.35, 11, 2)): vc((drape(w, .055, f, sd)[0].xf(Tr(x, .13, 0)), 'curtain'))
vc(bx(1.4, .13, 3.17, 2.75, .05, .03, 'white', .004, g='x'))

# ================================================================== pantry
# sofa along the west wall
Y0, Y1 = 1.3, 6.32; ym = 3.78
lm(bx(.44, (Y0 + Y1) / 2, 0, .74, Y1 - Y0 - .06, .06, 'black', 0), bx(.44, (Y0 + Y1) / 2, .05, .82, Y1 - Y0, .27, 'leather', .02, 2, 'y'))
for a, b in ((Y0, ym - .006), (ym + .006, Y1)):
    lm((cushion(.80, b - a, .16, .045, .014, 3, 8, 'y').xf(Tr(.45, (a + b) / 2, .385)), 'leather'), (cushion(.20, b - a, .56, .085, .012, 4, 8, 'y').xf(Tr(.115, (a + b) / 2, .635) @ Ry(-.05)), 'leather'))
col(.42, (Y0 + Y1) / 2, .84, Y1 - Y0, 0, .455, 0, 1); col(.11, (Y0 + Y1) / 2, .22, Y1 - Y0, 0, .9)
for y in np.arange(1.75, 6.2, .62): seat(.50, float(y), .455, -E, 'sofa')
vc(bx(.872, 3.95, .13, .008, .15, .085, 'white', .003), bx(.878, 3.92, .15, .004, .04, .045, 'dgrey', .001), bx(.878, 3.98, .15, .004, .04, .045, 'dgrey', .001)); put(move(P((cushion(.42, .42, .12, .055, .03, 3, 5), 'white_cloth')), Tr(.36, 6.02, .62) @ Rz(.2) @ Ry(1.15)))
# tables by the sofa
put(at(cafe_table(), 1.42, 3.98), 'lm'); put(at(cafe_table(), 1.42, 3.22), 'lm'); put(at(light_table(), 1.40, 2.14, 0, E), 'lm'); put(at(side_table(), .42, .82)); put(at(pilea(1.0, 26, 5, 'white'), .42, .82, .532)); col(1.42, 3.6, .75, 1.52, .68, .745, 0, 1); col(1.42, 3.6, .35, 1.1, 0, .7); col(1.4, 2.14, .74, 1.2, .68, .742, 0, 1); col(1.4, 2.14, .4, .9, 0, .7); col(.42, .82, .4, .4, 0, .75)
sc = mesh_('shell', shell_chair()); wc = mesh_('woodchair', wood_chair()); oc = mesh_('office', office_chair()); ocs = mesh_('officec', office_chair('chrome')); ec = mesh_('exec', exec_chair())
def chair(m, x, y, a, **k): obj('chair', m, x, y, 0, a, z1={'shell': .47, 'woodchair': .475, 'office': .50, 'officec': .50, 'exec': .55}[m], roll=int(m in ('office', 'officec', 'exec')), **k)
chair(sc, 2.03, 3.25, E); chair(sc, 2.05, 3.98, E + .08); chair(oc, 2.06, 2.05, E - .25)
# round table
RT = (4.95, 3.35); put(at(round_table(), *RT), 'lm'); col(*RT, 1.12, 1.12, .7, .75, 0, 1); col(*RT, 1.12, 1.12, .7, .75, pi / 4, 1); col(*RT, .5, .5, 0, .7)
for a in (45, 135, 225, 315): c, s = cos(a * D + .12), sin(a * D + .12); chair(wc, RT[0] + .80 * c, RT[1] + .80 * s, (a * D + .12) + pi / 2)
put(at(pilea(1.35, 30, 2), RT[0] - .05, RT[1] + .08, .75))
# fridge: two tall doors, open box inside
FX, FY, FW, FD, FH = 2.05, 6.0, .92, .66, 1.80
lm(slab(FX - FW / 2, FX - FW / 2 + .03, FY - FD / 2, FY + FD / 2, .03, FH, 'fridge', 'xXyzZ', 'z'), slab(FX + FW / 2 - .03, FX + FW / 2, FY - FD / 2, FY + FD / 2, .03, FH, 'fridge', 'xXyzZ', 'z'), slab(FX - FW / 2, FX + FW / 2, FY - FD / 2, FY + FD / 2, FH - .03, FH, 'fridge', 'yzZ', 'y'), slab(FX - FW / 2, FX + FW / 2, FY - FD / 2, FY + FD / 2, .03, .09, 'fridge', 'yZ', 'y'))
vc(slab(FX - FW / 2 + .03, FX + FW / 2 - .03, FY + FD / 2 - .05, FY + FD / 2 - .03, .09, FH - .03, 'white', 'y'), slab(FX - .015, FX + .015, FY - FD / 2, FY + FD / 2 - .05, .09, FH - .03, 'white', 'xXy'), slab(FX - FW / 2 + .028, FX - FW / 2 + .034, FY - FD / 2 + .01, FY + FD / 2 - .05, .09, FH - .03, 'white', 'X'), slab(FX + FW / 2 - .034, FX + FW / 2 - .028, FY - FD / 2 + .01, FY + FD / 2 - .05, .09, FH - .03, 'white', 'x'))
for sx in (-1, 1):
    X = FX + sx * .222; vc(bx(X, FY + .27, FH - .16, .36, .02, .09, 'fridgel', .004, g='x'))
    for z in (.42, .74, 1.06, 1.38): vc(bx(X, FY - .02, z, .405, .52, .012, 'glass', .002)); vc(bx(X, FY - .275, z - .003, .405, .014, .02, 'white', .003))
r = np.random.default_rng(3); cans = ['red', 'blue', 'green', 'orange', 'teal']
for z in (.435, .755, 1.075, 1.395):
    for sx in (-1, 1):
        for i in range(4):
            x = FX + sx * .222 - .145 + i * .098; y = FY + .10 + r.uniform(-.02, .05); q = r.integers(6)
            put(at([can(cans[r.integers(5)]), bottle('pet', 'blue'), bottle('juice', 'white'), flask(['white', 'mint'][r.integers(2)]), jar(.11, 'red', .042, 'orange'), move(lunch(), Sc(.55))][q], x, y, z))
def fdoor(s):
    w = FW / 2 - .003; p = P((box(w, .055, FH - .06, .008, 2).xf(Tr(s * w / 2, -.0275, (FH - .06) / 2)), 'fridge'), bx(s * (w - .028), -.058, .35, .014, .012, 1.1, 'blackg', .004), bx(s * w / 2, .004, .05, w - .07, .02, FH - .18, 'white', .006))
    for z in (.25, .62, .98, 1.32): p += [bx(s * w / 2, .055, z, w - .10, .085, .012, 'white', .003), bx(s * w / 2, .098, z + .01, w - .10, .006, .075, 'glass', .002)] + at(bottle('pet', 'green') if z in (.25, .98) else can('teal'), s * (w / 2 - .08), .052, z + .012) + at(can('orange'), s * (w / 2 + .05), .052, z + .012)
    return p
fl = fdoor(1); fr = fdoor(-1)
for x, z, k, w, h in ((.13, 1.45, 'paper', .06, .05), (.24, 1.52, 'teal', .05, .05), (.14, 1.34, 'yellow', .045, .06), (.25, 1.39, 'pinkt', .05, .035)): fl.append(bx(x, -.0575, z, w, .003, h, k, .001))
obj('fridge', mesh_('fridgeL', fl), FX - FW / 2, FY - FD / 2, .03, 0, open=-1.95); obj('fridge', mesh_('fridgeR', fr), FX + FW / 2, FY - FD / 2, .03, 0, open=1.95); col(FX, FY - .02, FW, FD + .08, 0, FH); use('fridge', FX, FY - .38, 1.15, .6)
for z, k, w in ((1.42, 'red', .07), (1.55, 'paper', .06)): vc(bx(FX + FW / 2 + .001, FY - .15, z, .003, w, .035, k, .001))
# counter
C0, C1, CY = 2.62, 8.12, 6.08; cw = C1 - C0
lm(slab(C0, C1, CY - .30, 6.4, .87, .905, 'quartz', 'xXyYzZ', 'x', .003), slab(C0 + .01, C1 - .01, CY - .22, 6.4, 0, .09, 'dark', 'xXy', 'x'), slab(C0, C0 + .018, CY - .27, 6.4, .09, .87, 'walnut', 'xXy', 'z'), slab(C1 - .018, C1, CY - .28, 6.4, 0, .87, 'walnut', 'xXy', 'z'), slab(C0, C1, CY + .29, CY + .30, .09, .87, 'white', 'y', 'z'), slab(C0, C1, CY - .27, 6.4, .09, .108, 'white', 'yZ', 'x'))
col((C0 + C1) / 2, CY + .02, cw, .62, 0, .905, 0, 1); nd = 10; dw = cw / nd
ld = mesh_('lowdoor', P(bx(dw / 2, -.009, 0, dw - .004, .018, .772, 'walnut', .002)) + P(bx(dw / 2, -.0095, .765, dw - .05, .012, .010, 'dark', 0)))
for i in range(nd):
    s = 1 if i % 2 == 0 else -1; o = obj('door', ld if s > 0 else mesh_('lowdoorR', P(bx(-dw / 2, -.009, 0, dw - .004, .018, .772, 'walnut', .002), bx(-dw / 2, -.0095, .765, dw - .05, .012, .010, 'dark', 0))), C0 + (i if s > 0 else i + 1) * dw, CY - .27, .095, 0, open=-1.75 * s, hx=dw / 2 * s, hz=.4, hr=.32, n='Lemari bawah')
    if i % 2: vc(slab(C0 + (i + 1) * dw - .009, C0 + (i + 1) * dw + .009, CY - .25, CY + .29, .108, .87, 'white', 'xXy', 'z'))
    X = C0 + (i + .5) * dw
    if i in (0, 3, 7): put(at(cardbox(.3, .3, .3), X, CY, .11, .1))
    elif i in (1, 5): put(at(P((lathe([(0, 0), (.13, 0), (.14, .01), (.14, .16), (.135, .16), (.133, .012), (0, .012)], 26), 'steel'), (lathe([(.142, .16), (.10, .185), (.02, .195), (0, .195)], 26), 'steel'), cy(0, 0, .19, .02, .025, 'black', 12)), X, CY, .11)); 
    elif i in (2, 8): [put(at(gallon(), X + dx, CY + .02, .11)) for dx in (-.12, .12)]
    else: [put(at(jar(.16, k, .055, 'cookie' if k == 'red' else 'rice'), X + dx, CY, .11)) for dx, k in ((-.15, 'red'), (0, 'white'), (.15, 'steel'))]
# shelf and cupboards above
U0, U1 = 2.62, 8.12; lm(slab(U0, U1, 6.06, 6.4, 1.62, 1.645, 'white', 'xXyYzZ', 'x', .002), slab(U0, U1, 6.06, 6.4, 1.945, 1.965, 'white', 'xXyzZ', 'x', .002), slab(U0, U1, 6.375, 6.4, 1.645, 1.945, 'slat', 'y', 'x'), slab(U0, U1, 6.08, 6.4, 2.60, 2.62, 'white', 'xXyzZ', 'x'), slab(U0, U1, 6.38, 6.4, 1.965, 2.6, 'white', 'y', 'z'))
for x in np.linspace(U0, U1, 11): lm(slab(x - .009 if x > U0 else x, x + .009 if x < U1 else x, 6.07, 6.38, 1.645, 1.945, 'slat', 'xXy', 'y')); vc(slab(x - .009 if x > U0 else x, x + .009 if x < U1 else x, 6.09, 6.38, 1.965, 2.6, 'white', 'xXy', 'z'))
ud = (U1 - U0) / 5; 
for i in range(5): obj('door', mesh_('updoor', P(bx(ud / 2, -.009, 0, ud - .004, .018, .645, 'whiteg', .002), (tube([(ud / 2 - .07, -.018, .035), (ud / 2 - .07, -.04, .035), (ud / 2 + .07, -.04, .035), (ud / 2 + .07, -.018, .035)], .005, 6), 'chrome'))), U0 + i * ud, 6.08, 1.965, 0, open=-1.9, hx=ud / 2, hz=.32, hr=.45, n='Lemari atas')
r = np.random.default_rng(12); J = ['red', 'yellow', 'white', 'steel', 'blue', 'black']
for c in range(10):
    x0 = U0 + c * .55 + .07; x = x0
    while x < U0 + (c + 1) * .55 - .06:
        q = r.integers(5); y = 6.2 + r.uniform(-.03, .04); put(at([jar(r.uniform(.11, .2), J[r.integers(6)], r.uniform(.032, .045), ['cookie', 'rice', 'orange', 'choc'][r.integers(4)]), mug(['white', 'teal', 'pot', 'pink'][r.integers(4)] if 0 else ['white', 'teal', 'mint', 'yellow'][r.integers(4)]), can(cans[r.integers(5)]), book(['yellow', 'blue', 'red'][r.integers(3)], .045), bottle('pet', 'yellow')][q] if q != 3 else move(P(bx(0, 0, 0, .06, .12, .18, ['blue', 'yellow', 'orange', 'green'][r.integers(4)], .003)), np.eye(4)), x, y, 1.646, r.uniform(0, 6))); x += r.uniform(.085, .15)
    if r.random() < .8: put(at(move(cardbox(.34, .22, .2), np.eye(4)) if c % 3 else jar(.24, 'steel', .07, 'rice'), U0 + (c + .5) * .55, 6.23, 1.967))
# on the counter
z = .9055
mw = 3.12; put(at(P(bx(0, 0, 0, .50, .36, .012, 'black', .003), bx(0, 0, .27, .50, .36, .012, 'black', .004), bx(-.243, 0, .01, .014, .36, .262, 'black', .003), bx(.165, 0, .01, .17, .36, .262, 'black', .004), bx(-.08, .172, .01, .33, .012, .262, 'dgrey', .001), bx(-.08, 0, .012, .32, .33, .004, 'greycab', 0), cy(-.08, -.01, .017, .125, .006, 'glass', 30), bx(-.08, .163, .235, .10, .004, .02, 'microl', .001), bx(.165, -.181, .20, .10, .002, .035, 'blackg', 0), *[bx(.135 + .03 * i, -.181, .05 + .03 * j, .02, .003, .018, 'dgrey', .001) for i in range(3) for j in range(4)]), mw, 6.17, z))
obj('micro', mesh_('microdoor', P(bx(.165, -.011, .003, .326, .022, .272, 'black', .004), bx(.165, -.0225, .05, .23, .001, .17, 'blackg', 0), bx(.305, -.036, .03, .012, .014, .21, 'dgrey', .004), bx(.085, -.0235, .15, .11, .0008, .07, 'paper', 0), bx(.085, -.0242, .155, .10, .0006, .025, 'red', 0))), mw - .247, 5.99, z, 0, open=-1.75); use('micro', mw - .05, 5.98, z + .14, .24)
af = 4.02; put(at(P((prism(rrect(.27, .30, .07, 5), .20, .012).xf(Tr(0, 0, .11)), 'blackm'), (prism(rrect(.27, .30, .07, 5), .02, .004), 'blackm'), bx(0, .05, .015, .25, .18, .10, 'blackm', .02), bx(0, -.135, .23, .13, .03, .05, 'blackg', .008)), af, 6.2, z)); col(af, 6.2, .27, .3, z, z + .31); obj('fryer', mesh_('basket', P(bx(0, -.012, .022, .235, .024, .085, 'blackm', .010), bx(0, -.06, .045, .035, .10, .035, 'blackm', .012), bx(0, .10, .024, .21, .19, .008, 'dgrey', .003), bx(-.103, .10, .024, .006, .19, .075, 'dgrey', .001), bx(.103, .10, .024, .006, .19, .075, 'dgrey', .001))), af, 6.05, z, 0, slide=.19); use('fryer', af, 6.02, z + .12, .22)
put(at(towel_roll(), 4.52, 6.2, z)); vc(cy(4.40, 6.0, z, .035, .085, 'white')); put(at(P(bx(0, 0, 0, .10, .10, .17, 'steel', .012)), 4.72, 6.27, z, .2)); put(at(toaster_oven(), 7.28, 6.2, z)); put(at(drawers(), 6.42, 6.2, z)); vc(bx(3.72, 6.3, z, .06, .05, .05, 'black', .01))
for x, y, h, k, i in ((4.98, 6.26, .13, 'pinkt', 'rice'), (5.10, 6.20, .11, 'white', 'choc'), (5.10, 6.31, .16, 'steel', None), (5.30, 6.24, .12, 'white', None)): put(at(jar(h, k, .047, i), x, y, z))
obj('cookiejar', mesh_('cookiejar', jar(.19, 'red', .07, 'cookie')), 5.46, 6.12, z, 0); use('cookies', 5.46, 6.1, z + .1, .2)
put(at(blender_base(), 5.86, 6.18, z)); obj('blender', mesh_('blenderjar', blender_jar()), 5.86, 6.18, z + .15, .4); mesh_('juiceB', P((lathe([(0, .016), (.050, .016), (.064, .13), (0, .132)], 22), 'juice'))); use('blender', 5.86, 6.05, z + .2, .26)
obj('glasses', mesh_('glasstray', P(bx(0, 0, 0, .30, .20, .012, 'steel', .004)) + [q for i in range(3) for j in range(2) for q in at(tumblerglass(), -.09 + i * .09, -.045 + j * .09, .013)]), 6.86, 6.14, z, 0); use('water', 6.86, 6.08, z + .1, .24)
for x in (3.55, 5.02): lm((M(*(lambda m: (m.P, m.N, m.UV, m.T))(box(1.42, .62, .012, .004, 1, 'y').xf(Tr(x, 5.36, .006) @ Rz(.02 if x < 4 else -.015)))), 'rug'))
def trolley():
    p = []
    for sx in (-1, 1): p.append((tube([(sx * .21, -.33, .09), (sx * .21, -.33, .84), (sx * .21, -.40, .92), (sx * .21, -.42, .92)], .012, 8, 16), 'chrome')); p.append(rod((sx * .21, .33, .09), (sx * .21, .33, .86), .012, 'chrome'))
    p.append((tube([(-.21, -.42, .92), (.21, -.42, .92)], .012, 8), 'chrome')); p.append((tube([(-.21, .33, .86), (.21, .33, .86)], .012, 8), 'chrome'))
    for z_, k in ((.16, 'red'), (.46, 'bluetray'), (.74, 'bluetray')): p += [bx(0, 0, z_, .40, .64, .012, k, .004)] + [bx(s * .20, 0, z_, .010, .64, .11, k, .004) for s in (-1, 1)] + [bx(0, s * .32, z_, .41, .010, .11, k, .004) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): p += [(cyl(.032, .022, 14, b=.005).xf(Tr(sx * .21 - .011, sy * .33, .032) @ Ry(E)), 'rubber'), cy(sx * .21, sy * .33, .055, .012, .04, 'chrome', 8)]
    p += [(cushion(.30, .40, .10, .045, .02, 2, 4).xf(Tr(0, 0, .215)), 'redcloth')] + at(papers(5, 3), 0, .1, .755, .3) + at(mug('white'), .05, -.18, .753) + at(lunch(), 0, 0, .475, 1.4); return p
obj('trolley', mesh_('trolley', trolley()), 8.25, 5.18, 0, 0)

# ================================================================== window side
put(at(P(bx(0, 0, 0, .56, .012, .82, 'red', .004), *[bx(s * .275, -.09, 0, .012, .18, .82, 'red', .003) for s in (-1, 1)], *[bx(0, -.09, q, .56, .18, .012, 'red', .003) for q in (0, .808)], bx(0, -.045, .02, .53, .07, .78, 'dark', 0)), 3.42, .61 + .0, 1.35, pi)); W['vc'][-1] = (W['vc'][-1][0], 'redd')
obj('hydrant', mesh_('hydrantdoor', P(*[bx(.28 + s * .235, -.008, 0, .09, .016, .82, 'red', .003) for s in (-1, 1)], *[bx(.28, -.008, q, .56, .016, .13, 'red', .003) for q in (0, .69)], bx(.28, -.008, .12, .40, .004, .58, 'glassd', 0), bx(.52, -.022, .38, .015, .02, .07, 'chrome', .003))), 3.70, .61, 1.35, pi, open=-1.9); use('hydrant', 3.42, .62, 1.75, .45); col(3.42, .52, .56, .2, 1.3, 2.2)
obj('apar', mesh_('apar', extinguisher()), 3.42, .53, 1.375, pi / 2, item=1)
# shoe rack
rk = P(*[rod((x, y, 0), (x, y, 1.0), .010, 'white') for x in (-.62, .62) for y in (-.13, .13)], *[rod((x, -.13, q), (x, .13, q), .008, 'white') for x in (-.62, .62) for q in (.12, .40, .68, .96)], *[rod((-.62, y, q), (.62, y, q), .0065, 'white', 6) for y in (-.12, -.04, .04, .12) for q in (.12, .40, .68, .96)]); put(at(rk, 3.42, .82)); col(3.42, .82, 1.26, .3, 0, 1.0)
r = np.random.default_rng(9)
for zi, q in enumerate((.128, .408, .688)):
    for i in range(5):
        if zi == 1 and i == 2: continue
        x = 2.94 + i * .24; kk = ['black', 'dgrey', 'blue', 'maroon', 'black'][r.integers(5)]
        for d in (-.05, .05): put(at(sandal(kk, ['rubber', 'white', 'red'][r.integers(3)]) if zi or i % 2 else shoe(['white', 'dgrey', 'black'][r.integers(3)]), x + d, .82, q, pi + r.uniform(-.1, .1)))
obj('sandals', mesh_('sandalpair', at(sandal('teal', 'white'), -.055, 0, 0, .06) + at(sandal('teal', 'white'), .055, 0, 0, -.05)), 3.42, .82, .408, pi); use('sandals', 3.42, .98, .45, .3); lm((box(1.25, .55, .012, .004, 1, 'y').xf(Tr(3.4, 1.35, .006) @ Rz(-.03)), 'rug'))
# coat stand
cs = P(bx(0, 0, 0, .36, .30, .015, 'white', .004), rod((0, .1, .015), (0, .1, 1.75), .012, 'white'), rod((-.28, .1, 1.70), (.28, .1, 1.70), .010, 'white'), *[rod((x, .1, 1.70), (x, .02, 1.66), .006, 'white') for x in (-.24, -.08, .08, .24)]); put(at(cs, 4.42, .42)); put(at(P((cushion(.36, .09, .74, .04, .03, 2, 5, 'z'), 'jacket')), 4.34, .44, 1.28, .1)); col(4.42, .45, .4, .3, 0, 1.7)
put(at(cafe_table(.9, .6), 5.0, 1.05), 'lm'); col(5.0, 1.05, .9, .6, .68, .745, 0, 1); col(5.0, 1.05, .3, .3, 0, .7); chair(sc, 4.74, 1.52, pi - .1); chair(sc, 5.28, 1.56, pi + .12)
# the pale green cupboard
GX = 6.12; lm(slab(GX - .45, GX - .43, .10, .55, 0, 2.05, 'greencab', 'xXy', 'z'), slab(GX + .43, GX + .45, .10, .55, 0, 2.05, 'greencab', 'xXY', 'z'), slab(GX - .45, GX + .45, .10, .55, 2.03, 2.05, 'greencab', 'zZY', 'x'), slab(GX - .45, GX + .45, .10, .12, 0, 2.05, 'greencab', 'yY', 'z'), slab(GX - .45, GX + .45, .10, .55, 0, .06, 'greencab', 'YZ', 'x')); col(GX, .33, .9, .46, 0, 2.05)
for q in (.45, .84, 1.24, 1.64): vc(slab(GX - .43, GX + .43, .12, .50, q, q + .018, 'greencab', 'YzZ', 'x'))
for (q, c) in ((.06, 0), (.468, 1), (.858, 2), (1.258, 3), (1.658, 4)): put(at([cardbox(.36, .28, .3), folders(9, 4), papers(9, 5), backpack('blue'), cardbox(.3, .3, .24)][c] if c != 3 else book('blue', .06), GX - .2, .32, q, .1)); put(at([greybox, lambda: papers(8, 9), lambda: folders(8, 6), lambda: book('maroon', .07), lambda: folders(5, 7)][c]() if c else cardbox(.3, .26, .24), GX + .2, .32, q, -.1))
def gdoor(s, h): return P(bx(s * .2235, .008, 0, .443, .016, h, 'greencab', .002), bx(s * .40, .022, h * .5 - .06, .012, .016, .12, 'chrome', .004))
for z0, h in ((.06, 1.0), (1.07, .955)):
    for s in (-1, 1): obj('door', mesh_(f'gdoor{s}{h}', gdoor(-s, h)), GX + s * .447, .555, z0, 0, open=1.9 * -s * -1 if 0 else 1.9 * s, hx=-s * .22, hz=h / 2, hr=.4, n='Lemari hijau')
# slatted sideboard and the mushroom lamp
SX = 7.62; lm(slab(SX - .85, SX + .85, .12, .52, .78, .81, 'slat', 'xXyYzZ', 'x', .003), slab(SX - .85, SX + .85, .12, .52, .10, .13, 'slat', 'xXYzZ', 'x'), slab(SX - .85, SX - .82, .12, .52, .13, .78, 'slat', 'xXY', 'z'), slab(SX + .82, SX + .85, .12, .52, .13, .78, 'slat', 'xXY', 'z'), slab(SX - .82, SX + .82, .12, .14, .13, .78, 'slat', 'yY', 'x'), slab(SX - .27, SX + .27, .14, .50, .44, .46, 'slat', 'YzZ', 'x')); col(SX, .32, 1.7, .42, 0, .81, 0, 1)
for x in (SX - .28, SX + .28): lm(slab(x - .012, x + .012, .14, .50, .13, .78, 'slat', 'xXY', 'z'))
for x in np.concatenate([np.arange(SX - .81, SX - .29, .034), np.arange(SX + .30, SX + .82, .034)]): vc(slab(x, x + .020, .505, .525, .135, .775, 'slat', 'xXY', 'z'))
for x in (SX - .55, SX + .55): vc(slab(x - .26, x + .26, .495, .505, .13, .78, 'dark', 'Y', 'z'))
for x in (-.78, .78):
    for y in (.17, .47): vc(cy(SX + x, y, 0, .018, .10, 'black', 10, .022))
put(at(book('blue'), SX - .1, .32, .46, .2)); put(at(book('red'), SX - .1, .32, .49, .1)); put(at(folders(5, 21), SX + .05, .32, .131, 1.6)); obj('mush', mesh_('mush', mushroom_lamp()), SX - .35, .32, .81, 0); use('mush', SX - .35, .36, .98, .22); put(at(pilea(.9, 20, 8, 'white'), SX + .55, .3, .81)); put(at(papers(4, 13), SX + .1, .33, .811, .4))
# pillar with pictures
for z_, w, h, k in ((2.05, .62, .46, 'dark'), (1.42, .36, .48, 'white')): vc(bx(10.98 - .02, .565, z_, w, .02, h, k, .003), bx(10.96, .578, z_ + .035, w - .07, .003, h - .07, 'mint' if k == 'white' else 'paper', 0))
for i in range(5): vc(bx(10.78 + .09 * i, .581, 2.13 + .05 * (i % 2), .07, .002, .22, ['teal', 'orange', 'green', 'yellow', 'blue'][i], 0))

# ================================================================== desks
SCR = []     # screens the player can switch on
def scatter(x, y, L, a, seed, lap=2, mon=0, works=()):
    """a lived-in desk: laptops, bottles, paper, lunch boxes"""
    r = np.random.default_rng(seed); A = Tr(x, y, .743) @ Rz(a); q = []
    for s in (-1, 1):
        for i, u in enumerate(np.linspace(-L / 2 + .55, L / 2 - .55, 3)):
            f = pi if s > 0 else 0; k = r.random(); c = u + r.uniform(-.08, .08)
            if k < .55: q += at(laptop(['laptop', 'dgrey', 'black'][r.integers(3)], r.uniform(10, 30)), c, s * .38, 0, f + r.uniform(-.12, .12)); q += at(mouse(['black', 'white', 'mint'][r.integers(3)]), c + s * -.24, s * .42, 0, f)
            elif k < .75: q += at(papers(r.integers(2, 6), seed + i), c, s * .44, 0, f + r.uniform(-.3, .3)); q += at(book(['teal', 'maroon', 'blue', 'yellow'][r.integers(4)], .02), c + .24, s * .42, 0, r.uniform(-.4, .4))
            else: g, t = lunch(r.random() < .5), r.uniform(-.4, .4); q += at(laptop('black', 20), c, s * .38, 0, f + .06) if (s, i) in works else at(g, c, s * .42, 0, t)      # whoever sits there types
            for d in (-.30, .30):
                k = r.integers(9); w = s * r.uniform(.22, .32); g = [flask(['white', 'black', 'mint', 'teal', 'pinkt'][r.integers(5)]), bottle('pet', ['blue', 'green'][r.integers(2)]), mug(['white', 'teal', 'yellow', 'maroon'][r.integers(4)]), penpot(r.integers(9)), tissue(['purple', 'mint', 'yellow', 'blue'][r.integers(4)]), sanitizer(), can(cans[r.integers(5)]), [], papers(2, seed + 5)][k]
                if g: q += at(g, c + d, w if k != 8 else s * .4, 0, r.uniform(0, 6) if k not in (4, 8) else r.uniform(-.2, .2))
    put(move(q, A))
def shared(x, y):
    """the long table six friends share, end on to the windows: laptops back to back and everything else in between"""
    q = []; S = lambda px, s, k, ang, da=0: at(laptop(k, ang), px, s * .40, 0, (pi if s > 0 else 0) + da)
    q += S(-1.04, 1, 'dgrey', 14, .05) + S(.02, 1, 'black', 18, -.10) + S(1.03, 1, 'laptop', 22, .06)
    q += S(-1.02, -1, 'laptop', 16, -.06) + S(.0, -1, 'laptop', 24, .08) + S(1.05, -1, 'rose', 20, -.05)
    q += move(heart(), Tr(-1.02, -.40, 0) @ Rz(-.06) @ Tr(-.03, .108, .013) @ Rx(-16 * D) @ Tr(0, .0066, .118))
    q += at(duffel(), -1.36, .03, 0, .35) + at(handbag(), -.36, .10, 0, -.25) + at(phone(), -.62, .43, 0, .2) + at(phone(), .33, -.50, 0, -.3)
    q += at(flask('black'), -1.28, .52, 0, 1) + at(bottle('teal', 'white'), -.50, -.30, 0, 0) + at(flask('teal'), -.60, -.12, 0, 2) + at(flask('steel'), .30, .13, 0, .5) + at(bottle('pet', 'green'), .64, .20, 0, 0) + at(flask('pinkt'), .68, -.24, 0, 1.4)
    q += at(tissue('yellow'), -.03, .035, 0, .12) + at(tumblerglass(), .36, -.13, 0) + at(tumblerglass(), .47, .03, 0) + at(mug('white'), 1.40, .16, 0, 2.2) + at(can('red'), 1.46, -.22, 0) + at(snack('pinkt'), -.80, -.02, 0, .7) + at(snack('yellow'), -.86, .12, .012, -.5)
    q += move(P(bx(0, 0, 0, .33, .006, .24, 'kraft', .001), bx(.01, .012, 0, .31, .004, .25, 'orange', .001), bx(-.02, -.010, 0, .22, .012, .20, 'purple', .002)), Tr(1.02, .02, .0) @ Rz(.10) @ Rx(-9 * D)) + at(cardbox(.34, .10, .10), 1.02, .11, 0, .10) + at(papers(3, 4), 1.36, -.52, 0, .2) + at(book('mint', .018), -.36, .50, 0, .25) + at(mouse('black'), .30, .44, 0, 3.0) + at(mouse('white'), -.76, -.44, 0, .1) + at(penpot(3), .16, -.10, 0)
    q += [cable([(-.88, .42), (-.72, .34), (-.60, .20), (-.70, .06), (-.52, -.03), (-.25, -.06), (.0, -.10)]), cable([(-.13, .38), (-.18, .24), (-.12, .13), (.08, .16), (.22, .02), (.50, -.10), (.75, -.04)], .0026, 'black'), cable([(-.86, -.32), (-.70, -.24), (-.44, -.16), (-.2, -.16), (-.05, -.05), (.14, .10)], .0024, 'black'), cable([(1.22, .38), (1.32, .30), (1.26, .06), (1.10, -.12), (.88, -.10), (.70, .02)])]
    put(move(q, Tr(x, y, .743)))
def desk_at(x, y, L=3.2, a=0, seed=1, seats=(1, 1, 1, 1, 1, 1), **k):
    if seats == 'crew':
        put(at(desk(L, trays=False), x, y), 'lm'); col(x, y, L, 1.5, .68, .743, 0, 1); [col(x + s * (L / 2 - .34), y, .05, 1.16, 0, .7) for s in (-1, 1)]; col(x, y, L - .72, .1, .3, .7); shared(x, y)
        for s in (1, -1):
            for u, m, j in zip((-1.04, .01, 1.05), ('office', 'officec', 'office'), (.10, -.08, .06)): chair(m, x + u, y + s * 1.03, (pi if s > 0 else 0) + j)
        return
    put(at(desk(L), x, y, 0, a), 'lm'); w = (L, 1.5) if abs(sin(a)) < .5 else (1.5, L); col(x, y, *w, .68, .743, 0, 1)
    for s in (-1, 1): d = s * (L / 2 - .34); col(x + d * cos(a), y + d * sin(a), *((.05, 1.16) if abs(sin(a)) < .5 else (1.16, .05)), 0, .7)
    col(x, y, *((L - .72, .1) if abs(sin(a)) < .5 else (.1, L - .72)), .3, .7); scatter(x, y, L, a, seed, **k); r = np.random.default_rng(seed + 50); i = 0
    for s in (-1, 1):
        for u in np.linspace(-L / 2 + .55, L / 2 - .55, 3):
            if seats[i]: c = ['office', 'office', 'officec'][r.integers(3)]; lx, ly = u + r.uniform(-.08, .08), s * (.98 + r.uniform(-.06, .22)); chair(c, x + lx * cos(a) - ly * sin(a), y + lx * sin(a) + ly * cos(a), a + (pi if s > 0 else 0) + r.uniform(-.45, .45))
            i += 1
RX = 16.35
for i, y in enumerate((5.6, 8.5, 11.4, 14.3, 17.2, 20.0)): desk_at(RX, y, 3.2, 0, 100 + i, 'crew' if i == 1 else (1, 1, 1, 1, 1, 1) if i % 2 == 0 else (1, 0, 1, 1, 1, 1) if i != 3 else (1, 1, 1, 1, 1, 0), **({'works': {(-1, 1), (-1, 2)}} if i == 2 else {}))
for i, y in enumerate((7.9, 10.8, 13.5)): desk_at(10.55, y, 3.0, 0, 200 + i, (1, 1, 1, 1, 1, 1) if i != 1 else (1, 1, 1, 0, 1, 1))
desk_at(11.4, 2.75, 3.0, 0, 303, (0, 1, 1, 1, 1, 0)); chair(ec, 9.45, 1.65, 2.2); desk_at(15.9, 2.65, 2.6, 0, 304, (1, 0, 1, 1, 0, 1))
put(at(blade_plant(3, 18, .8), 12.45, 2.55, .743)); put(at(greybox(), 14.35, 11.0, 0, E)); col(14.4, 11.0, .44, .64, 0, .4, 0, 1); put(at(greybox(), 14.45, 5.1, 0, E + .05)); col(14.45, 5.1, .44, .64, 0, .4, 0, 1)
for x, y, a, k in ((14.62, 14.75, .5, 'cloth'), (14.55, 17.7, 2.1, 'black'), (12.35, 11.4, 1.2, 'cloth'), (17.9, 8.9, .4, 'blue')): put(at(backpack(k), x, y, 0, a))
mesh_('phone', phone()); mesh_('screen', P((sheet(lambda u, v: (u - .5, 0 * u, v - .5), 2, 2), 'blackg')))
def screen(x, y, z, a, w, h, tilt=0, t='mon', **k): W['use'].append(dict(t=t, x=round(x, 3), y=round(y, 3), z=round(z, 3), r=.3, a=round(a, 4), w=w, h=h, tilt=tilt, **k))
for x, y, a, z0 in ((10.6, 2.45, 0, .743), (16.9, 11.72, pi, .743), (9.7, 10.42, 0, .743), (15.35, 19.62, 0, .743)):
    put(at(monitor_arm(.36), x, y + (.02 if a == 0 else -.02), z0, a)); s = -1 if a == 0 else 1; yy = y + (.02 if a == 0 else -.02) + s * (.185 + .0128); screen(x, yy, z0 + .36 + .002, a, .545, .308)
    put(at(keyboard(), x, y + s * .42, .743, a)); put(at(mouse(), x + s * -.3 * -1, y + s * .42, .743, a))
# printer on the end of the second desk
PX, PY, PZ = 9.35, 13.52, .743; W['vc'] = [q for q in W['vc'] if not (8.85 < q[0].P[:, 0].mean() < 9.85 and 13.0 < q[0].P[:, 1].mean() < 14.05 and .74 < q[0].P[:, 2].min() < 1.2 and q[0].P[:, 2].min() > .742 and np.ptp(q[0].P[:, 0]) < .5)]
put(at(printer(), PX, PY, PZ, E)); use('printer', PX + .2, PY, PZ + .12, .32, a=E); col(PX, PY, .4, .46, .74, .93)
# whiteboard on wheels
BX, BY = 16.6, 1.28; put(at(P(bx(0, .012, .95, 1.86, .02, 1.06, 'alu', .004), bx(0, -.002, .97, 1.80, .006, 1.02, 'whiteg', 0), bx(0, -.05, .93, 1.0, .07, .014, 'alu', .004), *[rod((s * .95, .02, .10), (s * .95, .02, 2.08), .015, 'dgrey') for s in (-1, 1)], *[(tube([(s * .95, -.28, .08), (s * .95, .30, .08)], .018, 8), 'dgrey') for s in (-1, 1)], rod((-.95, .02, .5), (.95, .02, .5), .012, 'dgrey'), *[cy(s * .95, q, .0, .03, .06, 'rubber', 12) for s in (-1, 1) for q in (-.28, .30)], (tube([(-.3, -.05, .952), (-.17, -.05, .952)], .008, 8), 'blue'), (tube([(-.1, -.05, .952), (.03, -.05, .952)], .008, 8), 'red'), bx(.28, -.05, .944, .12, .05, .03, 'black', .005)), BX, BY, 0, pi)); W['use'].append(dict(t='board', x=BX, y=BY + .0062, z=1.48, r=.9, a=pi, w=1.79, h=1.0)); col(BX, BY, 1.95, .12, 0, 2.05)
# folding table and grey cabinets by the north wall, projector above
put(at(folding_table(), 10.9, 15.55, 0, .02), 'vc'); col(10.9, 15.55, 1.2, .6, .66, .73, 0, 1); put(at(desklamp(), 10.45, 15.7, .73, .4)); put(at(laptop('black', 20), 10.75, 15.5, .73, 0)); put(at(P(*[bx(0, 0, 0, .34, .24, .015, 'white', .004), bx(0, .115, 0, .34, .012, .13, 'white', .003), bx(0, -.115, 0, .34, .012, .13, 'white', .003), bx(.165, 0, 0, .012, .24, .13, 'white', .003), bx(-.165, 0, 0, .012, .24, .13, 'white', .003)]), 11.25, 15.6, .73, .1)); put(at(papers(5, 77), 11.25, 15.6, .75, 1.4)); put(at(cardbox(.42, .32, .3), 11.2, 15.62, 0, .15)); chair(oc, 10.7, 14.98, .1); chair(sc, 11.25, 14.95, -.15)
def gcab(w, h, d, z0, k='greycab'):
    p = [bx(-w / 2 + .01, 0, z0, .02, d, h, k, .002), bx(w / 2 - .01, 0, z0, .02, d, h, k, .002), bx(0, 0, z0 + h - .02, w, d, .02, k, .002), bx(0, 0, z0, w, d, .04, k, .002), bx(0, d / 2 - .008, z0, w, .015, h, k, 0)]
    for s in (-1, 1): X = s * w / 4; p += [bx(X + t * (w / 4 - .035), -d / 2 - .008, z0 + .04, .06, .016, h - .06, k, .002) for t in (-1, 1)] + [bx(X, -d / 2 - .008, q, w / 2 - .01, .016, .07, k, .002) for q in (z0 + .04, z0 + h - .09)] + [bx(X, -d / 2 - .006, z0 + .1, w / 2 - .12, .003, h - .18, 'glass', 0), bx(s * .03, -d / 2 - .022, z0 + h / 2 - .06, .010, .014, .12, 'chrome', .003)]
    r = np.random.default_rng(int(h * 100)); n = max(2, int(h / .36))
    for j in range(n):
        q = z0 + .04 + j * (h - .08) / n
        if j: p.append(bx(0, 0, q - .012, w - .04, d - .03, .012, k, 0))
        for i in range(5): p.append(bx(-w / 2 + .10 + i * (w - .2) / 4, .02, q, r.uniform(.05, .12), .2, r.uniform(.10, .26), ['white', 'dgrey', 'blue', 'paper', 'maroon', 'teal'][r.integers(6)], .003))
    return p
lm(bx(9.95, 16.9, 0, 2.6, .55, .72, 'panel', .003), bx(9.95, 16.89, .72, 2.64, .60, .03, 'desk', .003, g='x')); col(9.95, 16.9, 2.64, .6, 0, .75, 0, 1)
for x in (9.15, 10.05, 10.9): put(at(gcab(.78, 1.02, .36, 0), x, 16.99, .75)); col(x, 16.99, .78, .36, .75, 1.77)
for i, y in enumerate((11.6, 12.65, 13.7, 14.75, 15.8)): put(at(gcab(1.0, 1.05 + .0, .34, 0, 'offwhite'), 8.79, y, 0, E)); col(8.79, y, .36, 1.0, 0, 1.05, 0, 1)
put(at(pilea(1.3, 26, 15, 'white'), 8.8, 12.5, 1.05)); put(at(cardbox(.3, .24, .2), 8.8, 14.6, 1.05, .1)); put(at(folders(7, 31), 8.8, 15.7, 1.05, 1.5))
vc(cy(10.2, 14.9, 2.52, .02, .33, 'white', 12), bx(10.2, 14.9, 2.40, .34, .27, .11, 'whiteg', .02), (cyl(.035, .03, 20).xf(Tr(10.2, 15.03, 2.455) @ Rx(-E)), 'blackg')); vc(bx(10.2, 17.13, 2.62, 2.5, .10, .10, 'white', .02, 2, 'x')); obj('pscreen', mesh_('pscreen', P((flip2(sheet(lambda u, v: ((u - .5) * 2.2, 0 * u, -v), 2, 2)), 'paper'), bx(0, 0, -1.012, 2.24, .02, .02, 'black', .004))), 10.2, 17.07, 2.62, 0, h=.02, H=1.36); use('projector', 10.2, 14.9, 2.45, .45); use('projector', 11.45, 17.18, 1.24, .12)
# switches and notices
vc(bx(11.45, 17.193, 1.18, .30, .012, .085, 'white', .003), *[bx(11.35 + i * .066, 17.185, 1.195, .052, .006, .055, 'greycab', .002) for i in range(4)], bx(11.68, 17.193, 1.18, .085, .012, .085, 'black', .003), bx(11.2, 17.196, 1.42, .21, .004, .30, 'paper', 0), bx(11.2, 17.194, 1.67, .21, .004, .045, 'red', 0)); use('lights', 11.5, 17.15, 1.22, .3); vc(bx(8.612, 6.95, 1.18, .012, .20, .085, 'white', .003)); use('lights', 8.64, 6.95, 1.22, .26)
put(at(bin_(), 8.95, 6.95)); W['bin'] = [8.95, 6.95, .145, .305]; put(at(gallon(), 11.35, 16.72)); put(at(gallon(), 11.53, 16.88)); vc(bx(11.44, 16.8, 0, .46, .36, .012, 'bluetray', .004), *[bx(11.44 + s * .23, 16.8, 0, .012, .36, .12, 'bluetray', .004) for s in (-1, 1)], *[bx(11.44, 16.8 + s * .18, 0, .46, .012, .12, 'bluetray', .004) for s in (-1, 1)]); col(11.44, 16.8, .46, .36, 0, .3)
for i in range(4): put(at(gallon(), 14.35 + i * .19, 21.72, 0, i))
col(14.63, 21.72, .8, .2, 0, .3)

# ================================================================== north end: doors, files, booths
def frame(x, y0, y1, k='door'): return [slab(x - .03, x + .13, y0 - .06, y0, 0, 2.2, k, 'xXyY', 'z', .003), slab(x - .03, x + .13, y1, y1 + .06, 0, 2.2, k, 'xXyY', 'z', .003), slab(x - .03, x + .13, y0 - .06, y1 + .06, 2.14, 2.2, k, 'xXz', 'y', .003)]
lm(*frame(11.7, 17.68, 18.52)); lm(*frame(11.7, 23.46, 24.30))
def handle(x, y, s): return [(tube([(x, y + s * .02, .98), (x, y + s * .055, .98), (x, y + s * .055, 1.26), (x, y + s * .02, 1.26)], .011, 8), 'chrome')]
def leafdoor(w=.835, glass=0): 
    k = 'door'; p = [bx(w / 2, 0, .008, w, .042, 2.125, k, .003)] if not glass else [bx(.10, 0, .008, .20, .042, 2.125, k, .003), bx(w - .22, 0, .008, .44, .042, 2.125, k, .003), bx(.30, 0, .008, .22, .042, .50, k, .003), bx(.30, 0, 1.95, .22, .042, .18, k, .003), bx(.30, 0, .5, .22, .006, 1.46, 'glassd', 0)]
    p += handle(w - .09, 0, -1) + handle(w - .09, 0, 1); p += [cy(w - .09, -.03, .86, .012, .01, 'chrome', 10)]; return p
obj('door', mesh_('leafdoor', leafdoor()), 11.75, 18.518, 0, -E, open=-1.6, hx=.42, hz=1.1, hr=.7, n='Pintu ruang meeting', big=1, w=.835); obj('locked', 'leafdoor', 11.75, 24.298, 0, -E, hx=.42, hz=1.1, hr=.7, n='Pintu', w=.835); col(11.75, 23.88, .1, .9)
lm(slab(16.55, 16.61, 21.87, 22.03, 0, 2.2, 'door', 'xXy', 'z', .003), slab(17.49, 17.55, 21.87, 22.03, 0, 2.2, 'door', 'xXy', 'z', .003), slab(16.55, 17.55, 21.87, 22.03, 2.14, 2.2, 'door', 'yz', 'x', .003)); obj('locked', mesh_('glassleaf', leafdoor(.88, 1)), 16.61, 21.96, 0, 0, hx=.44, hz=1.1, hr=.7, n='Pintu', w=.88); col(17.05, 21.97, .9, .1); vc(slab(16.5, 17.6, 22.3, 22.35, 0, 2.3, 'dark', 'y')); vc(bx(18.55, 21.88, 1.35, .5, .03, .7, 'red', .004), bx(17.95, 21.885, 1.55, .3, .012, .21, 'paper', .002))
def files(w, h, d, k, seed):
    r = np.random.default_rng(seed); p = [bx(s * (w / 2 - .01), 0, .08, .02, d, h - .08, k, .002) for s in (-1, 1)] + [bx(0, d / 2 - .006, .08, w, .012, h - .08, k, 0), bx(0, 0, h - .02, w, d, .02, k, .002)] + [bx(s * (w / 2 - .05), q, 0, .04, .04, .08, 'black', .004) for s in (-1, 1) for q in (-d / 2 + .05, d / 2 - .05)]
    for j in range(5):
        q = .08 + j * (h - .10) / 5; p.append(bx(0, 0, q, w - .04, d - .01, .018, k, .001)); x = -w / 2 + .05
        while x < w / 2 - .06:
            t = r.uniform(.035, .075); b = r.random(); hh = r.uniform(.22, .30)
            if b < .86: p.append((box(t - .006, d * .75, hh, .002).xf(Tr(x + t / 2, -.01 + r.uniform(-.02, .02), q + .018 + hh / 2) @ Ry(r.uniform(-.05, .05))), ['paper', 'white', 'pet', 'grey', 'paper', 'blue', 'white'][r.integers(7)]))
            x += t
    return p
put(at(files(.95, 1.95, .33, 'offwhite', 5), 11.99, 19.45, 0, E)); put(at(files(.95, 1.95, .33, 'greycab', 6), 11.99, 20.45, 0, E)); col(11.99, 19.95, .36, 2.0, 0, 1.95); put(at(P(bx(0, 0, 0, .36, .26, .16, 'dgrey', .01)), 11.98, 19.35, 1.95, E))
US = (11.98, 18.80); put(at(P((lathe([(.10, 0), (.105, 0), (.115, .46), (.110, .46), (.10, .004), (0, .004)], 22), 'alu')), *US)); put(at(umbrella('black'), US[0] - .03, US[1] + .03, .006, 1)); put(at(umbrella('dgrey'), US[0] + .04, US[1] + .02, .006, 3)); obj('umbrella', mesh_('umbrella', umbrella()), US[0] + .01, US[1] - .05, .006, 2); mesh_('umbrellaopen', umbrella_open()); use('umbrella', US[0], US[1], .7, .3); col(*US, .22, .22, 0, .6)
# booths: four little rooms along the corridor
BW = 1.95; bdoor = None
for i in range(4):
    y0 = 22.1 + i * BW; y1 = y0 + BW; xw = 13.6
    lm(slab(xw - .03, xw + .06, y0, y0 + .34, 0, 2.66, 'beech', 'xXyY', 'z', .003), slab(xw - .03, xw + .06, y1 - .38, y1, 0, 2.66, 'beech', 'xXyY', 'z', .003), slab(xw - .03, xw + .06, y0 + .34, y1 - .38, 2.18, 2.66, 'beech', 'xXz', 'z', .003)); 
    lm(slab(xw + .06, 15.5, y1 - .05, y1, 0, 2.45, 'felt', 'yY', 'z')) if i < 3 else None; lm(slab(xw + .06, 15.5, 29.88, 29.92, 0, 2.45, 'felt', 'y', 'z')) if i == 3 else None; lm(slab(xw + .06, 15.5, 22.04, 22.1, 0, 2.45, 'felt', 'Y', 'z')) if i == 0 else None
    col(xw + .02, y0 + .15, .1, .38, 0, 2.7); col(xw + .02, y1 - .17, .1, .42, 0, 2.7); col(14.55, y1 - .025, 1.95, .06, 0, 2.7); yc = (y0 + y1) / 2
    lm(bx(15.18, yc - .02, 0, .62, BW - .10, .30, 'beech', .006, g='y'), (cushion(.62, BW - .12, .14, .045, .012, 3, 5, 'y').xf(Tr(15.17, yc - .02, .37)), 'olive'), (cushion(.12, BW - .12, .55, .05, .012, 3, 5, 'y').xf(Tr(15.43, yc - .02, .74)), 'olive')); col(15.18, yc, .64, BW - .1, 0, .44, 0, 1)
    for d in (-.45, .4): seat(15.10, yc + d, .44, E, 'booth')
    lm((prism(rrect(.44, .80, .06, 4), .024, .005).xf(Tr(14.45, yc + .1, .70)), 'oakt')); vc(cy(14.45, yc + .1, 0, .028, .70, 'black', 14), cy(14.45, yc + .1, 0, .19, .012, 'black', 26)); col(14.45, yc + .1, .4, .74, .66, .73, 0, 1)
    dw_ = BW - .34 - .38 - .01; g = P(*[bx(q, 0, .008, .085, .04, 2.155, 'beech', .003) for q in (.0425, dw_ - .0425)], bx(dw_ / 2, 0, .008, dw_ - .17, .04, .10, 'beech', .003, g='x'), bx(dw_ / 2, 0, 2.075, dw_ - .17, .04, .09, 'beech', .003, g='x'), bx(dw_ / 2, 0, .10, dw_ - .16, .008, 1.98, 'glassd', 0), *[(lathe([(0, 0), (.012, 0), (.012, .025), (.026, .035), (.028, .05), (.018, .06), (0, .062)], 16).xf(Tr(dw_ - .045, s * .02, 1.02) @ Rx(-s * E)), 'chrome') for s in (-1, 1)])
    obj('door', mesh_('boothdoor', g), xw + .015, y0 + .345, 0, E, open=1.5, hx=dw_ / 2, hz=1.1, hr=.75, n='Pintu bilik', big=1, w=dw_, booth=i)
    lm(bx(14.5, yc, 2.385, .16, .16, .014, 'lampc', 0)); W['lamp'].append([14.5, yc, 2.38, .16, .16, 'c', 26]); use('booth', 14.5, yc, 1.2, .1, y0=y0, y1=y1)
put(at(laptop('laptop', 18), 14.42, 25.1, .724, -E)); put(at(mug('teal'), 14.46, 23.4, .724))

# ================================================================== meeting room behind the first door (not in the film, made up)
put(at(meeting_table(), 10.2, 19.6), 'lm'); col(10.2, 19.6, 1.0, 2.2, .68, .745, 0, 1); col(10.2, 19.6, .3, 1.5, 0, .7)
for s in (-1, 1):
    for y in (18.95, 19.7, 20.45): chair(oc if y != 19.7 else ocs, 10.2 + s * .92, y, s * E + (pi if 0 else 0) if s > 0 else -E)
vc(bx(8.735, 19.6, 1.12, .045, 1.46, .84, 'black', .006)); W['use'].append(dict(t='tv', x=8.7595, y=19.6, z=1.54, r=.8, a=E, w=1.42, h=.80, tilt=0)); lm(bx(8.93, 19.6, 0, .42, 1.8, .5, 'oak', .004, g='y')); col(8.93, 19.6, .44, 1.8, 0, .5, 0, 1); put(at(blade_plant(8, 20, 1.5), 8.98, 21.55)); col(8.98, 21.55, .3, .3, 0, .6); put(at(mug('white'), 10.0, 19.0, .745)); put(at(papers(3, 41), 10.35, 20.1, .745, 1.4)); put(at(marker(), 10.2, 19.6, .753)) if 0 else None

# ================================================================== carpet room
for x, y, a in ((10.4, 32.2, 0), (12.0, 32.2, 0), (10.4, 32.95, pi), (12.0, 32.95, pi), (15.0, 33.4, 0), (16.6, 33.4, 0), (15.0, 34.15, pi), (16.6, 34.15, pi), (10.4, 35.6, 0), (12.0, 35.6, 0)):
    put(at(desk_b(), x, y, 0, a), 'lm'); col(x, y, 1.5, .72, .68, .74, 0, 1); [col(x + s * .72, y, .04, .68, 0, .7) for s in (-1, 1)]; r = np.random.default_rng(int(x * 100 + y * 10)); f = 1 if a else -1
    put(at(monitor_stand() if r.random() < .6 else laptop('laptop', 18), x + r.uniform(-.1, .1), y - f * .12, .738, a + r.uniform(-.1, .1))); put(at(keyboard('white' if r.random() < .5 else 'black'), x, y + f * .16, .738, a)); put(at(flask(['white', 'teal', 'black'][r.integers(3)]), x + .5, y, .738)); put(at(papers(3, int(x * 7)), x - .5, y + f * .08, .738, .2)); chair(oc, x + r.uniform(-.1, .1), y + f * .68, (pi if a else 0) + r.uniform(-.4, .4))
for x in np.linspace(8.8, 19, 7)[:-1]: vc(slab(x + .02, x + 1.68, 37.90, 37.906, .12, 2.6, 'frost', 'y')); vc(slab(x - .02, x + .02, 37.86, 37.94, 0, 2.8, 'alu', 'xXy'))
vc(slab(8.8, 19, 37.86, 37.94, 0, .12, 'black', 'yZ'), slab(8.8, 19, 37.86, 37.94, 2.6, 2.64, 'alu', 'yz')); lm(slab(9.2, 10.8, 37.45, 37.85, 0, .75, 'offwhite', 'xXyZ', 'x', .003)); col(10.0, 37.65, 1.6, .4, 0, .75, 0, 1); put(at(blade_plant(12, 20, 1.7), 18.3, 37.4)); col(18.3, 37.4, .35, .35, 0, .7); put(at(P(bx(0, 0, 0, .46, .34, .22, 'pet', .02), bx(0, 0, .2, .48, .36, .025, 'purple', .006)), 13.75, 30.5)); col(13.75, 30.5, .48, .36, 0, .22)

# ================================================================== ceiling
def troffer(x, y, z, a, g, p=46):
    k = 'lampo' if g == 'o' else 'lampc'; q = P(bx(0, 0, -.012, 1.22, .32, .02, 'white', .003), *[bx(0, s * .072, -.0125, 1.14, .115, .002, k, 0) for s in (-1, 1)], *[bx(-.57 + i * .057, 0, -.028, .003, .27, .017, 'alu', 0) for i in range(21)], bx(0, 0, -.028, 1.16, .012, .017, 'alu', 0)); put(at(q, x, y, z, a)); W['lamp'].append([x, y, z - .04, 1.15 if abs(cos(a)) > .5 else .27, .27 if abs(cos(a)) > .5 else 1.15, g, p])
for x in (2.2, 5.0, 7.8): troffer(x, 4.6, H, 0, 'o'); troffer(x, 2.3, H, 0, 'o', 40)
for x in (10.4, 13.4, 16.4):
    for y in (3.2, 6.2, 9.2, 12.2, 15.2): troffer(x, y, H, 0, 'o')
for x in (13.4, 16.4): troffer(x, 18.2, H, 0, 'o'); troffer(x, 20.8, H, 0, 'o', 40)
for y in (23.2, 25.4, 27.6, 29.4): troffer(12.7, y, 2.65, 0, 'c', 30)
troffer(10.2, 18.6, 2.7, 0, 'c'); troffer(10.2, 20.6, 2.7, 0, 'c')
for x in (10.6, 13.6, 16.6):
    for y in (31.6, 34.0, 36.4): troffer(x, y, 2.8, 0, 'c')
def dl(x, y, z, g='o', p=7): vc((lathe([(.050, -.004), (.062, -.004), (.062, 0)], 20).xf(Tr(x, y, z)), 'white'), (lathe([(.001, -.002), (.050, -.002)], 18).xf(Tr(x, y, z) @ Rx(pi)), 'lampo' if g == 'o' else 'lampc')); W['lamp'].append([x, y, z - .02, .08, .08, g, p])
for x in (1.2, 3.4, 7.6, 9.4, 12.4, 14.3, 16.2, 18.2): dl(x, .85, HP)
for y in (3.0, 6.6, 10.2, 13.8, 17.4, 20.6): dl(18.35, y, HP)
for y in (23.9, 25.2, 26.6, 28.6): dl(12.05, y, 2.65, 'c', 9)
for x, y in ((9.2, 17.02), (10.2, 17.02), (11.2, 17.02)): dl(x, y - .18, H, 'o', 8)
for x, y in ((3.6, 3.4), (12.0, 7.7), (12.0, 13.6), (14.9, 10.6), (14.9, 16.7), (6.4, 3.4)): vc(cy(x, y, H - .035, .055, .035, 'white', 18, .06))
for x, y, L in ((6.3, 1.75, 1.6), (12.0, 1.75, 1.6), (17.45, 9.0, 0), (17.45, 15.0, 0)):
    for j in range(4): vc(slab(x - (L / 2 if L else .06) + (0 if L else j * .03), x + (L / 2 if L else -.05) + (0 if L else j * .03), y - .05 + (j * .03 if L else -.75), y - .04 + (j * .03 if L else .8), H - .003, H, 'black', 'z'))
for x, y in ((8.95, 16.8), (17.6, 1.7)): vc((lathe([(0, -.075), (.03, -.065), (.045, -.03), (.05, 0)], 16).xf(Tr(x, y, H)), 'black'), cy(x, y, H - .012, .056, .012, 'white', 18))

# ================================================================== things to take along (they may be picked up, used, thrown)
T1 = .743
obj('laptop', mesh_('lapbase', laptop_base()), 1.28, 3.42, T1, -E - .25, lid=mesh_('laplid', laptop_lid())); use('laptop', 1.22, 3.40, T1 + .12, .22)
vc((box(.23, .19, .003, .001).xf(Tr(1.18, 2.95, T1 + .0015) @ Rz(.2)), 'maroon')); put(at(mouse('mint'), 1.17, 2.95, T1 + .003, -E)); put(at(lunch(), 1.24, 3.92, T1, .35)); 
def wire(pts, k='kraft', r_=.0016): return (tube(pts, r_, 5, 60), k)
r = np.random.default_rng(1); vc(wire([(1.55 + .09 * cos(t) * (1 - .1 * i), 3.95 + .06 * sin(t), T1 + .003 + .002 * (i % 2)) for i, t in enumerate(np.linspace(0, 11, 16))], 'grey')); obj('buds', mesh_('buds', P(*[(cushion(.018, .014, .014, .006, .001, 2, 2).xf(Tr(x, y, .008)), 'steel') for x, y in ((0, 0), (.026, .012))])), 1.53, 3.98, T1, 0); use('buds', 1.55, 3.96, T1 + .02, .12)
for n, p in dict(tumbler=tumbler(), can=can('red'), canb=can('blue'), bottle=bottle(), mug=mug('teal'), lunch=lunch(), popcorn=popcorn(), fries=fries(), cookie=cookie(), apple=apple(), ball=ball(), paper=sheetpaper(), marker=marker(), glassw=tumblerglass() + fill('pet'), glassj=tumblerglass() + fill('juice'), glass0=tumblerglass()).items(): mesh_(n, p)
for n, x, y, z_, a in (('tumbler', 1.52, 3.76, T1, 0), ('apple', 5.25, 3.25, .75, 0), ('mug', 5.05, 3.0, .75, 1), ('ball', 12.95, 3.3, T1, 0), ('ball', 12.6, 7.4 - .0, 0, 0), ('ball', 9.35, 7.2, 0, 0), ('bottle', 16.0, 2.4, T1, 0), ('can', 5.2, .95, .743, 0), ('lunch', 4.78, 1.0, .743, .2), ('ball', 11.2, 8.35, T1, 1)): obj('item', n, x, y, z_, a, item=1)

ZONES = [[0, 8.6, 0, 6.4, 0, 3.2, 5.6, 2.2, 1.5], [8.6, 19, 0, 8.6, 0, 3.0, 13.6, 4.2, 1.6], [8.6, 19, 8.6, 21.9, 0, 3.0, 13.4, 12.9, 1.6], [11.8, 13.6, 22, 30, 0, 2.65, 12.7, 25.5, 1.4], [13.65, 15.5, 22.1, 30, 0, 2.4, 14.2, 24.6, 1.4], [8.8, 19, 30, 38, 0, 2.8, 13.6, 34.6, 1.5], [8.7, 11.7, 17.3, 21.9, 0, 2.7, 10.2, 19.0, 1.4]]
# light on the small things is kept per vertex: give their larger faces more vertices
def _big(m, k): d = np.sort(np.ptp(m.P, axis=0)); return len(m.T) <= 120 and k not in ('paper', 'leaf', 'leaf2', 'pet', 'glass', 'blackg') and (d[1] > .17 or d[2] > .4 and k != 'alu')
W['vc'] = [(fine(m, .22) if _big(m, k) else m, k) for m, k in W['vc']]
