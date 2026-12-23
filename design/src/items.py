"""Seeds, sprouts, particles, watering can, illustrations, diary pages. usage: items.py what,... px samples outdir"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars2 import *
from PIL import Image, ImageFilter, ImageDraw
def cam(w, h, res, z=0, pitch=9):
    """ortho view of w x h pt centred on (0,0,z)"""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = round(w*res), round(h*res); c = s.camera; c.data.ortho_scale = max(w, h)/PT; p = math.radians(pitch); d = V3(0, -math.cos(p), math.sin(p)); c.location = V3(0, 0, z)+d*12; c.rotation_euler = (math.radians(90)-p, 0, 0); bpy.context.view_layer.update()
def go(name, w, h, res, smp, objs, z=0, pitch=9, light='morning', trim=False, out=None):
    cam(w, h, res, z, pitch); s = bpy.context.scene
    for o in allobjs(): o.hide_render = o not in objs; o.visible_camera = True; o.is_holdout = False
    s.render.use_border = False; s.render.filepath = f'{out or OUT}/{name}.png'; bpy.ops.render.render(write_still=True); print('ITEM', name, flush=True)
def start(light='morning'): reset(1, SMP); bpy.context.scene.cycles.adaptive_threshold = .04; lights(light)

def leafpair(z, ln, wd, lm, spread, n=2, seed=0, a0=1.57):
    o = []
    for k in range(n): a = a0+6.283*k/n; l_ = leaf('lp', ln, wd, lm, loc=(0, 0, z), ruffle=.01, waves=2, bend=.9, cup=.35, thick=.03, seed=seed+k); l_.rotation_euler = (spread, 0, a); o.append(l_)
    return o
def sprouts():
    B = -.2                                      # soil line lies 10 pt lower, like the characters
    for i in (1, 2, 3):
        start(); lm = leaf_mat('sl', '#4FA43A', '#C2EE72', '#F0FBC8', ribw=.10); st = clay('ss', '#8FCB4E', '#CDEB8A', rough=.35, coat=.35, sss=.3, ssr=(.5, .9, .2)); g = np.random.default_rng(i); soil = soil_mat(); o = []
        def bumpy(r, h, n):
            q = [ell('mound', (0, 0, B-.10), (r, r*.8, h), soil, noise=.10, seed=3)]
            for k in range(n): a = g.uniform(0, 6.28); d = r*g.uniform(.55, 1.05); s = g.uniform(.03, .075); q.append(ell('c', (math.sin(a)*d, -math.cos(a)*d*.8, B-.06+h*max(0, 1-(d/r)**2)**.5*.9), (s, s*.9, s*.8), soil, noise=.2, seed=k, seg=14))
            return q
        if i == 1: o = bumpy(.42, .24, 16)+[tube('s', [(0, -.05, B+.05), (.02, -.08, B+.25), (-.02, -.08, B+.42)], [.05, .045, .04], st, n=20, seg=14)]+leafpair(B+.40, .34, .15, lm, .62)
        if i == 2: o = bumpy(.60, .32, 26)+[tube('s', [(0, -.05, B+.1), (.04, -.1, B+.5), (-.02, -.1, B+.92)], [.075, .06, .05], st, n=24, seg=14)]+leafpair(B+.52, .52, .21, lm, .95)+leafpair(B+.90, .46, .19, lm, .55, 2, 3, 1.2)
        if i == 3:
            o = bumpy(.84, .52, 44)+[tube('s', [(0, -.05, B+.2), (-.05, -.1, B+.7), (.03, -.1, B+1.22)], [.10, .08, .065], st, n=24, seg=14)]+leafpair(B+.62, .70, .27, lm, 1.05, 2, 0, 1.57)+leafpair(B+.92, .66, .25, lm, .85, 2, 5, 1.0)+leafpair(B+1.20, .54, .21, lm, .50, 3, 9, .4)
        bpy.context.scene.view_layers.update() if False else None
        # same view as the characters
        s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 640, 880; 
        for x in allobjs(): x.hide_render = x not in o; x.visible_camera = True
        s.render.filepath = f'{OUT}/sprout_{i}.png'; bpy.ops.render.render(write_still=True); print('ITEM sprout', i, flush=True)
def seeds():
    for cid in ('beet', 'pea', 'carrot', 'onion', 'corn', 'aubergine', 'chili', 'mushroom'):
        start(); k = .24; o = []
        if cid == 'beet': m = clay('m', '#A8553F', '#D07A5A', rough=.5, bump=.6, scale=20); o = [ell('s', (0, 0, 0), (k, k*.9, k*.92), m, noise=.16, seed=5)]+[ell('s', (math.cos(a)*k*.72, -.10, math.sin(a)*k*.66), (k*.42,)*3, m, noise=.15, seed=i) for i, a in enumerate((.3, 1.5, 2.6, 3.9, 5.2))]
        if cid == 'pea': m = clay('m', '#6CC23F', '#A5E060', rough=.28, coat=.5); o = [ell('s', (0, 0, 0), (k, k, k*.97), m, noise=.025), ell('h', (k*.35, -k*.86, k*.2), (.035, .03, .06), clay('h', '#EAF6BE', '#EAF6BE'))]
        if cid == 'carrot': m = clay('m', '#C98A4A', '#E0AE6E', rough=.5); q = clay('q', '#FFE2B0', '#F4CC8A', rough=.5); o = [ell('s', (0, 0, 0), (k*.62, k*.5, k*1.05), m, rot=(0, .5, 0))]+[tube('r', [Euler((0, .5, 0)).to_matrix() @ V3(math.sin(a)*k*.62*math.sin(t), -math.cos(a)*k*.5*math.sin(t)-.0, math.cos(t)*k*1.05) for t in np.linspace(.3, 2.84, 12)], [.012, .026, .012], q, n=30, seg=10) for a in (-1.2, -.6, 0, .6, 1.2)]
        if cid == 'onion': m = clay('m', '#2A2230', '#4A3E50', rough=.35, coat=.5, bump=.4, scale=16); o = [revolve('s', lambda V, P: (k*.86*np.sin(np.pi*V)**.8*(1-.45*V), -k*1.0+2.1*k*V, 0*P, 0*P), m, 64, 50)]; o[0].rotation_euler = (0, .35, 0)
        if cid == 'corn': m = NT('m'); m.base(m.ramp(m.n('ShaderNodeSeparateXYZ').outputs[2], [(0, '#FFC933'), (1, '#FFC933')])).set(rough=.25, coat=.6, sss=.3, ssc=.06); m.b.inputs['Base Color'].links and m.t.links.remove(m.b.inputs['Base Color'].links[0]); m.base('#FFC42A'); o = [revolve('s', lambda V, P: (k*(.42+.62*V)*np.clip(np.sin(np.pi*np.clip(V, .0, 1))**.32, 0, 1), -k*1.05+2.0*k*V, 0*P, 0*P), m.m, 64, 50), ell('t', (0, -.03, -k*.98), (k*.34, k*.3, k*.22), clay('w', '#FFF3CF', '#FFF3CF'))]; o[0].scale = (1, .72, 1)
        if cid == 'aubergine': m = clay('m', '#F1D08A', '#FFE7B4', rough=.35, coat=.4); o = [ell('s', (0, 0, 0), (k, k*.36, k*.88), m, noise=.05, seed=2), tube('e', [(k*.80*math.cos(t), -k*.27, k*.68*math.sin(t)) for t in np.linspace(.4, 5.9, 30)], [.014]*2, clay('d', '#D9A44E', '#D9A44E'), n=60, seg=8)]
        if cid == 'chili': m = clay('m', '#FFB057', '#FFD08A', rough=.3, coat=.5); o = [ell('s', (0, 0, 0), (k*.95, k*.34, k*.8), m, noise=.09, seed=9), tube('e', [(k*.62, -k*.26, k*.30), (k*.50, -k*.31, -k*.02), (k*.60, -k*.27, -k*.30)], [.016, .022, .012], clay('d', '#E0572A', '#E0572A'), n=30, seg=8)]
        if cid == 'mushroom': m = clay('m', '#1FB0A6', '#5CD8C6', rough=.3, coat=.5); f = clay('f', '#FFF6E2', '#FFF6E2', rough=.5); o = [ell('s', (0, 0, 0), (k*.92,)*3, m)]+[ell('d', (x*k, -math.sqrt(max(0, 1-x*x-z*z))*k*.92, z*k), (.045, .03, .045), f, rot=V3(x, -math.sqrt(1-x*x-z*z), z).to_track_quat('-Y', 'Z').to_euler(), seg=16) for x, z in ((-.35, .4), (.3, .5), (.05, -.05), (-.55, -.25), (.55, -.1), (.1, -.6))]
        go('seed_'+cid, 28, 28, 8, SMP, o)
def can_obj(c1='#2FA38C', c2='#3FB89E', dot='#FFF6E6'):
    t = NT('enamel'); vo = t.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3.0; vo.inputs['Randomness'].default_value = .0; t.l(t.coord(), vo.inputs[0]); t.base(t.ramp(vo.outputs[0], [(.0, dot), (.23, dot), (.25, c1), (1, c2)])).set(rough=.16, coat=1, coatr=.04); en = t.m; rim = clay('rim', '#FFF6E6', '#FFEFD6', rough=.2, coat=.8, bump=0); o = []
    o.append(revolve('b', lambda V, P: (np.where(V < .06, .50*(V/.06)**.4, .50+.05*np.sin((V-.06)*3.0)-.07*V)*np.where(V > .97, .92, 1), -.62+1.02*V, -.08+0*P, 0*P), en, 96, 60))
    for z, r in ((-.60, .505), (.40, .47)): o.append(torus('r', lambda V, P, z=z, r=r: (r+.035*np.cos(V*6.283), z+.035*np.sin(V*6.283), -.08+0*P, 0*P), rim, None, 96, 14))
    o.append(tube('sp', [(.34, 0, -.36), (.66, 0, -.18), (.88, 0, .28), (1.0, 0, .56)], [.14, .10, .075, .085], clay('sp', c1, c2, rough=.16, coat=1, bump=0), n=50, seg=22)); e = ell('ro', (1.03, 0, .62), (.20, .20, .065), rim, rot=(0, .5, 0)); o.append(e)
    dk = clay('dk', '#1C5A50', '#1C5A50'); 
    for a in np.linspace(0, 5.5, 6): o.append(ell('hl', V3(1.03, 0, .62)+Euler((0, .5, 0)).to_matrix() @ V3(math.cos(a)*.11, math.sin(a)*.11, .06), .02, dk, seg=10))
    o.append(tube('h', [(-.50, 0, -.25), (-.98, 0, -.12), (-1.02, 0, .42), (-.60, 0, .66), (-.10, 0, .74), (.25, 0, .40)], [.05, .062, .066, .066, .062, .05], rim, n=70, seg=18)); return o
def can(): start(); go('watering_can', 120, 100, 4, SMP, can_obj(), z=.06, pitch=14)
def notes():
    for i in (1, 2, 3, 4):
        start(); m = clay('n', '#FFFDF6', '#FFF6E2', rough=.3, coat=.5, sss=.15, bump=.03); H = lambda x, z: ell('h', (x, 0, z), (.105, .08, .078), m, rot=(0, -.42, 0)); s = lambda x, z0, z1: tube('s', [(x, 0, z0), (x, 0, z1)], [.024, .026], m, n=8, seg=14)
        if i == 1: o = [H(-.04, -.13), s(.05, -.10, .19)]
        if i == 2: o = [H(-.06, -.14), s(.03, -.11, .19), tube('f', [(.03, 0, .18), (.09, 0, .09), (.16, 0, .05), (.13, 0, -.06)], [.036, .034, .026, .010], m, n=30, seg=14)]
        if i == 3: o = [H(-.14, -.14), H(.10, -.11), s(-.055, -.11, .17), s(.185, -.08, .20), tube('b', [(-.055, 0, .165), (.185, 0, .20)], [.042, .042], m, n=8, seg=14)]
        if i == 4: o = [H(-.14, -.14), H(.10, -.11), s(-.055, -.11, .17), s(.185, -.08, .20), tube('b', [(-.055, 0, .175), (.185, 0, .21)], [.032]*2, m, n=8, seg=14), tube('b', [(-.055, 0, .09), (.185, 0, .125)], [.030]*2, m, n=8, seg=14)]
        go(f'fx_note_{i}', 24, 24, 5, SMP, o, pitch=4, out=PART)
def bits():
    cols = [('#1C6B3C', '#54B85E', '#E8517F'), ('#5FAE3A', '#C2EE72', '#F0FBC8'), ('#2B8A3E', '#7CCB55', '#D6F0A0')]
    for i, c in enumerate(cols): start(); l_ = leaf('l', .40, .13, leaf_mat('l', *c, ribw=.10), loc=(0, 0, 0), bend=.7, ruffle=.02, waves=3, cup=.5, thick=.015, seed=i); l_.location = (-.10, 0, -.17); l_.rotation_euler = (.1, .6, (-.6, .4, .1)[i]); go(f'fx_leaf_{i+1}', 24, 24, 5, SMP, [l_], out=PART)
    for i in range(3): start(); go(f'fx_soil_{i+1}', 24, 24, 5, SMP, [ell('c', (0, 0, 0), ((.20, .17, .15), (.15, .17, .19), (.12, .12, .11))[i], soil_mat(), noise=.24, seed=i*7+1, seg=30)]+[ell('c', (.13, -.1, -.10), .05, soil_mat(), noise=.2, seed=9, seg=14)], out=PART)
    for nm, c, e in (('fx_drop', '#58C4F5', .20), ('fx_tear', '#A8E6FF', .15)):
        start(); m = NT('w'); m.base(c).set(rough=.05, coat=1, coatr=.02, sss=.35, ssc=.1, ssr=(.4, .7, 1)); o = revolve('d', lambda V, P: (e*.78*np.sin(np.pi*V**.62)**.9*(1-.25*V), -e*1.0+2.2*e*V, 0*P, 0*P), m.m, 64, 60); go(nm, 24, 24, 5, SMP, [o, ell('hi', (-e*.24, -e*.66, -e*.15), (e*.10, .01, e*.2), emit('w', '#FFFFFF'), seg=16)], out=PART)
    start(); m = NT('st'); m.base('#FFFFFF').set(rough=1, sss=.4, ssc=.2); go('fx_steam', 24, 24, 5, SMP, [ell('s', p, r, m.m, noise=.04, seed=i) for i, (p, r) in enumerate((((-.09, 0, -.05), .11), ((.07, 0, -.07), .10), ((.0, -.02, .05), .13), ((.12, 0, .03), .08), ((-.13, 0, .06), .075)))], out=PART)
    # light: drawn, not modelled
    def soft(name, w, h, fn, col=(255, 255, 255)):
        Y, X = np.mgrid[0:h, 0:w]; a = np.clip(fn((X+.5)/w*2-1, (Y+.5)/h*2-1), 0, 1); im = np.zeros((h, w, 4), np.uint8); im[..., :3] = col; im[..., 3] = (a*255).astype(np.uint8); Image.fromarray(im).save(f'{PART}/{name}.png')
    soft('fx_firefly', 120, 120, lambda x, y: np.exp(-(x*x+y*y)/.012)+.55*np.exp(-(x*x+y*y)/.12)*np.clip(1-(x*x+y*y), 0, 1), (255, 236, 150))
    soft('fx_spark', 120, 120, lambda x, y: np.clip(1.1*np.exp(-(np.abs(x)**.62+np.abs(y)**.62)*4.6)*6, 0, 1)+.25*np.exp(-(x*x+y*y)/.05), (255, 250, 236))
    soft('fx_ray', 104, 760, lambda x, y: np.clip((y+1)/2, 0, 1)**1.5*np.clip(1-np.abs(x)/(.42+.58*(1-y)/2), 0, 1)**1.4*.9, (255, 246, 214))

# ------------------------------------------------------------------ illustrations
def basket(empty=True):
    w = NT('wick'); co = w.coord(); s = w.n('ShaderNodeSeparateXYZ'); w.l(co, s.inputs[0]); an = w.math('ARCTAN2', s.outputs[0], s.outputs[1]); row = w.math('MULTIPLY', s.outputs[2], 34.0); q = w.math('SINE', w.math('ADD', w.math('MULTIPLY', an, 26.0), w.math('MULTIPLY', w.math('FLOOR', w.math('DIVIDE', row, 3.14159)), 3.14159))); h = w.math('MULTIPLY', q, w.math('ABSOLUTE', w.math('SINE', row)))
    w.base(w.ramp(w.math('ADD', w.math('MULTIPLY', h, .5), .5), [(.1, '#8A5426'), (.55, '#D09650'), (1, '#F0C27C')])).set(rough=.55, coat=.15); w.normal(w.bump(h, .9, .08)); wm = w.m; o = [revolve('bk', lambda V, P: (np.where(V < .5, (1.06+.34*V*2)*np.clip(V*2/.08, 0, 1)**.5, (1.0+.34*(2-V*2))), np.where(V < .5, -.9+1.15*V*2, .25-1.05*(V*2-1)), 0*P, 0*P), wm, 160, 120)]
    rp = lambda ph: [(1.40*math.sin(a), -1.40*math.cos(a), .26+.05*math.sin(a*22+ph)) for a in np.linspace(0, 6.283, 160)]; o += [tube('rr', rp(p), [.075]*2, wm, n=320, seg=10, cap=False) for p in (0, 3.14)]
    o += [tube('hd', [(-1.38, 0, .2), (-1.25, 0, 1.0), (0, 0, 1.62), (1.25, 0, 1.0), (1.38, 0, .2)], [.075]*2, wm, n=80, seg=14)]; return o
def illus():
    lm = lambda n: leaf_mat(n, '#2B8A3E', '#7CCB55', '#D6F0A0', ribw=.09)
    if 1:   # empty basket with one curious sprout
        start(); o = basket(); l1 = lm('a'); st = clay('ss', '#8FCB4E', '#CDEB8A', rough=.35, coat=.35); cl = cloth('cl', '#E2453C', '#FFFFFF', 'gingham', '#F09A94', 7); o.append(tube('s', [(0, .1, -.2), (.06, 0, .3), (-.02, -.05, .72)], [.06, .05, .04], st, n=20, seg=12))
        for k, a in enumerate((1.57, -1.57)): q = leaf('l', .55, .22, l1, loc=(-.02, -.05, .70), bend=.8, ruffle=.01, waves=2, cup=.35, seed=k); q.rotation_euler = (.6, 0, a); o.append(q)
        vs = []; N = 30
        for i in range(N+1):
            for j in range(N+1): u, v = -1+2*i/N, j/N; a = u*.62+.35; r = 1.36+.10*math.sin(min(1, v*3)*1.57)+.05*math.sin(u*9+v*2)*v; z = .33-.02*math.sin(v*3)-v*.72*(1-.45*abs(u)); vs.append((r*math.sin(a), -r*math.cos(a), z))
        idx = np.arange((N+1)**2).reshape(N+1, N+1); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); c = mesh('cl', vs, f, cl); c.modifiers.new('s', 'SOLIDIFY').thickness = .035; o.append(c); go('empty_mixes', 280, 240, 3, SMP, [x for x in o], z=.30, pitch=20) if False else None
        cam(180, 154, 1); go('empty_mixes', 180, 154, 4.667, SMP, o, z=.34, pitch=22)
    if 1:   # wilted sprout in a cracked pot next to a hose with a knot
        start(); pt = clay('tc', '#D9784A', '#E8935F', rough=.6, coat=.05, bump=.25); so = soil_mat(); o = [revolve('p', lambda V, P: (np.where(V < .78, (.52+.20*V)*np.clip(V/.03, 0, 1)**.5, np.where(V < .95, .80, .60)), -.85+1.15*np.minimum(V, .95), 0*P, 0*P), pt, 96, 90), ell('so', (0, 0, .18), (.62, .62, .10), so, noise=.1)]
        st = clay('ss', '#A9A04A', '#C9BC62', rough=.5); o.append(tube('s', [(0, 0, .2), (.02, 0, .75), (.22, -.05, 1.05), (.50, -.12, .88), (.60, -.16, .55)], [.055, .05, .045, .04, .03], st, n=60, seg=14)); lw = leaf_mat('w', '#8A8A34', '#C8B65A', '#E8DCA0', ribw=.10)
        for loc, r in (((.60, -.16, .56), (2.7, .2, .3)), ((.45, -.12, .92), (2.3, .9, .5)), ((.20, -.05, 1.04), (1.9, -.8, -.4))): q = leaf('l', .46, .17, lw, loc=loc, bend=.9, ruffle=.03, waves=3, cup=.6, seed=2); q.rotation_euler = r; o.append(q)
        hs = clay('hose', '#2FA38C', '#3FB89E', rough=.25, coat=.6, bump=0); o.append(tube('hs', [(-.2, 1.0, -.80), (-1.0, .5, -.80), (-.98, -.5, -.72), (-1.36, -.62, -.60), (-1.42, -.2, -.70), (-1.05, -.35, -.55), (-.86, -.8, -.78), (.2, -1.0, -.80), (1.0, -.7, -.78), (1.35, -.6, -.42)], [.085]*2, hs, n=220, seg=18)); br = metal('br', '#E9B44C'); o.append(tube('nz', [(1.33, -.6, -.45), (1.42, -.58, -.28), (1.48, -.57, -.14)], [.11, .085, .10], br, n=16, seg=20)); dm = NT('w'); dm.base('#58C4F5').set(rough=.05, coat=1, sss=.3); o.append(ell('dr', (1.52, -.62, .06), (.06, .06, .08), dm.m)); go('error_garden', 180, 154, 4.667, SMP, o, z=.12, pitch=14)
UP = .22
def page(name, items, seed, res=3, tint='#FFF6E6', unknown=False):
    """a diary page: thick paper seen from above, pressed leaves held by tape. items: (kind, x, z, size, angle, flip)"""
    start(); p = NT('paper'); n = p.noise(3, 5, .7); fib = p.noise(60, 3, .7); p.base(p.ramp(n, [(.3, tint), (.75, '#F3E2C2')])).set(rough=.95, spec=.1); p.normal(p.bump(p.math('ADD', p.math('MULTIPLY', n, 2.0), p.math('MULTIPLY', fib, .5)), .35, .03)); g = np.random.default_rng(seed); W, H = 1.36, 1.76; o = []; lay = [0]
    pts = []; N = 44
    for side in range(4):
        for i in range(N): t = -1+2*i/N; j = g.uniform(-.018, .018); pts.append(((t*W, 0, H+j), (W+j, 0, -t*H), (-t*W, 0, -H+j), (-W+j, 0, t*H))[side])
    b = mesh('pg', pts, [tuple(range(len(pts)))], p.m, smooth=False); b.modifiers.new('s', 'SOLIDIFY').thickness = .05; o.append(b)
    mats = {}
    def lf(kind, x, z, L, a, fl=1):
        y = -.055-.022*lay[0]; lay[0] += 1; R = (0, a, 0); q = []
        if kind in ('beet', 'pea', 'husk', 'onion', 'aub', 'chili'):
            c = dict(beet=('#2A5E3C', '#5C9A58', '#C04A72', .13, .36, .06), pea=('#5E9A48', '#9CC46C', '#DDEBAF', .09, .46, .02), husk=('#8AA050', '#C4C97C', '#EDEBB8', .05, .22, .03), onion=('#4F8F4C', '#8FBF68', '#DCECB0', .06, .10, .0), aub=('#4E6A44', '#86986A', '#B79AC8', .10, .42, .05), chili=('#3B7A40', '#7CB062', '#DCEFB0', .08, .28, .01))[kind]; m = mats.setdefault(kind, leaf_mat(kind, c[0], c[1], c[2], ribw=c[3], vein=.6, rough=.7, coat=.0, sss=.05)); l_ = leaf(kind, L, L*c[4], m, bend=0, ruffle=L*c[5], waves=4, cup=.05, thick=.02, seed=int(g.integers(99))); l_.scale = (fl, .22, 1); l_.location = (x, y, z); l_.rotation_euler = R; q = [l_, tube('st', [(x, y, z), (x-math.sin(a)*L*.22, y, z-math.cos(a)*L*.22)], [.022*L+.01, .02], clay('stm'+kind, c[2], c[2], rough=.7), n=8, seg=10)]
        elif kind == 'frond':
            m = mats.setdefault(kind, clay('fr', '#4F8F48', '#86B862', rough=.7, coat=0)); d = V3(math.sin(a), 0, math.cos(a)); s_ = V3(d.z, 0, -d.x); base = V3(x, y, z); q = [tube('f', [base-d*L*.2, base+d*L*.5+s_*L*.03, base+d*L], [.024, .018, .008], m, n=20, seg=8)]
            for i in range(11):
                t = .12+.80*i/11; c0 = base+d*L*t+s_*L*.03*math.sin(t*3.14); ln = L*.36*(1-t)**.6*(.5+t*.6)
                for sg in (-1, 1):
                    dd = (s_*sg*.8+d*.6).normalized(); q.append(tube('b', [c0, c0+dd*ln], [.012, .007], m, n=6, seg=6))
                    for w in np.linspace(.3, 1, 4): cc = c0+dd*ln*w; q += [ell('x', cc+(dd*.5+s_*sg2*.0+d*sg2*.8).normalized()*.035, (.018, .01, .042), m, rot=(0, math.atan2((dd*.5+d*sg2*.8).x, (dd*.5+d*sg2*.8).z), 0), seg=8) for sg2 in (-1, 1)]
        elif kind == 'tendril': m = mats.setdefault(kind, clay('td', '#5E9A48', '#8CBF60', rough=.7)); q = [tube('t', [(x+math.sin(a+t*1.0)*0+L*(t*.10)*math.cos(t*1.7+a), y, z+L*(t*.10)*math.sin(t*1.7+a)) for t in np.linspace(.3, 6.2, 30)], [.010, .018], m, n=120, seg=8)]
        elif kind == 'cap':
            m = mats.setdefault(kind, clay('cp', '#4FA8A0', '#86CEC0', rough=.8, coat=0)); f = mats.setdefault('fl', clay('cf', '#FFF6E2', '#FFF0D4', rough=.8)); st = mats.setdefault('stm', clay('cs', '#E8CFA8', '#F4E2C4', rough=.8)); R_ = Matrix.Rotation(a, 3, 'Y'); T = lambda u, v: V3(x, y, z)+R_ @ V3(u*L, 0, v*L); hs = [T(.5*math.cos(t), .46*math.sin(t)**.8) for t in np.linspace(0, math.pi, 30)]+[T(.4*math.cos(t), -.06*math.sin(t)) for t in np.linspace(math.pi, 0, 14)[1:-1]]; q = [mesh('c', hs, [tuple(range(len(hs)))], m, smooth=False), tube('s', [T(0, .0), T(.02, -.55)], [.09*L, .12*L], st, n=12, seg=14)]; q[0].modifiers.new('s', 'SOLIDIFY').thickness = .03; q[1].scale = (1, 1, 1); q += [ell('f', T(u, v)+V3(0, -.02, 0), (r*L, .012, r*L), f, seg=16) for u, v, r in ((-.22, .18, .06), (.05, .28, .075), (.26, .14, .05), (-.02, .08, .04))]
        elif kind == 'flower': pm = mats.setdefault('fp', clay('fp', '#F2B8C8', '#FFE1E8', rough=.8, coat=0)); q = daisy((x, y-.02, z), L*.5, pm, clay('fc', '#E8B84A', '#D9A238', rough=.9, bump=.6, scale=50), n=9)
        o.extend(q)
    tp = NT('tape'); tp.base('#FFFFFF').set(rough=.5, alpha=.72); cols = ['#FF9A3A', '#7FD3C4', '#F5C542', '#F28FB0']
    def tape(x, z, a, L=.34):
        m = NT('tp'); c = cols[int(g.integers(4))]; w = m.n('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 5; m.l(m.coord(), w.inputs[0]); m.base(m.ramp(w.outputs[1], [(.0, c), (.5, c), (.52, '#FFF3DC')], 'CONSTANT')).set(rough=.6, alpha=.88); b_ = rbox('tape', (x, -.27, z), (L*.75, .006, .10), m.m, .004, rot=(0, a, 0)); o.append(b_)
    if unknown:
        m = clay('ink', '#D8C39C', '#CDB58A', rough=.95, coat=0, bump=.1); L = 1.7; l_ = leaf('gh', L, .52, m, bend=0, ruffle=.04, waves=4, cup=.03, thick=.012, seed=3); l_.scale = (1, .12, 1); l_.location = (-.10, -.05, -.88); l_.rotation_euler = (0, .12, 0); o.append(l_); q = clay('q', '#B89B68', '#B89B68', rough=.9, bump=0); o.append(tube('qm', [(-.26, -.20, .32), (-.10, -.20, .58), (.20, -.20, .52), (.26, -.20, .24), (.02, -.20, .02), (.01, -.20, -.20)], [.062]*2, q, n=70, seg=14)); o.append(ell('qd', (.01, -.20, -.42), (.078, .05, .078), q))
    for it in items:
        if it[0] == 'tape': tape(it[1], it[2]+(.0 if name.endswith('greenhouse_3') else UP), it[3])
        else: lf(it[0], it[1], it[2]+(0 if name.endswith('greenhouse_3') else UP), *it[3:])
    cam(150, 190, res, 0, 0); s = bpy.context.scene
    # flat raking light
    for l_ in [x for x in s.objects if x.type == 'LIGHT']: bpy.data.objects.remove(l_)
    area('k', (-4, -5, 5), (0, 0, 0), 1.6, 560, '#FFF0DC'); area('f', (4, -6, 1), (0, 0, 0), 4, 190, '#DCEBFF'); go(name, 150, 190, res, SMP, o, 0, 0)
PAGES = {
 'morning_1': [('husk', .35, -1.15, 2.1, .32), ('frond', -.05, -1.0, 1.9, -.10), ('beet', -.45, -.95, 1.55, -.42), ('tape', -.30, -.80, .9), ('tape', .42, -.92, .3)],
 'morning_2': [('cap', .42, .35, 1.15, .18), ('aub', -.55, -.10, 1.25, -.30), ('onion', .10, -1.35, 1.9, .10), ('onion', -.10, -1.35, 1.7, -.14), ('tape', .0, -1.10, .1), ('tape', -.62, .0, .6)],
 'morning_3': [('beet', -.05, -.55, 1.75, .06), ('chili', -.62, -.95, .95, -.75), ('chili', .62, -.95, .95, .75), ('tendril', -.72, .95, .9, 0), ('tendril', .78, .90, .8, 2), ('tape', .0, -.75, 1.4)],
 'night_1': [('pea', -.35, -.70, .95, -.75), ('pea', .35, -.70, .95, .75), ('frond', .0, -1.1, 2.3, .0), ('tendril', -.75, .75, .9, 1), ('onion', .55, -1.35, 1.6, .28), ('tape', .05, -.95, .4)],
 'night_2': [('husk', -.40, -1.20, 2.3, -.18), ('husk', .15, -1.25, 1.9, .28), ('beet', .40, -1.0, 1.3, .50), ('flower', -.45, 1.10, .62, 0), ('tape', -.05, -1.0, -.4)],
 'night_3': [('cap', -.40, .45, 1.1, -.22), ('aub', .30, -.85, 1.5, .38), ('chili', -.25, -1.0, 1.1, -.50), ('chili', -.02, -1.0, 1.1, -.06), ('tape', .18, -.85, .7), ('tape', -.42, .0, 1.3)],
 'greenhouse_1': [('beet', .30, -.90, 1.6, .28), ('husk', -.35, -1.15, 2.2, -.24), ('aub', -.05, -.60, 1.3, -.02), ('tape', .05, -.72, -.2)],
 'greenhouse_2': [('frond', -.45, -1.1, 2.0, -.24), ('chili', .15, -.80, 1.35, .22), ('pea', .55, -.35, .85, .95), ('tendril', .55, 1.0, 1.1, 0), ('tendril', -.70, 1.15, .6, 2), ('tape', -.40, -.85, .5), ('tape', .35, -.70, -.5)],
 'greenhouse_3': [(k, .78*math.sin(a), .95*math.cos(a), L, a+1.15) for k, a, L in (('beet', 0, .95), ('pea', .80, .62), ('husk', 1.55, 1.0), ('chili', 2.3, .72), ('frond', 3.05, .95), ('aub', 3.85, .74), ('onion', 4.6, 1.0), ('chili', 5.4, .72))]+[('cap', .0, .10, .95, .0), ('tape', .0, -.62, .2)],
}
def diary(which=None):
    for i, (k, v) in enumerate(PAGES.items()):
        if which is None or k in which: page('diary_'+k, v, i+1, tint=('#FFF6E6' if k[0] == 'm' else '#F2ECE6' if k[0] == 'n' else '#FFEFF0'))
    if which is None or 'unknown' in which: page('diary_unknown', [], 40, tint='#F6E8CC', unknown=True)
    if which is None: 
        im = Image.open(f'{OUT}/diary_unknown.png')
def empty_diary(): pass
if __name__ == '__main__':
    what, SMP = sys.argv[1].split(','), int(sys.argv[2]); OUT = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/apps/Beetbox/design/assets'; PART = OUT+'/particles'; os.makedirs(PART, exist_ok=True)
    for w in what:
        if ':' in w: diary(w.split(':')[1].split('+'))
        else: globals()[w]()
