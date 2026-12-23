import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars2 import *
# test.py char garden res samples eye:mouth[,eye:mouth] out
cid, gs, res, smp, combos, out = sys.argv[1:7]
from PIL import Image
ims = []
for g, em in zip(gs.split(','), combos.split(',')):
    eye, mo = em.split(':'); t = time.time(); reset(float(res), int(smp)); lights(g); C = CHARS[cid](g); vis = []
    for l in C.layers: vis += l['objs']
    for f in C.faces: vis = [o for o in vis if o is not f['mouth']['m'][0]]+f['eyes'][eye]+f['mouth'][mo]
    b = time.time()-t; render('/tmp/bbx/_t.png', vis); im = Image.open('/tmp/bbx/_t.png'); bg = Image.new('RGBA', im.size, {'morning': '#8FC7DE', 'night': '#232A5E', 'greenhouse': '#3A2A6B'}[g]); bg.alpha_composite(im); ims.append(bg); print('T', g, round(b, 1), round(time.time()-t-b, 1), flush=True)
    W = sum(i.width for i in ims); O = Image.new('RGB', (W, ims[0].height)); x = 0
    for i in ims: O.paste(i.convert('RGB'), (x, 0)); x += i.width
    O.save(out)
