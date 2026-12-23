"""Assembles the stage from assets, as the app does. scene(g, chars, ...) -> RGB(A) image of 402 x 874 pt."""
import json, os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter
import compose
HOLES = [(56, 428, .72), (152, 420, .72), (250, 420, .72), (346, 428, .72), (76, 616, .95), (201, 630, .95), (326, 616, .95)]; SINK = 10
BG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'backgrounds')
def layer(can, d, g, n, fr, px, at=None, scale=1, W=402):
    im = Image.open(f'{d}/{g}_{n}.png').convert('RGBA'); x, y, w, h = fr[n]
    if at: x, y, w, h = at[0]+x*scale, at[1]+y*scale, w*scale, h*scale
    im = im.resize((max(1, round(w*px)), max(1, round(h*px))), Image.LANCZOS); X, Y = round(x*px), round(y*px); cx, cy = max(0, -X), max(0, -Y); im = im.crop((cx, cy, im.width, im.height)); can.alpha_composite(im.crop((0, 0, min(im.width, can.width-max(0, X)), min(im.height, can.height-max(0, Y)))), (max(0, X), max(0, Y)))
def scene(g, chars, px=3, d=None, front=True, holes=True, glow=0, back=None, pos=None):
    """chars: slot -> dict(id, eyes, mouth, rot, off, hop, sx, sy, tilt) or callable(img)"""
    d = d or os.environ.get('BEETBG') or f'{BG}/{g}'; fr = json.load(open(f'{d}/{g}_frames.json')); can = Image.new('RGBA', (round(402*px), round(874*px)))
    for n in ('sky', 'back', 'mid', 'bed'): layer(can, d, g, n, fr, px)
    if back: can = back(can, px)
    for i, (hx, hy, s) in enumerate(pos or HOLES):
        if holes: layer(can, d, g, 'hole_back', fr, px, (hx, hy), s)
        c = chars.get(i)
        if c:
            im = compose.pose(g, c['id'], c.get('eyes', 'open'), c.get('mouth', 'smile'), c.get('rot'), c.get('glow', glow), c.get('lit', 0), off=c.get('off')); R = compose.RES; k = s*px/R; sx, sy = c.get('sx', 1), c.get('sy', 1)
            if c.get('dim'): im.putalpha(im.getchannel('A').point(lambda v: int(v*.42)))
            if c.get('tilt'): im = im.rotate(-c['tilt'], Image.BICUBIC, center=(110*R, 226*R))
            im = im.resize((round(im.width*k*sx), round(im.height*k*sy)), Image.LANCZOS); ox, oy = 110*s*px*sx, 226*s*px*sy; X, Y = round(hx*px-ox), round((hy+(SINK-c.get('hop', 0))*s)*px-oy); clip = round((hy+15*s)*px)-Y; im = im.crop((0, 0, im.width, min(im.height, clip))); cx, cy = max(0, -X), max(0, -Y); im = im.crop((cx, cy, min(im.width, can.width-X), min(im.height, can.height-Y))); can.alpha_composite(im, (max(0, X), max(0, Y)))
        if holes: layer(can, d, g, 'hole_front', fr, px, (hx, hy), s)
    if front: layer(can, d, g, 'front', fr, px)
    return can
