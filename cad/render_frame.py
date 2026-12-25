"""Two steps. 1) python render_frame.py mesh DIR   2) blender -b -P render_frame.py -- VIEW DIR"""
import sys, os, json, math
KINDS = dict(sleeve=('#D9A93A', .35, .7), handle=('#4A4F57', .7, 0), rail=('#B9BEC4', .35, .9), bracket=('#8E949A', .5, .8), steel=('#5A6068', .35, .9), rubber=('#22252A', .9, 0), foam=('#8FA7B5', .95, 0), panel=('#9CC9E8', .08, 0),
             plate=('#D5D9DD', .28, .9), ply=('#D9B27C', .8, 0), sheet=('#A9AFB6', .4, .8), print=('#E0702F', .7, 0), fsr=('#2F6B4F', .6, 0), bread=('#F2EFE6', .8, 0), pcb=('#1F7A4D', .5, 0), cable=('#22252A', .7, 0))
if 'mesh' in sys.argv[1:2]:
    import cadquery as cq, pad_frame as F
    d = sys.argv[2]; os.makedirs(d, exist_ok=True); P = F.build(); meta = {}
    half = F.box(-60, F.BOLT_X, 100, 300, -20, 60)
    for n, p in P.items():
        cq.exporters.export(p.shape, f'{d}/{n}.stl', tolerance=.05, angularTolerance=.2); meta[n] = [p.kind, p.group, False]
        b = p.shape.val().BoundingBox() if len(p.shape.vals()) == 1 else p.shape.combine().val().BoundingBox()
        if b.xmax > -60 and b.xmin < F.BOLT_X and b.ymax > 100:
            s = p.shape.intersect(half)
            if s.vals() and s.val().Volume() > .01: cq.exporters.export(s, f'{d}/{n}.cut.stl', tolerance=.02, angularTolerance=.1); meta[n][2] = True
    json.dump(meta, open(f'{d}/meta.json', 'w')); print(len(meta), 'meshes'); sys.exit()

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
view, d = sys.argv[sys.argv.index('--')+1:][:2]; d = os.path.abspath(d); meta = json.load(open(f'{d}/meta.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
def material(k):
    h, r, m = KINDS[k]; M = bpy.data.materials.new(k); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(lin(int(h[i:i+2], 16)/255) for i in (1, 3, 5))+(1,); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m*.55
    if k == 'panel' and view != 'section': b.inputs['Alpha'].default_value = .38; M.surface_render_method = 'BLENDED'
    return M
M = {k: material(k) for k in KINDS}
LIFT = dict(mat=-95, base=-60, frame=0, handle=0, electronics=0, hardware=0, sensor=55, pad=55, spacer=110, panel=165, top=165, screws=215, basescrews=-125)
HW = lambda n: 200 if n.startswith(('bolt_', 'sponge_', 'sleeve_', 'washer_')) and 'block' not in n and 'post' not in n else 0
for n, (k, g, c) in meta.items():
    if view == 'section' and not c: continue
    if view == 'inside' and g in ('panel', 'top', 'spacer', 'screws') : continue
    if view == 'inside' and n.startswith(('bolt_up', 'bolt_down', 'bolt_left', 'bolt_right', 'sponge', 'sleeve', 'washer')): continue
    bpy.ops.wm.stl_import(filepath=f'{d}/{n}{".cut" if view == "section" else ""}.stl'); o = bpy.context.selected_objects[0]; o.data.materials.append(M[k])
    if view == 'exploded': o.location.z += HW(n) or LIFT[g]
    bpy.ops.object.shade_auto_smooth(angle=.5)
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 2.6; sun.angle = .3; so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(40), math.radians(-18), math.radians(-30)); S.collection.objects.link(so)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.9, .93, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .85
CAM = dict(hero=((0, 0, 8), 28, 34, 700, 1500, 1050), exploded=((0, 0, 45), 28, 22, 760, 1500, 1350), inside=((0, 0, 0), 20, 58, 640, 1500, 1250), section=((115, 185, 14), 90, 0, 142, 1700, 640))[view]
t, az, el, scale, w, h = CAM; a, e = math.radians(az if view == 'section' else az-90), math.radians(el); v = Vector((math.cos(e)*math.cos(a if view != 'section' else 0), math.cos(e)*math.sin(a if view != 'section' else 0), math.sin(e)))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; c.clip_end = 5000; co = bpy.data.objects.new('c', c); co.location = Vector(t)+v*1500; co.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 48; S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
S.render.filepath = f'{d}/{view}.png'; bpy.ops.render.render(write_still=True)
ANCH = dict(section=dict(bolt=(115, 223.5, 31), sleeve=(115, 219.6, 25), sponge=(115, 217.6, 28.2), panel=(115, 180, 27), strip=(115, 231, 21.2), rail=(115, 231.5, 2.5), nut=(115, 226, 16.7), centre=(115, 130, 30.5), spacer=(115, 125, 24.5), base=(115, 190, -.8), mat=(115, 200, -3.2)),
            exploded=dict(screws=(128, -100, 247), top=(-60, -60, 197), panel=(60, -190, 197), spacer=(-100, -60, 135), sensor=(0, -160, 76), frame=(-160, -223, 10), base=(200, -223, -61), mat=(200, -223, -98)))
bpy.context.view_layer.update(); json.dump({k: [w2c(S, co, Vector(p)).x*w, (1-w2c(S, co, Vector(p)).y)*h] for k, p in ANCH.get(view, {}).items()}, open(f'{d}/{view}.json', 'w'))
