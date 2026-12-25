"""Bolted aluminium travel pad, parametric CAD (CadQuery). Units: mm. Origin: pad centre, z=0 at the underside of the rails.

build() returns {name: Part}. check_frame.py tests it, export_frame.py writes the cut and print files.
"""
from collections import namedtuple
import cadquery as cq

Part = namedtuple('Part', 'shape kind group')

# --- bought parts: 20x20 rail, slot nuts and inner bracket type B, sizes from the Phidgets PG20 datasheets
R = 20.0; SLOT = 6.2; LIP = 2.0; DEPTH = 6.0
RAIL_KG_M = 0.5
NUT_H = 4.0; NUT_NECK = 1.5               # T-nut TSL4208: drops in anywhere, the less secure kind
PRE_H, PRE_W, PRE_L = 4.5, 9.4, 10.0      # pre-set nut TSL4201: slides in from the rail end
WASHER_D, WASHER_T = 10.0, 1.0            # M5 flat washer
SLEEVE_D, SLEEVE_L = 8.0, 8.0             # M5 clearance spacer
HEAD_D, HEAD_H = 11.8, 2.75               # M5 flanged button head, ISO 7380-2
BOLT_L = 14.0                             # panel bolt
SPONGE_D, SPONGE_T = 12.0, 3.2             # ring punched from soft closed-cell sponge rubber, 1/8 in thick; wider only adds force
# --- sheets
PANEL_T = 9.0; PLATE_T = 3.175; SPACER_T = 9.0; BASE_T = 1.6; MAT_T = 5.0; PAD_T = 3.175
# --- layout
CENTRE = 279.4                            # 11 in centre plate
EDGE = 242.4                              # outer edge of panels and corner plates
PANEL_L, PANEL_W = 273.05, 100.0          # 10 3/4 x 3 15/16 in
CORNER_IN = 140.4                         # inner edges of the corner plates
INNER = 126.5; OUTER = 223.5              # rail centre lines
BOLT_X = 115.0                            # panel bolts, from the middle of the panel
HOLE_D, CBORE_D, CBORE_DEPTH = 9.0, 14.0, 5.0   # what counts is the 4 mm of plastic left below
FSR_T, NUB_T = 0.46, 0.50                 # NUB_T is the space for the tape dot. The real dot starts about 0.2 taller, so the panel rests on it
BLOCK = 44.45
WING_X, WING_W, WING_L = 69.0, 24.0, 30.0   # arms of the sensor block: they hold up the panel's inner edge between sensor and corner
FOAM_X = (WING_X, 127.5)                  # foam pads, from the middle of the panel
POST_X, POST_Y, POST, POST_H = 30.0, 42.0, 20.0, 19.8   # centre support: four posts around the breadboard
PLUG_TOP = 19.0                           # top of the USB plug, the highest thing under the centre
SPACER_HOLE = 7.0                         # plywood is routed with a 6.35 mm (1/4 in) bit

RAIL_CUT = 2.0                            # Phidgets cuts to 2 mm, so rails that sit between others are ordered this much shorter
RAIL_LEN = {'front/back': 2*OUTER+R, 'long': 2*OUTER-R-RAIL_CUT, 'cross': 2*INNER-R-RAIL_CUT, 'stub': OUTER-INNER-R-RAIL_CUT}
Z_PANEL = R+PAD_T; Z_PTOP = Z_PANEL+PANEL_T
Z_PLATE = R+SPACER_T; Z_CTOP = Z_PLATE+PLATE_T
Z_HEAD = R+WASHER_T+SLEEVE_L              # underside of the panel bolt head
SPONGE_GAP = Z_HEAD-(Z_PTOP-CBORE_DEPTH)  # height of the sponge ring once the bolt is tight
Z_BLOCK = Z_PANEL-FSR_T-NUB_T
CENTRE_SCREWS = [(sx*INNER, sy*100) for sx in (1, -1) for sy in (1, -1)]
CORNER_SCREWS = [(OUTER, 165), (165, OUTER), (OUTER, OUTER)]
# every rail is screwed to the base sheet: it squares the frame and backs up the single bracket at each joint
BASE_SCREWS = CENTRE_SCREWS + [(sx*OUTER, sy*180) for sx in (1, -1) for sy in (1, -1)] \
    + [(sx*100, sy*OUTER) for sx in (1, -1) for sy in (1, -1)] + [(0, sy*INNER) for sy in (1, -1)] \
    + [(sx*176, sy*INNER) for sx in (1, -1) for sy in (1, -1)]
MARKS = (INNER-R/2, OUTER-R/2)            # notches in the base sheet's edges: where the inner side of a joining rail goes
USB_Y = 195.0; USB_W = 12.0; WIRE_W = 12.0; CABLE_D = 4.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))

def cyl(x, y, z0, z1, d):
    return cq.Workplane().circle(d/2).extrude(z1-z0).translate((x, y, z0))

def ring(x, y, z0, z1, od, id_):
    return cq.Workplane().circle(od/2).circle(id_/2).extrude(z1-z0).translate((x, y, z0))

def profile():
    s = cq.Workplane().rect(R, R).extrude(1)
    h = R/2
    cut = [(-SLOT/2, h+1), (SLOT/2, h+1), (SLOT/2, h-LIP), (6, h-LIP), (6, h-2.6), (3.8, h-DEPTH),
           (-3.8, h-DEPTH), (-6, h-2.6), (-6, h-LIP), (-SLOT/2, h-LIP)]
    for a in range(4):
        s = s.cut(cq.Workplane().polyline(cut).close().extrude(1).rotate((0, 0, 0), (0, 0, 1), 90*a))
    return s.cut(cq.Workplane().circle(2.5).extrude(1)).faces('<Z').wires()

def rail(length, axis):
    outer = cq.Workplane().add(profile().vals()).toPending().extrude(length)
    outer = outer.translate((0, 0, -length/2))
    outer = outer.rotate((0, 0, 0), (0, 1, 0), 90) if axis == 'x' else outer.rotate((0, 0, 0), (1, 0, 0), 90)
    return outer.translate((0, 0, R/2))

def tnut():
    """Tightened nut in a slot that faces +z, slot face at z=0. Its long side spans the slot, which runs along x."""
    t = NUT_H-NUT_NECK; top = -LIP
    body = cq.Workplane('YZ').polyline([(-5, top), (5, top), (5, top-.6), (3.2, top-t), (-3.2, top-t), (-5, top-.6)]).close().extrude(6).translate((-3, 0, 0))
    return body.union(cyl(0, 0, top, top+NUT_NECK, 6)).cut(cyl(0, 0, -9, 1, 5))

def preset():
    """Pre-set nut in a slot that faces +z and runs along x, slot face at z=0."""
    top = -LIP; bot = top+NUT_NECK-PRE_H; h = PRE_W/2
    body = cq.Workplane('YZ').polyline([(-h, top), (h, top), (h, top-.8), (3.0, bot), (-3.0, bot), (-h, top-.8)]).close().extrude(PRE_L).translate((-PRE_L/2, 0, 0))
    return body.union(box(-PRE_L/2, PRE_L/2, -3, 3, top, top+NUT_NECK)).cut(cyl(0, 0, -9, 1, 5))

def button(length, flange=True):
    """Head sits on z=0, shank points down."""
    d, k = (HEAD_D, HEAD_H) if flange else (9.5, 2.75)
    return cyl(0, 0, 0, k, d).faces('>Z').edges().chamfer(1.0).union(cyl(0, 0, -length, 0, 5)).cut(cyl(0, 0, k-1.8, k, 3.3))

def flat(length):
    """Countersunk screw, top at z=0."""
    head = cq.Workplane('XZ').polyline([(0, 0), (5.0, 0), (5.0, -.3), (2.5, -2.8), (0, -2.8)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return head.union(cyl(0, 0, -length, 0, 5)).cut(cyl(0, 0, -1.8, 0, 3.3))

def bracket():
    """Hidden bracket, type B (TSL4110). The joined rail runs to -y and ends at y=0; its slot faces +x. The long leg lies
    in that slot. The short leg sits in the crossing rail's slot, behind the end of the joined rail."""
    t, w, n = 4.2, 3.9, 2.4                # leg thickness, half width with wings, half width without
    a = R/2-DEPTH+.05; b = a+t; y1 = DEPTH-.05; y0 = y1-t
    long = box(a, b, y1-20, y1, -n, n).union(box(a+.9, a+3.1, y1-20, -.5, -w, w))
    short = box(b-13.5, b, y0, y1, -n, n).union(box(b-13.5, b-4.5, y0+1.1, y1-.9, -w, w))
    s = long.union(short)
    s = s.cut(cq.Workplane('YZ').circle(2.1).extrude(9).translate((a-1, y1-13, 0)))  # set screws, 2.5 mm key
    return s.cut(cq.Workplane('XZ').circle(2.1).extrude(-9).translate((b-9, y0-1, 0)))

def rot(w, a): return w.rotate((0, 0, 0), (0, 0, 1), a)


def panel(cbore=True):
    p = box(-PANEL_L/2, PANEL_L/2, EDGE-PANEL_W, EDGE, Z_PANEL, Z_PTOP).edges('|Z').fillet(2)
    for x in (-BOLT_X, BOLT_X):
        p = p.cut(cyl(x, OUTER, Z_PANEL, Z_PTOP, HOLE_D))
        if cbore: p = p.cut(cyl(x, OUTER, Z_PTOP-CBORE_DEPTH, Z_PTOP, CBORE_D))
    return p

def centre_plate():
    p = box(-CENTRE/2, CENTRE/2, -CENTRE/2, CENTRE/2, Z_PLATE, Z_CTOP).edges('|Z').fillet(3)
    for x, y in CENTRE_SCREWS: p = p.cut(csk(x, y))
    return p

def csk(x, y):
    return cyl(x, y, Z_PLATE, Z_CTOP, 5.5).union(
        cq.Workplane('XZ').polyline([(0, 0), (5.3, 0), (5.3, -.3), (2.75, -2.85), (0, -2.85)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((x, y, Z_CTOP)))

def centre_spacer():
    h = INNER+R/2-.5                      # stops short of the sensor blocks
    p = box(-h, h, -h, h, R, Z_PLATE).edges('|Z').fillet(3)
    for x, y in CENTRE_SCREWS: p = p.cut(cyl(x, y, R, Z_PLATE, SPACER_HOLE))
    p = p.cut(box(17, 45, -7, 7, R, Z_PLATE).edges('|Z').fillet(3.2))          # window over the USB plug
    for a in range(4): p = p.cut(rot(box(-WIRE_W/2, WIRE_W/2, INNER-R/2-25, h+1, R, Z_PLATE), 90*a))    # long enough for the soldered tail end to drop
    return p.cut(rot(box(122, 215, -USB_W/2, USB_W/2, R, Z_PLATE), 45))

def corner(z0, z1, inset=0.0):
    a, b = CORNER_IN+inset, EDGE-inset
    p = box(a, b, a, b, z0, z1).edges('|Z').edges('>(1,1,0)').fillet(12-inset)
    for s in ('<(1,1,0)', '<(1,-1,0)', '>(1,-1,0)'): p = p.edges('|Z').edges(s).fillet(3-inset)   # no sharp points at the pad's edge
    return p

def corner_plate():
    p = corner(Z_PLATE, Z_CTOP)
    for x, y in CORNER_SCREWS: p = p.cut(csk(x, y))
    return p

def corner_spacer(usb=False):
    p = corner(R, Z_PLATE, .7)
    for x, y in CORNER_SCREWS: p = p.cut(cyl(x, y, R, Z_PLATE, SPACER_HOLE))
    if usb:
        p = p.cut(box(OUTER-R/2-14, EDGE+1, USB_Y-USB_W/2, USB_Y+USB_W/2, R, Z_PLATE))
        p = p.cut(rot(box(190, 250, -USB_W/2, USB_W/2, R, Z_PLATE), 45))
    return p

def sensor_block():
    y0 = INNER+R/2+.2
    p = box(-BLOCK/2, BLOCK/2, y0, y0+BLOCK, 0, Z_BLOCK).union(box(-WING_X, WING_X, y0, y0+6, 0, R-1))
    for s in (-1, 1): p = p.union(box(s*WING_X-WING_W/2, s*WING_X+WING_W/2, y0, y0+WING_L, 0, R))
    for x in (-31, 31): p = p.cut(cq.Workplane('XZ').circle(2.75).extrude(-8).translate((x, y0-1, R/2)))
    return p

def centre_support():
    """Stands loose on the base sheet around the breadboard and stops the centre from bending onto the electronics."""
    x, y, h = POST_X, POST_Y, POST/2
    p = box(-49, 49, -y-4, y+4, 0, 2).cut(box(-43, 43, -y+4, y-4, 0, 2))
    for sx in (-1, 1):
        for sy in (-1, 1): p = p.union(box(sx*x-h, sx*x+h, sy*y-h, sy*y+h, 0, POST_H))
    return p

def corner_post():
    a = INNER+R/2+.2
    p = box(a, a+26, a, a+26, 0, R).union(box(a, a+42, a, a+6, 0, R-1))
    return p.cut(cq.Workplane('XZ').circle(2.75).extrude(-8).translate((a+34, a-1, R/2)))

def base_sheet():
    h = OUTER+R/2
    p = box(-h, h, -h, h, -BASE_T, 0).edges('|Z').fillet(3)
    for x, y in BASE_SCREWS: p = p.cut(cyl(x, y, -BASE_T, 0, 5.5))
    for m in MARKS:
        for x in (-m, m):
            v = cq.Workplane().polyline([(x-1.2, h+1), (x-1.2, h), (x, h-2), (x+1.2, h), (x+1.2, h+1)]).close().extrude(BASE_T).translate((0, 0, -BASE_T))
            for a in range(4): p = p.cut(rot(v, 90*a))
    return p

def rubber_sheet():
    h = OUTER+R/2; z = -BASE_T-MAT_T
    p = box(-h, h, -h, h, z, -BASE_T).edges('|Z').fillet(3)
    for x, y in BASE_SCREWS: p = p.cut(cyl(x, y, z, -BASE_T, 14))
    return p


def build():
    P = {}
    def add(n, s, kind, group):
        assert n not in P; P[n] = Part(s, kind, group)
    # rails
    for s, n in ((-1, 'front'), (1, 'back')): add(f'rail_{n}', rail(RAIL_LEN['front/back'], 'x').translate((0, s*OUTER, 0)), 'rail', 'frame')
    for s, n in ((-1, 'left'), (1, 'right')):
        add(f'rail_side_{n}', rail(RAIL_LEN['long'], 'y').translate((s*OUTER, 0, 0)), 'rail', 'frame')
        add(f'rail_inner_{n}', rail(RAIL_LEN['long'], 'y').translate((s*INNER, 0, 0)), 'rail', 'frame')
    for s, n in ((-1, 'front'), (1, 'back')): add(f'rail_cross_{n}', rail(RAIL_LEN['cross'], 'x').translate((0, s*INNER, 0)), 'rail', 'frame')
    for sx in (-1, 1):
        for sy in (-1, 1): add(f'rail_stub_{sx}{sy}', rail(RAIL_LEN['stub'], 'x').translate((sx*(INNER+OUTER)/2, sy*INNER, 0)), 'rail', 'frame')
    # hidden brackets, one per joint: rail end (x, y), direction d into the crossing rail, side s where the set screw is reached
    b = bracket(); bm = b.mirror('YZ')
    def br(n, x, y, d, s):
        a = {(0, 1): 0, (-1, 0): 90, (0, -1): 180, (1, 0): 270}[d]
        natural = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[a]
        add('bracket_'+n, rot(b if natural == s else bm, a).translate((x, y, R/2)), 'bracket', 'frame')
    f = OUTER-R/2; g = INNER-R/2; k = INNER+R/2
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = f'{sx}{sy}'
            br('side_'+q, sx*OUTER, sy*f, (0, sy), (-sx, 0)); br('inner_'+q, sx*INNER, sy*f, (0, sy), (-sx, 0))
            br('cross_'+q, sx*g, sy*INNER, (sx, 0), (0, -sy))
            br('stubout_'+q, sx*f, sy*INNER, (sx, 0), (0, -sy)); br('stubin_'+q, sx*k, sy*INNER, (-sx, 0), (0, -sy))
    # arrows
    nx = preset(); ny = rot(nx, 90)        # top slots take what you step on, so they get the stronger nut
    bolt = button(BOLT_L)
    for a, n in ((0, 'up'), (90, 'left'), (180, 'down'), (270, 'right')):
        add(f'panel_{n}', rot(panel(), a), 'panel', 'panel')
        strip = box(-136, 136, OUTER-R/2, OUTER+R/2, R, Z_PANEL)
        for x in (-BOLT_X, BOLT_X): strip = strip.cut(cyl(x, OUTER, R, Z_PANEL, 11))
        add(f'strip_{n}', rot(strip, a), 'rubber', 'pad')
        for i, x in enumerate((-BOLT_X, BOLT_X)):
            add(f'nut_panel_{n}{i}', rot(nx.translate((x, OUTER, R)), a), 'steel', 'hardware')
            add(f'washer_{n}{i}', rot(ring(x, OUTER, R, R+WASHER_T, WASHER_D, 5.3), a), 'sleeve', 'hardware')
            add(f'sleeve_{n}{i}', rot(ring(x, OUTER, R+WASHER_T, Z_HEAD, SLEEVE_D, 5.3), a), 'sleeve', 'hardware')
            add(f'sponge_{n}{i}', rot(ring(x, OUTER, Z_HEAD-SPONGE_GAP, Z_HEAD, SPONGE_D, 8.05), a), 'rubber', 'hardware')
            add(f'bolt_{n}{i}', rot(bolt.translate((x, OUTER, Z_HEAD)), a), 'steel', 'hardware')
        for i, x in enumerate((-FOAM_X[1], FOAM_X[1], -FOAM_X[0], FOAM_X[0])):
            add(f'foam_{n}{i}', rot(box(x-8.5, x+8.5, 143, 165, R, Z_PANEL), a), 'foam', 'pad')
        add(f'block_{n}', rot(sensor_block(), a), 'print', 'sensor')
        yb = INNER+R/2+.2+BLOCK/2
        add(f'fsr_{n}', rot(box(-21.8, 21.8, yb-21.8, yb+21.8, Z_BLOCK, Z_BLOCK+FSR_T).union(box(-3.8, 3.8, yb+21.8-83.1, yb-21, Z_BLOCK, Z_BLOCK+FSR_T)), a), 'fsr', 'sensor')
        add(f'nub_{n}', rot(cyl(0, yb, Z_BLOCK+FSR_T, Z_PANEL, 25), a), 'rubber', 'sensor')
        side = tnut().rotate((0, 0, 0), (1, 0, 0), -90)
        for i, x in enumerate((-31, 31)):
            add(f'nut_block_{n}{i}', rot(side.translate((x, INNER+R/2, R/2)), a), 'steel', 'hardware')
            add(f'bolt_block_{n}{i}', rot(button(10, False).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, INNER+R/2+6.2, R/2)), a), 'steel', 'hardware')
    # corners
    for a, n in ((0, 'br'), (90, 'bl'), (180, 'fl'), (270, 'fr')):
        add(f'corner_plate_{n}', rot(corner_plate(), a), 'plate', 'top')
        add(f'corner_spacer_{n}', rot(corner_spacer(n == 'br'), a), 'ply', 'spacer')
        for i, (x, y) in enumerate(CORNER_SCREWS):
            X, Y = [(x, y), (-y, x), (-x, -y), (y, -x)][a//90]
            on_x_rail = abs(abs(Y)-OUTER) < 1e-6
            add(f'nut_corner_{n}{i}', (nx if on_x_rail else ny).translate((X, Y, R)), 'steel', 'hardware')
            add(f'screw_corner_{n}{i}', flat(16).translate((X, Y, Z_CTOP)), 'steel', 'screws')
        sx, sy = {0: (1, 1), 90: (-1, 1), 180: (-1, -1), 270: (1, -1)}[a]
        s = corner_post()
        if sx < 0: s = s.mirror('YZ')
        if sy < 0: s = s.mirror('XZ')
        add(f'post_{n}', s, 'print', 'sensor')
        px = INNER+R/2+.2+34
        n2 = tnut().rotate((0, 0, 0), (1, 0, 0), -90 if sy > 0 else 90); b2 = button(10, False).rotate((0, 0, 0), (1, 0, 0), -90 if sy > 0 else 90)
        add(f'nut_post_{n}', n2.translate((sx*px, sy*(INNER+R/2), R/2)), 'steel', 'hardware')
        add(f'bolt_post_{n}', b2.translate((sx*px, sy*(INNER+R/2+6.2), R/2)), 'steel', 'hardware')
    # centre
    add('centre_plate', centre_plate(), 'plate', 'top'); add('centre_spacer', centre_spacer(), 'ply', 'spacer')
    for i, (x, y) in enumerate(CENTRE_SCREWS):
        add(f'nut_centre{i}', ny.translate((x, y, R)), 'steel', 'hardware'); add(f'screw_centre{i}', flat(16).translate((x, y, Z_CTOP)), 'steel', 'screws')
    # underside
    add('base_sheet', base_sheet(), 'sheet', 'base'); add('rubber_sheet', rubber_sheet(), 'rubber', 'mat')
    under = tnut().rotate((0, 0, 0), (1, 0, 0), 180).rotate((0, 0, 0), (0, 0, 1), 90); ub = button(6, False).rotate((0, 0, 0), (1, 0, 0), 180)
    for i, (x, y) in enumerate(BASE_SCREWS):
        add(f'nut_base{i}', under.translate((x, y, 0)), 'steel', 'hardware'); add(f'screw_base{i}', ub.translate((x, y, -BASE_T)), 'steel', 'basescrews')
    # electronics: half-size breadboard, Teensy 4.0 on header pins, room for jumper wires
    add('centre_support', centre_support(), 'print', 'electronics')
    add('breadboard', box(-41, 41, -27.5, 27.5, 0, 9.5), 'bread', 'electronics')
    add('teensy', box(-17.8, 17.8, -8.9, 8.9, 12.0, 13.6).union(box(12.5, 18.8, -4, 4, 13.6, 16.4)), 'pcb', 'electronics')
    # USB cable: up over the frame corner, down into the back right bay, up again and out to the right
    path = [(39, 0, 15), (62, 28, 11), (92, 90, 17), (118, 118, 23.6), (146, 146, 24.2), (166, 167, 22.5), (184, 184, 13.5), (198, 192.5, 14.5), (212, 195, 22.6), (228, 195, 24), (252, 195, 24)]
    wire = cq.Workplane().spline([cq.Vector(*p) for p in path], tangents=[cq.Vector(1, 0, 0), cq.Vector(1, 0, 0)])
    cable = cq.Workplane('YZ', origin=path[0]).circle(CABLE_D/2).sweep(wire)
    add('usb_cable', cable.union(box(19, 39.5, -5.5, 5.5, 11, PLUG_TOP)), 'cable', 'electronics')
    # handle on the back rail: a placeholder for a bought one, bolts not modelled
    hy = OUTER+R/2
    h = box(-68, -52, hy, hy+32, 3, 17).union(box(52, 68, hy, hy+32, 3, 17)).union(box(-68, 68, hy+20, hy+32, 3, 17)).edges('|Z').edges('>Y').fillet(8)
    add('handle', h, 'handle', 'handle')
    return P
