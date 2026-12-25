"""Labels the step renders and draws the cut-parts sheet. Usage: guide_pictures.py MESHDIR CUTDIR OUTDIR"""
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont
d, cuts, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
F = lambda s, b=False: ImageFont.truetype('segoeuib.ttf' if b else 'segoeui.ttf', s)
INK, LINE = '#1B1F23', '#B3261E'
# view: [(text, point it marks in mm with pulled-back parts moved, label centre as a share of the picture)]; no point = no line
L = {
    '1-middle': [('Inner rail, 425 mm (2)', (-198, 30, 20), (.13, .28)), ('Cross rail, 231 mm (2)', (20, 128, 20), (.60, .10)), ('Bracket, 4 per inner rail', (180, -128, 10), (.50, .93)), ('Slide-in nut in the top slot,\n2 per inner rail', (198, 100, 20), (.88, .16))],
    '2-sides': [('Side rail, 425 mm (2)', (-308.5, 60, 20), (.13, .20)), ('Short rail, 75 mm (4)', (190, -128, 20), (.52, .93)), ('Bracket, 2 per side rail', (290, -128, 10), (.88, .90)), ('Slide-in nuts in the top slot,\n4 per side rail', (308.5, 165, 20), (.86, .13))],
    '3-ends': [('Back rail, 467 mm', (60, 298, 20), (.72, .08)), ('Front rail, 467 mm', (-60, -298, 20), (.17, .93)), ('Bracket, 4 per end rail', (128, 278, 10), (.89, .30))],
    'bracket': [('Short leg: slide into the slot,\nthen tighten this screw', (125.5, 215.5, 10), (.80, .17)), ('Long leg: goes into the\nnext rail', (120.5, 197, 10), (.24, .84)), ('Its screw is reached from\nthe side, once joined', (120.3, 206.5, 10), (.17, .47)), ('Next rail', (126.5, 160, 20), (.80, .84))],
    '4-base': [('The frame, upside down', (60, -233, 4), (.16, .07)), ('T-nuts: drop them into\nthe slots first (18)', (223.5, 180, -39), (.88, .10)), ('Base sheet', (-150, -200, -71.6), (.12, .60)), ('M5 x 6 button head (18)', (100, -223.5, -109), (.80, .93))],
    '5-prints': [('Sensor block (4)', (0, -165, 21), (.42, .95)), ('Corner post', (-150, -150, 20), (.10, .80)), ('Corner post', (150, 150, 20), (.90, .16)), ('Mirrored post', (150, -150, 20), (.86, .93)), ('Mirrored post', (-150, 150, 20), (.12, .13)), ('M5 x 10 and T-nut (12)', (-160.5, 31, 10), (.09, .46)), ('6 slide-in nuts in\neach end rail', (115, 223.5, 20), (.68, .06))],
    '6-soft': [('Rubber strip (4)', (-20, 223.5, 47), (.40, .05)), ('Foam pad (16)', (154, 127, 47), (.90, .22)), ('Sensor, tail to the middle', (-20, -170, 62), (.38, .95)), ('Dot of electrical tape\non the sensor (4)', (160, 0, 78), (.90, .84))],
    '7-electronics': [('Breadboard with the Teensy,\nUSB socket to the right', (-35, 0, 10), (.13, .90)), ('Centre support', (-30, 42, 20), (.15, .12)), ('USB cable out of the\nback right corner', (240, 195, 24), (.90, .52)), ('Cable tie on the cable here,\nso a tug stops at the corner', (184, 184, 14), (.72, .06))],
    '8-spacers': [('Centre spacer', (-60, 40, 74), (.12, .10)), ('Window for the\nUSB plug', (31, 0, 74), (.90, .60)), ('Corner spacer (3)', (-190, -190, 74), (.12, .92)), ('Corner spacer with the USB\nchannel: back right only', (205, 175, 74), (.86, .08)), ('Sensor wires go through\nthese four slots', (0, -128, 65), (.52, .94))],
    '9-plates': [('Centre plate', (-60, 60, 72), (.16, .10)), ('Corner plate (4)', (190, -190, 72), (.86, .93)), ('M5 x 16 countersunk (16)', (223.5, 165, 108), (.86, .08))],
    '10-arrows': [('Arrow panel (4)', (-50, 190, 82), (.20, .08)), ('M5 x 14 flanged bolt (8)', (115, 223.5, 128), (.72, .05)), ('Bolts at the outer edge,\nsensor at the inner edge', (-115, -223.5, 32), (.13, .93))],
    'stack': [('M5 x 14 flanged bolt', (115, 223.5, 137), (.86, .10)), ('Sponge ring', (115, 218, 116.5), (.88, .22)), ('Arrow panel, wide side of\nthe hole up', (115, 180, 87), (.14, .10)), ('Sleeve, 8 mm long', (115, 223.5, 65), (.88, .50)), ('Washer', (115, 223.5, 48.5), (.88, .62)), ('Rubber strip: the washer\nsits in its hole', (115, 214, 36), (.16, .86)), ('Slide-in nut', (115, 223.5, 16), (.88, .88))],
    '11-finish': [('Handle: any that bolts on', (0, 300, 14), (.84, .08)), ('Rubber sheet: the screw heads\ndrop into its holes', (60, -225, -62), (.20, .92))],
}
FRONT = ('5-prints', '6-soft', '7-electronics', '8-spacers', '9-plates', '10-arrows')
def paper(v):
    im = Image.open(f'{d}/{v}.png').convert('RGBA'); W = Image.new('RGB', im.size, 'white'); W.paste(im, (0, 0), im); return W
def save(im, n): im.quantize(160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f'{out}/{n}.png', optimize=True)
def tag(dr, c, text, f, line, size):
    box = lambda c: (lambda b: (b[0]-12, b[1]-7, b[2]+12, b[3]+9))(dr.multiline_textbbox(c, text, font=f, anchor='mm', align='center', spacing=2))
    b = box(c); c = tuple(c[i]+max(0, 8-b[i])-max(0, b[i+2]+8-size[i]) for i in (0, 1)); b = box(c)      # keep it on the picture
    if line:
        e = (min(max(line[0], b[0]), b[2]), min(max(line[1], b[1]), b[3])); dr.line([line, e], fill=LINE, width=3); dr.ellipse([line[0]-6, line[1]-6, line[0]+6, line[1]+6], fill=LINE)
    dr.rounded_rectangle(b, 8, fill='white', outline=LINE if line else None, width=2); dr.multiline_text(c, text, font=f, fill=INK, anchor='mm', align='center', spacing=2); return b
for v, labels in L.items():
    im = paper(v); dr = ImageDraw.Draw(im); J = json.load(open(f'{d}/{v}.json'))
    pt = lambda p: tuple(J['o'][i]+p[0]*J['x'][i]+p[1]*J['y'][i]+p[2]*J['z'][i] for i in (0, 1))
    boxes = []
    for text, p, (x, y) in labels:
        q = pt(p); assert 0 < q[0] < im.width and 0 < q[1] < im.height, (v, text, q)
        b = tag(dr, (x*im.width, y*im.height), text, F(28), q, im.size)
        assert not any(b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3] for o in boxes), (v, text, 'labels overlap'); boxes.append(b)
    if v in FRONT: q = pt((-20, -268, 0)); dr.text(q, 'FRONT', font=F(26, True), fill='#6B747D', anchor='mm')
    save(im, v)
# where every part comes from
im = paper('sources'); W = Image.new('RGB', (im.width, im.height+285), 'white'); W.paste(im, (0, -40)); dr = ImageDraw.Draw(W)
K = [('#3B82D0', 'Send out: sheet metal', '6 aluminium parts'), ('#C98B3C', 'Send out: plywood', '5 parts, same shop'), ('#58B7C9', 'Send out: plastics shop', '4 arrow panels'), ('#E8590C', 'Send out: 3D printing', '9 parts'),
     ('#8D959E', 'Buy cut to length', '12 rails'), ('#3A4048', 'Buy', 'screws, nuts, brackets'), ('#2F9E44', 'Buy, then wire yourself', 'electronics'), ('#5B4B8A', 'Cut yourself', 'rubber and foam')]
for i, (h, a, b) in enumerate(K):
    x, y = 40+(i % 4)*365, im.height+10+(i//4)*125; dr.rounded_rectangle([x, y, x+42, y+42], 8, fill=h); dr.text((x+56, y-6), a, font=F(26, True), fill=INK); dr.text((x+56, y+30), b, font=F(24), fill=INK)
save(W, 'sources')
# cut parts to scale, read from the DXF files themselves
import ezdxf
from ezdxf import path, bbox
NAMES = [('base_sheet', 'Base sheet', '1.6 mm aluminium'), ('centre_plate', 'Centre plate', '3.2 mm aluminium'), ('centre_spacer', 'Centre spacer', '9 mm plywood'), ('arrow_panel', 'Arrow panel', '9 mm polycarbonate'),
         ('corner_plate', 'Corner plate', '3.2 mm aluminium'), ('corner_spacer_x3', 'Corner spacer', '9 mm plywood'), ('corner_spacer_usb', 'Corner spacer, USB', '9 mm plywood')]
FILL = {'a': '#CFE0F5', 'p': '#CFEBF0', 'w': '#F0DDC0'}; im = Image.new('RGB', (1500, 780), 'white'); dr = ImageDraw.Draw(im); s = .92
SPOT = [(30, 30), (520, 30), (830, 30), (1140, 30), (520, 500), (830, 500), (1140, 500)]
for (key, name, mat), (X, Y) in zip(NAMES, SPOT):
    f, = glob.glob(f'{cuts}/{key}*.dxf'); n = int(os.path.basename(f).split('_x')[1].split('_')[0]); m = ezdxf.readfile(f).modelspace(); e = bbox.extents(m, fast=False)
    P = lambda v: (X+(v.x-e.extmin.x)*s, Y+(e.extmax.y-v.y)*s); col = FILL['a' if 'alum' in mat else 'w' if 'ply' in mat else 'p']
    rings = [[P(v) for v in path.make_path(q).flattening(.05)] for q in m.query('CIRCLE')]; outline = [q for q in m if q.dxftype() != 'CIRCLE']
    segs = [[P(v) for v in path.make_path(q).flattening(.05)] for q in outline]; ring = segs.pop(0); loops = [ring]
    while segs:
        if abs(ring[0][0]-ring[-1][0])+abs(ring[0][1]-ring[-1][1]) < .01: ring = segs.pop(0); loops.append(ring); continue      # closed: the next piece starts a window
        k = min(range(len(segs)), key=lambda i: min(abs(segs[i][t][0]-ring[-1][0])+abs(segs[i][t][1]-ring[-1][1]) for t in (0, -1))); g = segs.pop(k)
        if abs(g[0][0]-ring[-1][0])+abs(g[0][1]-ring[-1][1]) > abs(g[-1][0]-ring[-1][0])+abs(g[-1][1]-ring[-1][1]): g.reverse()
        ring += g[1:]
    assert abs(ring[0][0]-ring[-1][0])+abs(ring[0][1]-ring[-1][1]) < .01, (key, 'outline is open')
    loops.sort(key=lambda r: min(x for x, _ in r)); dr.polygon(loops[0], fill=col, outline=INK, width=2)
    for r in loops[1:]: dr.polygon(r, fill='white', outline=INK, width=2)
    for r in sorted(rings, key=lambda r: -(max(x for x, _ in r)-min(x for x, _ in r))): dr.polygon(r, fill='white', outline=INK, width=2)
    y = Y+e.size.y*s+10; dr.text((X, y), f'{name} ({n})', font=F(27, True), fill=INK); dr.text((X, y+34), f'{e.size.x:g} x {e.size.y:g} mm', font=F(24), fill=INK); dr.text((X, y+64), mat, font=F(24), fill=INK)
save(im, 'cut-parts')
# wiring: one row per arrow
RED, BLK, SIG = '#C92A2A', '#22252A', '#B98900'; s = []; x33, xg = 70, 655
T = lambda x, y, t, a='start', z=15, c=INK, w=400: s.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}" fill="{c}" font-weight="{w}">{t}</text>')
W = lambda p, c: s.append(f'<polyline points="{" ".join(f"{a},{b}" for a, b in p)}" fill="none" stroke="{c}" stroke-width="3.2"/>')
s.append('<rect x="330" y="20" width="215" height="92" rx="8" fill="#2C8A57"/>'); T(437, 50, 'Teensy 4.0', 'middle', 19, '#fff', 700); T(345, 98, '3.3V', c='#fff', w=700); T(530, 98, 'GND', 'end', c='#fff', w=700)
W([(330, 92), (x33, 92), (x33, 505)], RED); W([(545, 92), (xg, 92), (xg, 505)], BLK); T(x33+8, 82, '3.3 V rail', c=RED, w=700); T(xg-8, 82, 'GND rail', 'end', w=700)
for i, (n, p) in enumerate((('Left', '14 (A0)'), ('Down', '15 (A1)'), ('Up', '16 (A2)'), ('Right', '17 (A3)'))):
    y = 165+i*98; W([(x33, y), (140, y)], RED); s.append(f'<circle cx="{x33}" cy="{y}" r="5" fill="{RED}"/><rect x="140" y="{y-27}" width="54" height="54" fill="#A9A48F" stroke="#1F2326" stroke-width="4"/>'); T(167, y+48, 'Sensor '+n, 'middle', w=700)
    W([(194, y), (480, y)], SIG); W([(345, y), (345, y-32)], SIG); s.append(f'<circle cx="345" cy="{y}" r="5.5" fill="{SIG}"/><rect x="283" y="{y-57}" width="124" height="26" rx="5" fill="#fff" stroke="{SIG}" stroke-width="2"/>'); T(345, y-39, f'pin {p}', 'middle', c=SIG, w=700)
    W([(554, y), (xg, y)], BLK); s.append(f'<rect x="480" y="{y-11}" width="74" height="22" rx="4" fill="#fff" stroke="{INK}" stroke-width="2.5"/><circle cx="{xg}" cy="{y}" r="5" fill="{BLK}"/>'); T(517, y+5, '330 \u03a9', 'middle', 14, w=700)
open(f'{out}/wiring.svg', 'w', encoding='utf8', newline='\n').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 5 650 520" width="650" height="520" font-family="Segoe UI, Arial, sans-serif"><rect x="40" y="5" width="650" height="520" fill="#fff"/>{"".join(s)}</svg>\n')
print('pictures', len(L)+3)
