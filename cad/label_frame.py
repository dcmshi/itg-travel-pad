"""Adds labels to the section and exploded renders and shrinks all four images. Usage: label_frame.py MESHDIR OUTDIR"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); f = ImageFont.truetype('segoeui.ttf', 27)
def paper(n, pad=(0, 0, 0, 0)):
    im = Image.open(f'{d}/{n}.png').convert('RGBA'); l, t, r, b = pad; W = Image.new('RGB', (im.width+l+r, im.height+t+b), 'white'); W.paste(im, (l, t), im); return W
def save(im, n): im.quantize(192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f'{out}/{n}.png', optimize=True)
def label(im, a, off, text, xy, anchor):
    dr = ImageDraw.Draw(im); p = (a[0]+off[0], a[1]+off[1]); dr.line([p, xy], fill='#B3261E', width=3); dr.ellipse([p[0]-5, p[1]-5, p[0]+5, p[1]+5], fill='#B3261E')
    x, y = xy; dr.text((x+(8 if anchor[0] == 'l' else -8 if anchor[0] == 'r' else 0), y+(-4 if anchor[1] == 'b' else 4 if anchor[1] == 't' else 0)), text, font=f, fill='#1B1F23', anchor=anchor)
save(paper('hero'), 'assembled'); save(paper('inside'), 'inside')
A = json.load(open(f'{d}/section.json')); T, B = 190, 150; im = paper('section', (20, T, 20, B)); o = (20, T); y1, y2 = T+30, im.height-B+10
top = [('centre', 'Centre plate, 3.2 mm\naluminium', 70), ('panel', 'Arrow panel, 9 mm\npolycarbonate', 560), ('sponge', 'Sponge ring', 980), ('bolt', 'M5 x 14 bolt, just\nbelow the surface', 1160), ('sleeve', 'Metal sleeve: the bolt\nstops here', 1420)]
bot = [('spacer', '9 mm plywood', 60), ('base', 'Base sheet, 1.6 mm', 380), ('mat', 'Rubber sheet', 720), ('nut', 'Slot nut', 1060), ('rail', '20 mm rail', 1290), ('strip', 'Rubber strip', 1530)]
def callout(k, t, x, up):
    dr = ImageDraw.Draw(im); lines = t.split('\n'); h = 34*len(lines); ty = 95-h if up else im.height-B+55; w = max(dr.textlength(l, font=f) for l in lines)
    p = (A[k][0]+o[0], A[k][1]+o[1]); q = (x+w/2, 101 if up else ty-2); dr.line([p, q], fill='#B3261E', width=3); dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill='#B3261E')
    for i, l in enumerate(lines): dr.text((x+w/2, ty+34*i), l, font=f, fill='#1B1F23', anchor='ma')
for k, t, x in top: callout(k, t, x, True)
for k, t, x in bot: callout(k, t, x, False)
save(im, 'section')
A = json.load(open(f'{d}/exploded.json')); im = paper('exploded', (330, 0, 330, 0)); o = (330, 0)
for k, t, side, y in [('screws', 'Flush screws', 'r', 90), ('top', 'Metal plates', 'l', 330), ('panel', 'Arrow panels', 'r', 520), ('spacer', 'Plywood spacers', 'l', 640), ('sensor', 'Sensor blocks', 'r', 760), ('frame', 'Aluminium frame', 'l', 900), ('base', 'Base sheet', 'r', 1010), ('mat', 'Rubber sheet', 'r', 1140)]:
    label(im, A[k], o, t, (250 if side == 'l' else im.width-250, y), 'rm' if side == 'l' else 'lm')
save(im, 'exploded')
