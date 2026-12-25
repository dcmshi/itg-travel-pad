"""Stands and lands on the pad: bends the arrow panel and the centre plate under a heavy landing (thin-plate finite elements).
Run: uv run --no-project --python 3.12 --with cadquery --with scipy python load_test.py

LAND is an assumption: about 3 times the weight of a 100 kg player on one foot. Plywood, foam and rubber stiffness are estimates.
Limits: polycarbonate yields at 62 MPa and 5052-H32 at about 190 MPa. Repeated landings should stay well below that."""
import sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
import pad_frame as F
LAND, HEEL = 3000.0, 25.0                          # N, radius of a heel patch in mm
fails = 0
def ok(name, cond, info):
    global fails
    fails += not cond; print(('PASS ' if cond else 'FAIL ')+name+f'  ({info})')

class Plate:
    """Rectangular 4-node plate elements, 3 unknowns a node: deflection and two slopes."""
    def __init__(s, x0, x1, y0, y1, nx, ny, layers):  # layers: (E, poisson, thickness), free to slide on each other
        s.a, s.b = a, b = (x1-x0)/nx, (y1-y0)/ny; s.layers = layers
        m = lambda E, v, t: E*t**3/12/(1-v*v)*np.array([[1, v, 0], [v, 1, 0], [0, 0, (1-v)/2]]); s.D = [m(*q) for q in layers]; D = sum(s.D)
        p = lambda x, y: [1, x, y, x*x, x*y, y*y, x**3, x*x*y, x*y*y, y**3, x**3*y, x*y**3]
        px = lambda x, y: [0, 1, 0, 2*x, y, 0, 3*x*x, 2*x*y, y*y, 0, 3*x*x*y, y**3]
        py = lambda x, y: [0, 0, 1, 0, x, 2*y, 0, x*x, 2*x*y, 3*y*y, x**3, 3*x*y*y]
        s.Bm = lambda x, y: np.array([[0, 0, 0, 2, 0, 0, 6*x, 2*y, 0, 0, 6*x*y, 0], [0, 0, 0, 0, 0, 2, 0, 0, 2*x, 6*y, 0, 6*x*y], [0, 0, 0, 0, 2, 0, 0, 4*x, 4*y, 0, 6*x*x, 6*y*y]], float)
        s.corners = [(0, 0), (a, 0), (a, b), (0, b)]; s.Ci = np.linalg.inv(np.array([f(*c) for c in s.corners for f in (p, px, py)], float))
        g, w = np.polynomial.legendre.leggauss(3)
        Ke = sum(wi*wj*a*b/4*(s.Bm((1+gi)*a/2, (1+gj)*b/2)@s.Ci).T@D@(s.Bm((1+gi)*a/2, (1+gj)*b/2)@s.Ci) for gi, wi in zip(g, w) for gj, wj in zip(g, w))
        X, Y = np.meshgrid(np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)); s.x, s.y = X.ravel(), Y.ravel(); s.n = len(s.x)
        i, j = np.meshgrid(np.arange(nx), np.arange(ny)); q = (j*(nx+1)+i).ravel(); s.el = np.stack([q, q+1, q+nx+2, q+nx+1], 1)
        d = (3*s.el[:, :, None]+np.arange(3)).reshape(len(q), 12); s.K = sp.csr_matrix((np.tile(Ke.ravel(), len(q)), (np.repeat(d, 12, 1).ravel(), np.tile(d, 12).ravel())), (3*s.n,)*2)
        e = lambda v, lo, hi: np.where((abs(v-lo) < 1e-6) | (abs(v-hi) < 1e-6), .5, 1); s.area = a*b*e(s.x, x0, x1)*e(s.y, y0, y1)
    def spot(s, x, y, r): return np.hypot(s.x-x, s.y-y) <= r
    def rect(s, x, y, w, h): return (abs(s.x-x) <= w/2+1e-6) & (abs(s.y-y) <= h/2+1e-6)
    def press(s, P, where, props):
        """props: (nodes, stiffness in N/mm3, free gap before it touches). They only push up. Returns the deflection, down is positive."""
        f = np.zeros(3*s.n); f[3*np.flatnonzero(where)] = P*s.area[where]/s.area[where].sum(); w = np.zeros(s.n); on = None
        for _ in range(80):
            k = np.full(s.n, 1e-5); r = f.copy(); now = [m & (w > g-1e-9) for m, _, g in props]
            for o, (m, kk, g) in zip(now, props): k += o*kk*s.area; r[0::3] += o*kk*s.area*g
            if on is not None and all((a == b).all() for a, b in zip(on, now)): break
            on = now; new = sl.spsolve((s.K+sp.diags(np.kron(k, [1, 0, 0]))).tocsc(), r); w = .5*w+.5*new[0::3] if _ > 25 else new[0::3]; s.u = new
        return s.u[0::3]
    def stress(s, layer=0):
        t = s.layers[layer][2]; S = np.zeros((s.n, 3)); c = np.zeros(s.n)
        for e in range(4):
            M = (s.D[layer]*6/t**2)@s.Bm(*s.corners[e])@s.Ci; n = s.el[:, e]; ue = s.u.reshape(-1, 3)[s.el].reshape(len(s.el), 12); np.add.at(S, n, ue@M.T); np.add.at(c, n, 1)
        S /= c[:, None]; return abs(S[:, 0]+S[:, 1])/2+np.hypot((S[:, 0]-S[:, 1])/2, S[:, 2])

def main():
    # the solver itself, against the textbook: square plate held at its edges, load in the middle (deflection = 0.0116 P a2 / D)
    q = Plate(-100, 100, -100, 100, 24, 24, [(70000., .3, 3.)]); edge = np.maximum(abs(q.x), abs(q.y)) > 99.9; mid = q.spot(0, 0, .1); c = q.K.tolil(); f = np.zeros(3*q.n); f[3*np.flatnonzero(mid)] = 1000
    free = np.ones(3*q.n, bool); free[3*np.flatnonzero(edge)] = False; u = np.zeros(3*q.n); u[free] = sl.spsolve(q.K[free][:, free].tocsc(), f[free]); th = .0116*1000*200**2/(70000*27/12/.91)
    ok('solver agrees with the textbook', abs(u.max()/th-1) < .05, f'{u.max():.3f} against {th:.3f} mm')
    # arrow panel: strip, sensor block, foam pads that squash to 1 mm and then sit on something solid
    e = F.EDGE; p = Plate(-F.PANEL_L/2, F.PANEL_L/2, e-F.PANEL_W, e, 78, 28, [(2350., .38, F.PANEL_T)]); yb = F.INNER+F.R/2+.2+F.BLOCK/2; solid = F.PAD_T-1
    props = [(p.rect(0, F.OUTER, 999, F.R), 8., 0.), (p.spot(0, yb, 12.5), 60., 0.), (p.rect(0, yb, 43.6, 43.6), 60., F.NUB_T)]
    for x in F.FOAM_X:
        for sx in (-1, 1): m = p.rect(sx*x, 154, 17, 22); props += [(m, .02, 0.), (m, 30., solid)]
    worst = (0, 0, 0, 0)
    for x in range(0, 121, 10):
        for y in (e-F.PANEL_W+HEEL, e-F.PANEL_W/2): w = p.press(LAND, p.spot(x, y, HEEL), props); worst = max(worst, (p.stress().max(), w.max(), x, y))
    ok('arrow panel survives a landing anywhere', worst[0] < 40, f'{worst[0]:.0f} MPa and {worst[1]:.1f} mm of give at worst, {worst[2]} mm from the middle; yield is 62')
    # centre: aluminium on plywood, held by the rails and the printed support
    for E in (6000., 9000.):
        h = F.CENTRE/2; q = Plate(-h, h, -h, h, 56, 56, [(69000., .3, F.PLATE_T), (E, .3, F.SPACER_T)]); rails = np.maximum(abs(q.x), abs(q.y)) >= F.INNER-F.R/2
        props = [(rails, 60., 0.)]+[(q.rect(sx*F.POST_X, sy*F.POST_Y, F.POST, F.POST), 20., F.R-F.POST_H) for sx in (-1, 1) for sy in (-1, 1)]; sag = 0; sa = sw = 0
        for x, y in ((0, 0), (29, 0), (60, 0), (75, 40), (75, 75), (0, 75)):
            w = q.press(LAND, q.spot(x, y, HEEL+5), props); sa = max(sa, q.stress(0).max()); sw = max(sw, q.stress(1).max()); sag = max(sag, w[(abs(q.x) < 41) & (abs(q.y) < 28)].max())
        ok(f'centre stays off the electronics, plywood {E/1000:.0f} GPa', sag < F.R-F.PLUG_TOP, f'sags {sag:.2f} mm, {F.R-F.PLUG_TOP:.1f} mm free over the USB plug; aluminium {sa:.0f} MPa, plywood {sw:.0f} MPa')
        ok('centre plate and plywood survive it', sa < 120 and sw < 30, 'limits 120 and 30 MPa')
    print('ALL PASS' if not fails else f'{fails} FAILED'); return fails
if __name__ == '__main__': sys.exit(bool(main()))
