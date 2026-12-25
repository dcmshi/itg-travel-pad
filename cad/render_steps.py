"""Step pictures for BUILD.md, without labels. Blender: blender -b -P render_steps.py -- MESHDIR VIEW [VIEW ...]
MESHDIR comes from "render_frame.py mesh". guide_pictures.py adds the labels."""
import sys, os, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_steps as BS
OLD, NEW, HARD = '#BDC5CD', '#3B82D0', '#E8590C'     # already there, new in this step, new hardware
SOURCE = dict(rail='#8D959E', bracket='#3A4048', steel='#3A4048', sleeve='#3A4048', plate='#3B82D0', sheet='#3B82D0', ply='#C98B3C', panel='#58B7C9', print='#E8590C', rubber='#5B4B8A', foam='#5B4B8A',
              fsr='#2F9E44', bread='#2F9E44', pcb='#2F9E44', cable='#2F9E44', handle='#3A4048')
# step views: camera (target, azimuth, elevation, width in mm, picture size), how far each entry is pulled back, what else to do
V = {
    '1-middle': ((0, 0, 5), 24, 48, 800, (1500, 900), {1: 70, 2: 70}),
    '2-sides': ((0, 0, 5), 24, 48, 960, (1500, 900), {0: 28, 1: 28, 2: 85, 3: 85}),
    '3-ends': ((0, 0, 5), 24, 48, 860, (1500, 1050), {0: 75, 1: 75}),
    '4-base': ((0, 0, -45), 24, -24, 760, (1500, 900), {0: 40, 1: 70, 2: 105}),
    '5-prints': ((0, 0, 10), 24, 55, 800, (1500, 1050), {}),
    '6-soft': ((0, 0, 10), 24, 55, 800, (1500, 1050), {0: 25, 1: 40, 2: 55}),
    '7-electronics': ((0, 0, 5), 24, 60, 780, (1500, 1050), {}),
    '8-spacers': ((0, 0, 25), 24, 55, 800, (1500, 1050), {0: 45}),
    '9-plates': ((0, 0, 40), 24, 48, 800, (1500, 1000), {0: 40, 1: 75}),
    '10-arrows': ((0, 0, 50), 24, 42, 800, (1500, 1000), {0: 14, 1: 26, 2: 50, 3: 78, 4: 95}),
    '11-finish': ((0, 0, -5), 24, 34, 800, (1500, 950), {0: 60, 1: 45}),
}
STACK = dict(rail_back=0, nut_panel_up1=0, strip_up=14, washer_up1=28, sleeve_up1=40, panel_up=62, sponge_up1=88, bolt_up1=106)
args = sys.argv[sys.argv.index('--')+1:]; d = os.path.abspath(args[0]); views = args[1:]

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
meta = json.load(open(f'{d}/meta.json')); A = BS.assign(meta); names = [s[0] for s in BS.STEPS]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
mats = {}
def material(h, alpha=1.0, rough=.55):
    k = (h, alpha)
    if k not in mats:
        M = bpy.data.materials.new(str(k)); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; mats[k] = M
        b.inputs['Base Color'].default_value = tuple(lin(int(h[i:i+2], 16)/255) for i in (1, 3, 5))+(1,); b.inputs['Roughness'].default_value = rough
        if alpha < 1: b.inputs['Alpha'].default_value = alpha; M.surface_render_method = 'BLENDED'
    return mats[k]
O = {}
def load(n, cut=False):
    k = n+('.cut' if cut else '')
    if k not in O:
        bpy.ops.wm.stl_import(filepath=f'{d}/{k}.stl'); O[k] = o = bpy.context.selected_objects[0]; o.data.materials.append(material(OLD)); bpy.ops.object.shade_auto_smooth(angle=.5)
    return O[k]
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 1.9; sun.angle = .3; so = bpy.data.objects.new('s', sun); S.collection.objects.link(so)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.93, .95, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .62
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.clip_end = 6000; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 40; S.view_settings.view_transform = 'Standard'; S.render.film_transparent = True
HARDWARE = ('bracket', 'steel', 'sleeve')
def shoot(view, show, cam):
    """show: {object key: (colour, alpha, (dx, dy, dz))}; writes VIEW.png and the camera needed to place labels."""
    for k, o in O.items(): o.hide_render = k not in show
    for k, (h, al, off) in show.items(): o = O[k]; o.data.materials[0] = material(h, al); o.location = off
    t, az, el, scale, (w, h) = cam; a, e = math.radians(az-90), math.radians(el); v = Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)))
    c.ortho_scale = scale; co.location = Vector(t)+v*2000; co.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    so.rotation_euler = (math.radians(40 if el > 0 else 140), math.radians(-18), math.radians(-30)); S.render.resolution_x, S.render.resolution_y = w, h
    S.render.filepath = f'{d}/{view}.png'; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
    q = [w2c(S, co, Vector(p)) for p in ((0, 0, 0), (100, 0, 0), (0, 100, 0), (0, 0, 100))]; xy = [(p.x*w, (1-p.y)*h) for p in q]
    json.dump(dict(o=xy[0], x=[(xy[1][i]-xy[0][i])/100 for i in (0, 1)], y=[(xy[2][i]-xy[0][i])/100 for i in (0, 1)], z=[(xy[3][i]-xy[0][i])/100 for i in (0, 1)]), open(f'{d}/{view}.json', 'w'))
for view in views:
    show = {}
    if view in V:
        i = names.index(view); cam = V[view][:5]; pull = V[view][5]
        for n, (k, j, side) in A.items():
            if k > i or (view == '5-prints' and n.startswith('screw_base')): continue
            load(n); kind = meta[n][0]; new = k == i; off = tuple(pull.get(j, 0)*q for q in side) if new else (0, 0, 0)
            if new and view == '10-arrows' and '_up' not in n: off = (0, 0, 0)
            show[n] = (HARD if new and kind in HARDWARE else NEW if new else OLD, .45 if kind == 'panel' else 1, off)
    elif view == 'bracket':                          # one joint, rails see-through, joined rail pulled back
        cam = ((124.5, 196, 10), -32, 38, 135, (1300, 850))
        for n, h, al, off in (('rail_back', OLD, .35, (0, 0, 0)), ('rail_inner_right', NEW, .35, (0, -34, 0)), ('bracket_inner_11', HARD, 1, (0, 0, 0))): load(n); show[n] = (h, al, off)
    elif view == 'stack':                            # one arrow bolt, cut in half and pulled apart
        cam = ((115, 196, 67), 66, 14, 255, (1500, 950))
        for n, z in STACK.items():
            if not meta[n][2]: print('no cut mesh for', n); continue
            load(n, True); show[n+'.cut'] = ({'rail_back': OLD, 'strip_up': '#5B4B8A', 'panel_up': '#58B7C9', 'sponge_up1': '#22252A'}.get(n, HARD), 1, (0, 0, z))
    elif view == 'sources':                          # everything pulled apart, coloured by where it comes from
        cam = ((0, 0, 45), 28, 22, 760, (1500, 1350)); L = dict(mat=-95, base=-60, sensor=55, pad=55, spacer=110, panel=165, top=165, screws=215, basescrews=-125)
        for n, (kind, g, _) in meta.items():
            z = 200 if n.startswith(('bolt_', 'sponge_', 'sleeve_', 'washer_')) and 'block' not in n and 'post' not in n else L.get(g, 0)
            load(n); show[n] = (SOURCE[kind], .5 if kind == 'panel' else 1, (0, 0, z))
    shoot(view, show, cam); print('rendered', view, len(show))
