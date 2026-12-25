"""Checks the frame model: no two parts overlap, bolts reach their nuts without bottoming out, sizes suit the suppliers."""
import itertools, math, sys, time
import cadquery as cq
import pad_frame as F
t0 = time.time(); P = F.build(); fails = 0
def ok(name, cond, info=''):
    global fails
    fails += not cond; print(('PASS ' if cond else 'FAIL ')+name+(f'  ({info})' if info else ''))
solids = {n: p.shape.val() if len(p.shape.vals()) == 1 else p.shape.combine().val() for n, p in P.items()}
bb = {n: s.BoundingBox() for n, s in solids.items()}
def near(a, b, t=0.0): return all(getattr(a, k+'max') > getattr(b, k+'min')+t and getattr(b, k+'max') > getattr(a, k+'min')+t for k in 'xyz')
def overlap(a, b): return a.intersect(b).Volume()
for n, s in solids.items():
    if not s.isValid() or len(s.Solids()) != 1: ok('solid '+n, False, f'{len(s.Solids())} solids')
pairs = [(a, b) for a, b in itertools.combinations(solids, 2) if near(bb[a], bb[b], .01)]
hits = [(a, b, v) for a, b in pairs for v in [overlap(solids[a], solids[b])] if v > .05]
for a, b, v in hits[:25]: print('   overlap', a, b, round(v, 2), 'mm3')
ok(f'no overlaps in {len(pairs)} touching pairs of {len(P)} parts', not hits, f'{len(hits)} overlaps')

ok('panel bolt clears the slot floor', (F.Z_HEAD-F.BOLT_L)-(F.R-F.DEPTH) >= .8, f'{F.Z_HEAD-F.BOLT_L-(F.R-F.DEPTH):.1f} mm')
nut_top = -F.LIP+F.NUT_NECK
def grip(tip, h): return nut_top-max(nut_top-h, tip)
for n, tip, need, h in (('panel bolt M5x14', F.Z_HEAD-F.BOLT_L-F.R, 4.0, F.PRE_H), ('plate screw M5x16', F.SPACER_T+F.PLATE_T-16, 3.2, F.PRE_H), ('base screw M5x6', -(6-F.BASE_T), 3.2, F.NUT_H), ('block bolt M5x10', -(10-6.2), 3.2, F.NUT_H)):
    ok(n+' thread grip and clearance', grip(tip, h) >= need and tip > -F.DEPTH+.5, f'{grip(tip, h):.1f} mm in the nut, {F.DEPTH+tip:.1f} mm to the slot floor')
ok('panel bolt head below the panel surface', 0 <= F.Z_PTOP-(F.Z_HEAD+F.HEAD_H) <= .5, f'{F.Z_PTOP-F.Z_HEAD-F.HEAD_H:.2f} mm')
gap = F.ORING_SQ
ok('bolt tightens on the sleeve; O-ring lightly squeezed', gap > .8 and .08 < 1-gap/F.ORING_CS < .3, f'{gap:.2f} mm gap, {100*(1-gap/F.ORING_CS):.0f}% squeeze')
ok('head covers the O-ring', F.HEAD_D > F.ORING_ID+2*F.ORING_CS, f'{F.HEAD_D} over {F.ORING_ID+2*F.ORING_CS:.1f}')
ok('hole at least 2 diameters from the panel edge', (F.EDGE-F.OUTER)/F.HOLE_D >= 2 and (F.PANEL_L/2-F.BOLT_X)/F.HOLE_D >= 2, f'{(F.EDGE-F.OUTER)/F.HOLE_D:.2f} and {(F.PANEL_L/2-F.BOLT_X)/F.HOLE_D:.2f}')
ok('panel material left under the head', F.PANEL_T-F.CBORE_DEPTH >= 4.5, f'{F.PANEL_T-F.CBORE_DEPTH:.1f} mm')
ok('arrows level with the centre', abs(F.Z_PTOP-F.Z_CTOP) <= 1, f'{F.Z_PTOP-F.Z_CTOP:+.2f} mm')
ok('countersunk head fits the plate', 2.8 <= F.PLATE_T-.3, f'{F.PLATE_T} mm plate')
ok('Teensy and jumpers fit under the spacer', F.R-bb['teensy'].zmax >= 3, f'{F.R-bb["teensy"].zmax:.1f} mm above the USB socket')
ok('USB channel takes a micro-USB plug (11 x 8 mm)', F.USB_W >= 11.5 and F.SPACER_T >= 8.5, f'{F.USB_W:.0f} x {F.SPACER_T:.0f} mm')
rails = {n: b for n, b in bb.items() if P[n].kind == 'rail'}; held = {n for n, b in rails.items() for x, y in F.BASE_SCREWS if b.xmin < x < b.xmax and b.ymin < y < b.ymax}
ok('every rail is screwed to the base sheet', len(held) == len(rails) == 12, f'{len(held)} of {len(rails)}')
ok('screw heads stay inside the rubber sheet', F.MAT_T >= 2.75+.3, f'{F.MAT_T-2.75:.2f} mm')
# press the inner edge down 1.5 mm, pivoting on the outer strip: far more than a real press
ang = math.degrees(math.atan(1.5/(F.OUTER-(F.EDGE-F.PANEL_W))))
tilted = solids['panel_up'].rotate(cq.Vector(0, F.OUTER, F.Z_PANEL), cq.Vector(1, F.OUTER, F.Z_PANEL), ang)
moved = tilted.BoundingBox(); soft = ('rubber', 'foam', 'fsr', 'print')
rub = [n for n in solids if n != 'panel_up' and P[n].kind not in soft and near(moved, bb[n], .001) and overlap(tilted, solids[n]) > .05]
ok('a pressed panel touches only soft parts', moved.zmin < F.Z_PANEL-1.3 and not rub, f'lowest point {moved.zmin-F.Z_PANEL:+.2f} mm; {rub}')
# centre plate flex: 2000 N (a hard landing) on one point, simply supported square, plate and spacer not glued together
span = (2*F.INNER-F.R)/1000; stiff = (69e9*(F.PLATE_T/1000)**3+9e9*(F.SPACER_T/1000)**3)/(12*(1-.3**2)); sag = .0116*2000*span**2/stiff*1000
ok('centre cannot flex onto the Teensy', sag < F.R-bb['teensy'].zmax-1, f'{sag:.1f} mm at 2000 N, {F.R-bb["teensy"].zmax:.1f} mm free')
# suppliers
ok('rails within the 75-2500 mm cut range', all(75 <= v <= 2500 for v in F.RAIL_LEN.values()), ', '.join(f'{k} {v:.1f}' for k, v in F.RAIL_LEN.items()))
cp = bb['corner_plate_br']; ok('corner plate meets the 4 in countersink minimum', max(cp.xlen, cp.ylen) >= 101.6, f'{cp.xlen:.1f} x {cp.ylen:.1f}')
ok('centre plate within the 14 in countersink maximum', F.CENTRE <= 355.6)
RHO = dict(rail=None, handle=1.2, sleeve=7.85, bracket=6.6, steel=7.85, rubber=1.2, foam=.1, panel=1.2, plate=2.68, ply=.68, sheet=2.68, print=1.25, fsr=1, bread=1, pcb=1.8, cable=1.4)
kg = {}
for n, p in P.items():
    m = F.RAIL_KG_M*max(bb[n].xlen, bb[n].ylen)/1000 if p.kind == 'rail' else solids[n].Volume()*RHO[p.kind]/1e6
    kg[p.kind] = kg.get(p.kind, 0)+m
x = max(b.xmax for n, b in bb.items() if n != 'usb_cable'); print(f'size {2*x:.0f} mm square, {F.Z_CTOP+F.BASE_T+F.MAT_T:.1f} mm high; rail total {sum(max(bb[n].xlen, bb[n].ylen) for n in P if P[n].kind == "rail")/1000:.2f} m')
print('weight', {k: round(v, 2) for k, v in kg.items()}, f'total {sum(kg.values()):.1f} kg')
from collections import Counter; print('counts', dict(Counter(p.kind for p in P.values())))
print(f'{"ALL PASS" if not fails else str(fails)+" FAILED"} in {time.time()-t0:.0f} s'); sys.exit(bool(fails))
