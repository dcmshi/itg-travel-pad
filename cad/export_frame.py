"""Writes DXF cut files (mm), STL print files and a STEP of the whole pad into the folder given."""
import sys, os
import cadquery as cq, ezdxf
import pad_frame as F
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def dxf(name, solid, z, size, holes, extra=()):
    """Outline and through holes at height z; 'extra' circles (counterbores) go on their own layer."""
    wp = cq.Workplane('XY').add(solid.val()).section(z)
    p = os.path.join(out, name+'.dxf'); cq.exporters.export(wp, p)
    d = ezdxf.readfile(p); d.header['$INSUNITS'] = 4; m = d.modelspace()
    if extra:
        d.layers.add('COUNTERBORE_4.4mm_DEEP', color=1)
        for x, y, r in extra: m.add_circle((x, y), r, dxfattribs={'layer': 'COUNTERBORE_4.4mm_DEEP'})
    d.saveas(p)
    d = ezdxf.readfile(p); m = d.modelspace(); from ezdxf import bbox
    e = bbox.extents([x for x in m if x.dxf.layer != 'COUNTERBORE_4.4mm_DEEP'], fast=False); n = len([c for c in m.query('CIRCLE') if c.dxf.layer != 'COUNTERBORE_4.4mm_DEEP'])
    good = abs(e.size.x-size[0]) < .05 and abs(e.size.y-size[1]) < .05 and n == holes
    print('PASS' if good else 'FAIL', name, f'{e.size.x:.2f} x {e.size.y:.2f} mm, {n} holes', f'+ {len(extra)} counterbores' if extra else ''); return good
c = F.EDGE-F.CORNER_IN; h = 2*F.INNER+F.R-1; b = 2*F.OUTER+F.R
r = [dxf('centre_plate_x1_aluminium_0.125in', F.centre_plate(), F.Z_PLATE+.05, (F.CENTRE,)*2, 4),
     dxf('corner_plate_x4_aluminium_0.125in', F.corner_plate(), F.Z_PLATE+.05, (c, c), 3),
     dxf('centre_spacer_x1_plywood_0.354in', F.centre_spacer(), F.R+1, (h, h), 4),
     dxf('corner_spacer_x3_plywood_0.354in', F.corner_spacer(), F.R+1, (c-1.4,)*2, 3),
     dxf('corner_spacer_usb_x1_plywood_0.354in', F.corner_spacer(True), F.R+1, (c-1.4,)*2, 3),
     dxf('base_sheet_x1_aluminium_0.063in', F.base_sheet(), -.8, (b, b), len(F.BASE_SCREWS)),
     dxf('arrow_panel_x4_polycarbonate_0.375in', F.panel(False), F.Z_PANEL+1, (F.PANEL_L, F.PANEL_W), 2, [(x, F.OUTER, F.CBORE_D/2) for x in (-F.BOLT_X, F.BOLT_X)])]
for n, s in (('sensor_block_x4', F.sensor_block()), ('corner_post_x2', F.corner_post()), ('corner_post_mirrored_x2', F.corner_post().mirror('YZ'))):
    p = os.path.join(out, n+'.stl'); cq.exporters.export(s, p, tolerance=.02, angularTolerance=.1); bb = s.val().BoundingBox(); print('PASS', n, f'{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm')
A = cq.Assembly(name='travel_pad')
for n, p in F.build().items(): A.add(p.shape, name=n)
A.export(os.path.join(out, 'travel_pad_frame.step')); print('STEP', round(os.path.getsize(os.path.join(out, 'travel_pad_frame.step'))/1e6, 1), 'MB')
sys.exit(not all(r))
