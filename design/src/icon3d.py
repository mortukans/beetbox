"""Raw renders for the app icon, 1024 px, transparent. usage: icon3d.py outdir"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import items
from items import *
OUT = sys.argv[1]; items.OUT = OUT; items.SMP = 40; os.makedirs(OUT, exist_ok=True)
for name, cid, light, eye, mo, w, z, x in (('beet_day', 'beet', 'morning', 'open', 'a', 128, 1.12, 0), ('beet_night', 'beet', 'night', 'open', 'a', 128, 1.12, 0), ('pea_day', 'pea', 'morning', 'open', 'a', 150, 1.15, 0), ('chili_day', 'chili', 'morning', 'open', 'a', 124, 1.42, 0)):
    if os.path.exists(f'{OUT}/{name}.png'): continue
    items.start(light); C = CHARS[cid]('morning'); vis = []
    for l in C.layers:
        if not (l['id'].startswith('arm') or l['id'].startswith('outfit')): vis += l['objs']
    for f in C.faces: vis = [o for o in vis if o is not f['mouth']['m'][0]]+f['eyes'][eye]+f['mouth'][mo]
    items.go(name, w, w, 1024/w, 40, vis, z=z, pitch=9)
