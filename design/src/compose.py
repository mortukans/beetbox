"""Puts a character together from its layers exactly as the app does. pose(...) -> RGBA at 4 px per pt."""
import json, os, math
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'characters'); RES = 4; _c = {}
def _img(g, n):
    k = (g, n)
    if k not in _c: _c[k] = Image.open(f'{A}/{g}/{n}.png').convert('RGBA')
    return _c[k]
def pose(g, cid, eyes='open', mouth='smile', rot=None, glow=0, lit=0, pad=30, off=None):
    """rot: layer id -> degrees (clockwise). off: layer id -> (dx, dy) pt. eyes/mouth may be dicts per face."""
    J = json.load(open(f'{A}/{g}/{g}_{cid}.json')); W, H = (160+2*pad)*RES, (220+2*pad)*RES; out = Image.new('RGBA', (W, H)); rot = rot or {}; off = off or {}
    items = [(l['z'], l['id'], l) for l in J['layers']]+[(f['z'], f['parent'], f) for f in J['faces']]; L = {l['id']: l for l in J['layers']}
    for z, i, it in sorted(items, key=lambda q: q[0]):
        parts = []
        if 'eyes' in it:
            e = eyes[it['id']] if isinstance(eyes, dict) else eyes; m = mouth[it['id']] if isinstance(mouth, dict) else mouth; parts = [it['eyes'][e], it['mouth'][m]]
        else: parts = [it]
        if i == 'glow' and not glow: continue
        if i.startswith('lit') and i != f'lit_{lit}': continue
        lay = Image.new('RGBA', (W, H))
        for p in parts:
            if not p['frame']: continue
            x, y, w, h = p['frame']; im = _img(g, p['image']); im = im if i != 'glow' else im.resize((int(w*RES), int(h*RES)), Image.BICUBIC); lay.alpha_composite(im, (max(0, round((x+pad)*RES)), max(0, round((y+pad)*RES))))
        chain = [i] if not (i in L and L[i]['parent'] not in (None, 'body')) else [i, L[i]['parent']]
        for c in chain:
            a = rot.get(c, 0); dx, dy = off.get(c, (0, 0))
            if a or dx or dy: px, py = L[c]['pivot']; lay = lay.rotate(-a, Image.BICUBIC, center=((px+pad)*RES, (py+pad)*RES), translate=(round(dx*RES), round(dy*RES)))
        if i == 'glow': lay.putalpha(lay.getchannel('A').point(lambda v: int(v*glow)))
        out.alpha_composite(lay)
    return out
if __name__ == '__main__':
    import sys
    g, cs, out = sys.argv[1:4]; ims = [pose(g, c, *q) for c, q in zip(cs.split(','), [('open', 'smile'), ('open', 'a'), ('half', 'o'), ('happy', 'a'), ('open', 'o'), ('closed', 'm'), ('open', 'smile'), ('open', 'a')])]
    bg = dict(morning='#8FC7DE', night='#232A5E', greenhouse='#3A2A6B')[g]; O = Image.new('RGBA', (sum(i.width for i in ims), ims[0].height), bg); x = 0
    for i in ims: O.alpha_composite(i, (x, 0)); x += i.width
    O.convert('RGB').save(out)
