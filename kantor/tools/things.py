"""The furniture and the small things. Every function returns a part: a list of (mesh, material name)."""
from geo import *
rng = np.random.default_rng(7)

# name: layer, tint, roughness factor (1 = as the texture), metal, tiles per metre, glow kind
# glow: 1 office lamps, 2 corridor and room lamps, 3 the mushroom lamp, 4 daylight through cloth, 5 always on, 6 fridge light, 7 microwave light
LAY = 'flat floor walnut teak oak leather fabric mesh quartz plaster ceiling carpet rug linen'.split()
MAT = dict(
    wall=('plaster', '#f1ede4', 1, 0, 1, 0), warm=('plaster', '#efe6d3', 1, 0, 1, 0), pier=('plaster', '#d9d6cf', 1, 0, 1, 0), pink=('plaster', '#d9c2ba', 1, 0, 1, 0), bluegrey=('flat', '#8d9fae', .9, 0, 1, 0),
    beige=('flat', '#d9b88c', 1.1, 0, 1, 0), ceil=('ceiling', '#f0eee9', 1, 0, 1 / 2.4, 0), ceilp=('plaster', '#f0eee9', 1, 0, 1, 0), floor=('floor', '#ffffff', 1, 0, 1 / 2.4, 0), carpet=('carpet', '#85868b', 1, 0, 1.1, 0), rug=('rug', '#ffffff', 1, 0, 1.25, 0),
    walnut=('walnut', '#c79a78', 1, 0, 1.1, 0), teak=('teak', '#d69a5e', 1, 0, 1.15, 0), teakd=('teak', '#c0814c', 1, 0, 1.6, 0), oak=('oak', '#e8c698', 1, 0, 1.1, 0), oakt=('oak', '#dfae84', 1, 0, 1.1, 0), beech=('walnut', '#d59a6c', .95, 0, .9, 0), door=('walnut', '#b98960', .95, 0, .9, 0), slat=('oak', '#a97b52', 1, 0, 1.4, 0), dark=('flat', '#2b211c', 1.1, 0, 1, 0),
    leather=('leather', '#8f6552', 1, 0, 2.2, 0), leatherg=('leather', '#2f3835', .85, 0, 2.6, 0), olive=('fabric', '#b3b78c', 1, 0, 1.6, 0), felt=('fabric', '#c9beac', 1, 0, 1.3, 0), velvet=('fabric', '#77736f', 1, 0, 2.2, 0), cloth=('fabric', '#25262a', 1, 0, 3, 0), white_cloth=('fabric', '#efe9df', 1, 0, 3, 0), redcloth=('fabric', '#b3203a', 1, 0, 3, 0), mesh=('mesh', '#2c2d31', 1, 0, 9, 0), jacket=('fabric', '#1d1e24', 1, 0, 2.4, 0),
    quartz=('quartz', '#fbfaf6', 1, 0, 1, 0), desk=('flat', '#ece5d8', .62, 0, 1, 0), white=('flat', '#f2f1ed', .7, 0, 1, 0), whiteg=('flat', '#f4f3f0', .36, 0, 1, 0), offwhite=('flat', '#e9ece5', .75, 0, 1, 0), greencab=('flat', '#cfddc4', .7, 0, 1, 0), greycab=('flat', '#dde0de', .7, 0, 1, 0), grey=('flat', '#8d8f92', .9, 0, 1, 0), dgrey=('flat', '#4a4c50', 1, 0, 1, 0), bluetray=('flat', '#7d8fa3', .8, 0, 1, 0),
    black=('flat', '#1b1b1d', .85, 0, 1, 0), blackm=('flat', '#212124', 1.2, 0, 1, 0), blackg=('flat', '#0d0d0f', .26, 0, 1, 0), panel=('flat', '#26201d', .95, 0, 1, 0), fridge=('flat', '#17181b', .56, .25, 1, 0),
    chrome=('flat', '#d8dadc', .3, 1, 1, 0), steel=('flat', '#b9bcc0', .62, 1, 1, 0), alu=('flat', '#c9ccd0', .8, .85, 1, 0), laptop=('flat', '#b8bbc0', .72, .7, 1, 0),
    red=('flat', '#b91d2c', .6, 0, 1, 0), redd=('flat', '#8e1420', .8, 0, 1, 0), rose=('flat', '#cf9d8c', .72, .6, 1, 0), navy=('fabric', '#2b3450', 1, 0, 3, 0), pinkt=('flat', '#e0165f', .55, 0, 1, 0), yellow=('flat', '#e8b92c', .8, 0, 1, 0), green=('flat', '#3f8b57', .9, 0, 1, 0), blue=('flat', '#2d5fa8', .8, 0, 1, 0), teal=('flat', '#2a9d96', .8, 0, 1, 0), orange=('flat', '#dd7a2b', .8, 0, 1, 0), purple=('flat', '#7a4d9b', .8, 0, 1, 0), mint=('flat', '#9fd8c5', .8, 0, 1, 0), maroon=('flat', '#6e1b2b', 1.1, 0, 1, 0),
    leaf=('flat', '#4e8a3b', .85, 0, 1, 0), leaf2=('flat', '#6aa14b', .85, 0, 1, 0), stem=('flat', '#7f9a55', 1, 0, 1, 0), soil=('fabric', '#4a3728', 1, 0, 3, 0), pot=('plaster', '#b5afa6', .9, 0, 2, 0),
    paper=('flat', '#f3f1ea', 1.5, 0, 1, 0), kraft=('fabric', '#c79a63', 1, 0, 2, 0), card=('fabric', '#b58453', 1, 0, 1.5, 0), rubber=('flat', '#161617', 1.5, 0, 1, 0), foam=('fabric', '#f7f4ee', 1, 0, 3, 0), food=('leather', '#d39a4e', 1, 0, 9, 0), cookie=('leather', '#b9793e', 1.2, 0, 12, 0), choc=('flat', '#3a2116', 1, 0, 1, 0), rice=('carpet', '#fff8ea', .8, 0, 8, 0), juice=('flat', '#f08a24', .3, 0, 1, 0),
    curtain=('linen', '#f3f0e8', 1, 0, 1.4, 4), blind=('linen', '#f1ede2', 1, 0, 1.2, 4), lampo=('flat', '#fff4e2', 1, 0, 1, 1), lampc=('flat', '#fff1da', 1, 0, 1, 2), mush=('flat', '#fff0d2', 1, 0, 1, 3), led=('flat', '#35e07a', 1, 0, 1, 5), clock=('flat', '#59e6d0', 1, 0, 1, 5), fridgel=('flat', '#f3f8ff', 1, 0, 1, 6), microl=('flat', '#ffd48a', 1, 0, 1, 7),
    glass=('flat', '#dfeeee', .1, 0, 1, 0), glassd=('flat', '#5a5148', .1, 0, 1, 0), pet=('flat', '#cfe6ee', .16, 0, 1, 0), microglass=('flat', '#0b0b0c', .12, 0, 1, 0), frost=('flat', '#a9c4c4', .8, 0, 1, 0))
ALPHA = dict(glass=.10, glassd=.20, pet=.24, microglass=.72, frost=.62)     # the see-through ones

def P(*L): return list(L)
def move(part, A): return [(m.xf(A), k) for m, k in part]
def at(part, x=0, y=0, z=0, a=0): return move(part, Tr(x, y, z) @ Rz(a))
def bx(x, y, z, sx, sy, sz, k, r=.004, s=1, g='z', faces='xXyYzZ'):
    """box by its lower corner centre: x, y centre, z bottom"""
    return (box(sx, sy, sz, r, s, g, faces).xf(Tr(x, y, z + sz / 2)), k)
def cy(x, y, z, r, h, k, seg=18, r2=None, b=.002): return (cyl(r, h, seg, r2, b).xf(Tr(x, y, z)), k)
def rod(a, b, r, k, seg=8, taper=None): return (tube([a, b], r, seg, taper=taper), k)
def flip2(m): return join([m, M(m.P, -m.N, m.UV, m.T[:, ::-1])])

# ------------------------------------------------------------------ seats: the sitter looks along +y, seat over the origin
def base5(k):
    p = []
    for i in range(5):
        a = i * 72 * D + .3; c, s = cos(a), sin(a); p.append((tube([(.02 * c, .02 * s, .105), (.16 * c, .16 * s, .098), (.31 * c, .31 * s, .07)], (.021, .014), 8, 5, taper=[1.15, .75]), k))
        p.append(cy(.31 * c, .31 * s, .045, .010, .03, 'black', 8)); w = cyl(.029, .042, 12, b=.006).xf(Tr(.31 * c, .31 * s, .029) @ Rz(a + .6) @ Rx(90 * D) @ Tr(0, 0, -.021)); p.append((w, 'rubber'))
    return p + [cy(0, 0, .075, .034, .06, k, 14), cy(0, 0, .13, .024, .16, 'black', 12), cy(0, 0, .28, .014, .12, 'chrome', 12)]
def office_chair(k='black'):
    p = base5(k) + [bx(0, -.01, .392, .20, .26, .045, 'black', .012)]; p.append((cushion(.50, .47, .075, .034, .012, 3, 5).xf(Tr(0, .01, .462)), 'cloth'))
    def back(u, v): t = 2 * u - 1; w = .235 - .03 * v ** 2; return t * w, -.235 - .055 * v + .055 * t * t - .035 * np.exp(-((v - .28) / .22) ** 2) * -1, .565 + .47 * v
    p.append((sheet(back, 11, 13, .009), 'mesh')); e = lambda s: np.array([np.array(back(np.array(a), np.array(b)), float) for a, b in s])
    r = [(u, 0) for u in np.linspace(.08, .92, 6)] + [(1, v) for v in np.linspace(.06, .94, 7)] + [(u, 1) for u in np.linspace(.9, .1, 6)] + [(0, v) for v in np.linspace(.94, .06, 7)]
    p.append((tube(e(r) + [0, -.004, 0], .0125, 7, 52, True), 'black')); p.append((tube([(0, -.10, .41), (0, -.235, .43), (0, -.265, .56), (0, -.262, .74)], (.030, .011), 8, 12, up=(0, 1, .2)), 'black')); p.append(bx(0, -.232, .70, .30, .02, .05, 'black', .008))
    for s in (-1, 1): p += [(tube([(.17 * s, 0, .415), (.262 * s, 0, .425), (.278 * s, 0, .48), (.278 * s, 0, .645)], (.017, .011), 7, 10, up=(0, 1, 0)), 'black'), (cushion(.075, .25, .03, .013, .003, 2, 3).xf(Tr(.278 * s, .01, .662)), 'blackm')]
    return p
def shell_chair():
    n, w = 25, 18; H = .355
    def f(u, v):
        t = 2 * u - 1; a = t * 100 * D; top = H * np.maximum(np.cos(t * pi / 2), 0) ** .55; th = .024 * np.maximum(np.cos(t * pi / 2), 0) ** .35 + .0005; q = v * 2 * pi - pi / 2
        z = np.where(np.cos(q) * 0 + np.sin(q) >= 0, 1, 0); s = np.sin(q); c = np.cos(q); zz = .455 + top * .5 + np.sign(s) * np.abs(s) ** .45 * top * .5; r = .232 + .05 * (zz - .455) / H + c * th; return r * np.sin(a), .035 - r * np.cos(a) * .98 - .06 * (zz - .455) / H, zz
    p = P((sheet(f, n, w + 1), 'velvet')); pr = [(0, .398), (.17, .398), (.215, .408), (.236, .43), (.238, .452), (.222, .474), (.17, .484), (0, .487)]; p.append((lathe(pr, 26).xf(Tr(0, .03, 0) @ Sc(1, 1.02, 1)), 'velvet'))
    for sx in (-1, 1):
        for sy in (-1, 1): p.append(rod((.12 * sx, .03 + .11 * sy, .405), (.215 * sx, .03 + .215 * sy, 0), .0175, 'oak', 10, [1, .58]))
    return p + [bx(0, .03, .385, .27, .25, .016, 'black', .004)]
def wood_chair():
    p = []; R = [(-.258, .215, .650), (-.272, .05, .668), (-.262, -.10, .700), (-.200, -.225, .748), (-.085, -.285, .782)]; R = R + [(0, -.293, .787)] + [(-x, y, z) for x, y, z in R[::-1]]
    a = np.arange(12) * 30 * D; p.append((tube(R, .02, 12, 44, sec=np.c_[.0145 * np.cos(a), .026 * np.sin(a)], up=(0, .12, 1)), 'teak'))
    for s in (-1, 1):
        p += [(tube([(.262 * s, .205, .648), (.252 * s, .205, .45), (.262 * s, .235, 0)], .0195, 10, 8, taper=[.85, 1.05, 1, .62]), 'teak'), (tube([(.232 * s, -.185, .735), (.225 * s, -.200, .46), (.215 * s, -.265, 0)], .0195, 10, 8, taper=[.8, 1.05, 1, .62]), 'teak'), (tube([(.250 * s, .205, .405), (.226 * s, -.20, .405)], (.011, .021), 8), 'teak')]
    p += [(tube([(-.25, .205, .405), (.25, .205, .405)], (.011, .021), 8), 'teak'), (tube([(-.225, -.2, .41), (.225, -.2, .41)], (.011, .021), 8), 'teak')]
    return p + [(cushion(.475, .435, .055, .024, .014, 3, 6).xf(Tr(0, .004, .448)), 'white_cloth')]
def exec_chair():
    p = base5('black') + [bx(0, 0, .392, .24, .3, .04, 'black', .01), (cushion(.55, .54, .12, .05, .02, 4, 6).xf(Tr(0, .02, .48)), 'leatherg'), (cushion(.54, .11, .72, .05, .03, 4, 7, 'z').xf(Tr(0, -.29, .87) @ Rx(-.14) @ Rx(0)), 'leatherg')]
    p[-1] = (cushion(.54, .11, .72, .05, .03, 4, 7, 'z').xf(Tr(0, -.285, .86) @ Rx(.13)), 'leatherg')
    for s in (-1, 1): p += [(tube([(.27 * s, .19, .44), (.31 * s, .20, .52), (.31 * s, .15, .67), (.31 * s, -.12, .68), (.29 * s, -.25, .66)], .013, 8, 18), 'chrome'), (cushion(.06, .27, .03, .013, .004, 2, 3).xf(Tr(.31 * s, .02, .692)), 'leatherg')]
    return p

# ------------------------------------------------------------------ tables
def round_table():
    p = P((prism(disc(.78, 72), .034, .009).xf(Tr(0, 0, .716)), 'teak'), cy(0, 0, .0, .335, .022, 'teakd', 40), cy(0, 0, .69, .28, .026, 'teakd', 40), cy(0, 0, .02, .17, .67, 'dark', 24))
    for i in range(30): a = i * 12 * D; c, s = cos(a), sin(a); p.append((tube([(.315 * c, .315 * s, .02), (.225 * c, .225 * s, .70)], .02, sec=[(-.019, -.012), (.019, -.012), (.019, .012), (-.019, .012)], up=(c, s, 0)), 'teakd'))
    return p
def cafe_table(sx=.75, sy=.75): return P(bx(0, 0, .715, sx, sy, .028, 'oakt', .003, g='y'), cy(0, 0, .02, .033, .69, 'black', 18), bx(0, 0, 0, .42, .42, .012, 'black', .004), bx(0, 0, .70, .3, .3, .015, 'black', .003))
def light_table():
    p = P((prism(rrect(1.2, .74, .16, 8), .024, .006, 'y').xf(Tr(0, 0, .716)), 'oak'))
    for s in (-1, 1): p += [rod((.36 * s, -.10, .712), (.50 * s, -.28, 0), .021, 'white', 10, [1.1, .7]), rod((.36 * s, .10, .712), (.50 * s, .28, 0), .021, 'white', 10, [1.1, .7]), (tube([(.40 * s, -.16, .45), (.40 * s, .16, .45)], .014, 8), 'white')]
    return p + [(tube([(-.4, 0, .66), (.4, 0, .66)], .016, 8), 'white')]
def desk(L=3.2, W=1.5, trays=True):
    p = P(bx(0, 0, .705, L, W, .038, 'desk', .003, g='x'))
    for s in (-1, 1): p += [bx(s * (L / 2 - .34), 0, 0, .038, W - .34, .705, 'panel', .002)]
    p += [bx(0, 0, .33, L - .72, .022, .375, 'panel', .002), bx(0, 0, .60, L - .72, .30, .012, 'panel', .002)]
    for x in np.linspace(-L / 2 + .75, L / 2 - .75, 2 if L < 2.9 else 3) if trays else (): p += [bx(x, .085, .743, .80, .022, .085, 'black', .003), bx(x, -.085, .743, .80, .022, .085, 'black', .003), bx(x, 0, .743, .80, .15, .012, 'blackm', .002)] + [bx(x + s * .39, 0, .743, .02, .19, .085, 'black', .003) for s in (-1, 1)]
    return p
def folding_table():
    p = P(bx(0, 0, .70, 1.2, .6, .03, 'whiteg', .008))
    for s in (-1, 1): p += [rod((.48 * s, -.26, 0), (.44 * s, .22, .70), .013, 'white', 8), rod((.48 * s, .26, 0), (.44 * s, -.22, .70), .013, 'white', 8)]
    return p + [rod((-.46, .26, .02), (.46, .26, .02), .010, 'white'), rod((-.46, -.26, .02), (.46, -.26, .02), .010, 'white')]
def desk_b():
    return P(bx(0, 0, .71, 1.5, .72, .028, 'oak', .003, g='x'), *[bx(s * .72, 0, 0, .03, .68, .71, 'white', .004) for s in (-1, 1)], bx(0, .30, .34, 1.40, .018, .37, 'white', .003), bx(.50, .02, .05, .40, .52, .58, 'white', .006), bx(.50, -.245, .44, .385, .012, .17, 'white', .003), bx(.50, -.245, .25, .385, .012, .17, 'white', .003), bx(.50, -.245, .06, .385, .012, .17, 'white', .003))
def meeting_table():
    return P((prism(rrect(1.0, 2.2, .12, 6), .03, .005, 'y').xf(Tr(0, 0, .715)), 'oakt'), *[bx(0, s * .72, 0, .6, .06, .715, 'black', .006) for s in (-1, 1)], bx(0, 0, .55, .05, 1.4, .10, 'black', .004))
def side_table(): return P(cy(0, 0, .52, .24, .012, 'glass', 36), cy(0, 0, .018, .018, .50, 'white', 12), cy(0, 0, 0, .15, .018, 'white', 28))

# ------------------------------------------------------------------ green things
def leafdisc(r, bend=.25):
    a = np.arange(11) * 2 * pi / 11; ring = lambda q, z: np.c_[q * np.cos(a), q * np.sin(a), np.full(11, z)]; Q = np.concatenate([[[0, 0, 0]], ring(r * .6, .06 * r), ring(r, -bend * r)]); j = np.arange(11); k = (j + 1) % 11
    T = np.concatenate([np.stack([j * 0, 1 + j, 1 + k], -1), np.stack([1 + j, 12 + j, 12 + k], -1), np.stack([1 + j, 12 + k, 1 + k], -1)]); n = np.concatenate([[[0, 0, 1.]], ring(.12, 1), ring(.45, 1)]); n /= np.linalg.norm(n, axis=1, keepdims=True); return flip2(M(Q, n, Q[:, :2], T))
def pilea(s=1, n=24, seed=1, pot='pot'):
    r = np.random.default_rng(seed); p = P((lathe([(0, 0), (.052, 0), (.062, .10), (.056, .10), (.054, .088), (0, .088)], 24), pot), (lathe([(0, .087), (.055, .087)], 20).xf(np.eye(4)), 'soil'))
    p[1] = (lathe([(.0545, .0885), (0, .0905)], 20), 'soil')
    for i in range(n):
        a = i * 137.5 * D; q = (i + .5) / n; R = .035 + .10 * q ** .7; z = .09 + .15 * (1 - q * .62) + r.uniform(-.015, .015); c, t = cos(a), sin(a); e = np.array([R * c, R * t, z]); p.append((tube([(.008 * c, .008 * t, .085), (R * .45 * c, R * .45 * t, z * .8), e], .0016, 5, 5), 'stem')); p.append((leafdisc(r.uniform(.026, .042)).xf(Tr(*e) @ Rz(a) @ Ry(.25 + .75 * q + r.uniform(-.15, .15))), 'leaf' if r.random() < .6 else 'leaf2'))
    return move(p, Sc(s))
def blade_plant(seed=3, n=16, s=1):
    r = np.random.default_rng(seed); p = P((lathe([(0, 0), (.085, 0), (.105, .16), (.096, .16), (.092, .145), (0, .145)], 24), 'white'), (lathe([(.093, .146), (0, .15)], 20), 'soil'))
    for i in range(n):
        a = i * 137.5 * D; L = r.uniform(.28, .46); w = r.uniform(.022, .036); dr = r.uniform(.35, .95)
        def f(u, v): t = v; R = L * (t * dr); z = .15 + L * (t - .55 * dr * t * t * 1.2); ww = w * np.sin(pi * np.clip(t * .92 + .06, 0, 1)) ** .7; x = (2 * u - 1) * ww; return x, R, z + np.abs(2 * u - 1) * .25 * ww
        p.append((flip2(sheet(f, 3, 9)).xf(Rz(a)), 'leaf' if i % 3 else 'leaf2'))
    return move(p, Sc(s))

# ------------------------------------------------------------------ small things, origin at the bottom
def tumbler(): return P((lathe([(0, 0), (.031, 0), (.033, .004), (.043, .195), (.045, .197), (.045, .212), (.040, .218), (0, .219)], 24), 'pinkt'), (tube([(0.008, 0, .20), (.012, 0, .285)], .0042, 7), 'pinkt'))
def can(k='red'): return P((lathe([(0, .002), (.024, 0), (.0325, .010), (.0325, .105), (.027, .117)], 20), k), (lathe([(.027, .117), (.0255, .115), (0, .115)], 20), 'steel'))
def bottle(k='pet', cap='blue'): return P((lathe([(0, 0), (.030, 0), (.033, .006), (.032, .06), (.030, .07), (.032, .08), (.032, .13), (.026, .16), (.013, .185), (.012, .195)], 18), k), cy(0, 0, .192, .015, .018, cap, 14), (lathe([(.0332, .075), (.0332, .125)], 18), 'white' if k == 'pet' else 'teal'))
def flask(k='white'): return P((lathe([(0, 0), (.034, 0), (.036, .004), (.036, .19), (.030, .205), (.026, .21)], 20), k), cy(0, 0, .208, .029, .04, 'black' if k != 'black' else 'steel', 18))
def mug(k='white'): return P((lathe([(0, 0), (.036, 0), (.040, .004), (.041, .092), (.0385, .092), (.037, .010), (0, .008)], 22), k), (tube([(.040, 0, .075), (.062, 0, .070), (.066, 0, .045), (.058, 0, .026), (.039, 0, .022)], (.0045, .006), 7, 12), k))
def tumblerglass(): return P((lathe([(0, 0), (.030, 0), (.036, .12), (.0345, .12), (.029, .008), (0, .008)], 20), 'glass'))
def fill(k): return P((lathe([(0, .009), (.0285, .009), (.0335, .10), (0, .101)], 18), k))
def lunch(open_=False): return P(bx(0, 0, 0, .17, .125, .045, 'kraft', .006), *( [] if open_ else [bx(0, 0, .044, .176, .13, .006, 'kraft', .003)]), *( [bx(0, 0, .020, .155, .11, .022, 'rice', .008), (cushion(.07, .05, .03, .014, .004, 2, 3).xf(Tr(.03, .015, .050)), 'food'), (cushion(.05, .04, .02, .009, .003, 2, 3).xf(Tr(-.045, -.015, .048)), 'leaf2'), bx(-.04, .03, .04, .03, .02, .012, 'red', .005)] if open_ else []))
def popcorn():
    r = np.random.default_rng(4); p = P((prism(rrect(.12, .075, .02), .16, .004).xf(Tr(0, 0, 0)), 'red'), bx(0, -.0385, .03, .085, .002, .09, 'white', 0))
    for i in range(34): a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .5; p.append((lathe([(0, -.010), (.008, -.007), (.0115, 0), (.008, .008), (0, .010)], 7).xf(Tr(.05 * q * cos(a), .028 * q * sin(a), .162 + .014 * r.random() * (1 - q) + .006) @ Rx(r.uniform(0, 3))), 'foam'))
    return p
def cookie(): return P((lathe([(0, 0), (.030, 0), (.034, .005), (.030, .011), (0, .013)], 18), 'cookie'), *[cy(.018 * cos(a), .018 * sin(a), .010, .004, .004, 'choc', 7) for a in (0, 1.4, 2.9, 4.1, 5.2)])
def fries(): return P(*[(box(.007, .007, .075 + .02 * (i % 3), .001).xf(Tr((i % 6 - 2.5) * .011, (i // 6 - 1) * .014, .055 + .004 * (i % 4)) @ Rx(.12 * (i % 3 - 1)) @ Ry(.1 * (i % 5 - 2))), 'yellow') for i in range(18)], (prism(rrect(.085, .055, .01), .07, .002), 'red'))
def apple(): return P((lathe([(0, .008), (.012, 0), (.030, .012), (.038, .038), (.030, .064), (.014, .072), (0, .062)], 18), 'red'), rod((0, 0, .06), (.004, 0, .085), .002, 'dark', 5))
def ball(): m = lathe([(0, -.03), (.0155, -.026), (.026, -.015), (.030, 0), (.026, .015), (.0155, .026), (0, .03)], 11); r = np.random.default_rng(2); k = {}; m.P = np.array([p * k.setdefault(tuple(np.round(p, 4)), r.uniform(.82, 1.12)) for p in m.P]); return P((m.xf(Tr(0, 0, .03)), 'paper'))
def sheetpaper(): return P(bx(0, 0, 0, .21, .297, .0012, 'paper', 0))
def marker(): return P((lathe([(0, 0), (.008, 0), (.008, .10), (.0095, .10), (.0095, .135), (0, .135)], 10), 'blue'))
def laptop_base(k='laptop'):
    p = P((prism(rrect(.325, .225, .012, 3), .015, .003).xf(Tr(0, 0, 0)), k), bx(0, .030, .0148, .285, .110, .0008, 'black', 0)); 
    for j in range(5):
        for i in range(13): p.append((box(.0185, .0175, .0022, 0, faces='xXyYZ').xf(Tr(-.1296 + i * .0216, .073 - j * .0212, .0166)), 'blackm'))
    return p + [bx(0, -.068, .0149, .105, .066, .0006, 'grey', 0)]
def laptop_lid(k='laptop'): return P((prism(rrect(.325, .218, .012, 3), .006, .0015).xf(Rx(90 * D) @ Tr(0, .109, 0)), k), bx(0, -.0064, .006, .312, .0008, .206, 'blackg', 0))    # stands up from the hinge, screen on the -y side
def laptop(k='laptop', a=20): return laptop_base(k) + move(laptop_lid(k), Tr(0, .108, .013) @ Rx(-a * D))
def monitor(): return P(bx(0, 0, -.165, .56, .022, .33, 'black', .004), bx(0, .02, -.09, .20, .03, .18, 'black', .008), bx(0, -.0115, -.152, .545, .001, .308, 'blackg', 0))
def monitor_arm(z=.36): return P(cy(0, 0, 0, .05, .018, 'black', 20), cy(0, 0, .015, .017, z - .10, 'black', 14), (tube([(0, 0, z - .1), (.02, -.06, z - .07), (0, -.13, z)], .015, 8, 8), 'black'), (tube([(0, -.13, z), (0, -.16, z)], .02, 10), 'black')) + at(monitor(), 0, -.185, z)
def monitor_stand(): return P((prism(rrect(.24, .19, .02), .01, .003), 'black'), bx(0, .05, .008, .06, .02, .30, 'black', .006)) + at(monitor(), 0, .02, .33)
def keyboard(k='black'):
    return P((prism(rrect(.43, .13, .01, 2), .013, .003), k), *[(box(.0175, .0175, .005, 0, faces='xXyYZ').xf(Tr(-.195 + i * .0205, .043 - j * .0205, .0155)), 'blackm' if k == 'black' else 'white') for j in range(5) for i in range(20)])
def mouse(k='black'): return P((cushion(.058, .10, .03, .014, .006, 3, 3).xf(Tr(0, 0, .017)), k))
def penpot(seed=0):
    r = np.random.default_rng(seed); p = P((lathe([(0, 0), (.036, 0), (.038, .095), (.035, .095), (.034, .006), (0, .006)], 16), ['black', 'blue', 'white', 'steel'][seed % 4]))
    for i in range(6): a = r.uniform(0, 6.28); p.append(rod((.012 * cos(a), .012 * sin(a), .01), (.030 * cos(a), .030 * sin(a), r.uniform(.13, .165)), .0038, ['blue', 'red', 'yellow', 'black', 'green'][r.integers(5)], 6))
    return p
def heart(r=.034, k='red'):       # a sticker on the back of a lid
    t = np.linspace(0, 2 * pi, 40, endpoint=False); return P((prism(np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1)[::-1] / 17 * r, .0008, .0002).xf(Rx(-90 * D)), k))
def handbag(): return P((cushion(.27, .13, .13, .05, .015, 4, 5).xf(Tr(0, 0, .065)), 'jacket'), (tube([(-.10, .02, .12), (-.13, .13, .10), (0, .20, .012), (.13, .13, .10), (.10, .02, .12)], (.016, .006), 7, 15), 'jacket'), (tube([(-.09, -.02, .13), (-.05, -.05, .150), (.05, -.05, .150), (.09, -.02, .13)], .005, 6, 9), 'black'), bx(0, -.063, .075, .05, .006, .016, 'steel', .002))
def duffel(k='navy'): return P((cushion(.40, .26, .17, .075, .02, 5, 6).xf(Tr(0, 0, .085)), k), (cushion(.27, .06, .11, .028, .008, 3, 4).xf(Tr(0, -.135, .062)), k), (tube([(-.15, .02, .165), (-.09, -.03, .195), (.09, -.03, .195), (.15, .02, .165)], (.024, .006), 7, 11), 'black'), (tube([(.19, .02, .07), (.27, .07, .008), (.33, -.02, .006), (.40, .0, .006)], (.028, .005), 7, 13), 'black'), bx(0, -.172, .066, .036, .004, .022, 'steel', .002))
def phone(): return P((prism(rrect(.074, .152, .012, 4), .008, .002), 'black'), bx(0, 0, .0079, .066, .143, .0006, 'blackg', 0))
def cable(pts, r=.0024, k='white', n=36): return (tube([(x, y, r + .0005) for x, y in pts], r, 5, n), k)
def snack(k='pinkt'): return P((cushion(.12, .16, .034, .014, .006, 3, 4).xf(Tr(0, 0, .017)), k), (box(.122, .012, .004, .001).xf(Tr(0, .083, .016)), 'white'), (box(.122, .012, .004, .001).xf(Tr(0, -.083, .016)), 'white'))
def papers(n, seed=0):
    r = np.random.default_rng(seed); p = []; z = 0
    for i in range(n): h = r.uniform(.002, .009); p.append((box(.212, .299, h, 0).xf(Tr(r.uniform(-.012, .012), r.uniform(-.012, .012), z + h / 2) @ Rz(r.uniform(-.09, .09))), 'paper')); z += h
    return p
def folders(n, seed=0):
    r = np.random.default_rng(seed); p = []; z = 0
    for i in range(n): h = r.uniform(.006, .022); p.append((box(.235, .315, h, .002).xf(Tr(r.uniform(-.02, .02), r.uniform(-.02, .02), z + h / 2) @ Rz(r.uniform(-.12, .12))), ['paper', 'green', 'yellow', 'pinkt', 'white', 'blue', 'mint'][r.integers(7)])); z += h
    return p
def book(k, h=.03): return P(bx(0, 0, 0, .16, .23, h, k, .002), bx(.004, 0, .003, .156, .222, h - .006, 'paper', 0))
def tissue(k='purple'): return P(bx(0, 0, 0, .23, .12, .075, k, .003), (flip2(sheet(lambda u, v: ((2 * u - 1) * .05 * (1 - .3 * v), .015 * np.sin(u * 9 + v * 4), .074 + v * .06 * (1 - .5 * (2 * u - 1) ** 2)), 9, 5)), 'paper'))
def sanitizer(): return P((lathe([(0, 0), (.030, 0), (.032, .004), (.032, .11), (.014, .13), (.012, .135)], 18), 'pet'), cy(0, 0, .133, .016, .02, 'white', 12), (tube([(0, 0, .15), (0, 0, .172), (.035, 0, .168)], .006, 7), 'white'))
def cardbox(sx=.4, sy=.3, sz=.28): return P(bx(0, 0, 0, sx, sy, sz, 'card', .003), bx(0, 0, sz - .0005, .05, sy + .002, .0015, 'kraft', 0))
def greybox(): return P(bx(0, 0, 0, .62, .42, .36, 'grey', .010), bx(0, 0, .34, .64, .44, .05, 'grey', .008), bx(0, -.214, .19, .09, .006, .03, 'steel', .002)) + move(folders(4, 8), Tr(0, 0, .39) @ Rz(1.57))
def backpack(k='cloth'): return P((cushion(.30, .17, .42, .07, .02, 4, 5, 'z').xf(Tr(0, 0, .21)), k), (cushion(.24, .08, .22, .035, .012, 3, 4, 'z').xf(Tr(0, -.10, .14)), k), (tube([(-.06, .05, .41), (0, .05, .46), (.06, .05, .41)], .009, 7, 9), 'black'), *[(tube([(s * .09, .08, .38), (s * .12, .16, .25), (s * .10, .09, .06)], (.02, .006), 7, 9), 'black') for s in (-1, 1)])
def gallon():
    a = [(0, .0), (.058, 0), (.072, .012), (.074, .05), (.071, .06), (.074, .07), (.074, .12), (.071, .13), (.074, .14), (.074, .19), (.060, .235), (.030, .268), (.022, .275), (.022, .285)]
    return P((lathe(a, 20), 'pet'), cy(0, 0, .283, .026, .022, 'red', 16), (tube([(-.045, 0, .245), (-.03, 0, .30), (0, 0, .315), (.03, 0, .30), (.045, 0, .245)], .004, 6, 12), 'red'))
def sandal(k='black', st='rubber'):
    o = [(.0, -.125), (.032, -.11), (.036, -.04), (.040, .05), (.044, .09), (.028, .128), (-.005, .135), (-.034, .11), (-.040, .06), (-.030, -.03), (-.030, -.10)]; q = spline([(x, y, 0) for x, y in o], 30, True)[:, :2]
    return P((prism(q, .018, .004), k), (tube([(-.034, .02, .016), (-.014, .05, .042), (.004, .075, .020)], (.007, .004), 7, 8), st), (tube([(.036, .01, .016), (.022, .045, .042), (.004, .075, .020)], (.007, .004), 7, 8), st))
def shoe(k='white'): return P((cushion(.088, .26, .03, .013, .001, 1, 2).xf(Tr(0, 0, .016)), 'white'), (cushion(.080, .235, .075, .034, .006, 2, 3).xf(Tr(0, -.004, .055)), k), (cushion(.070, .11, .05, .022, .004, 2, 2).xf(Tr(0, -.058, .095)), k), bx(0, .03, .092, .03, .07, .006, 'white', .002))
def umbrella(k='maroon'): return P((lathe([(0, 0), (.004, 0), (.005, .03), (.016, .06), (.026, .30), (.030, .52), (.016, .60), (.006, .62), (.006, .70)], 12), k), (tube([(0, 0, .70), (0, 0, .80), (.012, 0, .835), (.045, 0, .84), (.060, 0, .81), (.058, 0, .78)], .010, 8, 18), 'dark'))
def umbrella_open(k='maroon'):
    def f(u, v): a = u * 2 * pi; R = .56 * v; s = 1 - .055 * v * (.5 - .5 * np.cos(a * 8)); return R * s * np.cos(a), R * s * np.sin(a), .86 - .26 * v ** 2 - .02 * v * (.5 - .5 * np.cos(a * 8))
    p = P((flip2(sheet(f, 65, 9)), k), rod((0, 0, 0), (0, 0, .92), .005, 'steel', 8), (tube([(0, 0, 0), (0, 0, -.06), (.012, 0, -.095), (.045, 0, -.10), (.060, 0, -.07)], .010, 8, 18), 'dark'))
    return p + [rod((0, 0, .60), (.42 * cos(i * pi / 4), .42 * sin(i * pi / 4), .70), .002, 'steel', 5) for i in range(8)]
def extinguisher(): return P((lathe([(0, 0), (.066, 0), (.070, .006), (.070, .33), (.055, .375), (.022, .395), (.020, .41)], 24), 'red'), cy(0, 0, .405, .018, .03, 'steel', 12), bx(.028, 0, .435, .11, .018, .012, 'black', .004), bx(.03, 0, .458, .10, .018, .010, 'black', .004), (tube([(-.018, 0, .42), (-.075, 0, .40), (-.092, 0, .28), (-.085, 0, .10)], .009, 7, 14), 'rubber'), cy(-.085, 0, .02, .020, .09, 'black', 12, .010), (lathe([(.0712, .10), (.0712, .24)], 24, .6, 2.6), 'white'))
def desklamp(): return P(cy(0, 0, 0, .075, .02, 'white', 24), rod((0, 0, .015), (0, .02, .27), .010, 'white'), rod((0, .02, .27), (0, -.12, .37), .010, 'white'), (lathe([(.055, 0), (.050, .05), (.02, .07), (0, .07)], 20).xf(Tr(0, -.13, .325) @ Rx(-.5)), 'white'))
def mushroom_lamp(): return P((lathe([(0, 0), (.055, 0), (.058, .008), (.030, .03), (.020, .10), (.022, .19), (0, .19)], 26), 'white'), (lathe([(.020, .175), (.115, .165), (.122, .172), (.112, .205), (.075, .245), (.03, .262), (0, .265)], 32), 'mush'))
def toaster_oven(): return P(bx(0, 0, .02, .34, .26, .20, 'whiteg', .015), bx(-.03, -.131, .05, .23, .004, .14, 'microglass', .002), bx(-.03, -.15, .18, .20, .014, .014, 'steel', .005))
def jar(h, k, r=.045, inside=None): return P((lathe([(0, 0), (r - .004, 0), (r, .005), (r, h * .86), (r * .82, h * .93), (r * .82, h)], 20), 'glass'), cy(0, 0, h - .004, r * .86, .022, k, 18), *([(lathe([(0, .004), (r - .005, .004), (r - .005, h * .6), (0, h * .62)], 16), inside)] if inside else []))
def blender_base(): return P((lathe([(0, 0), (.090, 0), (.095, .008), (.085, .10), (.062, .15), (0, .15)], 26), 'whiteg'), (cyl(.022, .012, 18).xf(Tr(0, -.082, .062) @ Rx(80 * D)), 'steel'))
def blender_jar(): return P((lathe([(0, .004), (.050, 0), (.055, .01), (.072, .20), (.069, .20), (.052, .014), (0, .014)], 26), 'glass'), cy(0, 0, .198, .074, .022, 'black', 26), cy(0, 0, .218, .025, .018, 'black', 16), (tube([(.070, 0, .175), (.112, 0, .165), (.115, 0, .08), (.066, 0, .05)], (.011, .007), 8, 14), 'whiteg'))
def towel_roll(): return P(cy(0, 0, 0, .075, .012, 'white', 26), (cyl(.060, .24, 30, b=.004).xf(Tr(0, 0, .012)), 'foam'), cy(0, 0, .25, .012, .05, 'white', 12), (sheet(lambda u, v: (.055 + .045 * u ** 1.4, -.028 - .02 * u, .012 + .235 * v - .05 * u * (1 - v)), 5, 5, .001), 'foam'))
def drawers(): return P(*[bx(x, 0, z, .19, .26, .085, 'pet', .006) for x in (-.1, .1) for z in (0, .09)], *[bx(x, -.133, z + .035, .05, .008, .012, 'white', .002) for x in (-.1, .1) for z in (0, .09)], *[bx(x, 0, z + .004, .16, .22, .045, k, .006) for (x, z, k) in ((-.1, 0, 'yellow'), (.1, 0, 'green'), (-.1, .09, 'orange'), (.1, .09, 'white'))])
def printer(): return P(bx(0, 0, 0, .46, .37, .17, 'whiteg', .016), bx(0, -.19, .045, .34, .03, .05, 'black', .004), bx(0, -.26, .040, .27, .16, .010, 'white', .003), bx(-.05, .02, .168, .30, .27, .012, 'greycab', .004), bx(.17, -.06, .168, .08, .18, .008, 'black', .002), bx(.17, -.09, .175, .012, .012, .003, 'led', 0)) + at(folders(9, 5), -.04, .03, .182, .1)
def bin_(): return P((lathe([(0, 0), (.115, 0), (.120, .006), (.145, .30), (.150, .305), (.140, .305), (.114, .012), (0, .012)], 28), 'dgrey'))

