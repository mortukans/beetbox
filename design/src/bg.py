"""Layered garden scenes. usage: bg.py garden layers px_per_pt samples [outdir]
layers: sky,back,mid,bed,front,hole. Reference frame 402 x 874 pt; layers are rendered on x -24..426, y -40..884."""
import sys, json, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from chars2 import *
from PIL import Image, ImageFilter, ImageDraw
FX, FY, FW, FH = -24, -40, 450, 924
HOLES = [(56, 428), (152, 420), (250, 420), (346, 428), (76, 616), (201, 630), (326, 616)]; SB, SF = .72, .95
F_ = 1200.0; HZ = -155.0
YF = F_/53.0; HCAM = (627-HZ)*YF/F_
def cam_bed(res):
    s = bpy.context.scene; c = s.camera.data; c.type = 'PERSP'; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = F_/FH*24; c.shift_x = 0; cy = FY+FH/2; c.shift_y = -(cy-HZ)/FH
    s.camera.location = (0, 0, HCAM); s.camera.rotation_euler = (math.radians(90), 0, 0); c.clip_end = 400; s.render.resolution_x = int(FW*res); s.render.resolution_y = int(FH*res)
def G(x, y, z=0):
    """ground point under screen position (pt) in the bed scene"""
    Y = F_*(HCAM-z)/(y-HZ); return V3((x-201)*Y/F_, Y, z)
FB = 900.0; HB = 338.0; HC = 3.0
def cam_back(res):
    s = bpy.context.scene; c = s.camera.data; c.type = 'PERSP'; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = FB/FH*24; c.shift_y = -(FY+FH/2-HB)/FH
    s.camera.location = (0, 0, HC); s.camera.rotation_euler = (math.radians(90), 0, 0); c.clip_end = 900; s.render.resolution_x = int(FW*res); s.render.resolution_y = int(FH*res)
def P(x, y, Y): return V3((x-201)*Y/FB, Y, HC-(y-HB)*Y/FB)      # screen point at depth Y

BL = {
 'morning': dict(world=('#CFE4F5', '#FFE4C4', .75), sun=((-.55, .55, .62), 3.4, '#FFE6BF', .12), fill=((.6, .9, .5), 1.0, '#CFE2FF', .6), rim=((.7, -.75, .5), 1.6, '#FFD08A', .2)),
 'night': dict(world=('#36469E', '#1F2358', .55), sun=((.5, .6, .7), 1.25, '#A9BCFF', .25), fill=((-.6, .9, .4), .55, '#7C88E8', .7), rim=((.45, -.8, .6), 2.2, '#9FB6FF', .2)),
 'greenhouse': dict(world=('#6B4BC8', '#3A2A7C', .60), sun=((-.5, .7, .7), 1.6, '#FFC9EA', .3), fill=((.7, .8, .35), 1.2, '#6FE4FF', .6), rim=((-.6, -.8, .5), 1.8, '#FF6BC6', .3)),
}
def blights(g):
    L = BL[g]; lights(g)
    for o in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    w = bpy.context.scene.world.node_tree; r = [n for n in w.nodes if n.type == 'VALTORGB'][0]; r.color_ramp.elements[0].color = hexlin(L['world'][1]); r.color_ramp.elements[1].color = hexlin(L['world'][0]); w.nodes['Background'].inputs[1].default_value = L['world'][2]
    for k in ('sun', 'fill', 'rim'):
        d, e, c, an = L[k]; l = bpy.data.lights.new(k, 'SUN'); l.energy = e; l.color = hexlin(c)[:3]; l.angle = an; o = link(bpy.data.objects.new(k, l)); o.rotation_euler = V3(d[0], -d[1], d[2]).to_track_quat('Z', 'Y').to_euler()   # d points from the scene to the light, y towards the camera
def point(loc, e, col, r=.3):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = hexlin(col)[:3]; l.shadow_soft_size = r; o = link(bpy.data.objects.new('p', l)); o.location = loc; return o

def plank_mat(name, a, b, c, axis='X', scale=1.0):
    t = NT(name); mp = t.n('ShaderNodeMapping'); k = (.55, 7, 7) if axis == 'X' else (7, 7, .55); mp.inputs['Scale'].default_value = tuple(v*scale for v in k); t.l(t.coord(), mp.inputs[0]); n = t.noise(1.7, 6, .62, mp.outputs[0], dist=.6)
    info = t.n('ShaderNodeObjectInfo'); col = t.ramp(n, [(.28, c), (.5, b), (.72, a)]); col = t.mix(t.math('MULTIPLY', info.outputs['Random'], .28), col, c); t.base(col).set(rough=.62, coat=.12, coatr=.4); t.normal(t.bump(n, .45, .05)); return t.m
def soilm(g):
    a, b, c = dict(morning=('#3A2118', '#6B4230', '#8A5A41'), night=('#4A3440', '#84606A', '#A87C80'), greenhouse=('#4A2C4A', '#8A5880', '#AE7AA0'))[g]
    t = NT('bsoil'); n = t.noise(1.6, 6, .7); t.base(t.ramp(n, [(.28, a), (.55, b), (.78, c)])).set(rough=.95, spec=.18); t.normal(t.bump(t.noise(9, 6, .72), .9, .06)); return t.m
def clods(pts, mat, g, r=(.03, .12)):
    """many lumps as one mesh"""
    V, Fc, n0 = [], [], 0; th = np.linspace(0, np.pi, 6); ph = np.linspace(0, 2*np.pi, 8, endpoint=False); T, PP = np.meshgrid(th, ph, indexing='ij'); u = np.stack([np.sin(T)*np.cos(PP), np.sin(T)*np.sin(PP), np.cos(T)], -1).reshape(-1, 3); idx = np.arange(48).reshape(6, 8); f = np.stack([idx[:-1], idx[1:], np.roll(idx, -1, 1)[1:], np.roll(idx, -1, 1)[:-1]], -1).reshape(-1, 4)
    for p in pts:
        s = g.uniform(*r)*g.uniform(.6, 1); q = u*(1+.22*vnoise(u, 3, int(g.integers(999))))[:, None]*s*g.uniform(.7, 1.15, 3); a = g.uniform(0, 6.28); c, d = math.cos(a), math.sin(a); q = np.stack([q[:, 0]*c-q[:, 1]*d, q[:, 0]*d+q[:, 1]*c, q[:, 2]], -1)+np.array(p); V.append(q); Fc.append(f+n0); n0 += len(u)
    return mesh('clods', np.vstack(V), np.vstack(Fc), mat)

# ------------------------------------------------------------------ bed
def hf(x, y):
    p = np.stack([x, y, 0*x], -1); return .16*vnoise(p, 1.1, 5)+.10*vnoise(p, 2.6, 6)+.05*vnoise(p, 6.0, 7)+.025*vnoise(p, 13, 8)
def bed(g):
    wm = dict(morning=('#D9A46A', '#B87B45', '#8A5730'), night=('#7A6484', '#5C4968', '#3E3150'), greenhouse=('#8E6BB8', '#6A4A98', '#46306E'))[g]
    top, bot = 372, 694; o = []; A0, A1 = G(0, top), G(0, bot); x0, x1 = -8.4, 8.4; ys = np.linspace(A1.y-.1, A0.y+.1, 190); xs = np.linspace(x0, x1, 230); X, Y = np.meshgrid(xs, ys); Z = hf(X, Y)-.05
    sm = soilm(g); idx = np.arange(X.size).reshape(X.shape); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); o.append(mesh('soil', np.stack([X, Y, Z], -1).reshape(-1, 3), f, sm))
    r = np.random.default_rng(4); pts = []
    for k in range(1500): x, y = r.uniform(x0, x1), r.uniform(A1.y, A0.y); pts.append((x, y, float(hf(np.array(x), np.array(y)))-.03))
    o.append(clods(pts, sm, r, (.03, .13)))
    # pebbles, straw, little weeds
    pb = clay('peb', '#B7A99A', '#DCD2C4', rough=.6, coat=.05); st = clay('strawb', '#E3B95C', '#F5DA8E', rough=.6, coat=.05)
    for k in range(34): x, y = r.uniform(-7, 7), r.uniform(A1.y+.4, A0.y-.3); s = r.uniform(.07, .14); o.append(ell('pb', (x, y, float(hf(np.array(x), np.array(y)))+.02), (s*1.2, s, s*.7), pb, seg=18, noise=.12, seed=k, rot=(0, 0, r.uniform(0, 3))))
    for k in range(46): x, y = r.uniform(-7, 7), r.uniform(A1.y+.3, A0.y-.3); a = r.uniform(0, 3.14); z = float(hf(np.array(x), np.array(y)))+.07; d = V3(math.cos(a), math.sin(a), r.uniform(-.1, .2))*r.uniform(.12, .3); o.append(tube('sw', [V3(x, y, z)-d, V3(x, y, z+.03), V3(x, y, z)+d], [.020]*2, st, n=8, seg=8))
    lm = leaf_mat('weed', '#2E8B45' if g != 'greenhouse' else '#1E8A7A', '#9ADB5E' if g != 'greenhouse' else '#6EE0B0', '#E3F7B0', ribw=.08)
    for x, y in ((101, 497), (201, 505), (303, 498), (12, 540), (392, 535), (143, 560), (262, 566), (28, 662), (150, 676), (258, 672), (384, 668)):
        c = G(x+r.uniform(-5, 5), y); n = int(r.integers(2, 5))
        for q in range(n): a = 6.28*q/n+r.uniform(0, 1); l_ = leaf('w', r.uniform(.34, .6), r.uniform(.11, .17), lm, loc=c+V3(0, 0, .03), ruffle=.012, waves=2, bend=1.1, cup=.3, seed=q); l_.rotation_euler = (.35, 0, a); o.append(l_)
    # worm says hello
    wmm = clay('worm', '#F08A8A', '#F7A8A0', rough=.3, coat=.5); c = G(300, 548); o.append(tube('worm', [c+V3(-.35, 0, -.1), c+V3(-.22, 0, .22), c+V3(0, 0, .30), c+V3(.16, 0, .05), c+V3(.30, 0, .10), c+V3(.40, -.05, .38)], [.085, .09, .09, .09, .09, .075], wmm, n=70, seg=16)); e = c+V3(.40, -.13, .40)
    dk = clay('wd', '#2A0A12', '#2A0A12', bump=0, rough=.2); o += [ell('we', e+V3(-.035, 0, .02), .02, dk, seg=12), ell('we', e+V3(.035, 0, .02), .02, dk, seg=12)]
    if g == 'night':
        for sx, sy, e in ((40, 560, 170), (362, 560, 170), (201, 470, 110)): point(G(sx, sy)+V3(0, -.6, 2.2), e, '#FFB565', .5)
    if g == 'greenhouse':
        for sx, sy, e, c in ((60, 540, 150, '#FF5CC8'), (345, 540, 150, '#35E6E0')): point(G(sx, sy)+V3(0, -.6, 2.4), e, c, .6)
    # frame: back board and the two sides
    pm = plank_mat('pl', *wm); yb = A0.y; w = 9.2
    for k in range(-1, 2): o.append(rbox('bb', (0, yb+.28, .12+.52*k), (w, .16, .25), pm, .06))
    pmz = plank_mat('plz', *wm, axis='Z')
    for s_ in (-1, 1):
        for q in (.96,): p = G(201+s_*192, top+4); o.append(rbox('post', (p.x, yb+.02, .38), (.24, .24, .86), pmz, .08))
    return o

def front(g):
    wm = dict(morning=('#DDA86D', '#BC7F48', '#8E5A32'), night=('#7F698A', '#604C6D', '#413354'), greenhouse=('#9270BE', '#6E4D9D', '#483272'))[g]; pm = plank_mat('pf', *wm); pmz = plank_mat('pfz', *wm, axis='Z'); o = []; y = G(0, 700).y
    for k, (zc, hh) in enumerate(((.10, .42), (-1.02, .62))): o.append(rbox('fb%d' % k, (0, y-.1*k*0, zc), (9.4, .22, hh), pm, .08))
    for sx in (18, 384): p = G(sx, 700); o.append(rbox('fpost', (p.x, y-.22, -.30), (.34, .26, 1.0), pmz, .10)); o.append(ell('cap', (p.x, y-.22, .72), (.30, .26, .10), pmz)); nail = metal('nail', '#C9CFD4', .35); o += [ell('n', (p.x, y-.50, z), (.06, .04, .06), nail, seg=16) for z in (.35, -.25, -.85)]
    # ground in front, seen only as a dark lawn behind the seed tray
    gm = NT('lawn'); n = gm.noise(1.2, 5, .7); c = dict(morning=('#3E8F3C', '#7CC24E'), night=('#1C3A4A', '#2E5A5E'), greenhouse=('#35246E', '#553C9A'))[g]; gm.base(gm.ramp(n, [(.3, c[0]), (.7, c[1])])).set(rough=.9); gm.normal(gm.bump(gm.noise(14, 4), .8, .05)); zz = -1.25
    o.append(rbox('lawn', (0, 0, zz-.5), (14, y-.2, .5), gm.m, .01)); r = np.random.default_rng(8)
    bl = leaf_mat('blade', *(dict(morning=('#2F8A3A', '#9ADB56', '#C9F08A'), night=('#1F4A5C', '#4B8A84', '#8AC8B8'), greenhouse=('#4A2F98', '#9A6BE0', '#E0B0FF'))[g]), ribw=.06)
    if g != 'greenhouse':
        for k in range(150):
            sx = r.uniform(-20, 420); d = r.uniform(.3, 2.6); p = G(sx, 700); p = V3(p.x, y-d, zz); l_ = leaf('gr', r.uniform(.5, 1.0), .06, bl, loc=p, ruffle=0, bend=r.uniform(.2, .9), cup=.3, thick=.012, seed=k, nu=5, nv=12); l_.rotation_euler = (0, 0, r.uniform(0, 6.28)); o.append(l_)
    # corner plants that frame the picture
    big = leaf_mat('big', *(dict(morning=('#1F7A3C', '#6CC552', '#D6F0A0'), night=('#1B4560', '#3E8A8E', '#9FE0D0'), greenhouse=('#176E78', '#38C6B0', '#C8FFF0'))[g]), ribw=.07)
    for sx, sg in ((2, 1), (404, -1)):
        p = G(sx, 700); p = V3(p.x, y-.95, zz+.1)
        for q, (ln, wd, a, lean) in enumerate(((2.3, .42, .3, .10), (1.9, .40, 1.2, .25), (1.7, .38, -.6, .30), (1.4, .34, 2.0, .5), (1.2, .30, -1.4, .55))): l_ = leaf('bg', ln, wd, big, loc=p, ruffle=.03, waves=3, bend=.75, cup=.35, seed=q); l_.rotation_euler = (lean, 0, sg*a); o.append(l_)
    if g == 'morning':
        pt, co = clay('pt', '#FFFDF6', '#FFF1E0', rough=.5, coat=0), clay('dc', '#FFC21F', '#FFB000', bump=.6, scale=60)
        for sx, z, r_ in ((26, .15, .34), (52, -.35, .27), (380, .05, .32), (352, -.45, .26)): p = G(sx, 700); q = V3(p.x, y-1.25, z); o += daisy(q, r_, pt, co, rot=(-.35, .1, r_)); o.append(tube('ds', [q+V3(0, .04, 0), V3(p.x+.05, y-1.2, z-.7), V3(p.x, y-1.1, zz)], [.035, .045], big, n=16, seg=10))
    elif g == 'night':
        for sx, z in ((36, .42), (372, .35)): p = G(sx, 700); o += lantern((p.x, y-1.0, z-.55), .52, glow_mat('ln', '#FFB13E', 5, '#FFF0BE'), metal('lm', '#C99A4A', .35)); point((p.x, y-1.7, z-.4), 120, '#FFB055', .3)
    else:
        for z, c in ((.58, '#22F0E2'), (-.34, '#FF4FC3')): o.append(tube('neon', [(-9, y-.30, z), (9, y-.30, z)], [.055]*2, glow_mat('nn'+c, c, 3), n=8, seg=14))
        point((0, y-1.4, .6), 160, '#35E6E0', .6); point((-3, y-1.2, -.6), 120, '#FF5CC8', .6)
    return o

def hole(g):
    """mound with a pit, own little stage: returns back objects, front objects"""
    sm = soilm(g); c = V3(0, G(0, 627).y, 0); r = np.random.default_rng(3); R0, RT = 1.12, .36
    def fn(V, P): a = V*2*np.pi; n = .05*np.sin(P*5+1)+.04*np.sin(P*9+2)+.03*np.sin(P*17); rr = R0+n+(RT*1.35*np.cos(a)); z = .02+(RT*.95+n*.6)*np.sin(a)*np.where(np.sin(a) > 0, 1, .4); return rr, z, 0*P, 0*P
    t = torus('mound', fn, sm, None, 220, 40); t.location = c; o = [t]; pts = []
    for k in range(420): a = r.uniform(0, 6.28); q = r.uniform(-1, 1); rr = R0+q*RT*1.5; pts.append((c.x+rr*math.sin(a), c.y-rr*math.cos(a), .0+RT*.95*math.sqrt(max(0, 1-min(1, q*q)))-.02))
    o.append(clods(pts, sm, r, (.03, .10)))
    if g == 'night': point(c+V3(-1.5, -1.2, 2.4), 130, '#FFB565', .5); point(c+V3(2.2, .8, 2.4), 70, '#FFB565', .5)
    if g == 'greenhouse': point(c+V3(-2, -.8, 2.4), 130, '#FF5CC8', .6); point(c+V3(2, -.8, 2.4), 130, '#35E6E0', .6)
    pit = NT('pit'); pit.base('#150A0A').set(rough=1, spec=0); d = ell('pit', c+V3(0, 0, .015), (1.0, 1.0, .02), pit.m); return o, [d], c

# ------------------------------------------------------------------ scenery helpers
def cloud(x, y, w, Y, mat, seed):
    r = np.random.default_rng(seed); o = []; k = Y/FB; n = 9
    for i in range(n):
        u = -1+2*i/(n-1); h = (1-u*u)**.5; rr = w*(.17+.15*h)*r.uniform(.85, 1.15); o.append(ell('cl', P(x+u*w*.80, y-rr*.42*h-r.uniform(0, 1)*w*.10*h, Y+r.uniform(-2, 2)), (rr*k, rr*k*.8, rr*k*.82), mat, seg=40, noise=.05, seed=i))
    return o
def hill(pts, Y, mat, depth=30, base=430):
    """rolling hill: crest line through screen points"""
    xs = np.linspace(-60, 462, 140); xp, yp = zip(*pts); c = np.interp(xs, xp, yp); from scipy.ndimage import gaussian_filter1d as gf; c = gf(c, 9); V_ = []; nv = 26
    for x, y in zip(xs, c):
        for j in range(nv): t = j/(nv-1); a = t*math.pi/2; q = P(x, y+(base-y)*(1-math.cos(a)), Y); V_.append((q.x, Y+depth*(.5-math.sin(a)*.5), q.z))
    V_ = np.array(V_); V_[:, 2] += .012*Y*vnoise(V_, 9/Y*3, 3)*.3; idx = np.arange(len(V_)).reshape(-1, nv); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); return mesh('hill', V_, f, mat)
def field(name, a, b, stripe=None, sc=.25):
    t = NT(name); c = t.ramp(t.noise(sc, 4), [(.3, a), (.7, b)])
    if stripe: w = t.n('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = sc*.55; w.inputs['Distortion'].default_value = 1.2; t.l(t.coord(), w.inputs[0]); c = t.mix(t.math('MULTIPLY', t.ramp(w.outputs[1], [(.4, 0.0), (.6, 1.0)]), .55), c, stripe)
    t.base(c).set(rough=.8, sheen=.2); t.normal(t.bump(t.noise(sc*14, 4), .5, .15)); return t.m
def tree(x, y, s, Y, mats, seed, trunk):
    """ball tree: clustered clay foliage, base at screen y, size s pt"""
    r = np.random.default_rng(seed); k = Y/FB; o = [tube('tr', [P(x, y, Y), P(x+r.uniform(-1, 1), y-s*.55, Y)], [s*.055*k, s*.04*k], trunk, n=10, seg=12)]
    for i in range(16): a = r.uniform(0, 6.28); q = r.uniform(0, 1)**.6; o.append(ell('fo', P(x+math.cos(a)*q*s*.30, y-s*.72+math.sin(a)*q*s*.26, Y+r.uniform(-1, 1)*s*.2*k), (s*.20*k*r.uniform(.8, 1.15),)*3, mats[i % len(mats)], noise=.10, seed=i, seg=28))
    return o
def shed(x, y, w, Y, g):
    k = Y/FB; h = w*.72; o = []; lit = g == 'night'
    a, b, c = dict(morning=('#F2B28A', '#DE8E62', '#B5663E'), night=('#5E5A94', '#4A4680', '#343162'), greenhouse=('#5E5A94',)*3)[g]; pm = plank_mat('sh', a, b, c, 'Z', .35)
    n = 7
    for i in range(n): q = P(x-w/2+w*(i+.5)/n, y-h/2, Y); o.append(rbox('sp', q, (w/n*.49*k, .5, h/2*k), pm, .12))
    rf = plank_mat('rf', *(('#3FA7A0', '#2E8C8A', '#1E6A70') if g == 'morning' else ('#4A4C92', '#383A7C', '#282A60')), 'X', .35)
    for s_ in (-1, 1):
        for j in range(5): t = (j+.5)/5; q = P(x+s_*(w*.60*(1-t)), y-h-w*.36*t+3, Y-1.0-.25*j); b_ = rbox('rp', q, (w*.092*k, 1.2, w*.022*k), rf, .1); b_.rotation_euler = (0, s_*.54, 0); b_.scale = (1.05, 1, 1); o.append(b_)
    tri = mesh('gable', [P(x-w*.5, y-h+1, Y-.3), P(x+w*.5, y-h+1, Y-.3), P(x, y-h-w*.31, Y-.3)], [(0, 1, 2)], pm); o.append(tri)
    q = P(x+w*.2, y-h*.56, Y-.7); fr = clay('wf', '#FFF3DC', '#FFE9C8') if g == 'morning' else clay('wf', '#8A86C8', '#7A76B8'); gl = glow_mat('win', '#FFB13E', 3.2, '#FFE9A8') if lit else plastic('win', '#8FD3E8'); o += [ell('win', q, (w*.13*k, .3, w*.13*k), gl), tube('wr', [q+V3(math.cos(t)*w*.14*k, -.3, math.sin(t)*w*.14*k) for t in np.linspace(0, 6.28, 40)], [w*.02*k]*2, fr, n=80, seg=12, cap=False), rbox('wb', q+V3(0, -.35, 0), (w*.012*k, .1, w*.13*k), fr, .02), rbox('wb', q+V3(0, -.35, 0), (w*.13*k, .1, w*.012*k), fr, .02)]
    d = P(x-w*.20, y-h*.36, Y-.7); dm = plank_mat('door', *(('#3E9FC0', '#2F86AA', '#1F6688') if g == 'morning' else ('#3A3C86', '#2E3072', '#222458')), 'Z', .4); o.append(rbox('door', d, (w*.13*k, .2, h*.36*k), dm, .1)); o.append(ell('knob', d+V3(w*.09*k, -.4, 0), w*.016*k, metal('kn', '#E9B44C')))
    if lit: point(q+V3(0, -3, 0), 900, '#FFB055', 1)
    return o
def sunflower(x, y, h, r, Y, seed, night=False):
    k = Y/FB; g = np.random.default_rng(seed); o = []; st = clay('sfs', '#4E9A3E' if not night else '#2E5E6A', '#6CB84A' if not night else '#3E7A7E', rough=.5); top = P(x+g.uniform(-3, 3), y-h, Y); o.append(tube('ss', [P(x, y, Y), P(x+g.uniform(-3, 3), y-h*.5, Y), top], [.028*h*k, .022*h*k], st, n=20, seg=10))
    pe = clay('sfp', '#FFB81C' if not night else '#8A7AC0', '#FFD23E' if not night else '#A898DA', rough=.45); co = clay('sfc', '#6A3A1A' if not night else '#3A2E60', '#8A5228' if not night else '#4A3C78', rough=.8, bump=1.0, scale=26/k/4); e = link(bpy.data.objects.new('sf', None)); e.location = top+V3(0, -.3, 0); e.rotation_euler = (g.uniform(-.1, .3), g.uniform(-.2, .2), g.uniform(-.35, .35)); e.scale = (r*k,)*3
    for ring_, n, off in ((.70, 15, 0), (.60, 15, .2)):
        for i in range(n): a = 6.283*i/n+off; o.append(ell('sp', (math.cos(a)*ring_, .06*(off > 0), math.sin(a)*ring_), (.34, .05, .12), pe, rot=(0, -a, 0), seg=18, parent=e))
    o.append(ell('sc', (0, -.06, 0), (.44, .16, .44), co, parent=e))
    lm = leaf_mat('sfl', '#2E7F3A' if not night else '#1E4A5E', '#7CC552' if not night else '#3E7E86', '#CFEB90' if not night else '#8AC8C8', ribw=.08)
    for s_, q in ((-1, .38), (1, .55)): l_ = leaf('sl', h*.34*k, h*.11*k, lm, loc=P(x, y-h*q, Y), bend=.8, ruffle=.02*h*k*.2, thick=.03*k, cup=.3); l_.rotation_euler = (.0, s_*1.05, 0); o.append(l_)
    return o
def fence(y0, y1, Y, mat, step=27, seed=1):
    r = np.random.default_rng(seed); k = Y/FB; o = []
    for i, x in enumerate(np.arange(-30, 436, step)):
        h = (y1-y0)*r.uniform(.94, 1.06); a = P(x, y1, Y); w = step*.34*k; hh = h*k; b = mesh('pk', [(sx*w, sy*.16, z) for sy in (-1, 1) for sx, z in ((-1, 0), (1, 0), (1, hh*.86), (0, hh), (-1, hh*.86))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], mat, smooth=False); m = b.modifiers.new('b', 'BEVEL'); m.width = .05; m.segments = 3; b.location = a; b.rotation_euler = (0, r.uniform(-.035, .035), 0); o.append(b)
    for f in (.32, .70): q = P(201, y1-(y1-y0)*f, Y+.3); o.append(rbox('rail', q, (260*k, .12, 3.6*k), mat, .05))
    return o
def bulbs(pts, Y, cols, wire, n=13, sag=16, e=2.6):
    o = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        c = []
        for t in np.linspace(0, 1, 24): c.append(P(xa+(xb-xa)*t, ya+(yb-ya)*t+sag*4*t*(1-t), Y))
        o.append(tube('wire', c, [.8*Y/FB]*2, wire, n=60, seg=6))
        m = max(2, int(abs(xb-xa)/26))
        for i in range(m): t = (i+.5)/m; q = P(xa+(xb-xa)*t, ya+(yb-ya)*t+sag*4*t*(1-t)+6, Y); k = Y/FB; o.append(ell('bl', q, (4.0*k, 4.0*k, 5.2*k), cols[i % len(cols)], seg=24)); o.append(ell('bs', q+V3(0, 0, 5.4*k), (2.3*k, 2.3*k, 2.2*k), wire, seg=12))
    return o
def pot(x, y, w, Y, mat):
    k = Y/FB*w; q = P(x, y, Y); e = link(bpy.data.objects.new('pot', None)); e.location = q; e.scale = (k,)*3
    return [revolve('pot', lambda V, P_: (np.where(V < .72, .32+.13*V/.72, np.where(V < .97, .52, .44)), .8*np.minimum(V, .97), 0*P_, 0*P_), mat, 64, 60, e)], q+V3(0, 0, .72*k)

def sky_img(g, res):
    H = int(FH*res); W = int(FW*res); y = np.linspace(FY, FY+FH, H); st = dict(morning=[(-40, '#7CC4EC'), (90, '#A9DCF2'), (190, '#FFE9C6'), (270, '#FFD39A'), (340, '#FFC68A'), (884, '#FFC68A')], night=[(-40, '#10133A'), (120, '#1C2258'), (250, '#33408E'), (330, '#5663B8'), (884, '#5663B8')], greenhouse=[(-40, '#2A1C66'), (120, '#5A3BB0'), (220, '#A24FC8'), (300, '#FF7EB6'), (350, '#FFB38A'), (884, '#FFB38A')])[g]
    a = np.stack([np.interp(y, [s[0] for s in st], [int(s[1][i:i+2], 16) for s in st]) for i in (1, 3, 5)], -1)[:, None].repeat(W, 1); X = np.linspace(FX, FX+FW, W)[None]; Y = y[:, None]
    def gl(cx, cy, r, col, amt): 
        nonlocal a; m = np.exp(-(((X-cx)**2+(Y-cy)**2)/r**2))[..., None]*amt; a = a*(1-m)+np.array([int(col[i:i+2], 16) for i in (1, 3, 5)])*m
    if g == 'morning': gl(318, 232, 130, '#FFF6D8', .85); gl(318, 232, 46, '#FFFFFF', .9)
    if g == 'night': gl(300, 150, 170, '#7E8CF0', .55); gl(300, 150, 80, '#C8D0FF', .45)
    if g == 'greenhouse': gl(201, 290, 190, '#FFD6A0', .6)
    r = np.random.default_rng(5); a = a+r.uniform(-1.6, 1.6, a.shape[:2])[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    if g != 'morning':
        d = Image.new('RGBA', im.size); dr = ImageDraw.Draw(d)
        for k in range(150 if g == 'night' else 60):
            x, yy = r.uniform(0, W), r.uniform(0, (250 if g == 'night' else 170)*res); s = r.uniform(.35, 1.15)*res*(1.5 if r.random() < .08 else 1); al = int(r.uniform(90, 245)); dr.ellipse((x-s, yy-s, x+s, yy+s), fill=(255, 246, 224, al))
        im = Image.alpha_composite(im, d.filter(ImageFilter.GaussianBlur(.35*res)))
    return im
def sky_obj(g):
    if g == 'morning':
        m = NT('cloud'); m.base('#FFFFFF').set(rough=.9, sss=.4, ssc=2, ssr=(1, .8, .6)); return cloud(86, 128, 76, 120, m.m, 1)+cloud(352, 96, 52, 130, m.m, 2)+cloud(232, 176, 38, 140, m.m, 3)+cloud(8, 214, 44, 140, m.m, 5)
    if g == 'night':
        t = NT('moon'); n = t.noise(.12, 4); vo = t.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .20; t.l(t.coord(), vo.inputs[0]); t.base(t.ramp(vo.outputs[0], [(.10, '#A99C8E'), (.34, '#FFF3D2')])).set(rough=.8, em=.30, emc='#FFE9BE'); cr = t.ramp(vo.outputs[0], [(.0, 0.0), (.22, .15), (.30, 1.0), (.36, .8)]); t.normal(t.bump(cr, .9, .8)); k = 120/FB
        m = NT('nc'); m.base('#A9B2E8').set(rough=.9, sss=.3, ssc=2); return [ell('moon', P(300, 150, 120), 44*k, t.m, seg=96)]+cloud(236, 196, 58, 100, m.m, 3)+cloud(60, 140, 44, 130, m.m, 4)+cloud(372, 232, 46, 110, m.m, 6)
    m = NT('gc'); m.base('#E9A8E0').set(rough=.9, sss=.3, ssc=2); sun = emit('gsun', '#FFE2A8', 1.0); k = 200/FB
    return cloud(80, 180, 54, 120, m.m, 2)+cloud(330, 206, 60, 120, m.m, 4)+cloud(210, 120, 40, 130, m.m, 7)
def back_obj(g):
    if g == 'morning':
        o = [hill([(-60, 262), (40, 236), (130, 262), (240, 240), (340, 262), (460, 240)], 150, field('h1', '#8FCB9A', '#B5DDA0', None, .06)), hill([(-60, 280), (80, 296), (200, 268), (330, 286), (460, 262)], 110, field('h2', '#6FBF63', '#A2D66A', '#58AC58', .10)), hill([(-60, 318), (90, 304), (210, 322), (330, 306), (460, 318)], 70, field('h3', '#5DB650', '#8ED25C', None, .2))]
        tr = clay('trk', '#8A5A36', '#6E4428'); f1 = [clay('fa', '#3F9E4B', '#5FBC54', rough=.7, bump=.6, scale=2), clay('fb', '#56B04E', '#86CE5E', rough=.7, bump=.6, scale=2)]
        for i, (x, y, s) in enumerate(((22, 292, 44), (50, 298, 34), (268, 286, 32), (292, 290, 42), (384, 288, 50))): o += tree(x, y, s, 85, f1, i, tr)
        return o+shed(130, 322, 88, 56, g)
    if g == 'night':
        o = [hill([(-60, 262), (60, 240), (170, 266), (280, 244), (460, 262)], 150, field('h1', '#3B4796', '#4A57A8', None, .06)), hill([(-60, 284), (80, 300), (200, 276), (330, 292), (460, 272)], 110, field('h2', '#27377A', '#35468C', '#22306E', .10)), hill([(-60, 318), (90, 306), (210, 322), (330, 308), (460, 318)], 70, field('h3', '#1F2F66', '#2B4076', None, .2))]
        tr = clay('trk', '#3A3560', '#2E2A50'); f1 = [clay('fa', '#1F3F70', '#2B5480', rough=.7, bump=.6, scale=2), clay('fb', '#284C7C', '#356590', rough=.7, bump=.6, scale=2)]
        for i, (x, y, s) in enumerate(((22, 292, 48), (52, 298, 34), (250, 288, 30), (384, 290, 54), (350, 294, 36))): o += tree(x, y, s, 85, f1, i, tr)
        return o+shed(130, 322, 88, 56, g)
    # greenhouse: the glass vault
    fr = plastic('fr', '#EAD9FF'); fr2 = plastic('fr2', '#B79AF0'); Y = 40; k = Y/FB; o = [hill([(-60, 300), (90, 286), (210, 304), (330, 288), (460, 302)], 110, field('h2', '#6A3FA8', '#8A55C0', None, .1))]
    def arch(Y_, w, topy, r, m): q = [P(201+w*math.cos(t), 330-(330-topy)*math.sin(t)**.86, Y_) for t in np.linspace(math.pi, 0, 41)]; return tube('arch', [P(201-w, 420, Y_)]+q+[P(201+w, 420, Y_)], [r*Y_/FB]*2, m, n=140, seg=16)
    for Y_, w, ty, r in ((70, 150, 176, 2.2), (54, 182, 128, 2.8), (42, 226, 66, 3.8)): o.append(arch(Y_, w, ty, r, fr if Y_ < 60 else fr2))
    for a in np.linspace(.26, math.pi-.26, 8): o.append(tube('rib', [P(201+w*math.cos(a), 330-(330-ty)*math.sin(a)**.86, Y_) for Y_, w, ty in ((42, 226, 66), (54, 182, 128), (70, 150, 176))], [.10, .12, .14], fr2, n=30, seg=10))
    for x in (-3, 1): pass
    for x in np.linspace(66, 336, 7): o.append(tube('mull', [P(x, 340, 70), P(x, 330-(330-176)*math.sqrt(max(0, 1-((x-201)/150)**2))**.86, 70)], [1.3*70/FB]*2, fr2, n=8, seg=10))
    for yy in (238, 290): w_ = 150*math.sqrt(max(0, 1-((330-yy)/154)**2)); o.append(tube('tran', [P(201-w_, yy, 70), P(201+w_, yy, 70)], [1.3*70/FB]*2, fr2, n=8, seg=10))
    for c, Y_, w, ty in (('#FF4FC3', 53, 176, 134), ('#22F0E2', 41, 218, 74)): o.append(arch(Y_, w, ty, 1.3, glow_mat('na'+c, c, 3)))
    return o
def mid_obj(g):
    o = []; r = np.random.default_rng(2)
    if g in ('morning', 'night'):
        n = g == 'night'; fm = clay('fw', *(('#FFF8EA', '#FFEFD6') if not n else ('#7E88D0', '#6A74C0')), rough=.6, coat=.1, bump=.3); gm = field('gmid', *(('#4FAE48', '#86CE56') if not n else ('#1C3560', '#28486E')), None, .6)
        o.append(hill([(-60, 356), (120, 352), (260, 356), (460, 352)], 34, gm, 12, 470)); o += fence(318, 372, 30, fm)
        # bean teepee with vines
        pl = wood_mat('pole', '#C98F52', '#8A5A30') if not n else wood_mat('pole', '#5E5688', '#463F6E'); Y = 27; vm = leaf_mat('vine', *(('#2B8A3E', '#7CCB55', '#D6F0A0') if not n else ('#1D4A66', '#3F8690', '#A0DCD8')), ribw=.08); ap = (346, 206); red = clay('bf', '#FF5A4A' if not n else '#B06AC8', '#FF7A5A' if not n else '#C084D8', rough=.4)
        for j, xb in enumerate((302, 330, 362, 392)):
            a, b = P(xb, 380, Y+(j % 2)), P(ap[0]+(ap[0]-xb)*.18, ap[1]-10, Y); o.append(tube('pole', [a, b], [1.9*Y/FB]*2, pl, n=10, seg=10)); path = [a.lerp(b, t)+V3(math.sin(t*26+j)*.14, -math.cos(t*26+j)*.14, 0) for t in np.linspace(0, .9, 60)]; o.append(tube('vn', path, [.045]*2, vm, n=120, seg=8))
            for i in range(17): t = r.uniform(.02, .9); q = a.lerp(b, t); s_ = r.choice([-1, 1]); l_ = leaf('vl', r.uniform(.38, .62), r.uniform(.17, .25), vm, loc=q+V3(0, -.15, 0), ruffle=.01, waves=2, bend=.6, cup=.3, seed=i, nu=13, nv=20); l_.rotation_euler = (r.uniform(-.3, .5), s_*r.uniform(.7, 1.9), r.uniform(-.5, .5)); o.append(l_)
            for i in range(3): q = a.lerp(b, r.uniform(.2, .85)); o.append(ell('bfl', q+V3(r.uniform(-.25, .25), -.35, 0), (.11, .08, .12), red, seg=16, noise=.1))
        for i, (x, h, rr) in enumerate(((22, 128, 21), (56, 96, 17), (86, 72, 13), (258, 74, 13))): o += sunflower(x, 376, h, rr, 26-i*.4, i, n)
        # birdhouse on a stick
        q = P(196, 268, 28); k = 28/FB; bh = clay('bh', '#FF8A5C' if not n else '#7A6AC8', '#FF7A48' if not n else '#6A5AB8', rough=.5); o += [tube('bp', [P(196, 380, 28), P(196, 282, 28)], [2.2*k]*2, pl, n=6, seg=10), rbox('bh', q, (13*k, 10*k, 13*k), bh, .08), ell('bo', q+V3(0, -10.4*k, 1*k), (4.4*k, .6*k, 4.4*k), inside_mat('bi')), tube('bpe', [q+V3(0, -9*k, -7*k), q+V3(0, -15*k, -7*k)], [1.2*k]*2, pl, n=6, seg=8)]
        for s_ in (-1, 1): b_ = rbox('br', q+V3(s_*8.4*k, 0, 16*k), (12.5*k, 13*k, 1.7*k), clay('brf', '#3FA7A0' if not n else '#3A3C86', '#3FA7A0' if not n else '#3A3C86'), .04); b_.rotation_euler = (0, s_*.72, 0); o.append(b_)
        if n:
            o += bulbs([(-26, 190), (236, 176), (430, 204)], 24, [glow_mat('b1', '#FFB13E', 3.2, '#FFEFC0'), glow_mat('b2', '#FF8A4D', 3.0, '#FFE0B8')], clay('wi', '#1B1F4B', '#1B1F4B'), sag=24)
            for x in (236,): o.append(tube('bpole', [P(x, 384, 24), P(x, 170, 24)], [1.9*24/FB]*2, pl, n=8, seg=10))
        else:
            wr = clay('wi', '#FFFFFF', '#FFF4E0'); cs = [cloth('pn%d' % i, c, c) for i, c in enumerate(('#FF7A1A', '#FFC933', '#B0184F', '#2F9E5B', '#6A5ACD'))]; seg_ = [(-26, 168), (236, 160), (430, 186)]
            i = 0
            for (xa, ya), (xb, yb) in zip(seg_, seg_[1:]):
                c = [P(xa+(xb-xa)*t, ya+(yb-ya)*t+24*4*t*(1-t), 24) for t in np.linspace(0, 1, 24)]; o.append(tube('wire', c, [.7*24/FB]*2, wr, n=60, seg=6)); m = int(abs(xb-xa)/24)
                for j in range(m): t = (j+.5)/m; q = P(xa+(xb-xa)*t, ya+(yb-ya)*t+24*4*t*(1-t), 24); kk = 24/FB; f = mesh('pen', [q+V3(-8*kk, 0, 0), q+V3(8*kk, 0, 0), q+V3(0, -.05, -17*kk)], [(0, 1, 2)], cs[i % 5]); md = f.modifiers.new('s', 'SOLIDIFY'); md.thickness = .03; f.rotation_euler = (0, 0, 0); o.append(f); i += 1
            for x in (236,): o.append(tube('bpole', [P(x, 384, 24.5), P(x, 154, 24.5)], [1.8*24/FB]*2, pl, n=8, seg=10))
        return o
    # greenhouse shelves with plants, hanging pots, grow tubes
    Y = 28; k = Y/FB; wd = plastic('shelf', '#C9A8F5'); tc = [clay('tc%d' % i, c, d, rough=.4, coat=.3) for i, (c, d) in enumerate((('#FF8FB8', '#FF7AA8'), ('#7FE0E8', '#5CCFDC'), ('#FFD07A', '#FFBE5A'), ('#B08CFF', '#9A74F0')))]
    lvs = [leaf_mat('gl%d' % i, *c, ribw=.09, vein=.4) for i, c in enumerate((('#157A6E', '#3FD6A8', '#D8FFE8'), ('#1E8A4E', '#8AE070', '#E8FFB8'), ('#7A2F9A', '#E070D0', '#FFD0F4'), ('#1C6A8A', '#58C8E8', '#D8F8FF')))]
    def bush(q, s, seed, mat, n=11, hang=False):
        rr = np.random.default_rng(seed); out = []
        for i in range(n): a = 6.283*i/n+rr.uniform(-.3, .3); l_ = leaf('gb', s*rr.uniform(.7, 1.1)*k, s*rr.uniform(.18, .28)*k, mat, loc=q, ruffle=.02*s*k, waves=3, bend=rr.uniform(.6, 1.5) if not hang else 2.2, cup=.35, thick=.025, seed=i, nu=17, nv=30); l_.rotation_euler = (rr.uniform(.1, .75), 0, a); out.append(l_)
        return out
    for yy in (300, 372):
        for xa, xb in ((-30, 104), (298, 432)): o.append(rbox('shf', P((xa+xb)/2, yy+4, Y), ((xb-xa)/2*k, .5, 3*k), wd, .05)); o.append(tube('tub', [P(xa+6, yy+10, Y-.55), P(xb-6, yy+10, Y-.55)], [2.0*k]*2, glow_mat('tb%d' % (yy+xa), '#FF4FC3' if yy == 300 else '#22F0E2', 3.2), n=6, seg=12))
    for i, (x, y, w, s) in enumerate(((10, 300, 34, 62), (46, 300, 28, 46), (82, 300, 30, 54), (320, 300, 30, 50), (356, 300, 28, 60), (392, 300, 34, 52), (4, 372, 34, 50), (44, 372, 32, 58), (86, 372, 28, 44), (316, 372, 28, 46), (354, 372, 34, 58), (396, 372, 32, 48))):
        b, q = pot(x, y, w, Y, tc[(i*3) % 4]); o += b+bush(q, s, i, lvs[(i*5+1) % 4])
    for i, (x, y, w, s) in enumerate(((104, 150, 34, 50), (298, 138, 36, 54), (201, 116, 30, 42))):
        b, q = pot(x, y, w, 24, tc[(i+1) % 4]); o += b+bush(q, s, 20+i, lvs[(i*2+1) % 4], 13, i != 1)
        for dx in (-.4, .4): o.append(tube('rope', [q+V3(dx*w*24/FB, 0, 0), P(x, y-70, 24), P(x, -60, 24)], [.03]*2, clay('rp', '#E8D8FF', '#E8D8FF'), n=20, seg=8))
    o.append(hill([(-60, 384), (460, 384)], 32, field('floor', '#3E2C80', '#5A3FA0', None, .5), 8, 480)); return o

def build(g, layer):
    if layer in ('bed', 'front', 'hole'): cam_bed(RES)
    else: cam_back(RES)
    blights(g)
if __name__ == '__main__':
    g, ls, RES, smp = sys.argv[1], sys.argv[2].split(','), float(sys.argv[3]), int(sys.argv[4]); out = sys.argv[5] if len(sys.argv) > 5 else f'/home/claude/apps/Beetbox/design/assets/backgrounds/{g}'; os.makedirs(out, exist_ok=True); fr = {}
    def shot(vis, ghosts, y0, y1, hold=(), x0=FX, x1=FX+FW):
        s = bpy.context.scene; v, gs_ = set(vis)|set(hold), set(ghosts)
        for o in allobjs(): o.hide_render = not (o in v or o in gs_); o.visible_camera = o in v; o.is_holdout = o in hold
        s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_y = max(0, 1-(y1-FY)/FH); s.render.border_max_y = min(1, 1-(y0-FY)/FH); s.render.border_min_x = max(0, (x0-FX)/FW); s.render.border_max_x = min(1, (x1-FX)/FW)
        s.render.filepath = f'/tmp/bbx/bg_{g}.png'; bpy.ops.render.render(write_still=True); return Image.open(s.render.filepath).convert('RGBA')
    def trim(im, name, dx=0, dy=0):
        a = np.array(im); a[a[..., 3] < 3] = 0; ys, xs = np.nonzero(a[..., 3]); b = (xs.min(), ys.min(), xs.max()+1, ys.max()+1); Image.fromarray(a).crop(b).save(f'{out}/{g}_{name}.png'); fr[name] = [round(b[0]/RES+FX-dx, 2), round(b[1]/RES+FY-dy, 2), round((b[2]-b[0])/RES, 2), round((b[3]-b[1])/RES, 2)]
    for l in ls:
        t0 = time.time(); reset(1, smp); bpy.context.scene.cycles.adaptive_threshold = .05; build(g, l); gh = []
        if l == 'sky': im = sky_img(g, RES); ob = sky_obj(g); im.alpha_composite(shot(ob, [], -40, 330)); trim(im.convert('RGBA'), 'sky')
        elif l == 'back': trim(shot(back_obj(g), [], 40, 420), 'back')
        elif l == 'mid': trim(shot(mid_obj(g), [], -40, 420), 'mid')
        elif l == 'bed': trim(shot(bed(g), [], 330, 712), 'bed')
        elif l == 'front':
            im = shot(front(g), [], 620, 884); trim(im, 'front')
        elif l == 'hole':
            o, d, c = hole(g); full = shot(o+d, [], 560, 690, (), 100, 302); A_ = np.array(full).astype(np.float32); H_, W_ = A_.shape[:2]; Y_, X_ = np.mgrid[0:H_, 0:W_]; Y_ = Y_/RES+FY-627; X_ = X_/RES+FX-201
            # soft outer edge so that the mound melts into the bed
            rr = np.sqrt((X_/88)**2+((Y_-3)/43)**2); A_[..., 3] *= np.clip((1.0-rr)/.16, 0, 1); trim(Image.fromarray(A_.astype(np.uint8)), 'hole_back', 201, 627)
            lip = 12*np.sqrt(np.clip(1-(X_/54)**2, 0, 1)); B = A_.copy(); B[..., 3] *= np.clip((Y_-lip)/2.2, 0, 1)*np.clip((78-np.abs(X_))/14, 0, 1); trim(Image.fromarray(B.astype(np.uint8)), 'hole_front', 201, 627)
        print('BG', g, l, round(time.time()-t0), flush=True)
        p = f'{out}/{g}_frames.json'; old = json.load(open(p)) if os.path.exists(p) else {}; old.update(fr); json.dump(old, open(p, 'w'), indent=1)
