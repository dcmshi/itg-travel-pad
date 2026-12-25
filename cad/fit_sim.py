"""Builds the pad thousands of times with parts as inexact as the shops deliver them, and checks that it still goes together.
Run: uv run --no-project --python 3.12 --with cadquery python fit_sim.py

Published tolerances: rails 2 mm (Phidgets, read as +-2), 1/8 in rubber +-0.51 mm (calendered sheet), polycarbonate +-5%, laser cut +-0.13 mm.
Sponge rubber, soft grade 2A1: 30-60 kPa at 25% squeeze, 80-160 kPa at 50% (one supplier's sheet; beyond 50% is an estimate).
Estimates: print, plywood and tape thickness, marking by hand, stiffness of the solid rubber and the foam. Errors are spread evenly over
each range. A frame whose rails overhang the base sheet unevenly isn't covered."""
import sys
import numpy as np
import pad_frame as F
rng = np.random.default_rng(1); N = 100_000; fails = 0
U = lambda t, *n: rng.uniform(-t, t, (N, *n)); share = lambda m: 100*float(np.mean(m))
def ok(name, cond, info):
    global fails
    fails += not cond; print(('PASS ' if cond else 'FAIL ')+name+f'  ({info})')
PLAY = (5.5-5)/2+(F.SLOT-6)/2                      # how far a loose rail can shift: screw in the sheet's hole, nut in the slot
CUT = .13

# rails: is there room for every rail between its neighbours once the base sheet holds them?
def fits(extra):                                  # extra length per opening along one chain of rails
    x = np.full(N, -PLAY)
    for e in extra.T: x = np.maximum(x+e, -PLAY); x = np.where(x > PLAY, 99, x)
    return x <= PLAY
space = dict(long=2*F.OUTER-F.R, cross=2*F.INNER-F.R, stub=F.OUTER-F.INNER-F.R)
e = {k: F.RAIL_LEN[k]-space[k]+U(2, n) for k, n in (('long', 4), ('cross', 2), ('stub', 4))}
row = np.stack([e['stub'][:, :2].max(1), e['cross'].max(1), e['stub'][:, 2:].max(1)], 1)+U(CUT, 3)
good = fits((e['long'].max(1)+U(CUT))[:, None]) & fits(row); gap = -min(v.min() for v in e.values())
ok('the frame goes together without filing a rail', share(good) > 99.9, f'{share(good):.1f}% of builds; widest gap {gap/2:.1f} mm at each end of a centred rail')

# brackets placed with the notches in the base sheet: do the sheet's screws line up? 0.4 mm is the least play of a leg in its slot.
# No pass mark: it only decides how many rails need a tap with the hand before the screws go in
for mark in (.3, .5, .75): print(f'     marks {mark} mm off: {share(np.abs(U(CUT, 20)+U(mark, 20)).max(1) <= .2+PLAY):.0f}% of builds line up without tapping a rail')
miss = np.abs(U(PLAY, 2)+U(PLAY, 2)+U(CUT, 2)+U(CUT, 2)+U(CUT, 2)).max(1); print(f'     centre plate: in {share(miss > .5):.0f}% of builds a screw only seats after loosening the base sheet under its rail')

# one arrow, heights above the rail
strip = F.PAD_T+U(.51); panel = F.PANEL_T*(1+U(.05)); head = F.WASHER_T+U(.1)+F.SLEEVE_L+U(.1); left = F.PANEL_T-F.CBORE_DEPTH+U(.3)
sq = 1-(head-strip-left)/(F.SPONGE_T+U(.4))
ok('sponge ring always squeezed, never solid', sq.min() > 0 and np.percentile(sq, 99) < .75, f'squeeze {np.percentile(sq, 1)*100:.0f} to {np.percentile(sq, 99)*100:.0f}% without measuring anything; at least {sq.min()*100:.0f}%')
proud = head+F.HEAD_H-strip-panel; ok('bolt heads do not stick up', share(proud > .3) < 5, f'above the panel in {share(proud > 0):.0f}%, by more than 0.3 mm in {share(proud > .3):.0f}%')
step = strip+panel-(F.SPACER_T+rng.uniform(-.3, .5, N)+F.PLATE_T+U(.1)); ok('arrows level with the centre', share(np.abs(step) > 1) < 5, f'{np.percentile(step, 5):+.1f} to {np.percentile(step, 95):+.1f} mm')
tip = F.BOLT_L+U(.35)-head; ok('panel bolt never reaches the slot floor', tip.max() < F.DEPTH-.3, f'{F.DEPTH-tip.max():.1f} mm left at worst, bolt length +-0.35 mm')

# rigid panel on springs: foot force in the middle of an arrow that puts 10 N more on the sensor
yb = F.INNER+F.R/2+.2+F.BLOCK/2; mid = F.EDGE-F.PANEL_W/2; Y = np.linspace(F.OUTER-9, F.OUTER+9, 7); D = np.array([yb-10, yb, yb+10])
AREA = np.pi/4*(F.SPONGE_D**2-F.HOLE_D**2)         # a little more than the head covers
def ring_push(sq, firm=False): return AREA*1e-3*np.interp(sq, (0, .25, .5, .75, .9), (0, 60, 160, 480, 1500) if firm else (0, 40, 105, 320, 1000))
def sensor(high, foam, load, push=ring_push(.43), k=8., y=None):   # high: how far sensor and dot stand above the strip; push, k: one ring with the panel flat; y: where the foot is
    w = lambda ys, sign: np.stack([np.full(np.size(ys), sign), sign*(np.ravel(ys)-mid)], 1)                                  # each spring only pushes: force K*max(a+b.p, 0)
    b = np.concatenate([w(Y, -1.), w(D, -1.), w(F.OUTER, 1.), w(154., -1.)]); a = np.r_[np.zeros(7), np.full(3, high), push/k, 0]; K = np.r_[np.full(7, 3e4), np.full(3, 3e3), 2*k, 4*foam]
    f = np.array([3.+load, load*((mid if y is None else y)-mid)]); E = lambda p: .5*np.sum(K*np.maximum(a+b@p, 0)**2)+f@p; p = np.array([-.01, 0.])
    for _ in range(200):                          # Newton steps with halving; the energy is convex, so there is one answer
        x = np.maximum(a+b@p, 0); g = (K*x)@b+f; d = np.linalg.solve((b*(K*(x > 0))[:, None]).T@b+1e-6*np.eye(2), -g); s = 1.
        while E(p+s*d) > E(p)+1e-4*s*(g@d) and s > 1e-9: s /= 2
        p = p+s*d
        if np.abs(g[0]) < 1e-6 and np.abs(g[1]) < 1e-4: break
    else: raise RuntimeError('spring model did not settle')
    return float(np.sum((K*np.maximum(a+b@p, 0))[7:10]))
def press(high, foam, y=None):
    rest = sensor(high, foam, 0); lo, hi = 0., 1500.
    for _ in range(11):
        m = (lo+hi)/2; lo, hi = (m, hi) if sensor(high, foam, m, y=y)-rest < 10 else (lo, m)
    return hi
T = {(h, k): press(h, k) for h in (.1, .2, .4, -.3) for k in (4, 30)}
ok('light presses register once the dot is tall enough', max(v for (h, _), v in T.items() if h > 0) < 40, f'dot 0.1 to 0.4 mm high: {min(v for (h, _), v in T.items() if h > 0):.0f} to {max(v for (h, _), v in T.items() if h > 0):.0f} N; 0.3 mm too low: {T[-.3, 4]:.0f} N on soft foam, {T[-.3, 30]:.0f} N on firmer foam')
for y in (F.OUTER-5, F.OUTER): print(f'     the same press {F.EDGE-y:.0f} mm from the outer edge takes {press(.2, 4, y):.0f} N')
loose = sensor(.2, 4, 0, push=0, k=.01); worst = ring_push(np.percentile(sq, 99), True); tight = sensor(.2, 4, 0), sensor(.2, 4, 0, push=worst, k=20.)
ok('tight bolts leave the sensor almost alone', max(tight) < 10, f'resting force {loose:.1f} N with the bolts out, {tight[0]:.1f} N tight, {tight[1]:.1f} N with the firmest ring squeezed most; the sensor is rated for 0.2 to 20 N')
print('ALL PASS' if not fails else f'{fails} FAILED'); sys.exit(bool(fails))
