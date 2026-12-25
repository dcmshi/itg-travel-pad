"""Tests what the other checks don't: the files you send out and the numbers in BUILD.md and README.md against the model,
plus screws, nuts, load path, free play, notches and bracket sides. Sizes come from pad_frame.py. Limits are justified beside each.
Run: uv run --no-project --python 3.12 --with cadquery --with ezdxf python test_hardware.py [REPO]   (or pytest, with PAD_REPO set if this file isn't in cad/)"""
import glob, math, os, pathlib, re, sys, time
from collections import Counter
ROOT = pathlib.Path(sys.argv[1] if __name__ == '__main__' and len(sys.argv) > 1 else os.environ.get('PAD_REPO', pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(ROOT/'cad'))
import cadquery as cq, ezdxf, numpy as np
from ezdxf import path as dpath
import pad_frame as F, build_steps as BS
P = F.build(); S = {n: p.shape.val() if len(p.shape.vals()) == 1 else p.shape.combine().val() for n, p in P.items()}
B = {n: s.BoundingBox() for n, s in S.items()}; GUIDE, README = ((ROOT/f).read_text('utf8') for f in ('BUILD.md', 'README.md'))
named = lambda rx: [n for n in P if re.fullmatch(rx, n)]
same = lambda n, w: abs(S[n].Volume()-w.val().Volume()) < .01                     # same screw or nut, wherever it sits
PRESET = [n for n in named('nut_.*') if same(n, F.preset())]; TNUT = [n for n in named('nut_.*') if same(n, F.tnut())]
SCREWS = named('(bolt|screw)_.*'); RAILS = named('rail_.*'); long = lambda n: max(B[n].xlen, B[n].ylen)
# file: (solid it must match, height of the through cut, parts of it in the model)
CUT = {'base_sheet': (F.base_sheet, -.8, 'base_sheet'), 'centre_plate': (F.centre_plate, F.Z_PLATE+.05, 'centre_plate'), 'corner_plate': (F.corner_plate, F.Z_PLATE+.05, 'corner_plate_.*'),
       'centre_spacer': (F.centre_spacer, F.R+1, 'centre_spacer'), 'corner_spacer': (F.corner_spacer, F.R+1, 'corner_spacer_(bl|fl|fr)'), 'corner_spacer_usb': (lambda: F.corner_spacer(True), F.R+1, 'corner_spacer_br'),
       'arrow_panel': (F.panel, F.Z_PANEL+1, 'panel_.*')}
PRINT = {'sensor_block': (F.sensor_block, 'block_.*'), 'corner_post': (F.corner_post, 'post_(br|fl)'), 'corner_post_mirrored': (lambda: F.corner_post().mirror('YZ'), 'post_(bl|fr)'), 'centre_support': (F.centre_support, 'centre_support')}

def one(folder, key, ext):
    f = glob.glob(str(ROOT/folder/f'{key}_x[0-9]*.{ext}')); assert len(f) == 1, f'{key}: {len(f)} files'; return f[0]

def test_cut_files_match_the_model():
    """Same outline and holes as the model, in mm, closed, no doubled lines. Name says the right count and thickness."""
    assert len(glob.glob(str(ROOT/'cut-files/*'))) == len(CUT), 'extra or missing files in cut-files'
    for key, (make, z, parts) in CUT.items():
        f = one('cut-files', key, 'dxf'); d = ezdxf.readfile(f); m = d.modelspace(); assert d.header.get('$INSUNITS') == 4, f'{key}: units are not mm'
        n, t = re.search(r'_x(\d+)_[a-z]+_([\d.]+)(?=in|mm)', f).groups(); t = float(t)*(25.4 if 'in.dxf' in f else 1); solid = make()
        assert int(n) == len(named(parts)), f'{key}: file says {n}, model has {len(named(parts))}'; assert abs(t-solid.val().BoundingBox().zlen) < .02, f'{key}: thickness {t:.2f}'
        want = cq.Workplane('XY').add(solid.val()).section(z)
        cut = list(m); ends = Counter()
        for x in cut:
            p = dpath.make_path(x)
            if not p.is_closed: ends.update((round(v.x, 2), round(v.y, 2)) for v in (p.start, p.end))
        assert set(ends.values()) <= {2}, f'{key}: open or doubled outline'
        length = sum(sum(a.distance(b) for a, b in zip(q, q[1:])) for q in (list(dpath.make_path(x).flattening(.001)) for x in cut))
        edges = sum(e.Length() for e in want.edges().vals()); assert abs(length-edges) < .2, f'{key}: {length:.1f} mm of lines, model {edges:.1f}'
        slab = lambda w: (lambda f: cq.Solid.extrudeLinear(f.translate(cq.Vector(0, 0, -f.Center().z)), cq.Vector(0, 0, 1)))(w.faces().val()); got = slab(cq.importers.importDXF(f)); ref = slab(want)
        off = got.cut(ref).Volume()+ref.cut(got).Volume(); assert off < .5, f'{key}: differs from the model by {off:.1f} mm2'

def test_cut_files_are_flat():
    """A cutting file is 2D: everything at z = 0, so a shop's CAM sees one drawing and not lines at several heights."""
    z = {key: sorted({round(v.z, 2) for x in ezdxf.readfile(one('cut-files', key, 'dxf')).modelspace() for v in dpath.make_path(x).control_vertices()}) for key in CUT}
    assert all(v == [0] for v in z.values()), f'heights in the files: {z}'

def test_print_files_match_the_model():
    """Every mesh corner lies on the model's surface and the volume agrees, so a moved hole or a mirrored part shows up."""
    for key, (make, parts) in PRINT.items():
        f = one('print-files', key, 'stl'); a = np.frombuffer(open(f, 'rb').read()[84:], np.dtype([('v', '<f4', (4, 3)), ('c', '<u2')]))['v'][:, 1:].astype(float); s = make().val(); shell = s.Shells()[0]
        assert int(re.search(r'_x(\d+)\.', f)[1]) == len(named(parts)), f'{key}: count'
        vol = np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum()/6; assert abs(vol/s.Volume()-1) < .002, f'{key}: volume {vol:.0f}, model {s.Volume():.0f}'
        far = max(shell.distance(cq.Vertex.makeVertex(*p)) for p in np.unique(a.reshape(-1, 3).round(3), axis=0)); assert far < .03, f'{key}: {far:.2f} mm off the model'

def test_guide_numbers():
    """Counts, lengths and sizes in BUILD.md. Each pattern must be found; each number must round from the model's value."""
    bad = ['unfinished text: '+t for t in re.findall(r'@@\w*|TODO|TBD', GUIDE)]
    def says(rx, *want):
        hits = re.findall(rx, GUIDE, re.S); hits = [h if isinstance(h, tuple) else (h,) for h in hits]
        if not hits: bad.append(f'not found: {rx}')
        for h in hits:
            if not all(t[:1].isdigit() and abs(float(t)-w) <= .5*10**-len(t.partition('.')[2])+1e-6 for t, w in zip(h, want)): bad.append(f'{rx}: says {h}, model {tuple(round(w, 2) for w in want)}')
    count = lambda kind: len([1 for p in P.values() if p.kind == kind]); per = lambda rx, ns: len(named(rx))/ns
    for key, (_, _, parts) in CUT.items():
        if key != 'arrow_panel': says(rf'`{key}(?:_x3)?` \|[^|]*\| (\d+) \|', len(named(parts)))
    says(r'(\d+) aluminium and (\d+) plywood parts', count('plate')+count('sheet'), count('ply')); says(r'\| (\d+) polycarbonate panels', count('panel')); says(r'\| (\d+) parts \|', count('print')); says(r'\| (\d+) pieces, cut', len(RAILS))
    for key, (make, parts) in PRINT.items():
        b = make().val().BoundingBox(); says(rf'`{key}_x\d` \| (\d+) \| ([\d.]+) x ([\d.]+) x ([\d.]+) mm \| (\S+) g', len(named(parts)), b.xlen, b.ylen, b.zlen, make().val().Volume()*1.25e-3)
    for row, rx, gap in (('End rails[^|]*', 'rail_(front|back)', None), ('Side and inner rails', 'rail_(side|inner)_.*', 2*F.OUTER-F.R), ('Cross rails', 'rail_cross_.*', 2*F.INNER-F.R), ('Short rails', 'rail_stub_.*', F.OUTER-F.INNER-F.R)):
        assert len({round(long(n), 2) for n in named(rx)}) == 1; says(rf'\| {row} \| (\d+) mm \| '+(r'(\d+) mm' if gap else '')+r'\s*\| (\d+) \|', *([long(named(rx)[0])]+([gap] if gap else [])+[len(named(rx))]))
    says(r'TSL4110 \(pack of 8\) \| (\d+), so (\d+) packs', count('bracket'), math.ceil(count('bracket')/8)); says(r'TSL4201 \| (\d+)', len(PRESET)); says(r'TSL4208 \| (\d+)', len(TNUT))
    for row, make in (('flanged button head', lambda n: F.button(n)), ('countersunk', F.flat), ('button head', lambda n: F.button(n, False))):
        rows = re.findall(rf'\| M5 x (\d+) {row}[^|]*\| (\d+) \|', GUIDE); bad.extend([] if rows else [f'no row for {row}'])
        for n, c in rows:
            k = len([1 for s in SCREWS if same(s, make(float(n)))]);
            if k != int(c): bad.append(f'M5 x {n} {row}: guide {c}, model {k}')
    says(r'Sleeve [^|]*?(\d+) mm outside, (\d+) mm long \| (\d+)', F.SLEEVE_D, F.SLEEVE_L, len(named('sleeve_.*'))); says(r'flat washer,[^|]*?(\d+) mm outside, (\d+) mm thick \| (\d+)', F.WASHER_D, F.WASHER_T, len(named('washer_.*'))); says(r'Punch (\d+) sponge rings, ([\d.]+) mm', len(named('sponge_.*')), F.SPONGE_D)
    left = F.PANEL_T-F.CBORE_DEPTH; says(r'polycarbonate \(not acrylic\), (\d+) mm nominal, (\d+) x (\d+) mm', F.PANEL_T, F.PANEL_L, F.PANEL_W)
    says(r'two (\d+) mm through holes, (\d+) mm apart, centred ([\d.]+) mm', F.HOLE_D, 2*F.BOLT_X, F.EDGE-F.OUTER); says(r'flat-bottomed (?:pocket, )?(\d+) mm (?:counterbore|wide)', F.CBORE_D); says(r'leav(?:e|ing)[\s>]+([\d.]+) mm \(±', left)
    s = B['strip_up']; says(r'Cut (\d+) rubber strips, (\d+) x (\d+) mm, each with two (\d+) mm holes (\d+) mm', len(named('strip_.*')), s.xlen, s.ylen, 11, 2*F.BOLT_X); q = B['foam_up0']; says(r'Cut (\d+) foam pads, (\d+) x (\d+)', len(named('foam_.*')), q.xlen, q.ylen); says(r'Their centre lines are (\d+) mm', F.OUTER-F.INNER)
    # nuts along each rail, and how many go on in each step
    for row, rail in (('Inner rail', 'rail_inner_right'), ('Side rail', 'rail_side_right'), ('End rail', 'rail_back')):
        b = B[rail]; k = 'x' if b.xlen > b.ylen else 'y'; on = [B[n].center for n in PRESET if b.xmin < B[n].center.x < b.xmax and b.ymin < B[n].center.y < b.ymax]
        says(rf'\| {row} \| (\d) \| '+'[^|]*?'.join([r'([\d.]+)']*len({round(abs(getattr(c, k)), 1) for c in on}))+' mm', len(on), *sorted({round(long(rail)/2-abs(getattr(c, k)), 2) for c in on}))
    A = BS.assign(P); at = lambda i, ns: len([n for n in ns if A.get(n, (99,))[0] == i-1])
    says(r'Slide (\d) nuts into the top slot of each inner rail', at(1, PRESET)/2); says(r'Slide (\d) nuts into the top slot of each side rail', at(2, PRESET)/2); says(r'Slide (\d) nuts into each end rail', at(5, PRESET)/2)
    says(r'Fit (\d) brackets to each inner rail', at(1, named('bracket.*'))/2); says(r'Fit (\d) brackets to each side rail', at(2, named('bracket.*'))/2); says(r'Fit (\d) brackets to each end rail', at(3, named('bracket.*'))/2)
    says(r'Drop the (\d+) T-nuts', at(4, TNUT)); says(r'Start all (\d+) screws\. Centre', at(4, SCREWS)); says(r'Start all (\d+) screws, then', at(9, SCREWS)); says(r'(?:the|all) (\d+) (?:bracket|long-leg) screws', count('bracket')); says(r'Stick (?:on )?the (\d+) foam', at(6, named('foam.*')))
    says(r'(\d) slide-in nuts, (\d) T-nuts, (\d) of the M5 x 14 bolts, (\d) M5 x 10 bolts', 2, len(named('nut_block_up.'))+4, len(named('bolt_up.'))+4, len(named('bolt_block_up.')))     # one-arrow test: 4 more hold the board
    body = [x for n, x in B.items() if P[n].kind not in ('cable', 'handle')]; b = min(x.xmin for x in body), max(x.xmax for x in body), min(x.zmin for x in body), max(x.zmax for x in body)     # README leaves cable and handle out
    readme = re.search(r'(\d+) mm \([\d.]+ in\) square, (\d+) mm high', README); want = f'{b[1]-b[0]:.0f}', f'{b[3]-b[2]:.0f}'
    if not readme or readme.groups() != want: bad.append(f'README size: {readme and readme.groups()}, model {want}')
    steps = re.findall(r'### Step (\d+): [^\n]*\n\n!\[[^\]]*\]\(images/steps/([\w-]+)\.png', GUIDE); want = [(n.split('-')[0], n) for n, _ in BS.STEPS]
    if steps != want: bad.append(f'steps {steps} are not in the tested order')
    assert not bad, '\n   '.join(bad)

def test_every_screw_has_its_nut():
    """Measured on the parts, not on typed lengths: 4 threads (3.2 mm) in the nut, tip 0.5 mm clear of the slot floor (nut face is 0.5 mm down)."""
    inside = lambda c, b: all(getattr(b, k+'min')-.01 <= getattr(c, k) <= getattr(b, k+'max')+.01 for k in 'xyz'); used = Counter()
    for s in SCREWS:
        b = B[s]; dims = {k: getattr(b, k+'len') for k in 'xyz'}; k = max(dims, key=lambda k: min(abs(dims[k]-dims[o]) for o in 'xyz' if o != k)); mid = {n: B[n].center for n in PRESET+TNUT}
        nuts = [n for n in mid if all(abs(getattr(mid[n], o)-getattr(b.center, o)) < .3 for o in 'xyz' if o != k) and getattr(b, k+'min') < getattr(B[n], k+'max') and getattr(B[n], k+'min') < getattr(b, k+'max')]
        assert len(nuts) == 1, f'{s} meets {len(nuts)} nuts'; n = B[nuts[0]]; used[nuts[0]] += 1; lo, hi = (max(getattr(b, k+'min'), getattr(n, k+'min')), min(getattr(b, k+'max'), getattr(n, k+'max')))
        up = getattr(b.center, k) > getattr(n.center, k); past = getattr(n, k+'max')-getattr(b, k+'min') if up else getattr(b, k+'max')-getattr(n, k+'min')
        mids = {o: getattr(b.center, o) for o in 'xyz'}; mids[k] = getattr(b, k+'min'); tube = cq.Workplane(cq.Plane(tuple(mids.values()), xDir=(0, 1, 0) if k == 'x' else (1, 0, 0), normal=tuple(float(o == k) for o in 'xyz'))).circle(4.5).circle(3).extrude(dims[k]).val(); t = tube.BoundingBox()
        held = [p for p in P if P[p].kind not in ('rail', 'steel', 'rubber') and all(getattr(t, o+'min') < getattr(B[p], o+'max') and getattr(B[p], o+'min') < getattr(t, o+'max') for o in 'xyz') and tube.intersect(S[p]).Volume() > 5]
        assert held, f'{s} holds nothing'
        assert hi-lo >= 3.2, f'{s}: only {hi-lo:.1f} mm in the nut'; assert past <= F.DEPTH-1.0+.01, f'{s}: {F.DEPTH-.5-past:.2f} mm from the slot floor'
    idle = set(PRESET+TNUT)-set(used); assert not idle and len(PRESET+TNUT) == len(named('nut_.*')), f'nuts without a screw: {idle}'

def test_load_path_has_no_gaps():
    for a in ('up', 'left', 'down', 'right'):
        for chain in (('base_sheet', f'block_{a}', f'fsr_{a}', f'nub_{a}', f'panel_{a}'), (f'strip_{a}', f'panel_{a}'), (f'washer_{a}0', f'sleeve_{a}0'), (f'washer_{a}1', f'sleeve_{a}1')):
            for lo, hi in zip(chain, chain[1:]): assert abs(B[lo].zmax-B[hi].zmin) < .01, f'{hi} is {B[hi].zmin-B[lo].zmax:+.2f} mm from {lo}'
        for i in '01': assert abs(B[f'sleeve_{a}{i}'].zmax+F.HEAD_H-B[f'bolt_{a}{i}'].zmax) < .01 and abs(B[f'washer_{a}{i}'].zmin-F.R) < .01, f'bolt {a}{i} does not clamp its sleeve'

def test_free_play():
    """Room for shop error where nothing may touch: 1.5 mm round a panel (saw-cut plastic is about 0.8 mm off), 0.4 mm for a hand-drilled hole round a sleeve, 0.8 mm round a bolt head."""
    for o in ('centre_plate', 'corner_plate_br', 'corner_plate_bl', 'centre_spacer', 'corner_spacer_br'): g = S['panel_up'].distance(S[o]); assert g >= 1.5, f'panel to {o}: {g:.2f} mm'
    assert S['panel_up'].distance(S['sleeve_up0']) >= .4, 'sleeve in the panel hole'; r = (F.CBORE_D-F.HEAD_D)/2; assert r >= .8, f'bolt head in its counterbore: {r:.2f} mm'
    for n in named('screw_base.*'): g = S[n].distance(S['rubber_sheet']); assert g >= 1.5, f'{n} head to the rubber: {g:.2f} mm (hand-punched)'

def test_notches_and_brackets():
    """The notches sit where the inner faces of the joining rails are. The reachable screw of every bracket faces the middle."""
    faces = {round(min(abs(b.xmin), abs(b.xmax)), 2)*(1 if b.center.x > 0 else -1) for b in (B[n] for n in RAILS if B[n].ylen > B[n].xlen)}; h = B['base_sheet'].ymax
    tips = {round(v.X, 2) for v in cq.Workplane(S['base_sheet']).vertices().vals() if abs(v.Y-(h-2)) < .01 and abs(v.X) < h-5}; assert tips == faces, f'notches {sorted(tips)}, rail faces {sorted(faces)}'
    for n in named('bracket_.*'):
        b = B[n]; c = abs(b.center.x if b.xlen < b.ylen else b.center.y); axis = min((F.INNER, F.OUTER), key=lambda a: abs(a-c)); assert c < axis, f'{n} has its screw on the outside'

if __name__ == '__main__':
    t0 = time.time(); bad = 0
    for n, t in list(globals().items()):
        if n.startswith('test_'):
            try: t(); print('PASS', n)
            except Exception as e: bad += 1; print('FAIL', n, '\n  ', str(e)[:1500] if isinstance(e, AssertionError) else repr(e)[:300])
    print(f'{"ALL PASS" if not bad else str(bad)+" FAILED"} in {time.time()-t0:.0f} s'); sys.exit(bool(bad))
