"""The people of the office, sculpted as distance fields, turned into meshes and weighted to one small skeleton.
Stylised figures: a shared, neutral body; what differs is the face, the hair or the scarf, and the clothes.
Units are metres, y up, +z is where they look. Usage: python people.py [name ...]  ->  public/data/orang.bin"""
import numpy as np, json, gzip, sys, os, pickle
from numba import njit, prange
from skimage import measure
import fast_simplification as fs
HERE = os.path.dirname(os.path.abspath(__file__))
# ------------------------------------------------------------------ shapes
@njit(cache=True)
def cone(px, py, pz, ax, ay, az, bx, by, bz, r1, r2):
    ex, ey, ez = bx-ax, by-ay, bz-az; t = ((px-ax)*ex+(py-ay)*ey+(pz-az)*ez)/(ex*ex+ey*ey+ez*ez); t = min(max(t, 0.), 1.)
    return np.sqrt((px-ax-ex*t)**2+(py-ay-ey*t)**2+(pz-az-ez*t)**2)-(r1+(r2-r1)*t)
@njit(cache=True)
def ell(px, py, pz, cx, cy, cz, rx, ry, rz):
    x, y, z = (px-cx)/rx, (py-cy)/ry, (pz-cz)/rz; k0 = np.sqrt(x*x+y*y+z*z); k1 = np.sqrt((x/rx)**2+(y/ry)**2+(z/rz)**2)
    return k0*(k0-1)/max(k1, 1e-9) if k0 > 1e-6 else -min(rx, ry, rz)
@njit(cache=True)
def sm(a, b, k): h = max(k-abs(a-b), 0.)/k; return min(a, b)-h*h*k*.25
@njit(cache=True)
def sM(a, b, k): return -sm(-a, -b, k)
@njit(cache=True)
def ss(a, b, x): t = min(max((x-a)/(b-a), 0.), 1.); return t*t*(3-2*t)
@njit(cache=True)
def h3(i, j, k): n = np.sin(i*127.1+j*311.7+k*74.7)*43758.5453; return n-np.floor(n)
@njit(cache=True)
def noise(x, y, z):
    i, j, k = np.floor(x), np.floor(y), np.floor(z); u, v, w = x-i, y-j, z-k; u = u*u*(3-2*u); v = v*v*(3-2*v); w = w*w*(3-2*w); o = 0.
    for a in range(2):
        for b in range(2):
            for c in range(2): o += h3(i+a, j+b, k+c)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return o*2-1
@njit(cache=True)
def rid(t): return 2*np.sqrt(abs(np.sin(t*.5)))-1.25      # folds in cloth: round ridges, narrow valleys
# ------------------------------------------------------------------ the body. q: numbers of one person
Q = 'sx hx wx bust fw jw chin cheek ew eu el tilt nw nt lip mw neck arm sleeve hem hemr leg cut ey bs smile ny my ear ox oy oc hl'.split(); QI = {k: i for i, k in enumerate(Q)}
SA, CA = np.sin(.52), np.cos(.52)                    # arms hang 30 degrees out in the rest pose
SHY, LU, LF, LH = 1.300, .262, .238, .165            # shoulder height, upper arm, forearm, hand
HIPY, KNY, ANY = .865, .465, .085
HC, HS = np.array([0, 1.494, .012]), 1.075           # head centre and size
@njit(cache=True)
def armS(ax, y, q): return (ax-q[0])*SA+(SHY-y)*CA
@njit(cache=True)
def armU(ax, y, q): return (ax-q[0])*CA-(SHY-y)*SA
@njit(cache=True)
def torso(x, y, z, q):
    ax = abs(x); d = ell(ax, y, z, 0, 1.205, -.008, .128+(q[0]-.15)*.8, .165, .092)
    d = sm(d, cone(ax, y, z, 0, 1.306, -.016, q[0]-.028, 1.288, -.014, .052, .036), .045); d = sm(d, cone(ax, y, z, .018, 1.375, -.022, q[0]-.020, 1.316, -.016, .029, .021), .05); d = sm(d, ell(ax, y, z, 0, 1.045, .000, q[2], .13, .080), .07)
    d = sm(d, ell(ax, y, z, 0, .905, -.006, q[1], .105, .098), .07); d = sm(d, ell(ax, y, z, .052, 1.212, .050, .062, .062, .040)-.004, .06) if q[3] > .5 else d
    return sm(d, cone(ax, y, z, 0, 1.31, -.022, 0, 1.43, -.004, q[16]+.004, q[16]), .035)
@njit(cache=True)
def arm(ax, y, z, q):
    s, u = armS(ax, y, q), armU(ax, y, q); k = q[17]; d = cone(s, u, z+.012, 0., 0., 0., LU, 0., 0., .0395*k, .034*k)
    return sm(d, cone(s, u, z+.012, LU, 0., 0., LU+LF, 0., 0., .034*k, .0235*k), .02)
@njit(cache=True)
def hand(ax, y, z, q):
    s, u, w = armS(ax, y, q)-LU-LF, armU(ax, y, q), z+.012; k = .92+.08*q[17]
    s /= k; u /= k; w /= k; d = cone(s, u, w, -.02, 0, 0, .02, 0, 0, .023, .021); d = sm(d, ell(s, u, w, .050, .000, .001, .043, .0125, .035), .018)
    for i in range(4):
        c = (-.0265, -.0092, .0088, .0262)[i]; L = (.060, .074, .080, .070)[i]; e = cone(s, u, w, .078, -.001, c, .078+L*.52, -.005, c*1.06, .0090, .0084); e = sm(e, cone(s, u, w, .078+L*.52, -.005, c*1.06, .078+L, -.017, c*1.08, .0084, .0066), .004); d = sm(d, e, .007)
    d = sm(d, cone(s, u, w, .022, -.004, .024, .058, -.012, .050, .0125, .0100), .014); return sm(d, cone(s, u, w, .058, -.012, .050, .090, -.018, .058, .0098, .0076), .004)*k
@njit(cache=True)
def leg(ax, y, z, q):
    d = cone(ax, y, z, .080, HIPY, -.004, .092, KNY, .006, .078, .051); d = sm(d, cone(ax, y, z, .092, KNY, .004, .098, ANY, -.016, .050, .033), .03); return sm(d, ell(ax, y, z, .095, .345, -.018, .046, .105, .047), .03)
@njit(cache=True)
def body(x, y, z, q): ax = abs(x); return min(sm(torso(x, y, z, q), arm(ax, y, z, q), .05), leg(ax, y, z, q))
@njit(cache=True)
def hip(ax, y, z, q): return sm(ell(ax, y, z, 0, .930, -.006, q[1]+.022, .137, .121), leg(ax, y, z, q)-.027, .06)      # what a top has to clear below the waist
# ---- the head: a distance grid made from the scanned shape (heads.py), so hair, scarves and glasses fit each skull
HLO, HCE, HN = (-.168, 1.285, -.192), .004, (85, 105, 95); HSC, HOY, HOZ = .0107, 1.4593, -.006
@njit(cache=True)
def hd(x, y, z, H):
    a, b, c = (x+.168)/.004, (y-1.285)/.004, (z+.192)/.004; nx, ny, nz = H.shape; o = (max(-a, 0., a-nx+1.001)**2+max(-b, 0., b-ny+1.001)**2+max(-c, 0., c-nz+1.001)**2)**.5*.004; a = min(max(a, 0.), nx-1.001); b = min(max(b, 0.), ny-1.001); c = min(max(c, 0.), nz-1.001); i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k
    return ((H[i, j, k]*(1-a)+H[i+1, j, k]*a)*(1-b)+(H[i, j+1, k]*(1-a)+H[i+1, j+1, k]*a)*b)*(1-c)+((H[i, j, k+1]*(1-a)+H[i+1, j, k+1]*a)*(1-b)+(H[i, j+1, k+1]*(1-a)+H[i+1, j+1, k+1]*a)*b)*c+o
# ---- the head, in its own units
@njit(cache=True)
def skinf(x, y, z, q, L, H): ax = abs(x); d = sm(torso(x, y, z, q), arm(ax, y, z, q), .05); d = sm(d, hand(ax, y, z, q), .012); return sm(d, hd(x, y, z, H), .014) if y > 1.33 else d
@njit(cache=True)
def bodyf(x, y, z, q, L, H): ax = abs(x); d = sm(torso(x, y, z, q), arm(ax, y, z, q), .05); return sm(d, hand(ax, y, z, q), .012)
# ------------------------------------------------------------------ clothes
@njit(cache=True)
def folds(x, y, z, q, k):       # soft creases: where the arm meets the body, at the elbow, above the hem
    ax = abs(x); s = armS(ax, y, q); a = np.arctan2(z, x); w = noise(x*9, y*9+4, z*9); d = .0036*rid((y*.8+ax*.75)*120+w*4)*np.exp(-((ax-.115)/.045)**2-((y-1.20)/.075)**2)
    d += .0034*rid(s*150+w*4+a*1.5)*np.exp(-((s-LU-.01)/.055)**2)*(ax > .2); d += .0030*np.sin(a*5+w*3.4+y*13)*np.exp(-((y-.93)/.09)**2)*(ax < .2); return (d+.0032*noise(x*21, y*13, z*21))*k
@njit(cache=True)
def shell(x, y, z, q, o, k): ax = abs(x); return sm(torso(x, y, z, q), arm(ax, y, z, q)-.004, k)-o
@njit(cache=True)
def drape(ax, y, z, q, k):        # loose cloth does not follow the waist: it falls from the chest to the hip
    a = q[1]+.004+k; b = .098+k*.6; r = np.sqrt((ax/a)**2+((z+.004)/b)**2); return max((r-1.)*b, y-1.17)
@njit(cache=True)
def tee(x, y, z, q, L, H):
    ax = abs(x); s = armS(ax, y, q); fl = .018*ss(.06, .16, s)*(1-ss(.17, .24, s))*(ax > .13); d = sm(shell(x, y, z, q, .009, .05), hip(ax, y, z, q)+.006, .04)-fl*.55+folds(x, y, z, q, .8); d = sM(d, s-q[18], .004) if ax > q[0]-.01 and armU(ax, y, q) > -.10 else d; d = max(d, q[19]-y)
    c = np.sqrt((x/1.0)**2+(y-1.385)**2+((z-.012)/1.0)**2)-.092; rib = abs(c)-.0055; d = sM(d, -c, .003); return min(d, max(rib-.001, shell(x, y, z, q, .0115, .05)))
@njit(cache=True)
def crew(x, y, z, q, L, H):        # a plain T-shirt, close at the neck, loose at the waist
    ax = abs(x); s = armS(ax, y, q); fl = .018*ss(.06, .16, s)*(1-ss(.17, .24, s))*(ax > .13); d = sm(shell(x, y, z, q, .0135+.010*(1-ss(1.0, 1.24, y)), .05), hip(ax, y, z, q)-.004, .06)-fl*.55+folds(x, y, z, q, 1.0); d = sM(d, s-q[18], .004) if ax > q[0]-.01 and armU(ax, y, q) > -.10 else d; d = max(d, q[19]-y); return sM(d, .0805-np.sqrt(x*x+(y-1.392)**2+(z-.012)**2), .003)
@njit(cache=True)
def crewrib(x, y, z, q, L, H): c = np.sqrt(x*x+(y-1.392)**2+(z-.012)**2)-.0835; e = shell(x, y, z, q, .0118, .05); return sM(abs(c)-.0072-.0*e, abs(e)-.0026, .002)
@njit(cache=True)
def sweat(x, y, z, q, L, H):       # loose, long sleeves, ribbed cuffs
    ax = abs(x); s = armS(ax, y, q); lo = .012*ss(.05, .3, s)*(1-ss(.41, .455, s))*(ax > .13)+.010*(1-ss(.86, .95, y)); d = sm(sm(shell(x, y, z, q, .015, .06), hip(ax, y, z, q), .04), drape(ax, y, z, q, .010), .03)-lo+folds(x, y, z, q, 1.5); cu = .0012*np.sin(np.arctan2(z+.012, armU(ax, y, q))*26)*ss(.44, .45, s)
    d = sM(d+cu, s-q[18], .004) if ax > q[0] and armU(ax, y, q) > -.10 else d; d = max(d, q[19]-y); c = np.sqrt(x*x+(y-1.392)**2+(z-.012)**2)-.079; return sM(d, -c, .004)
@njit(cache=True)
def hoodie(x, y, z, q, L, H):      # a thick sweater with a pocket in front and its hood down on the back
    ax = abs(x); p = max(max(ax-(.128-.050*ss(.955, 1.055, y)), abs(y-.968)-.088), -z); d = sweat(x, y, z, q, L, H)-.0035*ss(1.36, 1.30, y)-.0048*ss(.003, -.002, p)+.0016*ss(.006, .0, abs(p+.010))*(p < 0)
    r = np.sqrt(x*x+((z+.022)/1.06)**2); f = (z+.022)/(r+1e-6); w = noise(x*16, y*13, z*16); R = .0855-.006*max(f, 0.)+.010*max(-f, 0.); Y = 1.372-.034*max(f, 0.)**1.5+.004*max(-f, 0.); a = (r-R)/.0165; b = (y-Y-(r-R)*.35)/(.030-.006*max(f, 0.)); n = np.sqrt(a*a+b*b); d1 = (n-1.)*.0165-.0022*w
    bag = ell(x, y, z, 0., 1.322, -.128, .118, .074, .036)-.0045*w+.0030*np.sin(y*90+w*3+ax*20); bag = sM(bag, -(ell(x, y, z, 0., 1.392, -.108, .070, .030, .020)), .016); return sm(d, sm(d1, bag, .030), .014)
@njit(cache=True)
def cords(x, y, z, q, L, H):
    ax = abs(x); e = 1.196 if x > 0 else 1.180; c = .026+.004*np.sin(y*36+(1. if x > 0 else 2.2)); return max(np.sqrt((ax-c)**2+(hoodie(x, y, z, q, L, H)-.0024)**2)-(.0030 if y > e+.012 else .0040), max(y-1.334, e-y)) if z > 0 else 1.
@njit(cache=True)
def collar(x, y, z, q, L, H):      # two leaves folded down round the neck, open at the front
    a = np.arctan2(x, z+.018); f = ss(-.4, .9, np.cos(a)); top = 1.400-.020*f-.10*max(z, 0.)*.5; t = top-y; r = np.sqrt((x/1.02)**2+((z+.018)/1.06)**2); r0 = q[16]+.0095+.004*f; g = r0+.0045+max(t, 0.)*(.42+.45*f)+.0065*ss(.0, .010, t)
    low = .034+.026*np.exp(-((abs(a)-.50)/.34)**2)*(z > 0); lf = max(abs(r-g)*.80-.0021, max(-t, t-low)); st = max(abs(r-r0)-.0019, max(-t-.001, t-.040)); d = sm(lf, st, .004); return sM(d, (.17+t*7.0*(1 if t > 0 else 0)*.9-abs(a))*.06 if z > -.01 else -1., .002)
@njit(cache=True)
def shirt(x, y, z, q, L, H):
    ax = abs(x); s = armS(ax, y, q); lo = (.010*ss(.09, .20, s)*(ax > .13))+.012*(1-ss(.86, 1.0, y))*(q[19] < .9); d = sm(sm(shell(x, y, z, q, .0125, .055), hip(ax, y, z, q), .04), drape(ax, y, z, q, .010), .03)-lo+folds(x, y, z, q, 1.25); d = d-.0022*ss(.0145, .0125, ax)*(z > 0)
    d = sM(d, s-q[18], .003) if ax > q[0] and armU(ax, y, q) > -.10 else d; d = max(d, max(abs(s-q[18]+.013)-.013, d-.0050 if s < q[18] else 1.)) if False else d; d = max(d, q[19]+.012*np.cos(x*22)*(ax < .15)-y); c = np.sqrt(x*x+(y-1.392)**2+(z-.004)**2)-(.080 if q[22] > .085 else .080-.017*ss(.032, .052, z)); d = sM(d, -c, .003)
    v = max(ax-.52*(y-(1.392-q[22])), .0-z); d = sM(d, -v, .003) if y > 1.392-q[22] else d; r = max(abs(s-q[18]+.014)-.0145, abs(arm(ax, y, z, q)-.0200-.004*ss(.2, .3, s))-.0042) if ax > q[0]+.05 else 1.; return min(d, r)
@njit(cache=True)
def over(x, y, z, q, L, H):        # an open overshirt with two chest pockets
    ax = abs(x); s = armS(ax, y, q); lo = .011*ss(.09, .20, s)*(ax > .13)+.016*(1-ss(.84, 1.05, y)); b = sm(sm(shell(x, y, z, q, .0190, .06), hip(ax, y, z, q)-.008, .04), drape(ax, y, z, q, .016), .03)-lo; d = b+folds(x, y, z, q, 1.5); p = max(max(abs(ax-.083)-.036, abs(y-1.150)-.044), -z); d -= .0032*ss(.002, -.001, p); fl = max(max(abs(ax-.083)-.038, abs(y-1.183)-.013), -z); d -= .0026*ss(.002, -.001, fl)
    d = sM(d, s-q[18], .003) if ax > q[0] and armU(ax, y, q) > -.10 else d; r = max(abs(s-q[18]+.020)-.021, abs(arm(ax, y, z, q)-.0285)-.0042) if ax > q[0]+.05 else 1.; d = min(d, r); d = max(d, q[19]+.016*np.cos(x*20)*(ax < .16)-y); w = .034+.10*max(y-1.22, 0.)+.05*max(1.05-y, 0.); d = sM(d, (w-ax) if z > 0 else -1., .004); return sM(d, -(np.sqrt(x*x+(y-1.395)**2+(z-.0)**2)-.085), .004)
@njit(cache=True)
def shawl(x, y, z, q, L, H):       # a wide blanket scarf round the shoulders
    ax = abs(x); s = armS(ax, y, q); b = sm(torso(x, y, z, q), arm(ax, y, z, q), .13)-.030-.016*(1-ss(1.0, 1.25, y)); a = np.arctan2(z, x); w = noise(x*7, y*5, z*7); b += .0068*np.sin(a*8+w*3.+ax*30)*(1-ss(1.30, 1.36, y))+.004*noise(x*17, y*9, z*17)
    d = max(b, s-.268-.010*np.sin(z*40)) if ax > q[0]+.02 else b; d = max(d, .985+.10*ss(.12, .24, ax)*(ax < .3)+.012*np.sin(x*31+1)-y); w = .038+.20*max(1.30-y, 0.)*(y > 1.0)+.02*np.sin(y*24+x*9); d = sM(d, (w-ax) if z > -.0 else -1., .012); r = np.sqrt((x/.98)**2+((z+.018)/1.02)**2); n = abs(r-.083-(1.375-y)*.62)-.0125+.003*np.sin(a*7+y*50); n = max(max(n, y-1.392-.015*np.sin(a*3)), 1.30-y); n = max(n, (.052+(1.36-y)*.2-ax) if z > .02 else -1.); return sm(d, n, .03)
@njit(cache=True)
def pants(x, y, z, q, L, H):
    ax = abs(x); t = ss(.80, .10, y); d = leg(ax, y, z, q)-.011-q[20]*t; d = sm(d, ell(ax, y, z, 0, .915, -.006, q[1]+.006, .105, .104), .055); w = noise(ax*9, y*7, z*9+(x > 0)*5); d += .0042*np.sin(y*78+w*4+ax*20)*(np.exp(-((y-KNY)/.075)**2)*.8+np.exp(-((y-.13)/.07)**2)*1.1)+.0036*np.sin((y-ax*.8)*85+w*2)*np.exp(-((y-.84)/.05)**2)*(z > 0)+.0025*noise(x*17, y*9, z*17); return max(max(d, .048+.012*(z > 0)*0-y), y-1.018+.0*ax)
@njit(cache=True)
def shoes(x, y, z, q, L, H):
    ax = abs(x); u = cone(ax, y, z, .100, .052, -.036, .112, .036, .108, .043, .038); u = sm(u, ell(ax, y, z, .106, .058, .040, .040, .044, .078), .03); u = sm(u, cone(ax, y, z, .099, .06, -.022, .098, .105, -.020, .041, .038), .03); u = max(max(u, .014-y), y-.108); return u-.0014*np.sin(z*230)*np.exp(-((ax-.105)/.013)**2)*ss(.030, .045, z)*ss(.105, .09, z)*(y > .06)
@njit(cache=True)
def soles(x, y, z, q, L, H): ax = abs(x); d = cone(ax, .03, z, .100, .03, -.038, .113, .03, .112, .0475, .0445); return sM(d, abs(y-.0125)-.0125, .004)
# ------------------------------------------------------------------ a scarf worn as hijab: close round the face, folded across the chest
@njit(cache=True)
def hijab(x, y, z, q, L, H):
    X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; ax = abs(X); d = ell(ax, Y, Z, 0, .034, -.018, .0930, .1030, .1100); d = sm(d, ell(ax, Y, Z, 0, -.034, .000, .0860, .078, .0800), .03); d = sm(d, ell(ax, Y, Z, 0, -.085, -.005, .0700, .060, .0660), .03)*HS; d = sm(d, hd(x, y, z, H)-.0070, .034)
    aw = abs(x); ed = 1.200+.70*max(aw-.045, 0.)+.012*np.sin(x*23+.6)-(.03 if z < 0 else 0.)*ss(0., .06, -z); b = sm(torso(x, y, z, q), arm(aw, y, z, q), .10)-.0125-.017*ss(.0, .055, y-ed); ne = cone(x, y, z, 0, 1.40, .000, 0, 1.33, -.006, .076, .092); d = sm(d, ne, .03)
    g = np.sqrt((x*.86)**2+(y-1.455)**2+.3*(z-.05)**2); w = noise(x*11, y*8, z*11); lo = 1-ss(1.36, 1.41, y); fo = lo*(.0058*rid(g*150+w*3.6+x*13)+.0034*np.sin(g*58+x*21+w*3)); d = sm(d, sM(b+fo*ss(.0, .05, y-ed), ed-y, .008), .035)
    tx = x-.070-.12*(1.28-y); tl = sm(torso(x, y, z, q), arm(aw, y, z, q), .10)-.030-.0050*rid(tx*190+1.2+w*2)-.004*ss(1.10, 1.22, y); tl = sM(sM(tl, abs(tx)-.050, .012), 1.075+.12*tx+.004*np.sin(tx*125)-y, .008) if z > -.02 else 1.; d = sm(d, max(tl, y-1.37), .012); e = (x*.80+(y-1.30)*.62); d -= .0050*ss(-.012, .010, e)*ss(1.40, 1.36, y)*ss(-.05, .0, z)
    t = (Y-q[31])/q[30]; p = 2+L[0, 0, 1]*ss(.1, -.6, t); op = ((ax/(q[29]*(1-L[0, 0, 0]*max(t, 0.)**1.4)))**p+abs(t)**p)**(1/p); rd = (op-1)*.066; hi = ss(1.36, 1.42, y); d += hi*(.0026*rid(rd*170+w*3.2+Y*7+(3. if X > 0 else 0.))*np.exp(-rd/.10)*ss(.003, .018, rd)+.0014*np.sin((Y*1.0-Z*.8)*82+w*2)*ss(.035, .075, ax)*ss(.03, -.04, Z))
    o = max(rd, -.012-Z)*HS; return sM(d, -o, .011)
@njit(cache=True)
def under(x, y, z, q, L, H):       # the band under the scarf
    X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; ax = abs(X); d = ell(ax, Y, Z, 0, .036, -.013, .0830, .0905, .0985); op = (np.abs(ax/.0660)**1.62+np.abs((Y+.016)/.1080)**1.62)**(1/1.62); return sM(min(d*HS, hd(x, y, z, H)-.0035), -max((op-1)*.058, -Z)*HS, .003)
# ------------------------------------------------------------------ hair, as locks. L[i] = [n, points..., radii]
@njit(cache=True)
def locks(x, y, z, L, k):
    d = 1.
    for i in range(L.shape[0]):
        lo = L[i, 0]; hi = L[i, 1]
        if x < lo[0] or y < lo[1] or z < lo[2] or x > hi[0] or y > hi[1] or z > hi[2]: continue
        e = 1.
        for j in range(2, L.shape[1]-1): a, b = L[i, j], L[i, j+1]; e = sm(e, cone(x, y, z, a[0], a[1], a[2], b[0], b[1], b[2], a[3], b[3]), .003)
        d = sm(d, e, k)
    return d
@njit(cache=True)
def hairlong(x, y, z, q, L, H):    # parted, close to the skull, then straight down: over the chest on both sides and over the back
    part, end, wave, vol = L[0, 0]; short, off, bun, tuck = L[0, 1]; X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; k = np.sqrt(q[4]); sg = 1. if X > 0 else -1.; tu = tuck*ss(.0, -.03, X)*ss(.026, .002, Y)*ss(-.104, -.080, Y); w = wave*ss(.03, -.14, Y); X = X+w*np.sin(Y*58+1.4*sg+Z*16); Z = Z+w*.6*np.cos(Y*52+X*16); ax = abs(X)
    dn = ss(.050, -.095, Y); rx = (.0885+.006*(vol-1))*k+(.0075*vol+.30*(off-.012))*dn; rz = .1050-.019*dn; zc = -.018-.012*dn; do = ell(X, Y, Z, 0, .036, -.018, rx, .0925, .1020); co = (np.sqrt((X/rx)**2+((Z-zc)/rz)**2)-1)*min(rx, rz); d = do if Y > .036 else co; d = sm(d*HS, hd(x, y, z, H)-.0060, .016)/HS
    a = np.arctan2(X, Z-zc); f = ss(.137, .105, Y); d += f*(.0020*noise(a*5.5, Y*5, 3.)+.0010*noise(a*12, Y*7, 7.))-.0010; d += (.0045*np.exp(-((X-part)/.0045)**2)*ss(.085, .105, Y)*ss(-.05, .0, Z)); T = q[32]; t = min(max((Y+.012)/(T+.012), 0.), 1.); wd = .0715*k*(1-t**1.8)**.60 if Y > -.012 else (.0715-.010*ss(-.012, -.115, Y))*k; z0 = .014-.052*max(ss(-.070, -.105, Y), tu)+.012*ss(.02, .09, Y); o = max(abs(X-part*t)-wd-.05*tu, z0-Z); d = sM(d, -o, .012)
    if short > .5: d = sM(d, (end+.005*noise(a*8, 1., 2.)-Y), .012); return d*HS
    d = max(d*HS, 1.300-y); u = noise(x*42, y*5, z*18); b = sm(torso(x, y, z, q), arm(abs(x), y, z, q), .09)-off-.014*vol*ss(end-.03, end+.16, y)-.012*ss(1.27, 1.36, y)+.0034*u+.0022*noise(x*95, y*7, z*40); xx = x+wave*1.1*np.sin(y*54+1.4*sg); axx = abs(xx); e = end+.030*noise(x*48, 2., z*20)+.018*noise(x*110, 5., z*30)+(.0 if z > 0 else -.02); lim = max(axx-.104-.010*vol+.05*max(1.25-y, 0.), (.054+tuck*.034*(x < 0)+.034*ss(1.345, 1.405, y)+.04*max(1.32-y, 0.)-axx) if z > -.012 else -1.); b = sM(sM(b, lim, .014), max(e-y, y-1.420), .010); return sm(d, b, .055)
@njit(cache=True)
def hairshort(x, y, z, q, L, H):
    X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; ax = abs(X); k = np.sqrt(q[4]); d = min(ell(ax, Y, Z, 0, .036, -.018, .0815*k, .0890, .0970), hd(x, y, z, H)/HS-.0050); lo = .060 if Z > .046 else (.060-(.046-Z)*1.35 if Z > .012 else (.015-(.012-Z)*.2 if Z > -.012 else max(.010-(-.012-Z)*1.4, -.050))); return (sM(d, lo-Y, .010)-.0015*noise(X*60, Y*60, Z*60))*HS
@njit(cache=True)
def dome(x, y, z, q, L, H): X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; return min(ell(X, Y, Z, 0, .036, -.018, .0830*np.sqrt(q[4]), .0905, .0985)*HS, hd(x, y, z, H)-.0065)
@njit(cache=True)
def hairtop(x, y, z, q, L, H):     # short sides with volume on top. L[0, 0]: 1 swept across the forehead, 2 combed up and back or 3 parted in the middle, smooth or in locks, volume
    st, plain, vol, _ = L[0, 0]; X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; ax = abs(X); k = np.sqrt(q[4]); d = min(ell(ax, Y, Z, 0, .036, -.018, .0815*k, .0890, .0970), hd(x, y, z, H)/HS-.0035); top = ss(.045, .105, Y); fr = ss(-.03, .05, Z); w = noise(X*34, Y*30, Z*34)
    if st < 1.5: t = .0035+vol*top*(.0150+.0050*fr+.0030*ss(-.03, .03, X))+.0070*fr*ss(.085, .05, Y)*ss(-.05, -.02, X); lo = .0600-.36*max(X+.036, 0.)-.30*max(-X-.045, 0.)
    elif st < 2.5: t = .0035+vol*top*(.0135+.0125*fr*ss(-.06, .02, X)+.0030*ss(-.05, .03, X)); lo = .0735-4.2*ax*ax
    else: t = .0035+vol*(top*(.0145+.0060*fr)*(.50+.50*ss(.001, .026, ax))+.0075*ss(.035, .065, ax)*ss(.010, .050, Y)*ss(.105, .070, Y)); lo = .0745-5.6*ax*ax
    if Z < .050: lo = lo+(min(-.012+max(Z-.030, 0.)*1.2, lo)-lo)*ss(.050, .036, Z) if Z > .010 else (.016 if Z > -.012 else max(.010-(-.012-Z)*1.4, -.050))
    if st > 2.5: t = .0010+(t-.0010)*(1-(1-ss(-.002, .024, Y-lo))*ss(.030, .050, Z))      # it rises out of the forehead, no ledge
    t = t-.0022*ss(.030, .0, Y); d -= t; a = ss(.050, .085, Y); fz = (-.55*ss(.0, -.08, Z)-.25*ss(.02, .07, Z)) if st < 1.5 else -1.5; c = a*((ax*.75 if st > 2.5 else X)*fz-Z)/np.sqrt(1+fz*fz)+(1-a)*(Z+(.35 if st < 1.5 else 1.1)*Y); cl = c*560+w*2.6
    if plain < .5: d += .0016*rid(cl)*(.45+.55*a)+.0012*noise(c*620, X*20, Y*20); lo += (.0052*np.sin(cl*.5)+.0040*w)*ss(.02, .05, Z)*(1. if st < 2.5 else .15)
    return (sM(d, lo-Y, .008)-.0010*noise(X*60, Y*60, Z*60))*HS
@njit(cache=True)
def hairbun(x, y, z, q, L, H): X, Y, Z = x/HS, (y-1.494)/HS, (z-.012)/HS; ax = abs(X); k = np.sqrt(q[4]); d = min(ell(ax, Y, Z, 0, .036, -.018, .0800*k, .0890, .0980), hd(x, y, z, H)/HS-.0045); a = np.arctan2(X, Y-.05); d += .0022*noise(a*9, Z*7, 3.)+.0016*noise(a*18, Z*8, 5.); hl = np.sqrt((ax/.0705)**2+((Y+.030)/(.030+q[32]))**2)-1; d = sM(d, -max(hl*.06, .010-Z), .006); d = sM(d, -.030-.4*max(-Z-.02, 0.)*.2-Y, .010); b = ell(X, Y, Z, 0, .062, -.128, .036, .035, .029)+.0030*np.sin(np.arctan2(X, Y-.062)*2+np.sqrt(X*X+(Y-.062)**2)*170); return sm(d, b, .012)*HS
# ------------------------------------------------------------------ small things
@njit(cache=True)
def glasses(x, y, z, q, L, H):     # upswept frames
    ex, ey, bz, ew = L[0, 0]; X, Y, Z = x/HS*.0372/(ex+.0012), ((y-ey)/HS+.0010)*1.10, (z-bz)/HS+.0885; ax = abs(X); u, v = ax-.0372, Y+.0015; v2 = v-.13*u-.0035*ss(.010, .032, u)*ss(-.005, .015, v); wd = 1+.17*min(max(v2/.025, -1.1), 1.); a = abs(u)/((.0318 if u > 0 else .0298)*wd); b = abs(v2)/(.0235 if v2 > 0 else .0262); r = np.power(a**3.1+b**3.1, 1/3.1)-1; e = r*.027; up = .0013*ss(-.004, .018, v2)+.0009*ss(.0, .02, u); fz = .0975-3.0*ax*ax; d = max(abs(e)-.0018-up, abs(Z-fz+.10*max(-v2, 0.))-.0024)
    d = min(d, cone(ax, Y, Z, .0, .0075, .0978, .0090, .0060, .0968, .0021, .0024)); d = min(d, cone(ax, Y, Z, .0690, .0185, .0830, ew/HS, .0110, -.002, .0028, .0020)); return min(d, cone(ax, Y, Z, ew/HS, .0110, -.002, ew/HS, -.012, -.022, .0020, .0018))*HS
@njit(cache=True)
def wire(x, y, z, q, L, H):        # thin metal, two bars over the nose
    ex, ey, bz, ew = L[0, 0]; X, Y, Z = x/HS*.0372/(ex+.0012), (y-ey)/HS+.0052, (z-bz)/HS+.0875; ax = abs(X); ew = ew+.0052; u, v = ax-.0378, Y; a = abs(u-.0020*ss(.0, -.024, v))/(.0282-.0022*ss(.0, -.026, v)); b = abs(v)/(.0232 if v > 0 else .0256); p = 3.6 if v > 0 else 2.7; e = (np.power(a**p+b**p, 1/p)-1)*.0255; fz = .0985-3.0*ax*ax-.05*max(-v, 0.); d = np.sqrt(e*e+(Z-fz)**2)-.00118
    d = min(d, cone(ax, Y, Z, .0, .0228, .0992, .0320, .0222, .0955, .0011, .0011)); d = min(d, cone(ax, Y, Z, .0, .0092, .1000, .0102, .0070, .0978, .0011, .0011)); d = min(d, cone(ax, Y, Z, .0650, .0100, .0860, .0705, .0104, .0800, .0014, .0013)); d = min(d, cone(ax, Y, Z, .0705, .0104, .0800, ew/HS, .0120, -.002, .0011, .0011)); return min(d, cone(ax, Y, Z, ew/HS, .0120, -.002, ew/HS, -.012, -.022, .0016, .0016))*HS
@njit(cache=True)
def acetate(x, y, z, q, L, H):     # thick round frames with a keyhole over the nose
    ex, ey, bz, ew = L[0, 0]; k = .0372/(abs(ex)+.0012)/HS; X, Y, Z = x*k, (y-ey)/HS+.0100, (z-bz)/HS+.0840; ax = abs(X); ew = ew*k+.0010; u, v = ax-.0415, Y; wd = 1+.07*min(max(v/.027, -1.1), 1.); a = abs(u)/(.0322*wd); b = abs(v)/(.0262 if v > 0 else .0276); r = np.power(a**2.4+b**2.4, 1/2.4)-1; e = r*.029; fz = .0980-3.0*ax*ax; w = .0019+.0008*ss(.0, .02, v); d = max(abs(e-.0010)-w, abs(Z-fz+.02*max(-v, 0.))-.0023)
    d = min(d, cone(ax, Y, Z, .0, .0165, .0988, .0112, .0140, .0968, .0025, .0027)); d = min(d, cone(ax, Y, Z, .0735, .0170, .0812, .0780, .0180, .0760, .0033, .0029)); d = min(d, cone(ax, Y, Z, .0780, .0180, .0760, ew, .0165, -.002, .0028, .0022)); return min(d, cone(ax, Y, Z, ew, .0165, -.002, ew, -.008, -.022, .0021, .0020))*HS
@njit(cache=True)
def thin(x, y, z, q, L, H):        # a thin wire, a little higher at the outer corners
    ex, ey, bz, ew = L[0, 0]; k = .0372/(abs(ex)+.0012)/HS; X, Y, Z = x*k, (y-ey)/HS+.0116, (z-bz)/HS+.0865; ax = abs(X); ew = ew*k+.0012; u = ax-.0424; v = Y-.11*u-.0030*ss(.008, .028, u)*ss(-.004, .014, Y); wd = 1+.10*min(max(v/.024, -1.1), 1.); a = abs(u)/(.0302*wd); b = abs(v)/(.0222 if v > 0 else .0262); p = 2.75 if v > 0 else 2.35; e = (np.power(a**p+b**p, 1/p)-1)*.0255; fz = .0985-3.0*ax*ax-.05*max(-v, 0.); d = np.sqrt(e*e+(Z-fz)**2)-.00118
    d = min(d, cone(ax, Y, Z, .0, .0120, .1002, .0128, .0090, .0975, .0012, .0012)); d = min(d, cone(ax, Y, Z, .0745, .0155, .0812, .0795, .0165, .0755, .0018, .0016)); d = min(d, cone(ax, Y, Z, .0795, .0165, .0755, ew, .0165, -.002, .0012, .0012)); return min(d, cone(ax, Y, Z, ew, .0165, -.002, ew, -.008, -.022, .0016, .0016))*HS
@njit(cache=True)
def innert(x, y, z, q, L, H):      # what shows of a T-shirt in an open collar
    d = shell(x, y, z, q, .0072, .05); c = np.sqrt(x*x+(y-1.392)**2+(z-.012)**2)-.0775; d = sM(d, -c, .002); r = sM(abs(c)-.0062, abs(shell(x, y, z, q, .0078, .05))-.0022, .002); return max(min(d, r), max(abs(x)-.115, 1.10-y), .030-z)
@njit(cache=True)
def tracker(x, y, z, q, L, H):     # a slim smart band on the left wrist
    if x < 0: return 1.
    s, u, w = armS(x, y, q)-LU-LF+.022, armU(x, y, q), z+.012; r = np.sqrt((u/.95)**2+(w/1.0)**2); e = np.sqrt(max(abs(s)-.0125, 0.)**2+max(abs(w)-.0050, 0.)**2+max(abs(u-.0288)-.0012, 0.)**2)-.0022; return min(max(abs(r-.0275)-.0016, abs(s)-.0076), e)
@njit(cache=True)
def fitband(x, y, z, q, L, H): return tracker(-x, y, z, q, L, H)
@njit(cache=True)
def band(x, y, z, q, L, H):        # a watch strap on the right wrist
    if x > 0: return 1.
    s, u, w = armS(-x, y, q)-LU-LF+.022, armU(-x, y, q), z+.012; r = np.sqrt((u/.95)**2+(w/1.0)**2); return max(abs(r-.0262)-.0016, abs(s)-.0072)
@njit(cache=True)
def metal(x, y, z, q, L, H):
    s, u, w = armS(-x, y, q)-LU-LF+.022, armU(-x, y, q), z+.012; r = np.sqrt(s*s+w*w); d = max(r-.0125, abs(u-.0285)-.0038) if x < 0 else 1.; return d
@njit(cache=True)
def lwatch(x, y, z, q, L, H):      # a black watch with a round face on the left wrist, sized to the arm
    if x < 0: return 1.
    s, u, w = armS(x, y, q)-LU-LF+.020, armU(x, y, q), z+.012; r = np.sqrt((u/.97)**2+(w/1.03)**2); R = .0262*q[17]+.0004; return min(max(abs(r-R)-.0017, abs(s)-.0088), max(np.sqrt(s*s+w*w)-.0170, abs(u-R*.97-.0020)-.0040))
@njit(cache=True)
def studs(x, y, z, q, L, H): lx, ly, lz, _ = L[0, 1]; ax = abs(x); r = np.sqrt((y-ly+.0045)**2+(z-lz)**2); return np.sqrt((r-.0066)**2+(ax-lx)**2)-.0017
@njit(cache=True)
def hoop(x, y, z, q, L, H): return studs(x, y, z, q, L, H)-.0004 if x < 0 else 1.      # only the ear that shows
@njit(cache=True)
def buttons(x, y, z, q, L, H):
    d = 1.
    for i in range(6): d = min(d, np.sqrt(x*x+(y-(1.392-q[22]-.012-.078*i))**2)-.0056) if 1.392-q[22]-.012-.078*i > q[19]+.02 else d
    b = shell(x, y, z, q, .0125, .055)-.012*(1-ss(.86, 1.0, y))*(q[19] < .9); return max(d, abs(b-.0032)-.0022) if z > 0 else 1.
# ------------------------------------------------------------------ to meshes
def field(fn):
    @njit(parallel=True)
    def g(lo, c, nx, ny, nz, q, L, H):
        o = np.empty((nx, ny, nz), np.float32)
        for i in prange(nx):
            for j in range(ny):
                for k in range(nz): o[i, j, k] = fn(lo[0]+i*c, lo[1]+j*c, lo[2]+k*c, q, L, H)
        return o
    @njit(parallel=True)
    def p(P, q, L, H):
        o = np.empty(P.shape[0])
        for i in prange(P.shape[0]): o[i] = fn(P[i, 0], P[i, 1], P[i, 2], q, L, H)
        return o
    return g, p
FN = {}; HEAD = [np.ones(HN)]
def F(fn):
    if fn not in FN: g, p = field(fn); FN[fn] = (lambda lo, c, nx, ny, nz, q, L: g(lo, c, nx, ny, nz, q, L, HEAD[0]), lambda P, q, L: p(P, q, L, HEAD[0]))
    return FN[fn]
L0 = np.zeros((1, 4, 4))
def mesh(fn, lo, hi, cell, tris, q, L=L0, far=0, e=None):
    g, p = F(fn); n = np.ceil((np.array(hi)-lo)/cell).astype(int)+1; vol = g(np.array(lo, float), cell, *n, q, L); v, f, _, _ = measure.marching_cubes(vol, 0.); v = v*cell+lo; f = f[:, ::-1]; e = e or cell*.7
    def fin(v, f):
        v = v.astype(np.float64); n = np.stack([p(v+np.eye(3)[k]*e, q, L)-p(v-np.eye(3)[k]*e, q, L) for k in range(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; m = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
        return dict(v=v, f=f if (np.einsum('ij,ij->i', m, n[f[:, 0]]) > 0).mean() > .5 else f[:, ::-1], n=n)
    def cut(t, a): return fs.simplify(v.astype(np.float32), f.astype(np.int32), 1-t/len(f), agg=a) if len(f) > t else (v, f)
    return fin(*cut(tris, 3)), fin(*cut(far or tris//4, 5))
BONES = [('hips', -1, (0, .90, 0)), ('spine', 0, (0, 1.02, 0)), ('chest', 1, (0, 1.17, -.008)), ('neck', 2, (0, 1.345, -.018)), ('head', 3, (0, 1.425, -.004)), ('lid', 4, (0, 0, 0))]
def bones(q, h):
    e = np.mean([c for c, r in h['eyes']], 0); B = list(BONES); B[5] = ('lid', 4, (0, e[1], e[2])); at = lambda s, sx: ((q[0]+s*SA)*sx, SHY-s*CA, -.012)
    for sd, sx in (('L', 1), ('R', -1)): n = len(B); B += [('upper'+sd, 2, at(0, sx)), ('fore'+sd, n, at(LU, sx)), ('hand'+sd, n+1, at(LU+LF, sx)), ('fing'+sd, n+2, at(LU+LF+.080, sx))]
    for sd, sx in (('L', 1), ('R', -1)): n = len(B); B += [('thigh'+sd, 0, (.082*sx, HIPY, -.002)), ('shin'+sd, n, (.092*sx, KNY, .006)), ('foot'+sd, n+1, (.098*sx, ANY, -.016))]
    return B+[('jaw', 4, (0, HOY+.004, HOZ+.012))]
def S(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def weights(m, q, B, soft=0):
    P = m['v']; I = [b[0] for b in B].index; n = len(P); W = np.zeros((n, len(B))); x, y, z = P.T; ax = np.abs(x); L = x > 0
    yc = np.minimum(y, 1.33) if soft in (1, 5) else y      # shirts and collars stay on the shoulders when the head turns
    ys = [.92, 1.02, 1.17, 1.33, 1.40, 1.44]; bi = [0, 1, 2, 2, 3, 4]; k = np.clip(np.searchsorted(ys, yc)-1, 0, 4); t = np.clip((yc-np.array(ys)[k])/(np.array(ys)[k+1]-np.array(ys)[k]), 0, 1); r = np.arange(n); W[r, np.array(bi)[k]] += 1-t; W[r, np.array(bi)[k+1]] += t
    if soft not in (1, 3, 5):       # chin and jaw follow the head, not the neck
        h = S(1.375, 1.41, y+np.clip(z, 0, .1)*.9)*(y > 1.35); H = np.zeros_like(W); H[:, 4] = 1; W = W*(1-h[:, None])+H*h[:, None]
    s = (ax-q[0])*SA+(SHY-y)*CA; out = S(-.035, .070, s)*S(q[0]-.045, q[0]+.035, ax+np.clip(y-1.27, -.2, .05)*.18)*S(-.125, -.078, (ax-q[0])*CA-(SHY-y)*SA)      # only what lies round the arm goes with it, not the side of a shirt
    if soft == 3: out = out*.88*S(1.335, 1.27, y)
    if soft != 4:
        A = np.stack([1-S(LU-.045, LU+.045, s), S(LU-.045, LU+.045, s)*(1-S(LU+LF-.03, LU+LF+.012, s)), S(LU+LF-.03, LU+LF+.012, s)*(1-S(LU+LF+.066, LU+LF+.098, s)), S(LU+LF+.066, LU+LF+.098, s)], 1)
        th = (z+.012 > .030) & (s < LU+LF+.11); A[th, 2] += A[th, 3]; A[th, 3] = 0; X = np.zeros_like(W)
        for j, nm in enumerate(('upper', 'fore', 'hand', 'fing')): X[L, I(nm+'L')] = A[L, j]; X[~L, I(nm+'R')] = A[~L, j]
        W = W*(1-out[:, None])+X*out[:, None]
    dn = S(.955, .80, y)*(1-out)
    if soft == 1: dn = dn*.62
    if soft == 3: dn = dn*0
    A = np.stack([1-S(KNY+.055, KNY-.055, y), S(KNY+.055, KNY-.055, y)*(1-S(ANY+.03, ANY-.02, y)), S(ANY+.03, ANY-.02, y)], 1); lr = S(-.045, .045, x); X = np.zeros_like(W)
    for j, nm in enumerate(('thigh', 'shin', 'foot')): X[:, I(nm+'L')] = A[:, j]*lr; X[:, I(nm+'R')] = A[:, j]*(1-lr)
    W = W*(1-dn[:, None])+X*dn[:, None]
    if soft == 2:       # long hair and scarves rest on the shoulders and give way a little when an arm moves
        W[:] = 0; h = S(1.30, 1.42, y); W[:, 4] = h; W[:, 2] = 1-h; o = .75*S(-.05, .06, s)*S(q[0]-.045, q[0]+.02, ax)*S(1.40, 1.33, y); W *= 1-o[:, None]; W[L, I('upperL')] += o[L]; W[~L, I('upperR')] += o[~L]
    if soft == 4: W[:] = 0; W[:, 4] = 1
    return W
# ------------------------------------------------------------------ hair styles
def lockset(rows, n=8):
    o = np.zeros((len(rows), n+2, 4))
    for i, (P, r) in enumerate(rows):
        P = np.asarray(P, float); m = len(P); t = np.linspace(0, m-1, n); k = np.clip(t.astype(int), 0, m-2); f = (t-k)[:, None]; G = lambda j: P[np.clip(j, 0, m-1)]; a, b, c, d = G(k-1), G(k), G(k+1), G(k+2); X = .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)
        o[i, 2:, :3] = X; o[i, 2:, 3] = R; o[i, 0, :3] = X.min(0)-R.max()-.03; o[i, 1, :3] = X.max(0)+R.max()+.03
    return o
def flow(part=0., end=1.13, wave=0., vol=1., short=0, off=.012, tuck=0): L = np.zeros((1, 4, 4)); L[0, 0] = part, end, wave, vol; L[0, 1] = short, off, 0, tuck; return L
def grad(fn, p, q, L, e=.0015): h = F(fn)[1]; g = np.stack([h(p+np.eye(3)[c]*e, q, L)-h(p-np.eye(3)[c]*e, q, L) for c in range(3)], 1); return g/(np.linalg.norm(g, axis=1, keepdims=True)+1e-9)
def strands(kind, q, L, seed=5, vol=1., fringe=1.):
    """hair as thin ribbons that lie on the shape underneath and follow the way it is combed: points (n, m, 3), normals, half widths"""
    R = np.random.default_rng(seed); U = lambda a, b, n: R.uniform(a, b, n); k = np.sqrt(q[4]); long = kind in (LONG, BOB)
    if kind == SHORT and L[0, 0, 0] > .5:
        sty = L[0, 0, 0]; L = L.copy(); L[0, 0, 1] = 1; fn, m, n, ds = hairtop, 7, 1700, .0052; N = 16; d = R.normal(size=(12000, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d*[.0855*k, .104, .106]+[0, .039, -.014]; X, Y, Z = d.T; ax = np.abs(X); fl = (.0600-.36*np.maximum(X+.036, 0)-.30*np.maximum(-X-.045, 0)) if sty < 1.5 else .0735-4.2*ax*ax; lo = np.where(Z > .046, fl+.002, np.where(Z > .012, -.004, np.where(Z > -.012, .018, np.maximum(.012-(-.012-Z)*1.4, -.046)))); keep = (Y > lo) & (R.random(len(Y)) < .35+.65*S(.03, .09, Y)); d = d[keep][:n]; n = len(d); Y = d[:, 1]; top = S(.045, .09, Y); p = d*HS+HC; half = U(.0014, .0032, n); off = U(.0002, .0026, n); ln = U(.7, 1.3, n)*(.34+.66*top); lift = vol*(U(-.001, .0045, n)+(R.random(n) > .955)*U(.004, .014, n))*(.15+.85*top); cr = U(-.62, .62, n)*(.35+.65*(R.random(n) > .5)); edge = R.uniform(-.004, .008, n)
        if sty > 2.5:      # fine short hair along the line where it leaves the forehead
            e_ = 520; xh = U(-.068, .068, e_); yh = .0745-5.6*xh*xh+U(-.0040, .0030, e_); zh = .106*np.sqrt(np.maximum(1-(xh/(.0855*k))**2-((yh-.039)/.104)**2, .02))-.014; p[-e_:] = np.c_[xh, yh, zh]*HS+HC; half[-e_:] = U(.0005, .0012, e_); off[-e_:] = U(.0002, .0014, e_); ln[-e_:] = U(.35, .75, e_); lift[-e_:] = U(.0, .0015, e_); edge[-e_:] = -.006
        def flo(p): X = (p-HC)/HS; return np.where(X[:, 2] > .040, .0745-5.6*X[:, 0]**2 if sty > 2.5 else (.0600-.36*np.maximum(X[:, 0]+.036, 0)-.30*np.maximum(-X[:, 0]-.045, 0)) if sty < 1.5 else .0735-4.2*X[:, 0]**2, np.where(X[:, 2] > .012, -.016, np.where(X[:, 2] > -.012, .010, -.055)))
        stop = -9.
        def way(p, i):
            X = (p-HC)/HS; a = S(.050, .085, X[:, 1])[:, None]; f = S(.045, .070, X[:, 2])[:, None]*(1-S(.095, .115, X[:, 1]))[:, None]
            if sty < 1.5: T_ = np.c_[np.ones(n), np.zeros(n)-.1, -.55*S(.0, -.08, X[:, 2])+.35*S(.02, .07, X[:, 2])+cr]; s_ = np.c_[np.zeros(n), -np.ones(n), -.35+cr]; f_ = np.c_[np.ones(n), -.42+cr*.5, np.zeros(n)]
            elif sty > 2.5: sg = np.where(X[:, 0] > 0, 1., -1.); T_ = np.c_[sg*(1.+.4*cr), np.zeros(n), -.75+cr*.6]; s_ = np.c_[np.zeros(n), -.95+cr*.5, -.55*np.ones(n)]; f_ = np.c_[sg*(.95+.3*cr), .55*S(.040, .010, np.abs(X[:, 0]))-.25, -.45*np.ones(n)]
            else: T_ = np.c_[.55+cr, np.zeros(n), -np.ones(n)]; s_ = np.c_[np.zeros(n), -.75+cr, -np.ones(n)*.9]; f_ = np.c_[.30+cr, np.ones(n), -.2*np.ones(n)]
            a = np.maximum(a, f); return (T_*(1-f)+f_*f)*a+s_*(1-a)
    elif long:
        fn, m, ds = hairlong, 17 if kind == LONG else 10, .0062; part, end, wave, v = L[0, 0]; n1, n2, n3 = (330, 170, 34) if kind == LONG else (230, 130, 14); n = n1+n2+n3
        sg = np.where(R.random(n) < .5, -1, 1.); z = np.r_[U(-.085, .092, n1), U(-.10, .07, n2), U(-.07, .07, n3)]; x = np.r_[part+sg[:n1]*U(.001, .010, n1), sg[n1:n1+n2]*U(.02, .085, n2), sg[n1+n2:]*U(.0, .05, n3)]; y = np.r_[np.full(n1, .14), U(.05, .13, n2), np.full(n3, .14)]
        p = np.c_[x, y, z]*HS+HC; off = np.r_[U(.0002, .0036, n1+n2), U(.004, .009, n3)]; half = np.r_[U(.0036, .0066, n1+n2), U(.0010, .0018, n3)]; stop = (end+U(-.045, .030, n)) if kind == LONG else HC[1]+HS*(end+U(-.010, .012, n)); N = 170 if kind == LONG else 60
        def way(p, i): X = p-HC; a = S(1.52, 1.62, p[:, 1]); t = np.c_[(X[:, 0]-part*HS)*9*a, -1+.80*S(1.565, 1.635, p[:, 1]), -.42*S(1.50, 1.60, p[:, 1])]; t[:, 0] += wave*62*np.cos(p[:, 1]*54+1.4*np.sign(p[:, 0]))*(1-a)*.55; return t
    else:
        fn, m, n, ds = dome, 7, 1500, .0045; P = np.array([.20, .90, -.42]) if kind == SHORT else np.array([0, .35, -1.]); P /= np.linalg.norm(P); d = R.normal(size=(9000, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); Y, Z = d[:, 1]*.094+.039, d[:, 2]*.101-.018
        lo = np.where(Z > .046, .058, np.where(Z > .012, .056-(.046-Z)*1.65, np.where(Z > -.012, .002, np.maximum(.008-(-.012-Z)*1.3, -.046)))) if kind == SHORT else np.where(Z > .02, q[32]-.004-np.abs(d[:, 0])**2*.05, .0); d = d[Y > lo+.002][:n]; n = len(d); p = (d*[.085*k, .094, .101]+[0, .039, -.018])*HS+HC; top = S(.0, .06, d[:, 1]*.094+.039); half = U(.0016, .0034, n); off = U(.0002, .003, n); N = 14 if kind == SHORT else 22; ln = U(.75, 1.25, n)*(.55+.45*top); lift = vol*(U(.0, .010, n)+(R.random(n) > .90)*U(.004, .014, n))*(.25+.75*top); cr = U(-.35, .35, n); fr = p[:, 2] > .055; stop = np.where(fr, HC[1]+HS*(.0455-.004*fringe+U(-.006, .010, n)), HC[1]+HS*np.where(p[:, 2] > -.01, -.004, -.060))
        Pw = P*np.array([.085*k, .094, .101])*HS+np.array([0, .039, -.018])*HS+HC
        if kind == SHORT:
            def way(p, i): t = p-Pw; b = np.cross(t, P); f = (p[:, 2] > .05)[:, None]; return t/np.linalg.norm(t, axis=1, keepdims=True)+b/np.linalg.norm(b, axis=1, keepdims=True)*(.42+cr[:, None])+f*np.array([[.16, -.10, 0]])
        else:
            def way(p, i): return (np.array([0, .062, -.115])*HS+HC)-p
    T = [p.copy()]; NN = []; live = np.ones(n, bool); dirs = []
    for _ in range(3): g = grad(fn, p, q, L); p = p-g*(F(fn)[1](p, q, L)-off)[:, None]
    T = [p]; 
    for i in range(N):
        g = grad(fn, p, q, L); t = way(p, i); t -= g*(t*g).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; st = ds*(1. if long else ln[:, None]); r = p+t*st*live[:, None]; o = off if long else off+lift*((i+1)/N)**1.6
        d = F(fn)[1](r, q, L); r = r-grad(fn, r, q, L)*np.clip(d-o, -.004, .004)[:, None]*live[:, None]; live &= r[:, 1] > (stop if not np.isscalar(stop) else HC[1]+HS*(flo(r)+edge)); p = r; T.append(p)
    T = np.array(T).transpose(1, 0, 2); G = np.linalg.norm(np.diff(T, axis=1), axis=2).cumsum(1); G = np.c_[np.zeros(n), G]; out = np.zeros((n, m, 3))
    for i in range(n): u = np.linspace(0, G[i, -1], m); out[i] = np.stack([np.interp(u, G[i]+np.arange(G.shape[1])*1e-9, T[i, :, c]) for c in range(3)], 1)
    ok = G[:, -1] > (.05 if long else .02); out, half = out[ok], half[ok]; nn = grad(fn, out.reshape(-1, 3), q, L).reshape(out.shape); v = np.linspace(0, 1, m); w = half[:, None]*(np.minimum(1, .45+v*4))*(1-.72*np.clip((v-.62)/.38, 0, 1)**1.5); return out, nn, w
def ribbons(P, N, w, seed=1):
    n, m = P.shape[:2]; t = np.gradient(P, axis=1); t /= np.linalg.norm(t, axis=2, keepdims=True)+1e-9; b = np.cross(N, t); b /= np.linalg.norm(b, axis=2, keepdims=True)+1e-9; V = np.stack([P-b*w[..., None], P+b*w[..., None]], 2).reshape(-1, 3); nn = np.stack([N-b*.45, N+b*.45], 2).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-9
    i = np.arange(n*m*2).reshape(n, m, 2); f = np.concatenate([np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 0]], -1).reshape(-1, 3), np.stack([i[:, 1:, 0], i[:, :-1, 1], i[:, 1:, 1]], -1).reshape(-1, 3)]); id = np.random.default_rng(seed).random(n); uv = np.stack(np.broadcast_arrays(np.array([0., 1.])[None, None], np.linspace(0, 1, m)[None, :, None], id[:, None, None]), -1).reshape(-1, 3); return V, nn, f, np.repeat(t.reshape(-1, 3), 2, 0), uv
def lashes(h, ln):
    P, N, U_, F_, W_ = [], [], [], [], []; o = 0
    for (c, r), sd in zip(h['eyes'], 'RL'):
        for up in (1,):
            L, w = h['lid'][sd][1-up], h['lidw'][sd][1-up]; t = np.linspace(0, 8, 15); g = np.stack([np.interp(t, np.arange(9), L[:, k]) for k in range(3)], 1); g[1:-1] = (g[:-2]+g[2:])*.25+g[1:-1]*.5; w = np.interp(t, np.arange(9), w); sg = 1 if sd == 'L' else -1; u = np.linspace(1, -1, 15); out = g-c; out /= np.linalg.norm(out, axis=1, keepdims=True); root = g+out*.0003; le = ln*(.55+.45*S(-.7, .7, u))*np.minimum(1, .3+3*(1-np.abs(u)))*(1 if up else .42); d = np.stack([u*.38*sg, np.full(15, .50 if up else -.70), np.full(15, .85)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); tip = root+d*le[:, None]; v = np.stack([root, tip], 1).reshape(-1, 3)
            i = np.arange(30).reshape(15, 2); f = np.concatenate([np.stack([i[:-1, 0], i[1:, 0], i[:-1, 1]], -1), np.stack([i[1:, 0], i[1:, 1], i[:-1, 1]], -1)]); P.append(v); N.append(np.tile([0, .3, .95], (30, 1))); F_.append(f+o); o += 30; U_.append(np.stack([np.repeat(np.linspace(0, 1, 15), 2), np.tile([0., 1.], 15), np.full(30, .5)], 1)); W_.append(np.repeat(w, 2))
    P = np.concatenate(P); return P, np.concatenate(N), np.concatenate(F_), np.tile([0, 0, 1.], (len(P), 1)), np.concatenate(U_), np.concatenate(W_)
def scan(name, q, covered, tuck=0):
    """one person's head from heads.py, in metres, on the neck of the body"""
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter
    h = pickle.load(open(f"{os.environ.get('CACHE', '/tmp/orang')}/{name}.head.pkl", 'rb')); O = np.array([0, HOY, HOZ]); w = lambda v: np.asarray(v)*HSC+O; v, n, m = w(h['v']), h['n'].copy(), h['v']; L = L0
    bl = np.maximum(-h['blink'][:, 1], 0); k = np.argmax(bl); E = [(w(c), r*HSC) for c, r in h['eyes']]; c = np.mean([e[0] for e in E], 0); p0, p1 = v[k]-c, v[k]+h['blink'][k]*HSC-c; la = np.arctan2(p0[1], p0[2])-np.arctan2(p1[1], p1[2]); wl = np.clip(bl/bl.max(), 0, 1); jd = np.linalg.norm(h['jaw'], axis=1); jm = np.percentile(jd[m[:, 1] < h['chin'][1]+.6], 90) if (m[:, 1] < h['chin'][1]+.6).any() else jd.max(); wj = np.clip(jd/jd.max()*1.08, 0, 1); ear = (np.abs(m[:, 0]) > 7.0) & (m[:, 2] < 3.4) & (m[:, 1] > -3.2) & (m[:, 1] < 6)
    lobe = m[ear & (m[:, 1] < -1.0)]; lob = w(lobe[np.argmin(lobe[:, 1])]) if len(lobe) else np.array([.085, 1.44, 0]); ew = np.percentile(np.abs(v[ear, 0]), 45)
    if covered: x = np.abs(v[ear, 0]); v[ear, 0] = np.where(tuck*(v[ear, 0] < 0) > .5, v[ear, 0], np.sign(v[ear, 0])*np.minimum(x, .0775+(x-.0775)*.22))
    # the skull as a distance grid, without the ears
    g = (~ear) & (v[:, 1] > 1.342); P, N = [v[g]], [n[g]]
    for c_, r in E: d = np.random.default_rng(1).normal(size=(400, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d[d[:, 2] > .5]; P.append(c_+d*r); N.append(d)
    P, N = np.concatenate(P), np.concatenate(N); T_ = cKDTree(P); X = np.stack(np.meshgrid(*[HLO[i]+HCE*np.arange(HN[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); ds, ix = T_.query(X, k=4, workers=-1); pl = np.einsum('ijk,ijk->ij', X[:, None]-P[ix], N[ix]).mean(1); core = ((X[:, 0]/.066)**2+((X[:, 1]-1.505)/.095)**2+((X[:, 2]+.012)/.082)**2 < 1) | ((np.hypot(X[:, 0], X[:, 2]+.01) < .045) & (X[:, 1] < 1.44)); G = np.where(ds[:, 0] < .007, pl, np.where(core, -1, 1)*ds[:, 0]).reshape(HN); HEAD[0] = gaussian_filter(G, .8)
    # below the jaw the neck takes the form of the body it stands on
    top = min(1.372, w(h['chin'])[1]-.006); d = F(bodyf)[1](v, q, L); gr = grad(bodyf, v, q, L); k = S(top, top-.030, v[:, 1])*S(.040, .024, np.abs(d)); v = v-gr*((d-.0010)*k)[:, None]; n = n*(1-k[:, None])+gr*k[:, None]; n /= np.linalg.norm(n, axis=1, keepdims=True); f = h['f']; f = f[(v[f][:, :, 1] > 1.318).all(1)]
    lid = {s: [w(a) for a in h['lid'][s]] for s in 'RL'}; lw = {s: [np.clip(-np.array(a)[:, 1]/bl.max(), 0, 1) for a in h['lidb'][s]] for s in 'RL'}; ins = [dict(v=w(h[k]['v']), n=h[k]['n'], f=h[k]['f'], j=np.clip(np.linalg.norm(h[k]['jaw'], axis=1)/jd.max(), 0, 1)) for k in ('teeth', 'mouth')]
    ey = np.array(E[1][0]); br = v[(np.abs(v[:, 0]) < .004) & (np.abs(v[:, 1]-ey[1]) < .004), 2].max(); return dict(v=v, n=n, f=f, uv=h['uv'], wl=wl, wj=wj, la=float(la), eyes=E, lid=lid, lidw=lw, ins=ins, spec=np.array([[[ey[0], ey[1], br, ew+.002], [abs(lob[0])-.002, lob[1], lob[2], 0], [0]*4, [0]*4]], float))
# ------------------------------------------------------------------ who is who. Colours are for the shader
f0 = dict(sx=.150, hx=.139, wx=.106, bust=1, fw=1., jw=1., chin=.005, cheek=.0, ew=.0146, eu=.0070, el=.0048, tilt=.10, nw=1.05, nt=1., lip=1., mw=.0268, neck=.0440, arm=1., sleeve=.13, hem=.90, hemr=.012, leg=0, cut=.09, ey=0., bs=1., smile=.0026, ny=-.004, my=-.004, ear=0., ox=.0640, oy=.1040, oc=-.0085, hl=.090)
m0 = {**f0, **dict(sx=.160, hx=.131, wx=.116, bust=0, jw=1.06, chin=.0110, eu=.0058, el=.0040, tilt=.08, lip=.90, mw=.0252, neck=.0530, arm=1.16, sleeve=.17, hem=.835, hemr=.006, nw=1.15, ear=.6)}
LONG, SHORT, HIJ, BOB, BUN = range(5)
WHO = {
 'shafa': dict(q={**f0, 'fw': 1.02, 'chin': .0041, 'tilt': .10, 'ny': -.0037, 'my': -.0037, 'mw': .0275, 'lip': 1.0, 'smile': .0030, 'hl': .085, 'sleeve': .125, 'hem': .935, 'hemr': .010, 'jw': 1.0, 'nw': 0.93, 'ew': 0.0142, 'eu': 0.0062, 'el': 0.0042}, top=tee, hair=(LONG, dict(part=.010, end=1.115, vol=.95)), extra='glasses watch'),
 'aca': dict(q={**f0, 'fw': .99, 'chin': .0061, 'tilt': .06, 'ny': -.0070, 'my': -.0045, 'mw': .0268, 'lip': 1.06, 'smile': .0022, 'ox': .0630, 'oy': .1050, 'oc': -.0090, 'sleeve': .470, 'hem': .845, 'hemr': .024, 'jw': 0.92, 'nw': 0.86, 'ew': 0.014, 'eu': 0.0076, 'el': 0.0044}, top=sweat, hair=(HIJ, {}), extra=''),
 'vanessa': dict(q={**f0, 'fw': 1.08, 'chin': .0100, 'cheek': .0012, 'tilt': .10, 'nt': 1.08, 'ny': -.0095, 'my': -.0105, 'mw': .0258, 'lip': 1.18, 'smile': .0004, 'hl': .073, 'hemr': .020, 'jw': 1.06, 'nw': 1.05, 'ew': 0.014, 'eu': 0.007, 'el': 0.0044}, top=tee, hair=(LONG, dict(part=.0, end=1.095, wave=.0055, vol=1.35, off=.040)), extra='shawl studs'),
 'anjani': dict(q={**f0, 'fw': 1.07, 'chin': .0078, 'cheek': .0012, 'tilt': .08, 'nt': 1.03, 'ny': -.0056, 'my': -.0056, 'mw': .0278, 'lip': 1.0, 'smile': .0042, 'hl': .079, 'sleeve': .275, 'hem': .845, 'cut': .105, 'hemr': .022, 'jw': 1.05, 'nw': 1.04, 'ew': 0.0142, 'eu': 0.0066, 'el': 0.0043}, top=shirt, hair=(LONG, dict(part=-.012, end=1.130, vol=1.05, off=.017)), extra='buttons'),
 'fikri': dict(q={**m0, 'fw': 1.03, 'chin': .0130, 'nt': 1.05, 'ny': -.0028, 'my': -.0056, 'ear': 1., 'jw': 0.98, 'neck': .0612, 'nw': 1.18, 'ew': 0.0142, 'eu': 0.0062, 'el': 0.004}, top=shirt, hair=(SHORT, dict(seed=3)), extra='buttons', male=1),
 'tiara': dict(q={**f0, 'fw': 1.04, 'chin': .0100, 'cheek': .0010, 'tilt': .07, 'nt': 1.10, 'ny': -.0056, 'my': -.0070, 'mw': .0305, 'lip': .96, 'smile': .0058, 'ox': .0690, 'oy': .1020, 'oc': -.0120, 'sleeve': .440, 'hem': .815, 'hemr': .022, 'jw': 0.97, 'nw': 1.13, 'ew': 0.0142, 'eu': 0.0074, 'el': 0.0044}, top=over, hair=(HIJ, {}), extra='inner band'),
 'deni': dict(q={**m0, 'fw': 1.01, 'sx': .162, 'sleeve': .470, 'hem': .815, 'hemr': .014, 'neck': .0520}, top=hoodie, hair=(SHORT, dict(seed=21, style=1, vol=1.0)), extra='cords', male=1),
 'dimas': dict(q={**m0, 'fw': 1.05, 'sx': .166, 'hx': .136, 'wx': .128, 'sleeve': .185, 'hem': .825, 'hemr': .010, 'neck': .0555, 'arm': 1.22}, top=crew, hair=(SHORT, dict(seed=23, style=2, vol=1.0)), extra='wire tracker rib', male=1),
 'adiba': dict(q={**f0, 'fw': 1.06, 'chin': .0090, 'sx': .157, 'hx': .137, 'wx': .114, 'bust': .7, 'neck': .0440, 'arm': 1.08, 'nw': 1.08, 'hl': .083, 'sleeve': .300, 'hem': .825, 'cut': .118, 'hemr': .018, 'ew': .0142, 'eu': .0062, 'el': .0043}, top=shirt, hair=(LONG, dict(part=-.008, end=1.200, wave=.0062, vol=1.25, off=.026, tuck=1)), extra='buttons white acetate hoops'),
 'ayu': dict(q={**f0, 'fw': 1.03, 'chin': .0080, 'smile': .0040, 'ox': .0725, 'oy': .0978, 'oc': -.0030, 'bust': .8, 'sleeve': .460, 'hem': .830, 'hemr': .024, 'nw': 1.02, 'ew': .0142, 'eu': .0070, 'el': .0044}, top=sweat, hair=(HIJ, dict(peak=.34, round=.5)), extra='thin fit'),
 'ziya': dict(q={**m0, 'fw': 1.03, 'sx': .165, 'hx': .132, 'wx': .119, 'sleeve': .455, 'hem': .815, 'hemr': .014, 'neck': .0612, 'cut': .082}, top=shirt, hair=(SHORT, dict(seed=31, style=3, vol=1.0)), extra='buttons lwatch', male=1),
 # four invented colleagues, for the desks further away
 'a1': dict(q={**m0, 'fw': 1.02, 'sleeve': .44, 'hem': .86, 'jw': 1.02, 'nw': 1.1, 'ew': 0.0136, 'eu': 0.0062, 'el': 0.004}, top=sweat, hair=(SHORT, dict(seed=11, vol=.5, fringe=.2)), extra='', male=1),
 'a2': dict(q={**f0, 'fw': 1.0, 'sleeve': .45, 'hem': .85, 'hemr': .024, 'nw': 1.0, 'ew': 0.0136, 'eu': 0.0062, 'el': 0.004}, top=sweat, hair=(HIJ, {}), extra=''),
 'a3': dict(q={**f0, 'fw': 1.02, 'sleeve': .43, 'hem': .86, 'cut': .09, 'hemr': .018, 'nw': 0.92, 'ew': 0.0136, 'eu': 0.0062, 'el': 0.004}, top=shirt, hair=(BOB, dict(end=-.088, vol=1.2, short=1)), extra='buttons'),
 'a4': dict(q={**f0, 'fw': .98, 'sleeve': .13, 'hem': .90, 'hemr': .02, 'nw': 0.98, 'ew': 0.0136, 'eu': 0.0062, 'el': 0.004}, top=tee, hair=(LONG, dict(part=.022, end=1.215, vol=.9)), extra=''),
}
SKIN, TOP, BOT, SHOE, HAIR, EYE, WRAP, DARK, INNER, METAL, PALE, SOLE, FRAME, STRAND, LASH, FACE, GUM, TOOTH = range(18)
def build(name, w):
    q = np.array([w['q'][k] for k in Q], float); parts = []; ex = w['extra'].split(); kind, ho = w['hair']; top = w['top']; h = scan(name, q, kind != SHORT and kind != BUN, ho.get('tuck', 0)); B = bones(q, h); LID, JAW, HD = [[b[0] for b in B].index(k) for k in ('lid', 'jaw', 'head')]
    def add(fn, lo, hi, cell, tris, mat, L=L0, soft=0, far=0, e=None): a, b = mesh(fn, lo, hi, cell, tris, q, L, far, e); parts.append([a, b, mat, soft, fn, L])
    add(bodyf, (-.62, .60, -.13), (.62, 1.352, .12), .0030, 6400, SKIN, far=1000)
    add(top, (-.62, .70, -.24), (.62, 1.43, .24), .0044, 7000, TOP, soft=1, far=1300); add(pants, (-.26, .03, -.18), (.26, 1.03, .19), .0060, 2600, BOT, far=600); add(shoes, (-.18, 0, -.12), (.18, .12, .19), .0040, 1500, SHOE, far=220); add(soles, (-.18, -.005, -.12), (.18, .035, .19), .0040, 500, SOLE, far=90)
    if kind == HIJ: L = L0+0; L[0, 0, :2] = ho.get('peak', 0), ho.get('round', 0); add(hijab, (-.30, 1.03, -.24), (.30, 1.65, .24), .0034, 9000, WRAP, L, soft=2, far=1300, e=.0032)
    else: hk = {a: b for a, b in ho.items() if a in ('seed', 'fringe')}; L = L0+0 if kind == SHORT else flow(**ho); L[0, 0, 3] = L[0, 0, 3] or 1; L[0, 0, :3] = [ho['style'], 0, ho.get('vol', 1.)] if 'style' in ho else L[0, 0, :3]; add({SHORT: hairtop if 'style' in ho else hairshort, BUN: hairbun}.get(kind, hairlong), (-.19, 1.04 if kind == LONG else 1.36, -.21), (.19, 1.67, .20), .0036, 6000 if kind == LONG else 4200 if 'style' in ho else 2600 if kind == SHORT else 3600, HAIR, L, soft=2 if kind == LONG else 4, far=1500 if kind == LONG else 900)
    if 'shawl' in ex: add(shawl, (-.60, .92, -.26), (.60, 1.45, .28), .0055, 5200, WRAP, soft=3, far=1000)
    if 'inner' in ex: add(tee, (-.40, .86, -.2), (.40, 1.42, .2), .0055, 2600, INNER, soft=1, far=400)
    if 'band' in ex: add(under, (-.12, 1.38, -.13), (.12, 1.63, .14), .0036, 1800, DARK, soft=4, far=200)
    if 'glasses' in ex: add(glasses, (-.11, 1.44, -.05), (.11, 1.55, .14), .0015, 2600, FRAME, h['spec'], soft=4, far=500, e=.0008)
    if 'acetate' in ex: add(acetate, (-.11, 1.44, -.05), (.11, 1.55, .14), .0011, 5000, FRAME, h['spec'], soft=4, far=560, e=.0008)
    if 'thin' in ex: add(thin, (-.11, 1.44, -.05), (.11, 1.55, .14), .0011, 2600, METAL, h['spec'], soft=4, far=600, e=.0006)
    if 'white' in ex: add(innert, (-.13, 1.09, -.14), (.13, 1.42, .17), .0028, 1800, INNER, soft=1, far=300)
    if 'fit' in ex: add(fitband, (-.52, .90, -.06), (-.40, 1.02, .04), .0016, 800, PALE, far=60, e=.0008)
    if 'hoops' in ex: add(hoop, (-.115, h['spec'][0, 1, 1]-.02, h['spec'][0, 1, 2]-.012), (.115, h['spec'][0, 1, 1]+.012, h['spec'][0, 1, 2]+.012), .0011, 500, DARK, h['spec'], soft=4, far=40, e=.0006)
    if 'rib' in ex: add(crewrib, (-.12, 1.28, -.12), (.12, 1.42, .13), .0022, 2600, TOP, soft=5, far=260, e=.0012)
    if 'wire' in ex: add(wire, (-.11, 1.44, -.05), (.11, 1.55, .14), .0011, 2600, FRAME, h['spec'], soft=4, far=600, e=.0006)
    if 'tracker' in ex: add(tracker, (.40, .90, -.06), (.52, 1.02, .04), .0016, 800, DARK, far=60, e=.0008)
    if 'cords' in ex: add(cords, (-.05, 1.15, .02), (.05, 1.36, .19), .0014, 700, PALE, soft=1, far=80, e=.0008)
    if 'watch' in ex: add(band, (-.52, .90, -.06), (-.40, 1.02, .04), .0016, 700, DARK, far=60, e=.0008); add(metal, (-.54, .90, -.06), (-.40, 1.03, .04), .0016, 400, METAL, far=40, e=.0008)
    if 'lwatch' in ex: add(lwatch, (.36, .86, -.07), (.58, 1.07, .05), .0016, 1000, DARK, far=80, e=.0008)
    if 'studs' in ex: add(studs, (-.115, h['spec'][0, 1, 1]-.02, h['spec'][0, 1, 2]-.012), (.115, h['spec'][0, 1, 1]+.012, h['spec'][0, 1, 2]+.012), .0011, 500, METAL, h['spec'], soft=4, far=40, e=.0006)
    if top is shirt: add(collar, (-.11, 1.30, -.12), (.11, 1.42, .13), .0022, 2400, TOP, soft=5, far=260, e=.0012)
    if 'buttons' in ex: add(buttons, (-.01, .84, .0), (.01, 1.40, .17), .0015, 600, PALE, soft=1, far=40, e=.0008)
    # drop what clothes hide, and darken what sits in a fold or under a chin
    def solid(P, skip): return [np.where(P[:, 1] > 1.424, 1., F(fn)[1](P, q, L)) if fn is top else F(fn)[1](P, q, L) for a, b, mat, soft, fn, L in parts if fn is not skip and mat in (TOP, WRAP, HAIR, BOT, SHOE, INNER)]
    al = [(fn, L) for a, b, mat, soft, fn, L in parts if mat not in (DARK, METAL, PALE, SOLE, FRAME, SKIN)]+[(skinf, L0)]
    def allf(P): return np.min([F(fn)[1](P, q, L) for fn, L in al], 0)
    out = []
    for lod in (0, 1):
        V, N, T, Wt, M, A = [], [], [], [], [], []; o = 0
        for p in parts:
            m, mat, soft, fn = p[lod], p[2], p[3], p[4]; v, f, n = m['v'], m['f'], m['n']
            if mat == SKIN: f = f[~(v[f][:, :, 1] > 1.332).all(1)]; g_ = v[f]; gx = np.abs(g_[:, :, 0]); f = f[~(((g_[:, :, 1] < 1.22) & (gx < .150)).all(1) | ((g_[:, :, 1] < .80) & (gx < .33)).all(1))]      # what trousers and shirts always cover
            if mat in (SKIN, INNER, TOP, BOT, HAIR) and fn is not collar: hid = np.min(solid(v, fn), 0) < (-.0045 if mat != HAIR else -.030); f = f[~hid[f].all(1)]
            if mat in (DARK, METAL, PALE, SOLE, FRAME): ao = np.ones(len(v))
            else:
                occ = 0; tot = 0; k = 1.
                for s in (.006, .018, .045, .10): occ = occ+k*np.clip(1-allf(v+n*s)/s, 0, 1); tot += k; k *= .8
                ao = np.clip(1-occ/tot*.95, .10, 1)
            if top is hoodie and mat == SKIN: ao = 1-(1-ao)*(1-.45*S(1.28, 1.33, v[:, 1]))
            u = np.unique(f); r = np.full(len(v), -1); r[u] = np.arange(len(u)); m2 = dict(v=v[u]); V.append(v[u]); N.append(n[u]); T.append(r[f]+o); Wt.append(weights(m2, q, B, soft)); M.append(np.full(len(u), mat)); A.append(ao[u]); o += len(u)
        X = [np.zeros((len(v), 5)) for v in V]
        if lod == 0:
            *la_, lw = lashes(h, 0.0030 if w.get('male') else .0050); add2 = [(LASH, 4, la_)]
            if kind != HIJ: add2.append((STRAND, 2 if kind == LONG else 4, ribbons(*strands(kind, q, L, vol=ho.get('vol', 1.), **hk))))
            for mat, soft, (v, n, f, t, uv) in add2:
                occ = np.zeros(len(v)); body_ = lambda P: np.min([F(fn)[1](P, q, l) for fn, l in al if fn not in (hairlong, hairshort, hairbun, hairtop)], 0)
                for s_, k_ in ((.02, .30), (.05, .45), (.11, .35)): occ += k_*np.clip(1-body_(v+n*s_)/s_, 0, 1)
                V.append(v); N.append(n); T.append(f+o); Wt.append(weights(dict(v=v), q, B, soft)); M.append(np.full(len(v), mat)); A.append(np.clip(1-occ, .25, 1) if mat == STRAND else np.ones(len(v))); X.append(np.c_[t, uv]); o += len(v)
                if mat == LASH: Wt[-1][:, HD] = 1-lw; Wt[-1][:, LID] = lw
        X = [np.c_[x, np.zeros(len(x))] if x.shape[1] == 5 else x for x in X]
        # the head itself
        hid = np.min(solid(h['v'], None), 0) < -.0060; tile = h['uv'][:, 0] >= 0; f = h['f'][~hid[h['f']].all(1)]; vv, nn = h['v'], h['n']; sets = []
        if lod == 0: sets.append((vv, nn, f, np.arange(len(vv))))
        else:
            from scipy.spatial import cKDTree
            for on, t_ in ((True, 1500), (False, 420)):
                g = f[tile[f[:, 0]] == on]; u = np.unique(g); r = np.full(len(vv), -1); r[u] = np.arange(len(u))
                if len(g) < 30: continue
                v2, f2 = fs.simplify(vv[u].astype(np.float32), r[g].astype(np.int32), max(0., 1-t_/len(g)), agg=4); k = u[cKDTree(vv[u]).query(v2)[1]]; sets.append((v2.astype(float), nn[k], f2, k))
        for v, n, f, src in sets:
            u = np.unique(f); r = np.full(len(v), -1); r[u] = np.arange(len(u)); v, n, src = v[u], n[u], src[u]; occ = 0; tot = 0; k = 1.; al2 = [(fn, L if fn is not hairtop else L*(1-np.eye(4)[1])+np.eye(4)[1]*(np.arange(4) == 0)[:, None]) for fn, L in al if fn is not skinf]
            for s_ in (.006, .018, .045, .10): occ = occ+k*np.clip(1-np.min([F(fn)[1](v+n*s_, q, L) for fn, L in al2], 0)/s_, 0, 1); tot += k; k *= .8
            e = weights(dict(v=v), q, B, 0); l_ = h['wl'][src]; j_ = h['wj'][src]*S(1.330, 1.375, v[:, 1]); e[:, LID] = e[:, HD]*l_; e[:, JAW] = e[:, HD]*(1-l_)*j_; e[:, HD] *= (1-l_)*(1-j_); uv = h['uv'][src]; fl = uv[:, 0] < 0; V.append(v); N.append(n); T.append(r[f]+o); Wt.append(e); M.append(np.full(len(v), FACE)); A.append(1-(1-np.clip(1-occ/tot*.95, .12, 1))*(1-(.45*(top is hoodie)+.7*('white' in ex))*S(1.385, 1.365, v[:, 1]))); X.append(np.c_[np.where(fl[:, None], 0, uv)*2-1, fl*2.-1, np.zeros((len(v), 3))]); o += len(v)
        if lod == 0:
            for d, mat, t_ in zip(h['ins'], (TOOTH, GUM), (1100, 500)):
                from scipy.spatial import cKDTree
                v2, f2 = fs.simplify(d['v'].astype(np.float32), d['f'].astype(np.int32), 1-t_/len(d['f']), agg=5); k = cKDTree(d['v']).query(v2)[1]; d = dict(v=v2.astype(float), f=f2, n=d['n'][k], j=d['j'][k]); e = np.zeros((len(d['v']), len(B))); e[:, JAW] = d['j']; e[:, HD] = 1-d['j']; V.append(d['v']); N.append(d['n']); T.append(d['f']+o); Wt.append(e); M.append(np.full(len(e), mat)); A.append(np.ones(len(e))); X.append(np.zeros((len(e), 6))); o += len(e)
        t, ph = np.meshgrid(np.linspace(0, np.pi*.52, 13 if lod == 0 else 4), np.linspace(0, 2*np.pi, 27 if lod == 0 else 9)); nt, npn = t.shape[1], t.shape[0]; d = np.stack([np.sin(t)*np.cos(ph), np.sin(t)*np.sin(ph), np.cos(t)], -1).reshape(-1, 3); i = np.arange(nt*npn).reshape(npn, nt); f = np.concatenate([np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, :-1]], -1).reshape(-1, 3), np.stack([i[1:, :-1], i[:-1, 1:], i[1:, 1:]], -1).reshape(-1, 3)]); fn = np.cross(d[f[:, 1]]-d[f[:, 0]], d[f[:, 2]]-d[f[:, 0]]); f = f if np.einsum('ij,ij->', fn, d[f[:, 0]]) > 0 else f[:, ::-1]
        for (c, r), sd in zip(h['eyes'], 'RL'):
            v = d*r*.988+c; e = np.zeros((len(d), len(B))); e[:, HD] = 1; so = lambda L: L[np.argsort(L[:, 0])]; a_, b_ = [so(x) for x in h['lid'][sd]]; yu, yl = np.interp(v[:, 0], a_[:, 0], a_[:, 1]), np.interp(v[:, 0], b_[:, 0], b_[:, 1]); ao = (.45+.55*S(-.0002, .0036, yu-v[:, 1]))*(.72+.28*S(-.0003, .0018, v[:, 1]-yl))*(.60+.40*S(.0, .005, np.minimum(v[:, 0]-a_[0, 0], a_[-1, 0]-v[:, 0]))); V.append(v); N.append(d); T.append(f+o); Wt.append(e); M.append(np.full(len(d), EYE)); A.append(ao); X.append(np.c_[d, np.zeros((len(d), 3))]); o += len(d)
        out.append([np.concatenate(k) for k in (V, N, T, Wt, M, A, X)])
    return dict(la=h['la'], q={k: float(v) for k, v in zip(Q, q)}, bones=[(n, p, [round(float(c), 5) for c in x]) for n, p, x in B], lod=out)
# ------------------------------------------------------------------ the file
def write(path, P):
    buf = bytearray()
    def push(a):
        while len(buf) % 4: buf.append(0)
        o = len(buf); buf.extend(np.ascontiguousarray(a).tobytes()); return [o, int(a.size)]
    J = {}
    for name, p in P.items():
        e = dict(la=round(p['la'], 4), q=p['q'], bones=p['bones'], lod=[])
        for V, N, T, W, M, A, P0, X in p['lod']:
            lo = np.array([-.8, -.05, -.4]); s = 1.8; order = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, order, 1); w /= w.sum(1, keepdims=True)+1e-12; w8 = np.round(w*255).astype(int); w8[:, 0] += 255-w8.sum(1)
            f = np.unique(T.ravel(), return_index=True); od = f[0][np.argsort(f[1])]; r = np.full(len(V), -1); r[od] = np.arange(len(od)); t = r[T]
            q16, k16 = [np.uint16(np.clip((v[od]-lo)/s*65535+.5, 0, 65535)) for v in (V, P0)]; rb = (M[od] >= STRAND) | (M[od] == EYE); k16[rb] = np.uint16(np.clip((P0[od][rb]*.5+.5)*65535, 0, 65535)); mi = np.c_[M[od], np.round(A[od]*255), np.round(X[od, :2]*255)].astype('u1')
            e['lod'].append(dict(o=lo.tolist(), s=s, n=len(od), i=push(t.astype('u2').ravel()), p=push(np.c_[q16, np.zeros(len(od), 'u2')]), k=push(np.c_[k16, np.uint16(X[od, 2]*65535)]), nn=push(np.int8(np.clip(np.round(np.c_[N[od], np.zeros(len(od))]*127), -127, 127))), b=push(order[od].astype('u1')), w=push(w8[od].astype('u1')), m=push(mi)))
        J[name] = e
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); raw = np.uint32(len(js)).tobytes()+js+bytes(buf); open(path, 'wb').write(gzip.compress(raw, 9, mtime=0)); print(path, len(raw)//1024, 'KB raw', os.path.getsize(path)//1024, 'KB packed')
def shape(p):      # what the painter needs beside the position: the untouched position, or for hair the direction it runs, for the face its place on the sheet
    out = []
    for V, N, T, Wt, M, A, X in p['lod']: r = (M >= STRAND) | (M == EYE); P0 = V.copy(); P0[r] = X[r, :3]; out.append([V, N, T, Wt, M, A, P0, X[:, 3:]])
    return {**p, 'lod': out}
if __name__ == '__main__':      # python people.py name ...   sculpt;   python people.py =   pack
    import time; a = sys.argv[1:]; C = os.environ.get('CACHE', '/tmp/orang'); os.makedirs(C, exist_ok=True)
    if a[:1] != ['=']:
        for k in a or list(WHO): t = time.time(); p = shape(build(k, WHO[k])); pickle.dump(p, open(f'{C}/{k}.s.pkl', 'wb')); print(k, [(len(l[0]), len(l[2])) for l in p['lod']], round(time.time()-t, 1), 's', flush=True)
    if a[:1] == ['='] or not a:      # the six one can choose from, and the four extras that arrive a little later
        for f, g in (('orang', [k for k in WHO if not k[1:].isdigit()]), ('rekan', [k for k in WHO if k[1:].isdigit()])): write(f'{HERE}/../public/data/{f}.bin', {k: pickle.load(open(f'{C}/{k}.s.pkl', 'rb')) for k in g if os.path.exists(f'{C}/{k}.s.pkl')})
