"""The assembly order from BUILD.md as data, and a test that it works: every part is used once, each part can reach its
place past the parts already there, and a hex key can reach every bracket screw and turn. Run: python build_steps.py"""
import math, re, sys, time
UP, DOWN, LEFT, RIGHT, FRONT, BACK = (0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0)
# step name: list of (parts as a regex, side it comes from). Entries go on in the order given.
STEPS = [
    ('1-middle', [(r'rail_cross_.*', UP), (r'rail_inner_left|bracket_(cross|stubin)_-1-?1|nut_centre[23]', LEFT), (r'rail_inner_right|bracket_(cross|stubin)_1-?1|nut_centre[01]', RIGHT)]),
    ('2-sides', [(r'rail_stub_-1-?1', LEFT), (r'rail_stub_1-?1', RIGHT),
                 (r'rail_side_left|bracket_stubout_-1-?1|nut_panel_left\d|nut_corner_(bl1|fl0)', LEFT), (r'rail_side_right|bracket_stubout_1-?1|nut_panel_right\d|nut_corner_(br0|fr1)', RIGHT)]),
    ('3-ends', [(r'rail_front|bracket_(side|inner)_-?1-1', FRONT), (r'rail_back|bracket_(side|inner)_-?11', BACK)]),
    ('4-base', [(r'nut_base\d+', DOWN), (r'base_sheet', DOWN), (r'screw_base\d+', DOWN)]),
    ('5-prints', [(r'nut_panel_(up1|down0)|nut_corner_[bf]l\d', LEFT), (r'nut_panel_(up0|down1)|nut_corner_[bf]r\d', RIGHT),   # end rails: from the open ends, once it is the right way up
                  (r'(nut_|bolt_)?block_up\d?', BACK), (r'(nut_|bolt_)?block_down\d?', FRONT), (r'(nut_|bolt_)?block_left\d?', LEFT), (r'(nut_|bolt_)?block_right\d?', RIGHT),
                  (r'(nut_|bolt_)?post_b.', BACK), (r'(nut_|bolt_)?post_f.', FRONT)]),
    ('6-soft', [(r'strip_.*|foam_.*', UP), (r'fsr_.*', UP), (r'nub_.*', UP)]),
    ('7-electronics', [(r'centre_support', UP), (r'breadboard', UP), (r'teensy', UP), (r'usb_cable', UP)]),
    ('8-spacers', [(r'(centre|corner)_spacer.*', UP)]),
    ('9-plates', [(r'(centre|corner)_plate.*', UP), (r'screw_(centre|corner).*', UP)]),
    ('10-arrows', [(r'washer_.*', UP), (r'sleeve_.*', UP), (r'panel_.*', UP), (r'sponge_.*', UP), (r'bolt_(up|down|left|right)\d', UP)]),
    ('11-finish', [(r'rubber_sheet', DOWN), (r'handle', BACK)]),
]
TNUTS = r'nut_(base|block|post).*'          # drop in sideways, then turn: not a straight path

def assign(names):
    """{part: (step number, entry number, side)}; the first match wins."""
    out = {}
    for i, (_, entries) in enumerate(STEPS):
        for j, (rx, side) in enumerate(entries):
            for n in names:
                if n not in out and re.fullmatch(rx, n): out[n] = (i, j, side)
    return out

def main():
    import cadquery as cq, pad_frame as F
    t0 = time.time(); P = F.build(); A = assign(P); bad = 0
    def ok(name, cond, info=''):
        nonlocal bad
        bad += not cond; print(('PASS ' if cond else 'FAIL ')+name+(f'  ({info})' if info else ''))
    ok('every part belongs to a step', set(A) == set(P), f'{len(A)} of {len(P)}; missing {sorted(set(P)-set(A))[:8]}')
    S = {n: p.shape.val() if len(p.shape.vals()) == 1 else p.shape.combine().val() for n, p in P.items()}; B = {n: s.BoundingBox() for n, s in S.items()}
    def hit(shape, others):
        b = shape.BoundingBox()
        return [o for o in others if all(getattr(b, k+'max') > getattr(B[o], k+'min')+.01 and getattr(B[o], k+'max') > getattr(b, k+'min')+.01 for k in 'xyz') and shape.intersect(S[o]).Volume() > .05]
    for i, (name, entries) in enumerate(STEPS):
        blocked = set(); moved = 0
        for j, (_, d) in enumerate(entries):
            new = [n for n in A if A[n][:2] == (i, j) and not re.fullmatch(TNUTS, n)]; there = [n for n in A if A[n][:2] < (i, j)]
            for n in new:
                moved += 1
                # printed parts slide in sideways the last 8 mm, after coming down from above
                path = [tuple(k*c for c in d) for k in (.5, 2, 4, 8, 14, 22, 40)] if name != '5-prints' or n.startswith(('nut_panel', 'nut_corner')) else [tuple(k*c for c in d) for k in (.5, 2, 4, 6, 8)]+[(8*d[0], 8*d[1], z) for z in (5, 12, 22, 40)]
                for v in path:
                    h = hit(S[n].moved(cq.Location(cq.Vector(*v))), there)
                    if h: blocked.add((n, h[0], v)); break
        ok(f'step {name}: {moved} parts reach their place', not blocked, '; '.join(f'{a} hits {b} at {v}' for a, b, v in sorted(blocked)[:3]))
    # hex key: straight access to each bracket screw once the base sheet is on, 25 mm deep
    there = [n for n in A if A[n][0] <= 3]; stuck = []; keys = 0
    f, g, k = F.OUTER-F.R/2, F.INNER-F.R/2, F.INNER+F.R/2; back = 13-F.DEPTH
    for sx in (-1, 1):
        for sy in (-1, 1):
            for x, y, d in ((sx*F.OUTER, sy*(f-back), (-sx, 0)), (sx*F.INNER, sy*(f-back), (-sx, 0)), (sx*(g-back), sy*F.INNER, (0, -sy)), (sx*(f-back), sy*F.INNER, (0, -sy)), (sx*(k+back), sy*F.INNER, (0, -sy))):
                key = cq.Solid.makeCylinder(1.45, 25, cq.Vector(x+d[0]*8, y+d[1]*8, F.R/2), cq.Vector(d[0], d[1], 0)); keys += 1
                h = hit(key, there)
                if h: stuck.append((x, y, h[0]))
    ok(f'a hex key reaches all {keys} bracket screws', not stuck, str(stuck[:3]) if stuck else '')
    # L-shaped key: 60 degrees of free swing is enough to regrip. One screw of each kind; the pad is symmetric.
    def swing(p, d, af, short, long, depth, there):
        p, d, z = cq.Vector(*p), cq.Vector(*d), cq.Vector(0, 0, 1); free = []; r = af/2*1.12
        for a in range(-180, 180, 10):
            arm = z*math.cos(math.radians(a))+d.cross(z)*math.sin(math.radians(a))
            free.append(not hit(cq.Solid.makeCylinder(r, short+depth, p-d*depth, d).fuse(cq.Solid.makeCylinder(r, long, p+d*short, arm)), there))
        best = run = 0
        for x in free*2: run = run+1 if x else 0; best = max(best, run)
        return min(best-1, 35)*10
    own = lambda n: not n.startswith('bracket'); at4 = [n for n in there if own(n)]; at5 = [n for n in A if A[n][0] <= 4 and own(n)]; I, O = F.INNER, F.OUTER
    arcs = {n: swing(p, d, 2.5, 18, 56, 0, at4) for n, p, d in (('side rail', (O-10, f-back, 10), LEFT), ('inner rail', (I-10, f-back, 10), LEFT), ('cross rail', (g-back, I-10, 10), FRONT), ('short rail outside', (f-back, I-10, 10), FRONT), ('short rail inside', (k+back, I-10, 10), FRONT))}
    for n, b in (('sensor block', 'bolt_block_up1'), ('corner post', 'bolt_post_br')): c = B[b]; arcs[n] = swing((c.center.x, c.ymax, 10), BACK, 3, 20, 63, 1.7, [m for m in at5 if m != b])
    ok('an L key can turn at every kind of screw', min(arcs.values()) >= 60, ', '.join(f'{n} {v} deg' for n, v in arcs.items()))
    print(f'{"ALL PASS" if not bad else str(bad)+" FAILED"} in {time.time()-t0:.0f} s'); return bad

if __name__ == '__main__': sys.exit(bool(main()))
