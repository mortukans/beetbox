"""Beetbox Blender kit: scene, light, materials, geometry and the shared face rig.
1 blender unit = 50 pt. Canvas 160 x 220 pt. Soil line (z = 0) at y = 196 pt."""
import bpy, math, os
import numpy as np
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
PT = 50.0; CW, CH = 160, 220; GROUND = 196
rng = np.random.default_rng(7)

def hexlin(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (a,)

# ---------------------------------------------------------------- scene
def reset(res=4, samples=48, w=CW, h=CH):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('denoiser', e)
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False
    s.render.film_transparent = True
    s.render.resolution_x = int(w*res); s.render.resolution_y = int(h*res); s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.compression = 30
    s.render.use_persistent_data = True
    for vt in ('Khronos PBR Neutral', 'Standard'):
        try: s.view_settings.view_transform = vt; break
        except Exception: pass
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); s.collection.objects.link(co); s.camera = co
    cam.type = 'ORTHO'; cam.ortho_scale = max(w, h)/PT
    pitch = math.radians(9)
    target = Vector((0, 0, (GROUND - CH/2)/PT*1.0/math.cos(pitch)))
    d = Vector((0, -math.cos(pitch), math.sin(pitch)))
    co.location = target + d*12; co.rotation_euler = (math.radians(90)-pitch, 0, 0)
    cam.clip_end = 60
    bpy.context.view_layer.update()
    return s

def proj(p):
    s = bpy.context.scene; v = world_to_camera_view(s, s.camera, Vector(p))
    return [round(v.x*CW, 2), round((1-v.y)*CH, 2)]

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def area(name, loc, target, size, energy, color, spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = energy; l.color = hexlin(color)[:3]; l.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

LIGHTS = {
 'morning': dict(world=('#CFE4F5', '#FFE9CF', .55), key=((-3.2, -5.2, 5.2), 2.6, 520, '#FFF0DC'), fill=((4.5, -4.2, 2.0), 4.0, 150, '#CFE6FF'),
                 rimL=((-3.0, 3.6, 3.4), 1.6, 230, '#FFD59A'), rimR=((3.4, 3.2, 3.0), 1.6, 300, '#FFE2B0'), up=((0, -3, -1.6), 3, 40, '#FFC79A')),
 'night':   dict(world=('#4A57B8', '#2A2C66', .60), key=((3.0, -5.0, 2.6), 2.2, 300, '#FFD9AE'), fill=((-4.6, -4.4, 4.2), 4.0, 250, '#9DB2FF'),
                 rimL=((-3.0, 3.4, 4.4), 1.5, 620, '#9FC0FF'), rimR=((3.4, 3.2, 3.8), 1.5, 460, '#8FA6FF'), up=((1.5, -3, -1.2), 2.5, 60, '#FF9A4D')),
 'greenhouse': dict(world=('#7A5BD6', '#3E2C80', .55), key=((-2.6, -5.4, 4.4), 2.4, 400, '#FFE3F2'), fill=((4.6, -4.0, 2.2), 3.6, 260, '#7FE9FF'),
                 rimL=((-3.2, 3.2, 3.4), 1.6, 640, '#FF6BC6'), rimR=((3.4, 3.2, 3.8), 1.6, 640, '#3EE6F0'), up=((0, -3, -1.5), 3, 70, '#FF7AD0')),
}
def lights(garden):
    L = LIGHTS[garden]; s = bpy.context.scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    m = nt.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; m.inputs[2].default_value = 1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], m.inputs[0]); nt.links.new(m.outputs[0], r.inputs[0])
    r.color_ramp.elements[0].color = hexlin(L['world'][1]); r.color_ramp.elements[1].color = hexlin(L['world'][0])
    r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .75
    nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = L['world'][2]
    for k in ('key', 'fill', 'rimL', 'rimR', 'up'):
        loc, size, e, col = L[k]; area(k, loc, (0, 0, 1.1), size, e, col)

# ---------------------------------------------------------------- materials
class NT:
    """tiny node helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.b.subsurface_method = os.environ.get('SSS', 'BURLEY'); s.b.inputs['Subsurface Radius'].default_value = (1, .35, .2)
    def n(s, kind, **kw):
        x = s.t.nodes.new(kind)
        for k, v in kw.items():
            if k.startswith('i_'): x.inputs[int(k[2:]) if k[2:].isdigit() else k[2:].replace('_', ' ')].default_value = v
            else: setattr(x, k, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def coord(s, kind='Object'): return s.n('ShaderNodeTexCoord').outputs[kind]
    def noise(s, scale, detail=3, rough=.55, vec=None, out=0, dist=0):
        x = s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist
        s.l(vec if vec is not None else s.coord(), x.inputs['Vector']); return x.outputs[out]
    def ramp(s, fac, stops, interp='LINEAR'):
        r = s.n('ShaderNodeValToRGB'); e = r.color_ramp; e.interpolation = interp
        while len(e.elements) < len(stops): e.elements.new(.5)
        for el, (p, c) in zip(e.elements, stops): el.position = p; el.color = c if isinstance(c, tuple) else (hexlin(c) if isinstance(c, str) else (c, c, c, 1))
        s.l(fac, r.inputs[0]); return r.outputs[0]
    def mix(s, fac, a, b, blend='MIX'):
        x = s.n('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = blend
        fi, ai, bi = x.inputs[0], x.inputs[6], x.inputs[7]
        for sock, v in ((fi, fac), (ai, a), (bi, b)):
            if isinstance(v, str): sock.default_value = hexlin(v)
            elif isinstance(v, (int, float, tuple)): sock.default_value = v
            else: s.l(v, sock)
        return x.outputs[2]
    def math(s, op, a, b=0.0, c=None):
        x = s.n('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b) + ((c,) if c is not None else ())):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def attr(s, name):
        x = s.n('ShaderNodeAttribute'); x.attribute_name = name; return x
    def bump(s, h, strength=.2, dist=.02, prev=None):
        x = s.n('ShaderNodeBump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist; s.l(h, x.inputs['Height'])
        if prev is not None: s.l(prev, x.inputs['Normal'])
        return x.outputs[0]
    def base(s, c):
        if isinstance(c, str): s.b.inputs['Base Color'].default_value = hexlin(c)
        else: s.l(c, s.b.inputs['Base Color'])
        return s
    def set(s, **kw):
        names = dict(rough='Roughness', spec='Specular IOR Level', coat='Coat Weight', coatr='Coat Roughness', sss='Subsurface Weight', ssc='Subsurface Scale', sheen='Sheen Weight', sheenr='Sheen Roughness', metal='Metallic', em='Emission Strength', trans='Transmission Weight', alpha='Alpha')
        for k, v in kw.items():
            if k == 'ssr': s.b.inputs['Subsurface Radius'].default_value = v
            elif k == 'emc': s.b.inputs['Emission Color'].default_value = hexlin(v)
            elif k == 'sheent': s.b.inputs['Sheen Tint'].default_value = hexlin(v)
            elif isinstance(v, (int, float)): s.b.inputs[names[k]].default_value = v
            else: s.l(v, s.b.inputs[names[k]])
        return s
    def normal(s, n): s.l(n, s.b.inputs['Normal']); return s

def clay(name, col, col2=None, rough=.42, coat=.25, coatr=.25, sss=.18, ssc=.12, bump=.12, scale=14, ssr=(1, .4, .25)):
    """soft waxy clay: two close tones in low noise, fine hand-made bump"""
    t = NT(name); n = t.noise(1.7, 3); c = t.ramp(n, [(.35, col), (.7, col2 or col)])
    t.base(c).set(rough=rough, coat=coat, coatr=coatr, sss=sss, ssc=ssc, ssr=ssr)
    t.normal(t.bump(t.noise(scale, 4, .6), bump, .03)); return t.m

def emit(name, col, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexlin(col); e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m

# ---------------------------------------------------------------- geometry
def mesh(name, verts, faces, mat=None, smooth=True, parent=None, attrs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    for k, v in (attrs or {}).items():
        a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32).ravel())
    o = bpy.data.objects.new(name, me)
    if mat:
        for x in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(x)
    return link(o, parent)

def vnoise(p, f, seed=0):
    """cheap smooth 3d noise from sines, -1..1"""
    r = np.random.default_rng(seed); o = np.zeros(p.shape[:-1])
    for i in range(6):
        d = r.normal(size=3); d /= np.linalg.norm(d); o += np.sin(p@d*f*(.7+.13*i) + r.uniform(0, 6.28))
    return o/6*1.6

def revolve(name, fn, mat, nu=192, nv=120, parent=None, attr=None):
    """fn(v[0..1] bottom..top, phi) -> (r, z, xoff, yoff) arrays; closed at both poles. phi=0 is the front (-y)."""
    v = np.linspace(0, 1, nv); ph = np.linspace(0, 2*np.pi, nu, endpoint=False)
    V, P = np.meshgrid(v, ph, indexing='ij'); r, z, xo, yo = fn(V, P)
    X = r*np.sin(P)+xo; Y = -r*np.cos(P)+yo; pts = np.stack([X, Y, z+0*X], -1)
    vs = pts.reshape(-1, 3); fs = []
    idx = np.arange(nv*nu).reshape(nv, nu)
    a = idx[:-1]; b = idx[1:]
    f = np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], -1).reshape(-1, 4)
    n = len(vs); vs = np.vstack([vs, pts[0].mean(0), pts[-1].mean(0)])
    fs = [tuple(x) for x in f] + [(n, idx[0][(i+1) % nu], idx[0][i]) for i in range(nu)] + [(n+1, idx[-1][i], idx[-1][(i+1) % nu]) for i in range(nu)]
    at = {k: g(np.append(V.ravel(), [0, 1]), np.append(P.ravel(), [0, 0])) for k, g in (attr or {}).items()}
    return mesh(name, vs, fs, mat, parent=parent, attrs=at)

def ell(name, loc, scale, mat, rot=(0, 0, 0), seg=48, parent=None, noise=0, seed=0):
    th = np.linspace(0, np.pi, seg//2+1); ph = np.linspace(0, 2*np.pi, seg, endpoint=False)
    T, P = np.meshgrid(th, ph, indexing='ij'); p = np.stack([np.sin(T)*np.cos(P), np.sin(T)*np.sin(P), np.cos(T)], -1).reshape(-1, 3)
    if noise: p = p*(1+noise*vnoise(p, 3.2, seed))[:, None]
    idx = np.arange(len(p)).reshape(len(th), len(ph)); a, b = idx[:-1], idx[1:]
    f = np.stack([a, b, np.roll(b, -1, 1), np.roll(a, -1, 1)], -1).reshape(-1, 4)
    o = mesh(name, p, f, mat, parent=parent); o.location = loc; o.scale = scale if hasattr(scale, '__len__') else (scale,)*3; o.rotation_euler = rot; return o

def smooth_path(pts, n):
    pts = np.asarray(pts, float); m = len(pts); t = np.linspace(0, m-1, n); out = []
    P = np.vstack([2*pts[0]-pts[1], pts, 2*pts[-1]-pts[-2]])
    for x in t:
        i = min(int(x), m-2); u = x-i; a, b, c, d = P[i], P[i+1], P[i+2], P[i+3]
        out.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(out)

def tube(name, pts, radii, mat, n=48, seg=20, parent=None, noise=0, seed=0, flat=1.0, cap=True, attrs=None):
    """tapered tube through control points with round caps; radii are interpolated"""
    c = smooth_path(pts, n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    if cap:
        k = 7; a = np.linspace(np.pi/2, 0, k, endpoint=False)
        s0 = np.array([c[0]-T[0]*R[0]*math.sin(x) for x in a]); s1 = np.array([c[-1]+T[-1]*R[-1]*math.sin(x) for x in a[::-1]])
        c2 = np.vstack([s0, c, s1]); T2 = np.vstack([np.repeat(T[:1], k, 0), T, np.repeat(T[-1:], k, 0)]); R2 = np.concatenate([R[0]*np.cos(a)+1e-4, R, R[-1]*np.cos(a[::-1])+1e-4])
        U = np.concatenate([np.zeros(k), np.linspace(0, 1, n), np.ones(k)])
    else: c2, T2, R2, U = c, T, R, np.linspace(0, 1, n)
    up = np.array([0, 1, 0.]) if abs(T2[0][1]) < .9 else np.array([1, 0, 0.]); vs = []
    N = np.cross(T2[0], np.cross(up, T2[0])); N /= np.linalg.norm(N)
    ang = np.linspace(0, 2*np.pi, seg, endpoint=False)
    for i in range(len(c2)):
        N = N-T2[i]*(N@T2[i]); N /= np.linalg.norm(N); B = np.cross(T2[i], N)
        vs.append(c2[i]+R2[i]*(np.cos(ang)[:, None]*N*flat+np.sin(ang)[:, None]*B))
    vs = np.array(vs).reshape(-1, 3)
    if noise: vs = vs+noise*np.stack([vnoise(vs, 7, seed+q) for q in range(3)], -1)
    idx = np.arange(len(vs)).reshape(-1, seg); a, b = idx[:-1], idx[1:]
    f = [tuple(x) for x in np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], -1).reshape(-1, 4)]+[tuple(idx[0][::-1]), tuple(idx[-1])]
    at = {'along': np.repeat(U, seg)}
    return mesh(name, vs, f, mat, parent=parent, attrs=at)

def leaf(name, length, width, mat, loc=(0, 0, 0), rot=(0, 0, 0), bend=.6, ruffle=.05, waves=5, shape=1.0, cup=.25, stem=.0, thick=.02, seed=0, parent=None, nu=33, nv=60, notch=0, tip=1.0):
    """blade growing along +z from its base, facing -y. attribute 'mid' = |u| (0 at the rib), 'along', 'vein'"""
    u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); V, U = np.meshgrid(v, u, indexing='ij')
    prof = np.sin(np.pi*np.clip(V, 0, 1)**(.62*shape))**.78*(1-.15*V); prof = prof*(1-(V > .85)*(V-.85)*(1.0-tip))
    if notch: prof = prof*(1-notch*np.abs(np.sin(V*np.pi*waves))**2)
    W = width*(prof+.0)
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 4)
    edge = np.abs(U)**2.2
    x = U*W*(1+.0*V); a = bend*V  # angle along the spine
    y0 = np.cumsum(np.sin(bend*v)*length/nv); z0 = np.cumsum(np.cos(bend*v)*length/nv)
    ruf = ruffle*edge*(np.sin(V*np.pi*waves*2+ph[0]+U*1.2)+.5*np.sin(V*np.pi*waves*3.3+ph[1]-U))*np.minimum(1, V*5)
    vein = np.abs(np.sin((V*9-np.abs(U)*2.4)*np.pi))
    n = cup*np.abs(U)**1.6*W-ruf-.035*width*(1-np.clip(np.abs(U)/.09, 0, 1)**2)*(1-V)+.012*width*np.clip(vein-.75, 0, 1)*(np.abs(U) > .08)
    ang = np.interp(V, v, bend*v)
    Y = np.interp(V, v, y0)-n*np.cos(ang); Z = np.interp(V, v, z0)+n*np.sin(ang)
    p = np.stack([x, Y, Z], -1).reshape(-1, 3); idx = np.arange(nu*nv).reshape(nv, nu)
    f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    o = mesh(name, p, f, mat, parent=parent, attrs={'mid': np.abs(U).ravel(), 'along': V.ravel(), 'vein': vein.ravel()})
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    md = o.modifiers.new('b', 'SUBSURF'); md.levels = md.render_levels = 1
    o.location = loc; o.rotation_euler = rot; return o

def leaf_mat(name, dark, light, rib, sss=.25, rough=.38, coat=.3, ribw=.10, vein=.5):
    t = NT(name); mid = t.attr('mid').outputs['Fac']; al = t.attr('along').outputs['Fac']; ve = t.attr('vein').outputs['Fac']
    c = t.ramp(t.math('ADD', t.math('MULTIPLY', t.noise(3.0, 4), .6), t.math('MULTIPLY', al, .45)), [(.25, dark), (.85, light)])
    veinm = t.math('MULTIPLY', t.math('GREATER_THAN', mid, ribw*.6), t.ramp(ve, [(.0, 1.0), (.16, 0.0)]))
    c = t.mix(t.math('MULTIPLY', veinm, vein), c, rib)
    w = t.math('MULTIPLY', t.math('SUBTRACT', 1.15, al), ribw); ribm = t.ramp(t.math('DIVIDE', mid, w), [(.75, 1.0), (1.0, 0.0)])
    c = t.mix(ribm, c, rib)
    t.base(c).set(rough=rough, coat=coat, coatr=.3, sss=sss, ssc=.08, ssr=(.35, .8, .15))
    h = t.math('ADD', t.math('MULTIPLY', t.ramp(ve, [(0, 0.0), (.3, 1.0)]), .7), t.math('MULTIPLY', t.noise(22, 3), .5))
    t.normal(t.bump(h, .35, .03)); return t.m

# ---------------------------------------------------------------- face rig
def bvh_of(o):
    dg = bpy.context.evaluated_depsgraph_get(); return BVHTree.FromObject(o, dg), o.matrix_world.copy()
def hit(b, x, z):
    """front surface of the body at x,z (world)"""
    t, mw = b; inv = mw.inverted(); a = inv @ Vector((x, -8, z)); d = (inv.to_3x3() @ Vector((0, 1, 0))).normalized()
    loc, n, i, dist = t.ray_cast(a, d)
    if loc is None: return None, None
    return mw @ loc, (mw.to_3x3() @ n).normalized()
def hit_near(b, x, z):
    "like hit, but slides down until the ray meets the body"
    for k in range(40):
        p, n = hit(b, x, z-.02*k)
        if p is not None: return p+Vector((0, .02*k*.6, .02*k)), n
    return Vector((x, -.5, z)), Vector((0, -1, 0))

def eye_mat(name, iris, iris2, gaze=(0, 0), pupil=.40, ir=.74, sclera='#FFF8EC'):
    t = NT(name); co = t.coord('Object'); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0])
    dx = t.math('SUBTRACT', sep.outputs[0], gaze[0]); dz = t.math('SUBTRACT', sep.outputs[2], gaze[1])
    d = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', dx, dx), t.math('MULTIPLY', dz, dz)))
    grad = t.ramp(t.math('ADD', t.math('MULTIPLY', dz, -.75), .5), [(.12, iris), (.9, iris2)])
    # fine radial fibres
    ang = t.math('ARCTAN2', dz, dx); fib = t.math('SINE', t.math('MULTIPLY', ang, 26.0)); grad = t.mix(t.math('MULTIPLY', t.math('ADD', fib, 1.0), .028), grad, '#FFFFFF')
    m1 = t.ramp(d, [(pupil-.02, 0.0), (pupil+.05, 1.0)]); c = t.mix(m1, '#120709', grad)
    m2 = t.ramp(d, [(ir-.13, 0.0), (ir-.02, 1.0)]); c = t.mix(m2, c, '#170A0D')
    m3 = t.ramp(d, [(ir, 0.0), (ir+.03, 1.0)]); c = t.mix(m3, c, sclera)
    t.base(c).set(rough=.12, coat=1.0, coatr=.03, spec=.5); return t.m

def eyelid(name, r, psi0, psi1, mat, slant=0, parent=None, thick=.10, side=1, arch=0):
    """part of a shell round the unit eyeball. psi: 0 front, 90 up, -90 down. Edge at psi0 gets a soft roll."""
    na, np_ = 40, 26; a = np.linspace(.02, np.pi-.02, na); q = np.linspace(0, 1, np_)
    vs = []; edge = []
    for i, x in enumerate(a):
        c = math.cos(x); e0 = psi0+slant*c*side+arch*(1-c*c)
        for k, t_ in enumerate(q):
            ps = math.radians(e0+(psi1-e0)*t_); rr = r*math.sin(x); vs.append((r*c, -rr*math.cos(ps), rr*math.sin(ps)))
        ps = math.radians(e0); rr = r*math.sin(x); edge.append((r*c, -rr*math.cos(ps), rr*math.sin(ps)))
    idx = np.arange(na*np_).reshape(na, np_)
    f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    o = mesh(name, vs, f, mat, parent=parent); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = thick; md.offset = 0
    e = tube(name+'_edge', edge[1:-1:3], [thick*.35, thick*.62, thick*.62, thick*.35], mat, parent=parent, n=36, seg=12)
    return [o, e]

def make_eye(pre, b, x, z, r, iris, iris2, lid, line, gaze=(0, 0), open_psi=48, half_psi=26, slant=0, low=-52, side=1, sx=1.0, sz=1.12, sy=.80, sink=.42, pupil=.40, ir=.74, tilt=.35):
    """returns dict state -> objects. Unit eyeball in an empty that is scaled and turned a little with the surface."""
    p, n = hit(b, x, z)
    e = link(bpy.data.objects.new(pre+'_root', None)); e.location = p+Vector((n.x*tilt, n.y, n.z*tilt))*(-r*sink*sy)
    e.scale = (r*sx, r*sy, r*sz); e.rotation_euler = (0, 0, math.atan2(n.x, -n.y)*tilt)
    em = eye_mat(pre+'_m', iris, iris2, gaze, pupil, ir)
    ball = ell(pre+'_ball', (0, 0, 0), 1, em, parent=e, seg=64)
    w = emit(pre+'_w', '#FFFFFF', 1.25); gl = []
    def disc(nm, dx, dz, rad, asp=1.0):
        y = -math.sqrt(max(0, 1-dx*dx-dz*dz)); o = ell(nm, (dx, y*1.015, dz), (rad, .03, rad*asp), w, parent=e, seg=28)
        o.rotation_euler = (math.asin(dz)*-1*-1*0, 0, 0)
        # turn the disc to the surface normal
        o.rotation_euler = Vector((dx, y, dz)).to_track_quat('-Y', 'Z').to_euler(); return o
    gx, gz = gaze
    gl += [disc(pre+'_g1', gx-.27, gz+.33, .20, 1.15), disc(pre+'_g2', gx+.27, gz-.30, .095)]
    st = {'open': [ball]+gl, 'half': [ball]+gl, 'closed': [], 'happy': []}
    st['open'] += eyelid(pre+'_lu', 1.07, open_psi, 165, lid, slant, e, side=side) + eyelid(pre+'_ll', 1.07, low, -165, lid, 0, e, side=side)
    st['half'] += eyelid(pre+'_hu', 1.07, half_psi, 165, lid, slant*.6, e, side=side) + eyelid(pre+'_hl', 1.07, low+10, -165, lid, 0, e, side=side)
    full = ell(pre+'_full', (0, 0, 0), (1.08, 1.02, 1.06), lid, parent=e, seg=64)
    def arc(nm, sgn, z0, amp, wx=.80):
        pts = []
        for t_ in np.linspace(-1, 1, 11):
            X = t_*wx; Z = z0+sgn*amp*(1-t_*t_); Y = -1.03*math.sqrt(max(.02, 1-(X/1.08)**2-(Z/1.06)**2)); pts.append((X, Y, Z))
        return tube(nm, pts, [.05, .10, .115, .10, .05], line, parent=e, n=40, seg=14)
    st['closed'] += [full, arc(pre+'_c', -1, -.02, .36)]
    st['happy'] += [full, arc(pre+'_h', 1, -.18, .62)]
    return st

def merge_states(*eyes):
    return {k: sum((e[k] for e in eyes), []) for k in eyes[0]}

def outline(kind, w, h, n=72):
    """closed mouth outline (u right, v up), centred"""
    t = np.linspace(0, 2*np.pi, n, endpoint=False)
    if kind == 'round': return np.stack([w*np.cos(t), h*np.sin(t)], -1)
    if kind == 'D':     # open happy mouth: gently curved top, deep bottom, soft corners
        c, s = np.cos(t), np.sin(t); u = w*np.sign(c)*np.abs(c)**.86
        v = np.where(s > 0, h*.34*np.abs(s)**.8-h*.0, -h*np.abs(s)**.92); v = v+h*.30*(u/w)**2
        return np.stack([u, v], -1)
    if kind == 'heart':
        return np.stack([w*np.cos(t), h*np.sin(t)*(1-.18*np.abs(np.cos(t)))], -1)

def cut_mouth(body, b, x, z, out, depth, inside, lip, tongue=None, tooth=None, name='m', lipr=.035, tilt=0):
    """returns [body with cavity, lip, tongue, tooth]"""
    objs = []; ca, sa = math.cos(tilt), math.sin(tilt); out = np.stack([out[:, 0]*ca-out[:, 1]*sa, out[:, 0]*sa+out[:, 1]*ca], -1)
    c0, n0 = hit(b, x, z); rings = [(1.0, -.6), (1.0, 0.0), (.97, depth*.5), (.8, depth*.85), (.45, depth), (.1, depth*1.03)]
    vs = []
    surf = []
    for u, v in out:
        p, _ = hit(b, x+u, z+v); surf.append(p.y if p else c0.y)
    surf = np.array(surf)
    for s_, d in rings:
        for (u, v), sy in zip(out, surf): vs.append((x+u*s_, (sy if d <= depth*.6 else c0.y)+d, z+v*s_))
    n = len(out); idx = np.arange(len(rings)*n).reshape(-1, n); a, bb = idx[:-1], idx[1:]
    f = [tuple(q) for q in np.stack([a, bb, np.roll(bb, -1, 1), np.roll(a, -1, 1)], -1).reshape(-1, 4)]+[tuple(idx[0]), tuple(idx[-1][::-1])]
    cut = mesh(name+'_cut', vs, f, inside)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(cut.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(cut.data); bm.free()
    nb = body.copy(); nb.data = body.data.copy(); nb.name = name+'_body'; link(nb)
    if inside.name not in [m.name for m in nb.data.materials if m]: nb.data.materials.append(inside)
    md = nb.modifiers.new('cut', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    try: md.material_mode = 'TRANSFER'
    except Exception: pass
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(nb.evaluated_get(dg)); nb.modifiers.clear(); nb.data = me
    bpy.data.objects.remove(cut); objs.append(nb)
    if lip:
        pts = [(x+u, sy-.004, z+v) for (u, v), sy in zip(out, surf)]; pts.append(pts[0]); pts = pts[::2]+[pts[0]]
        objs.append(tube(name+'_lip', pts, [lipr, lipr], lip, n=120, seg=12, cap=False))
    lo, hi = out[:, 1].min(), out[:, 1].max(); w = np.abs(out[:, 0]).max()
    if tongue: objs.append(ell(name+'_tongue', (x+out[:, 0].mean(), c0.y+depth*.62, z+lo+.12*(hi-lo)), (w*.66, depth*.40, (hi-lo)*.30), tongue, noise=.02))
    if tooth:
        tw, th = tooth[1], tooth[2]
        for dx in tooth[3]: objs.append(rbox(name+'_t', (x+dx, c0.y+.075, z+hi-th*.35), (tw, .05, th), tooth[0], .05))
    return objs

def rbox(name, loc, half, mat, bev=.03, rot=(0, 0, 0), parent=None, sub=0):
    v = [(sx*half[0], sy*half[1], sz*half[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, v, f, mat, parent=parent); m = o.modifiers.new('b', 'BEVEL'); m.width = min(bev, *(h*.95 for h in half)); m.segments = 4; m.limit_method = 'NONE'
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    o.location = loc; o.rotation_euler = rot; return o

def line_mouth(b, x, z, w, curve, mat, r=.032, name='sm', dimple=None, wob=0, tilt=0):
    """closed mouth as a soft pressed line"""
    pts = []
    for t in np.linspace(-1, 1, 13):
        u = t*w; v = curve*(t*t-.5)+wob*math.sin(t*math.pi*2)+tilt*u; p, n = hit(b, x+u, z+v); pts.append(p+n*(r*.18))
    o = [tube(name, pts, [r*.55, r, r, r, r*.55], mat, n=60, seg=14)]
    if dimple:
        for p, s in ((pts[0], -1), (pts[-1], 1)):
            o.append(tube(name+'_d', [Vector(p)+Vector((s*.0, 0, .055)), Vector(p)+Vector((s*.022, 0, 0)), Vector(p)+Vector((0, 0, -.055))], [r*.4, r*.75, r*.4], mat, n=16, seg=10))
    return o

def brow(b, x, z, w, r, mat, tilt=0, arch=.05, lift=.03, name='brow'):
    pts = []
    for t in np.linspace(-1, 1, 7):
        p, n = hit_near(b, x+t*w, z+tilt*t+arch*(1-t*t)); pts.append(p+n*(lift+r*.5))
    return tube(name, pts, [r*.7, r*1.1, r, r*.7], mat, n=30, seg=16)

def blush(t, base, spots, col, amt=.6, soft=(.0, 1.0)):
    """rosy cheeks in the body shader. spots: (x, z, radius)"""
    co = t.coord('Object'); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0]); c = base
    front = t.math('LESS_THAN', sep.outputs[1], 0.0)
    for x, z, r in spots:
        dx = t.math('DIVIDE', t.math('SUBTRACT', sep.outputs[0], x), r*1.25); dz = t.math('DIVIDE', t.math('SUBTRACT', sep.outputs[2], z), r)
        d = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', dx, dx), t.math('MULTIPLY', dz, dz)))
        m = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(d, [(soft[0], 1.0), (soft[1], 0.0)], 'EASE'), front), amt); c = t.mix(m, c, col)
    return c

def crumbs(b, n, zmax, mat, seed=1, r=(.02, .05), xr=1.0, zmin=0.02, group=None):
    g = np.random.default_rng(seed); out = []
    while len(out) < n:
        x = g.uniform(-xr, xr); z = zmin+(zmax-zmin)*g.power(.45) if False else zmin+(zmax-zmin)*g.beta(1, 2.4); p, nn = hit(b, x, z)
        if p is None: n -= .2; continue
        s = g.uniform(*r); out.append(ell('crumb', p+nn*s*.35, (s, s*g.uniform(.7, 1), s*g.uniform(.7, 1.1)), mat, rot=tuple(g.uniform(0, 3, 3)), seg=14, noise=.16, seed=int(g.integers(99))))
    return out

# ---------------------------------------------------------------- render
def allobjs(): return [o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE')]
def render(path, visible, ghosts=(), region=None):
    """visible: seen by the camera. ghosts: still cast shadow and bounce light. everything else is off."""
    s = bpy.context.scene; v = set(visible); g = set(ghosts)-v
    for o in allobjs():
        o.hide_render = not (o in v or o in g); o.visible_camera = o in v
    if region:
        x, y, w, h = region; s.render.use_border = True; s.render.use_crop_to_border = False
        s.render.border_min_x = max(0, x/CW); s.render.border_max_x = min(1, (x+w)/CW); s.render.border_min_y = max(0, 1-(y+h)/CH); s.render.border_max_y = min(1, 1-y/CH)
    else: s.render.use_border = False
    s.render.filepath = path; bpy.ops.render.render(write_still=True); return path
