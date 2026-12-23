"""Renders every layer of every character. Resumable: finished sets are skipped.
usage: produce.py [gardens] [chars] [samples]"""
import sys, json, time, traceback; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars2 import *
from PIL import Image, ImageFilter
from scipy import ndimage as nd
A = '/home/claude/apps/Beetbox/design/assets/characters'; TMP = '/tmp/bbx/prod'; os.makedirs(TMP, exist_ok=True); RES = 4
COL = dict(beet=('#B0184F', '#FF5C93'), pea=('#4FAE3A', '#B6F06A'), carrot=('#FF7A1A', '#FFB45C'), onion=('#E39A45', '#FFD79A'), corn=('#FFC933', '#FFF08A'), aubergine=('#5B2390', '#B98BFF'), chili=('#E0261C', '#FF7A4D'), mushroom=('#1FB0A6', '#8CF5E4'))
def ground(im):
    a = np.array(im); h, w = a.shape[:2]; y = np.arange(h)[:, None]/RES; x = np.arange(w)[None]/RES
    edge = 199+7*np.sqrt(np.clip(1-((x-80)/78)**2, 0, 1)); m = np.clip((edge-y)/1.5, 0, 1); a[..., 3] = (a[..., 3]*m).astype(np.uint8); return Image.fromarray(a)
def save(im, path, thr=3):
    a = np.array(im); a[a[..., 3] < thr] = 0; ys, xs = np.nonzero(a[..., 3])
    if len(xs) == 0: return None
    x0, x1, y0, y1 = max(0, xs.min()-2), min(a.shape[1], xs.max()+3), max(0, ys.min()-2), min(a.shape[0], ys.max()+3)
    x0 -= x0 % 2; y0 -= y0 % 2
    Image.fromarray(a[y0:y1, x0:x1]).save(path); return [round(float(v)/RES, 2) for v in (x0, y0, x1-x0, y1-y0)]
def bbox(objs, pad=5):
    p = [proj(o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]; p = np.array(p); x0, y0 = p.min(0)-pad; x1, y1 = p.max(0)+pad; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(CW, x1), min(CH, y1); return (x0, y0, x1-x0, y1-y0)
def img(p): return Image.open(p).convert('RGBA')
def crop(im, base, out):
    a = np.asarray(im).astype(np.int16); b = np.asarray(base).astype(np.int16); d = np.abs(a-b).max(-1) > 11; d &= a[..., 3] > 0
    d = nd.binary_opening(d, iterations=1); lab, n = nd.label(nd.binary_dilation(d, iterations=6)); keep = np.zeros_like(d)
    if n:
        sz = nd.sum(d, lab, range(1, n+1))
        for i, s_ in enumerate(sz):
            if s_ > 90: keep |= lab == i+1
    keep = nd.binary_fill_holes(keep); m = np.clip(nd.gaussian_filter(keep.astype(np.float32), 2.0)*2-0.6, 0, 1)
    o = np.asarray(im).copy(); o[..., 3] = (o[..., 3]*m).astype(np.uint8); return save(Image.fromarray(o), out)

def full(p, fr):
    im = Image.new('RGBA', (CW*RES, CH*RES)); im.paste(Image.open(p).convert('RGBA'), (round(fr[0]*RES), round(fr[1]*RES))); return np.asarray(im).astype(np.float32)
def faces_from_morning(g, cid, J, base, d):
    '''Eyes and mouths are relit instead of rendered again: the smooth ratio between the new body and the morning body is the light of the garden.'''
    M = json.load(open(f'{A}/morning/morning_{cid}.json')); ml = {l['id']: l for l in M['layers']}
    for f in M['faces']:
        p = f['parent']; a = full(f"{A}/morning/{ml[p]['image']}.png", ml[p]['frame']); b = np.asarray(base[p]).astype(np.float32); w = ((a[..., 3] > 250) & (b[..., 3] > 250)).astype(np.float32); den = nd.gaussian_filter(w, 7)+1e-4
        gain = np.stack([(nd.gaussian_filter(b[..., c]*w, 7)/den+6)/(nd.gaussian_filter(a[..., c]*w, 7)/den+6) for c in range(3)], -1); lum = gain.mean(-1, keepdims=True); O = dict(id=f['id'], parent=p, z=f['z'], eyes={}, mouth={})
        for part in ('eyes', 'mouth'):
            for st, q in f[part].items():
                n = q['image'].replace('morning_', g+'_', 1); x, y, w_, h_ = [round(v*RES) for v in q['frame']]; im = np.array(Image.open(f"{A}/morning/{q['image']}.png").convert('RGBA')); G = gain[y:y+h_, x:x+w_][:im.shape[0], :im.shape[1]]; L_ = lum[y:y+h_, x:x+w_][:im.shape[0], :im.shape[1]]; c = im[..., :3].astype(np.float32)
                sat = (c.max(-1)-c.min(-1))/(c.max(-1)+1); white = np.clip((c.min(-1)-150)/70, 0, 1)*np.clip(1-sat*3, 0, 1); light = {'night': np.array([.90, .93, 1.0]), 'greenhouse': np.array([1.0, .93, 1.0])}[g]
                shiny = np.clip((c.min(-1)-246)/8, 0, 1)[..., None]; k = np.clip(np.where(white[..., None] > 0, G*(1-white[..., None])+np.clip(L_, .80, 1.02)*light*white[..., None], G), .25, 2.2); k = k*(1-shiny)+shiny
                im[..., :3] = np.clip(c*k, 0, 255).astype(np.uint8); Image.fromarray(im).save(f'{d}/{n}.png'); O[part][st] = dict(image=n, frame=q['frame'])
        J['faces'].append(O)
def one(g, cid, smp):
    t0 = time.time(); reset(RES, smp); bpy.context.scene.cycles.adaptive_threshold = .04; lights(g); C = CHARS[cid](g); bpy.context.view_layer.update()
    d = f'{A}/{g}'; os.makedirs(d, exist_ok=True); J = dict(layers=[], faces=[]); L = {l['id']: l for l in C.layers}; body = L['body']['objs']; prop = L['prop']['objs'] if 'prop' in L else []
    outfits = [o for l in C.layers if l['id'].startswith('outfit') or l['id'] in ('cap', 'prop') or (l['id'] == 'leaves') for o in l['objs']]
    under = set(o for l in C.layers if l['z'] < 20 for o in l['objs'])      # behind the body: no ghost, or their insides leave dark spots
    F = {f['parent']: f for f in C.faces}; tot = Image.new('RGBA', (CW*RES, CH*RES)); base = {}
    def shot(vis, ghosts=(), hold=(), region=None, tag='x'):
        for o in allobjs(): o.is_holdout = o in hold
        return img(render(f'{TMP}/{g}_{cid}_{tag}.png', list(vis)+list(hold), ghosts, region))
    for l in sorted(C.layers, key=lambda q: q['z']):
        i = l['id']; name = f'{g}_{cid}_{i}'; hold = (); gh = [o for o in outfits if o not in l['objs']]
        if i.startswith('arm') or i.startswith('peel') or i in ('cap',): hold = body+(prop if cid == 'carrot' and i.startswith('arm') else [])
        elif i.startswith('outfit') or i.startswith('lit') or (i == 'leaves' and l['z'] > 20) or i == 'prop': hold = L[l['parent']]['objs'] if l['parent'] in L else body
        gh = [o for o in gh if o not in under]
        if cid == 'pea' and (i.startswith('head') or i.startswith('outfit')): gh = [o for q in C.layers if q['id'] == 'outfit_'+i[-1] and q is not l for o in q['objs']]      # neighbours' hats reach into the head and leave dark spots
        if i.startswith('head') or i in ('back',): gh = gh+body
        if i.startswith('lit'): gh = []
        im = ground(shot(l['objs'], gh, hold, bbox(l['objs']), i)); 
        if i in ('body',) or i.startswith('head'): base[i] = im
        if i.startswith('lit'):
            h = im.filter(ImageFilter.GaussianBlur(9)); a = np.array(h).astype(np.float32); a[..., :3] = np.array(im)[..., :3].max((0, 1)); a[..., 3] = np.clip(a[..., 3]*1.3, 0, 200); im = Image.alpha_composite(Image.fromarray(a.astype(np.uint8)), im)
        fr = save(im, f'{d}/{name}.png'); piv = proj(l['pivot']) if l['motion'] != 'body' else [80, GROUND]
        J['layers'].append(dict(id=i, image=name, z=l['z'], pivot=piv, frame=fr, parent=None if i == 'body' else l['parent'], motion=l['motion'], amp=l['amp'], **({'blend': 'add'} if i.startswith('lit') else {})))
        if not i.startswith('lit'): tot.alpha_composite(im)
    if g != 'morning': faces_from_morning(g, cid, J, base, d); C.faces = []
    for f in C.faces:
        par = f['parent']; B = base[par]; others = [o for o in L[par]['objs'] if o is not f['mouth']['m'][0]]; gh = [o for o in outfits if o not in others and o not in under]+(body if par != 'body' else [])
        tag = '' if f['id'] == 'main' else '_'+f['id']; O = dict(id=f['id'], parent=par, z=f['z'], eyes={}, mouth={})
        if f['z'] < L[par]['z']: O['z'] = L[par]['z']+1
        er = bbox(sum(f['eyes'].values(), []), 6); mr = bbox(sum((v[1:] for v in f['mouth'].values()), []), 6)
        for st, ob in f['eyes'].items():
            n = f'{g}_{cid}{tag}_eyes_{st}'; O['eyes'][st] = dict(image=n, frame=crop(ground(shot(L[par]['objs']+ob, gh, (), er, 'f')), region(B, er), f'{d}/{n}.png'))
        for st, ob in f['mouth'].items():
            n = f'{g}_{cid}{tag}_mouth_{st}'; O['mouth'][st] = dict(image=n, frame=crop(ground(shot(others+ob, gh, (), mr, 'f')), region(B, mr), f'{d}/{n}.png'))
        J['faces'].append(O)
    # back glow: soft tinted silhouette, 1 px per pt, larger than the canvas
    s_ = Image.new('L', (CW+60, CH+60)); s_.paste(tot.getchannel('A').resize((CW, CH), Image.LANCZOS), (30, 30)); b1 = s_.filter(ImageFilter.GaussianBlur(13)); c = tuple(int(COL[cid][1][k:k+2], 16) for k in (1, 3, 5))
    gl = Image.new('RGBA', s_.size, c+(0,)); gl.putalpha(b1.point(lambda v: min(255, int(v*1.25)))); gl.save(f'{d}/{g}_{cid}_glow.png')
    J['layers'].insert(0, dict(id='glow', image=f'{g}_{cid}_glow', z=0, pivot=[80, GROUND], frame=[-30, -30, CW+60, CH+60], parent='body', motion='glow', amp=1, blend='screen'))
    json.dump(J, open(f'{d}/{g}_{cid}.json', 'w'), indent=1); print('DONE', g, cid, round(time.time()-t0), flush=True)
def region(im, r):
    """keep only the rendered border region so that the difference is meaningful"""
    x, y, w, h = r; a = np.array(im); m = np.zeros(a.shape[:2], bool); m[math.ceil(y*RES):math.floor((y+h)*RES), math.ceil(x*RES):math.floor((x+w)*RES)] = 1; a[~m] = 0; return Image.fromarray(a)
def done(g, c):
    '''a set counts only when its json exists and every picture in it opens completely'''
    p = f'{A}/{g}/{g}_{c}.json'
    if not os.path.exists(p): return False
    J = json.load(open(p)); names = [l['image'] for l in J['layers']]+[q['image'] for f in J['faces'] for k in ('eyes', 'mouth') for q in f[k].values()]
    try:
        for n in names: Image.open(f'{A}/{g}/{n}.png').load()
        return True
    except Exception: return False
def only(g, cid, layer, smp):
    '''renders one layer again and updates its json'''
    p = f'{A}/{g}/{g}_{cid}.json'; J = json.load(open(p)); reset(RES, smp); lights(g); C = CHARS[cid](g); L = {l['id']: l for l in C.layers}; body = L['body']['objs']; bpy.context.view_layer.update(); ob = L[layer]['objs']
    for o in allobjs(): o.is_holdout = o in body
    im = ground(img(render(f'{TMP}/only.png', ob+body, (), bbox(ob)))); fr = save(im, f'{A}/{g}/{g}_{cid}_{layer}.png')
    for l in J['layers']:
        if l['id'] == layer: l['frame'] = fr; l['pivot'] = proj(L[layer]['pivot'])
    json.dump(J, open(p, 'w'), indent=1); print('ONLY', g, cid, layer, flush=True)
def eyes(g, cid, smp):
    '''renders the eyes of one set for real: needed where the morning hat or headband touched the brows'''
    p = f'{A}/{g}/{g}_{cid}.json'; d = f'{A}/{g}'; J = json.load(open(p)); reset(RES, smp); bpy.context.scene.cycles.adaptive_threshold = .04; lights(g); C = CHARS[cid](g); bpy.context.view_layer.update(); L = {l['id']: l for l in C.layers}; body = L['body']['objs']; jl = {l['id']: l for l in J['layers']}
    outfits = [o for l in C.layers if l['id'].startswith('outfit') or l['id'] in ('cap', 'prop', 'leaves') for o in l['objs']]; under = set(o for l in C.layers if l['z'] < 20 for o in l['objs'])
    for f, jf in zip(C.faces, J['faces']):
        par = f['parent']; B = Image.fromarray(full(f"{d}/{jl[par]['image']}.png", jl[par]['frame']).astype(np.uint8)); own = L[par]['objs']; gh = [o for o in outfits if o not in own and o not in under]+(body if par != 'body' else [])
        if cid == 'pea' and g == 'night': gh = [o for o in L['outfit_'+par[-1]]['objs']]
        er = bbox(sum(f['eyes'].values(), []), 6); tag = '' if f['id'] == 'main' else '_'+f['id']
        for st, ob in f['eyes'].items():
            for o in allobjs(): o.is_holdout = False
            n = f'{g}_{cid}{tag}_eyes_{st}'; jf['eyes'][st]['frame'] = crop(ground(img(render(f'{TMP}/e.png', own+ob, gh, er))), region(B, er), f'{d}/{n}.png')
    json.dump(J, open(p, 'w'), indent=1); print('EYES', g, cid, flush=True)
if __name__ == '__main__' and sys.argv[1] == 'eyes':
    for q in sys.argv[2:]: eyes(*q.split('/'), 18)
    sys.exit()
if __name__ == '__main__' and sys.argv[1] == 'only': only(sys.argv[2], sys.argv[3], sys.argv[4], 20); sys.exit()
if __name__ == '__main__':
    gs = (sys.argv[1] if len(sys.argv) > 1 else 'morning,night,greenhouse').split(','); cs = (sys.argv[2] if len(sys.argv) > 2 else ','.join(COL)).split(','); smp = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    for g in gs:
        for c in cs:
            if done(g, c): continue
            try: one(g, c, smp)
            except Exception: traceback.print_exc(); print('FAIL', g, c, flush=True)
