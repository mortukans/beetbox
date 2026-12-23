import sys, time, traceback; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars2 import *
from PIL import Image
# sheet.py chars garden res samples eye:mouth out
cs, g, res, smp, em, out = sys.argv[1:7]; ims = []
for i, cid in enumerate(cs.split(',')):
    eye, mo = em.split(',')[i % len(em.split(','))].split(':'); t = time.time()
    try:
        reset(float(res), int(smp)); lights(g); C = CHARS[cid](g); vis = []
        for l in C.layers:
            if l['motion'] != 'lit': vis += l['objs']
        for f in C.faces: vis = [o for o in vis if o is not f['mouth']['m'][0]]+f['eyes'][eye]+f['mouth'][mo]
        if cid == 'pea':   # heads carry the face bodies
            pass
        b = time.time()-t; render('/tmp/bbx/_t.png', vis); im = Image.open('/tmp/bbx/_t.png').convert('RGBA'); bg = Image.new('RGBA', im.size, {'morning': '#8FC7DE', 'night': '#232A5E', 'greenhouse': '#3A2A6B'}[g]); bg.alpha_composite(im); ims.append(bg); print('T', cid, round(b, 1), round(time.time()-t-b, 1), flush=True)
    except Exception: traceback.print_exc(); print('T FAIL', cid, flush=True); continue
    O = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for q in ims: O.paste(q.convert('RGB'), (x, 0)); x += q.width
    O.save(out)
