"""Outfits: small wardrobe that fits itself to any body by ray casting."""
from bk import *
def rad(b, a, z, cx=0, cy=0):
    t, mw = b; inv = mw.inverted(); d = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((cx, cy, z))+d*6
    loc, n, i, q = t.ray_cast(inv @ o, (inv.to_3x3() @ (-d)).normalized())
    if loc is None: return Vector((cx, cy, z))+d*.3, d
    return mw @ loc, (mw.to_3x3() @ n).normalized()

def cloth(name, a, b, pattern='plain', c3=None, scale=14, rough=.85, knit=False, coord='Object'):
    t = NT(name); co = t.coord(coord); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0])
    if pattern == 'gingham':
        def st(o): return t.math('GREATER_THAN', t.math('SINE', t.math('MULTIPLY', o, scale*3.1416)), 0.0)
        ang = t.math('MULTIPLY', t.math('ARCTAN2', sep.outputs[0], t.math('MULTIPLY', sep.outputs[1], -1.0)), .95)
        s = t.math('MULTIPLY', t.math('ADD', st(ang), st(sep.outputs[2])), .5); c = t.ramp(s, [(0, a), (.5, c3 or b), (1, b)], 'CONSTANT')
        c = t.ramp(s, [(0.0, a), (.3, c3 or b), (.8, b)], 'CONSTANT')
    elif pattern == 'stripes':
        c = t.ramp(t.math('SINE', t.math('MULTIPLY', t.attr('along').outputs['Fac'], scale*6.283)), [(.0, a), (.5, b)], 'CONSTANT')
    elif pattern == 'zstripes':
        c = t.ramp(t.math('SINE', t.math('MULTIPLY', sep.outputs[2], scale)), [(.0, a), (.5, b)], 'CONSTANT')
    elif pattern == 'dots':
        vo = t.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale; vo.inputs['Randomness'].default_value = .25; t.l(co, vo.inputs[0]); c = t.ramp(vo.outputs[0], [(0, b), (.28, a)], 'CONSTANT')
    else: c = t.ramp(t.noise(4, 3), [(.3, a), (.7, b)])
    t.base(c).set(rough=rough, sheen=.35, sheenr=.4, spec=.2)
    if knit:
        w = t.n('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 9; w.inputs['Distortion'].default_value = .6; t.l(co, w.inputs[0])
        w2 = t.n('ShaderNodeTexWave'); w2.bands_direction = 'X'; w2.inputs['Scale'].default_value = 11; w2.inputs['Distortion'].default_value = .4; t.l(co, w2.inputs[0])
        t.normal(t.bump(t.math('MULTIPLY', w.outputs[1], w2.outputs[1]), .55, .05))
    else: t.normal(t.bump(t.noise(60, 3), .15, .02))
    return t.m
def straw(name='straw'):
    t = NT(name); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0])
    r = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', sep.outputs[0], sep.outputs[0]), t.math('MULTIPLY', sep.outputs[1], sep.outputs[1])))
    a = t.math('ARCTAN2', sep.outputs[0], sep.outputs[1]); rr = t.math('ADD', r, t.math('MULTIPLY', sep.outputs[2], .8))
    w = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', rr, 95.0)), t.math('SINE', t.math('MULTIPLY', a, 44.0)))
    h = t.math('ADD', t.math('MULTIPLY', w, .5), .5)
    t.base(t.ramp(h, [(.2, '#C98F3C'), (.6, '#F0C66B'), (1, '#FBE09A')])).set(rough=.6, coat=.1, sss=.1, ssc=.05); t.normal(t.bump(h, .6, .03)); return t.m
def metal(name, col, rough=.25):
    t = NT(name); t.base(col).set(rough=rough, metal=1.0); return t.m
def glow_mat(name, col, st=4, core=None):
    if core is None: core = '#%02X%02X%02X' % tuple(int(int(col[i:i+2], 16)*.45+255*.55) for i in (1, 3, 5))
    t = NT(name); lw = t.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    c = t.ramp(lw.outputs[1], [(.1, core), (.7, col)]); t.base('#000000'); t.l(c, t.b.inputs['Emission Color']); t.set(em=st, rough=.3); return t.m
def glass(name, col, alpha=.45):
    t = NT(name); t.base(col).set(rough=.05, coat=1.0, coatr=.02, alpha=alpha); return t.m
def plastic(name, col): return clay(name, col, col, rough=.22, coat=.8, coatr=.08, sss=.08, bump=0)

def band(name, b, z, w, th, mat, tilt=0, n=96, off=.0, roll=0, back=0):
    """a strap round the body at height z, tilted forward"""
    prof = [(-1, 0), (-.96, .55), (-.6, 1), (0, 1.12), (.6, 1), (.96, .55), (1, 0), (.7, -1.2), (-.7, -1.2)]; vs = []
    for i in range(n):
        a = 2*math.pi*i/n; zz = z+tilt*math.cos(a)+roll*math.sin(a); p, nn = rad(b, a, zz); d = Vector((math.sin(a), -math.cos(a), 0))
        pu, _ = rad(b, a, zz+w); pl, _ = rad(b, a, zz-w)
        for u, q in prof:
            base = pl.lerp(pu, (u+1)/2) if abs(u) < 1.01 else p; vs.append(base+d*(th*(q+.15)+off))
    m = len(prof); idx = np.arange(n*m).reshape(n, m); f = np.stack([idx, np.roll(idx, -1, 0), np.roll(np.roll(idx, -1, 0), -1, 1), np.roll(idx, -1, 1)], -1).reshape(-1, 4)
    o = mesh(name, vs, f, mat, attrs={'along': np.repeat(np.linspace(0, 1, n), m)}); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1; return o

def straw_hat(loc, r, rot=(0, 0, 0), ribbon='#D8324B', parent=None, h=.62):
    """brim r, crown on top. origin = crown base"""
    st = straw(); rb = cloth('hatband', ribbon, ribbon)
    e = link(bpy.data.objects.new('hat', None), parent); e.location = loc; e.rotation_euler = rot; e.scale = (r,)*3
    def brim(V, P):   # closed thin shell: outward on top then back below
        rr = np.where(V < .5, V*2, 2-V*2); rr = np.clip(rr, 0, 1); w = .06*np.sin(P*3+1)*rr**3+.05*np.sin(P*2)*rr**3; z = -.12*rr**2+w+np.where(V < .5, -.018, .018)*np.sqrt(np.clip(1-rr**12, 0, 1)); return rr, z, 0*P, 0*P
    def crown(V, P):
        t = V; rr = np.where(t < .62, .60-.07*t, .557*np.sqrt(np.clip(1-np.clip((t-.62)/.38, 0, 1)**2.6, 0, 1))); z = np.where(t < .62, t/.62*h*.8, h*.8+h*.24*np.sin((t-.62)/.38*np.pi/2)); z = z-.05*np.exp(-(rr/.25)**2)*(t > .8); return rr, z, 0*P, 0*P
    return [revolve('brim', brim, st, 96, 60, e), revolve('crown', crown, st, 96, 60, e), revolve('ribbon', lambda V, P: (np.where((V > .02) & (V < .98), .612-.02*V, .5), .02+.20*V, 0*P, 0*P), rb, 96, 24, e)]

def scarf(b, z, mat, th=.13, w=.15, tilt=.04, tail=True, side=1, ln=.55, roll=.04):
    o = [band('scarf', b, z, w, th, mat, tilt=-tilt, roll=roll)]
    if tail:
        a = .42*side; p, n = rad(b, a, z-.02); p = p+n*(th+.05)
        o.append(ell('knot', p, (.15, .11, .14), mat, noise=.05))
        for k, (dx, dz) in enumerate(((.10*side, -ln), (-.13*side, -ln*.8))):
            pts = [p, p+Vector((dx*.6, -.08, dz*.45)), p+Vector((dx*1.3, -.03, dz))]
            t = tube('tail', pts, [.10, .13, .15], mat, n=30, seg=18, flat=1); t.scale = (1, 1, 1); o.append(t)
            for q in range(4):
                e = pts[-1]+Vector((-.09+.06*q, 0, -.12)); o.append(tube('fr', [e+Vector((0, 0, .05)), e+Vector((.01*(q-1.5), -.01, -.09))], [.022, .018], mat, n=8, seg=8))
    return o

def bandana(b, z, mat, side=0, w=.10, ln=.52):
    """neckerchief: rolled band with a triangle hanging in front"""
    o = [band('bnd', b, z, w*.55, .075, mat, tilt=-.02)]; vs = []; fs = []; N = 26
    for i in range(N+1):
        for j in range(N+1):
            u = -1+2*i/N; v = j/N; a = u*.62*(1-v)+side; p, n = rad(b, a, z-v*ln-.02); f = .06+.03*math.sin(u*5)*(1-v)+.05*v; vs.append(p+Vector((n.x, n.y, 0)).normalized()*f)
    idx = np.arange((N+1)**2).reshape(N+1, N+1); fs = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    t = mesh('tri', vs, fs, mat); m = t.modifiers.new('s', 'SOLIDIFY'); m.thickness = .035; m = t.modifiers.new('b', 'SUBSURF'); m.levels = m.render_levels = 1; return o+[t]

def beanie(loc, r, mat, brimm, pom=None, rot=(0, 0, 0), h=1.0, slouch=0, parent=None):
    e = link(bpy.data.objects.new('bn', None), parent); e.location = loc; e.rotation_euler = rot; e.scale = (r,)*3
    def cap(V, P):
        a = V*np.pi/2; rr = np.cos(a)**.8*(1+.025*np.sin(P*18)); return rr, np.sin(a)*h, slouch*V**2, 0*P
    o = [revolve('cap', cap, mat, 180, 60, e)]
    def br(V, P): a = V*2*np.pi; return 1.03+.10*np.cos(a)*1.0+.018*np.sin(P*30), .06+.19*np.sin(a), 0*P, 0*P
    vsn = 24; o.append(torus('rim', br, brimm, e))
    if pom:
        g = np.random.default_rng(2); c = Vector((slouch, 0, h+.12)); o.append(ell('pom', c, .22, pom, parent=e, noise=.05))
        for k in range(70):
            d = Vector(g.normal(size=3)).normalized(); o.append(ell('pf', c+d*.21, (.055, .055, .10), pom, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=10, parent=e))
    return o
def torus(name, fn, mat, parent=None, nu=180, nv=28):
    v = np.linspace(0, 1, nv, endpoint=False); ph = np.linspace(0, 2*np.pi, nu, endpoint=False); V, P = np.meshgrid(v, ph, indexing='ij'); r, z, xo, yo = fn(V, P)
    p = np.stack([r*np.sin(P)+xo, -r*np.cos(P)+yo, z+0*P], -1).reshape(-1, 3); idx = np.arange(nu*nv).reshape(nv, nu)
    f = np.stack([idx, np.roll(idx, -1, 1), np.roll(np.roll(idx, -1, 1), -1, 0), np.roll(idx, -1, 0)], -1).reshape(-1, 4); return mesh(name, p, f, mat, parent=parent)

def nightcap(loc, r, mat, brimm, pom, rot=(0, 0, 0), side=1, ln=1.5, parent=None):
    e = link(bpy.data.objects.new('nc', None), parent); e.location = loc; e.rotation_euler = rot; e.scale = (r,)*3; o = []
    pts = [(0, 0, -.05), (0, 0, .35), (.10*side, 0, .80), (.50*side, -.05, 1.12), (.98*side, -.12, .92), (1.22*side, -.18, .92-ln*.45)]
    o.append(tube('nc', pts, [1.0, .93, .66, .42, .25, .10], mat, n=80, seg=40, parent=e, noise=.02))
    o.append(torus('rim', lambda V, P: (1.02+.15*np.cos(V*2*np.pi), .03+.17*np.sin(V*2*np.pi)+.015*np.sin(P*14), 0*P, 0*P), brimm, e))
    c = Vector(pts[-1])+Vector((0, 0, -.12)); g = np.random.default_rng(4); o.append(ell('pom', c, .20, pom, parent=e))
    for k in range(60):
        d = Vector(g.normal(size=3)).normalized(); o.append(ell('pf', c+d*.18, (.05, .05, .09), pom, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=10, parent=e))
    return o

def glasses(b, xs, z, r, frame, lens, th=.035, off=.10, kind='round', bridge=True):
    """spectacles in front of the eyes, slightly low so the pupils stay readable"""
    o = []; cs = []; ys = min(hit(b, x, z)[0].y for x in xs)-off-r*.55
    for i, x in enumerate(xs):
        c = Vector((x, ys, z)); cs.append(c); pts = []
        for t in np.linspace(0, 2*np.pi, 60, endpoint=False):
            u, v = math.cos(t), math.sin(t)
            if kind == 'heart': u, v = (math.sin(t)**3)*1.05, (13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/15.5+.08
            if kind == 'square': u, v = np.sign(u)*abs(u)**.45, np.sign(v)*abs(v)**.45*.85
            if kind == 'star': k = 1+.22*math.cos(5*t); u, v = k*math.sin(t), k*math.cos(t)
            pts.append(c+Vector((u*r, abs(u)*0+.10*r*(abs(u)**2), v*r)))
        o.append(tube('rim', pts+pts[:2], [th]*2, frame, n=140, seg=14, cap=False))
        if lens:
            ctr = [c+Vector((0, 0, 0))]; m = len(pts); o.append(mesh('lens', ctr+pts, [(0, 1+k, 1+(k+1) % m) for k in range(m)], lens))
    if bridge and len(xs) == 2:
        a, d = cs[0]+Vector((r*1.0, .1*r, .1*r)), cs[1]+Vector((-r*1.0, .1*r, .1*r)); o.append(tube('br', [a, (a+d)/2+Vector((0, -.03, .06)), d], [th*.9]*2, frame, n=20, seg=12))
    for c, s in ((cs[0], -1), (cs[-1], 1)):
        a = c+Vector((s*r, .1*r, .06*r)); p, n = hit(b, a.x+s*.06, a.z)
        if p: q = Vector((a.x+s*.10, p.y+.1, a.z+.03)); o.append(tube('arm', [a, (a+q)/2+Vector((s*.05, 0, 0)), q], [th*.9]*2, frame, n=16, seg=10))
    return o

def headphones(b, z, top, col, cup, glowm=None, r=.27):
    o = []; ends = []
    for s in (-1, 1):
        p, n = rad(b, s*math.pi/2*.93, z); c = p+Vector((s*.07, -.02, 0)); ends.append(c)
        e = link(bpy.data.objects.new('cup', None)); e.location = c; e.rotation_euler = (0, 0, s*.18)
        o.append(ell('pad', (-s*.02, 0, 0), (.13, r*.95, r*1.05), cup, parent=e)); o.append(ell('shell', (s*.07, 0, 0), (.12, r*.82, r*.92), col, parent=e))
        if glowm: o.append(tube('ring', [(s*.17, math.cos(t)*r*.48, math.sin(t)*r*.54) for t in np.linspace(0, 2*np.pi, 30)], [.022]*2, glowm, n=60, seg=10, parent=e, cap=False))
    a, d = ends; mid = Vector(((a.x+d.x)/2, .0, top)); w = (d.x-a.x)/2
    pts = [Vector((-w*math.cos(t)+mid.x, 0, z+.15+(top-z-.15)*math.sin(t)**.8)) for t in np.linspace(0, np.pi, 15)]
    o.append(tube('band', pts, [.06, .075, .06], col, n=70, seg=16)); return o

def headlamp(b, z, strap, case, light, tilt=.05, r=.17):
    p, n = rad(b, 0, z+tilt); o = [band('strap', b, z, .055, .035, strap, tilt=tilt)]; c = p+Vector((0, -.12, 0))
    e = link(bpy.data.objects.new('hl', None)); e.location = c; e.rotation_euler = (.12, 0, 0)
    o.append(revolve_y('case', [(0, .10), (r*.95, .10), (r*1.05, 0), (r*1.12, -.10), (r*1.05, -.14), (r*.9, -.13), (r*.84, -.08), (0, -.05)], case, e))
    o.append(ell('bulb', (0, -.07, 0), (r*.80, .07, r*.80), light, parent=e)); return o
def revolve_y(name, prof, mat, parent=None, n=64):
    vs = []; m = len(prof)
    for i in range(n):
        a = 2*math.pi*i/n
        for r, y in prof: vs.append((r*math.cos(a), y, r*math.sin(a)))
    idx = np.arange(n*m).reshape(n, m); f = np.stack([idx[:, :-1], idx[:, 1:], np.roll(idx, -1, 0)[:, 1:], np.roll(idx, -1, 0)[:, :-1]], -1).reshape(-1, 4)
    o = mesh(name, vs, f, mat, parent=parent); md = o.modifiers.new('b', 'BEVEL'); md.width = .015; md.segments = 2; return o

def lantern(loc, s, light, frame, parent=None):
    e = link(bpy.data.objects.new('lan', None), parent); e.location = loc; e.scale = (s,)*3
    o = [ell('fl', (0, 0, 0), (.42, .42, .5), light, parent=e), rbox('b', (0, 0, -.55), (.48, .48, .08), frame, .05, parent=e), rbox('t', (0, 0, .55), (.44, .44, .07), frame, .05, parent=e), ell('cap', (0, 0, .66), (.30, .30, .18), frame, parent=e)]
    for a in range(4):
        x, y = .42*math.cos(a*math.pi/2+.78), .42*math.sin(a*math.pi/2+.78); o.append(tube('p', [(x, y, -.55), (x, y, .55)], [.045]*2, frame, n=6, seg=10, parent=e))
    o.append(tube('h', [(-.25, 0, .72), (-.2, 0, 1.0), (.2, 0, 1.0), (.25, 0, .72)], [.035]*2, frame, n=30, seg=10, parent=e)); return o

def fairy(b, zs, wire, bulbs, n=12, turns=1.6, a0=-1.5, off=.05):
    """string of lamps winding round the front"""
    pts = []; o = []; m = 80
    for i in range(m):
        t = i/(m-1); a = a0+t*turns*math.pi; z = zs[0]+(zs[1]-zs[0])*t+.03*math.sin(t*30); p, nn = rad(b, a, z); pts.append(p+nn*off*.5)
    o.append(tube('wire', pts, [.016]*2, wire, n=200, seg=8))
    for k in range(n):
        i = int((k+.5)/n*m); p, nn = rad(b, a0+i/(m-1)*turns*math.pi, pts[i].z); c = p+nn*(off+.04)+Vector((0, 0, -.06)); o.append(ell('bulb', c, (.055, .055, .075), bulbs[k % len(bulbs)], seg=20)); o.append(ell('sock', c+Vector((0, 0, .07)), (.035, .035, .04), wire, seg=12))
    return o

def daisy(loc, r, petal, core, rot=(0, 0, 0), n=11, parent=None):
    e = link(bpy.data.objects.new('daisy', None), parent); e.location = loc; e.rotation_euler = rot; o = [ell('core', (0, -.05*r, 0), (r*.34, r*.22, r*.34), core, parent=e, noise=.05)]
    for k in range(n):
        a = 2*math.pi*k/n+.1; o.append(ell('pet', (math.cos(a)*r*.64, .02*(k % 2), math.sin(a)*r*.64), (r*.40, r*.07, r*.17), petal, rot=(0, -a, 0), seg=24, parent=e))
    return o
def bow(loc, s, mat, rot=(0, 0, 0)):
    e = link(bpy.data.objects.new('bow', None)); e.location = loc; e.rotation_euler = rot; e.scale = (s,)*3; o = [ell('k', (0, -.1, 0), (.16, .14, .17), mat, parent=e)]
    for q in (-1, 1):
        o.append(ell('w', (q*.42, 0, .04), (.34, .13, .26), mat, rot=(0, q*-.25, 0), parent=e, noise=.05)); o.append(tube('t', [(q*.05, 0, -.05), (q*.18, -.02, -.3), (q*.30, 0, -.52)], [.08, .10, .07], mat, n=16, seg=12, parent=e))
    return o
def goggles(b, z, strap, frame, lens, r=.2, gap=.24, tilt=.06):
    o = [band('strap', b, z, .06, .035, strap, tilt=tilt)]
    for s in (-1, 1):
        a = math.atan2(s*gap, .9); p, n = rad(b, a, z+tilt); e = link(bpy.data.objects.new('g', None)); e.location = p+n*.08; e.rotation_euler = (.1, 0, math.atan2(n.x, -n.y)*.8)
        o.append(revolve_y('gf', [(r*.9, .12), (r*1.12, .08), (r*1.18, -.04), (r*1.02, -.11), (r*.86, -.10), (r*.84, 0)], frame, e)); o.append(ell('gl', (0, -.02, 0), (r*.88, .07, r*.88), lens, parent=e))
    p, _ = rad(b, 0, z+tilt); o.append(ell('gb', p+Vector((0, -.09, 0)), (.07, .05, .05), frame)); return o
