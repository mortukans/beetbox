from bk import *
from acc import *
def V3(*a): return Vector(a)
def finger_hand(pre, wrist, d, size, mat, spread=.55, parent=None, curl=(0, -1, 0)):
    pass

class Char:
    def __init__(s, cid): s.id = cid; s.layers = []; s.faces = []
    def layer(s, lid, objs, z, pivot, motion='static', amp=0, parent='body', ghosts=(), hold=()):
        s.layers.append(dict(id=lid, objs=list(objs), z=z, pivot=pivot, motion=motion, amp=amp, parent=parent, ghosts=list(ghosts)))
    def face(s, fid, parent, z, eyes, mouth, static=()):
        """eyes: state -> objs. mouth: state -> objs (first one is the body variant)"""
        s.faces.append(dict(id=fid, parent=parent, z=z, eyes=eyes, mouth=mouth, static=list(static)))

def soil_mat():
    t = NT('soil'); c = t.ramp(t.noise(6, 5, .7), [(.3, '#4A2B20'), (.7, '#7A5140')]); t.base(c).set(rough=.95, spec=.15); t.normal(t.bump(t.noise(40, 5, .7), .7, .03)); return t.m
def wood_mat(name='twig', a='#A8713E', b='#6E4424'):
    t = NT(name); co = t.coord(); mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 1.4); t.l(co, mp.inputs[0])
    n = t.noise(3.2, 5, .6, mp.outputs[0]); t.base(t.ramp(n, [(.3, b), (.7, a)])).set(rough=.62, coat=.1); t.normal(t.bump(n, .4, .03)); return t.m
def inside_mat(name='inside', a='#4A0A22', b='#1C0410'):
    t = NT(name); t.base(a).set(rough=.5, sss=.0, spec=.3); return t.m

# =================================================================== BEET
def beet(garden):
    C = Char('beet')
    def fn(V, P):
        th = (1-V)*np.pi                                   # pi at the bottom
        z = .86+1.02*np.cos(th); r = 1.10*np.sin(th)**.82
        low = np.clip((.62-z)/.8, 0, 1); r = r*(1-.30*low**1.4)            # tapers to the root
        top = np.clip((z-1.50)/.4, 0, 1); z = z-.05*top                     # flat shoulders
        cr = np.exp(-(np.sin(th)/.22)**2)*(V > .5); z = z+.06*cr
        # hand-made: soft lobes and growth rings
        r = r*(1+.018*np.sin(P*3+.6)+.012*np.sin(P*5+2)); r = r+.010*np.sin(z*26+np.sin(P*2)*1.3)*np.clip((z-1.35)*2.2, 0, 1)
        return r, z, .02*np.sin(z*2), 0*z
    t = NT('beet_skin'); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0])
    n1 = t.noise(1.5, 4); base = t.ramp(n1, [(.28, '#A30F49'), (.5, '#C2185B'), (.75, '#D62A6E')])
    # rough brown crown and faint growth rings
    zz = t.math('ADD', sep.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', t.noise(5, 4), .5), .35))
    base = t.mix(t.math('MULTIPLY', t.ramp(t.math('MULTIPLY', zz, .5), [(.80, 0.0), (.92, 1.0)]), .75), base, '#6E1733')
    ring = t.n('ShaderNodeTexWave'); ring.bands_direction = 'Z'; ring.inputs['Scale'].default_value = 4.2; ring.inputs['Distortion'].default_value = 2.4; ring.inputs['Detail'].default_value = 3; t.l(co, ring.inputs[0])
    base = t.mix(t.math('MULTIPLY', t.ramp(ring.outputs[1], [(.0, 1.0), (.25, 0.0)]), .22), base, '#7E0B3A')
    # pale lenticel dashes
    mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (7, 7, 26); t.l(co, mp.inputs[0]); vo = t.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1; t.l(mp.outputs[0], vo.inputs[0])
    dash = t.math('MULTIPLY', t.ramp(vo.outputs[0], [(.10, 1.0), (.2, 0.0)]), t.math('GREATER_THAN', t.noise(4, 2), .52)); base = t.mix(t.math('MULTIPLY', dash, .35), base, '#F27FA6')
    base = blush(t, base, [(-.70, .70, .25), (.70, .70, .25)], '#FF7FA3', .7)
    t.base(base).set(rough=t.ramp(t.noise(9, 4), [(.3, .30), (.7, .46)]), coat=.35, coatr=.18, sss=.22, ssc=.14, ssr=(1, .25, .3))
    t.normal(t.bump(t.noise(30, 4, .65), .16, .03, t.bump(ring.outputs[1], .10, .04))); skin = t.m
    body = revolve('beet', fn, skin); bpy.context.view_layer.update(); b = bvh_of(body)
    lid = clay('beet_lid', '#A81450', '#BE1F62', rough=.38, coat=.3); line = clay('beet_line', '#3A0518', '#4A0820', rough=.4, bump=0)
    lipm = clay('beet_lip', '#B5185A', '#C9276A', rough=.34, coat=.4); ins = inside_mat(); tong = clay('tongue', '#FF7D8E', '#F2627B', rough=.3, coat=.5, bump=.05); tth = clay('tooth', '#FFF9EE', '#FFF3DE', rough=.18, coat=.7, sss=.1, bump=0)
    browm = clay('beet_brow', '#5C0A2B', '#6E1034', rough=.55, bump=.25, scale=30)
    # ---- face
    ek = dict(r=.325, iris='#5E2A0E', iris2='#E8922E', low=-64, pupil=.50, ir=.78, lid=lid, line=line)
    L = make_eye('L', b, -.385, 1.06, side=-1, slant=-4, open_psi=60, gaze=(.06, -.03), **ek); R = make_eye('R', b, .385, 1.06, side=1, slant=-4, open_psi=60, gaze=(-.06, -.03), **ek)
    eyes = merge_states(L, R)
    for st, (dz, ti, ar) in dict(open=(1.545, .012, .055), half=(1.52, -.03, .05), closed=(1.46, -.035, .035), happy=(1.57, -.02, .07)).items():
        eyes[st] += [brow(b, -.42, dz, .19, .048, browm, -ti, ar, name='bL'), brow(b, .42, dz+(.045 if st == 'open' else 0), .19, .048, browm, ti, ar, name='bR')]
    mz = .52
    mouth = {'a': cut_mouth(body, b, 0, mz-.01, outline('D', .30, .25), .36, ins, lipm, tong, (tth, .075, .07, (-.075, .085)), 'ma'),
             'o': cut_mouth(body, b, 0, mz-.02, outline('round', .155, .185), .34, ins, lipm, None, None, 'mo', lipr=.045),
             'm': [body]+line_mouth(b, 0, mz, .13, .02, line, .036, 'mm'),
             'smile': [body]+line_mouth(b, .02, mz+.0, .25, .15, line, .036, 'ms', dimple=True, tilt=.05)}
    soil = soil_mat(); cr = crumbs(b, 30, .26, soil, 3, (.012, .032), 1.0)
    hair = []
    g = np.random.default_rng(5)
    for i in range(9):
        a = g.uniform(-1.4, 1.4); z = g.uniform(.02, .34); p, n = hit(b, math.sin(a)*.98, z)
        if p is None or abs(p.x) < .34: continue
        q = p+n*.10+V3(g.uniform(-.05, .05), 0, -.09); hair.append(tube('hair', [p-n*.02, p+n*.06, q, q+n*.03+V3(.02, 0, -.06)], [.016, .012, .008, .004], skin, n=16, seg=8))
    # ---- leaves: a quiff of beet greens, crimson stems
    lm = leaf_mat('beet_leaf', '#125430', '#3C9F4C', '#D81E5E', ribw=.13, vein=.75); stemm = clay('beet_stem', '#C2185B', '#E23A74', rough=.32, coat=.4)
    leaves = []
    #        x0    y0    lean  back   len   width bend  ruffle seed twist
    specs = [(-.02, .10, .06, -.10, 1.32, .47, .35, .070, 1, .05), (-.16, .05, -.42, -.05, 1.22, .42, .55, .065, 2, -.45), (.17, .05, .46, -.02, 1.16, .43, .60, .070, 3, .5),
             (-.24, -.06, -.92, .10, .92, .34, .85, .060, 4, -.9), (.26, -.06, .98, .10, .84, .32, .9, .060, 5, .9), (.06, -.16, .20, .34, .62, .27, .8, .050, 6, .25)]
    for (x, y, lean, back, ln, wd, bend, ruf, sd, tw) in specs:
        base = V3(x, y, 1.74); d = V3(math.sin(lean), -math.sin(back)*.6, math.cos(lean)*math.cos(back)); sl = .34*ln+.05; tip = base+d*sl
        leaves.append(tube('stem', [base-d*.14, base+d*sl*.5+V3(-lean*.03, 0, 0), tip], [.085, .058, .030], stemm, n=20, seg=14))
        o = leaf('leaf', ln, wd, lm, bend=0, ruffle=ruf, waves=4, seed=sd, cup=.35); o.location = tip-d*.05
        # bend sideways away from the centre
        o.rotation_mode = 'XYZ'; o.rotation_euler = (-.12+back*.8, lean, tw*.35)
        me = o.data; co_ = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); k = co_[:, 2]/ln; s_ = np.sign(lean) if abs(lean) > .1 else .4
        co_[:, 0] += s_*bend*.30*k**2*ln; co_[:, 2] -= bend*.16*k**2*ln; co_[:, 1] -= .16*k**2*ln; me.vertices.foreach_set('co', co_.ravel()); me.update(); leaves.append(o)
    crown = [tube('nub', [V3(math.sin(a)*.17, -math.cos(a)*.15, 1.70), V3(math.sin(a)*.23, -math.cos(a)*.22, 1.83)], [.06, .035], stemm, n=8, seg=12) for a in (-1.0, -.3, .5, 1.2)]
    # ---- arms: root arms with mitten hands and twig sticks
    armm = clay('beet_arm', '#B3124F', '#CF2768', rough=.36, coat=.3); tw_ = wood_mat() if garden != 'greenhouse' else glow_mat('lstick', '#FFC21E', 1.7, '#FFEFA0'); bud = leaf_mat('bud', '#3E9B4C', '#A9DE62', '#D9F0A0', ribw=.1)
    arms = {}
    for s_, nm in ((-1, 'arm_l'), (1, 'arm_r')):
        sh = V3(s_*.94, -.30, .56); el = V3(s_*1.30, -.55, .38); wr = V3(s_*1.30, -.85, .66); o = []
        o.append(tube(nm, [sh, el, wr], [.13, .115, .11], armm, n=30, seg=20, noise=.006))
        h = wr+V3(-s_*.02, -.03, .10); o.append(ell('palm', h, (.18, .15, .17), armm, noise=.03, seed=3))
        ax = V3(-s_*.16, -.25, .92).normalized()                       # stick direction, leans over the head side
        for k in range(3):                                             # fingers wrapped round the stick
            c = h+ax*(-.085+.09*k)+V3(0, -.10, 0); o.append(tube('f', [c+V3(s_*.11, .02, 0), c+V3(s_*.03, -.055, 0), c+V3(-s_*.075, -.02, 0)], [.058, .062, .054], armm, n=14, seg=14))
        o.append(tube('th', [h+V3(-s_*.10, -.02, -.02), h+V3(-s_*.13, -.10, .06), h+V3(-s_*.07, -.15, .12)], [.052, .052, .045], armm, n=14, seg=14))
        a0 = h-ax*.24+V3(0, -.07, 0); a1 = h+ax*.72+V3(0, -.07, 0); mid = (a0+a1)/2+V3(s_*.03, 0, 0)
        o.append(tube('stick', [a0, mid, a1], [.040, .043, .036], tw_, n=36, seg=14, noise=.010, seed=int(4+s_))); o.append(ell('tip', a1, (.062, .062, .07), tw_, noise=.05))
        k0 = mid+ax*.10; o.append(tube('knot', [k0, k0+V3(s_*.10, 0, .09)], [.026, .02], tw_, n=8, seg=10))
        lf = leaf('bl', .17, .07, bud, loc=k0+V3(s_*.10, 0, .08), rot=(-.2, s_*.7, 0), ruffle=0, thick=.012, bend=.5); o.append(lf); arms[nm] = (o, sh)
    # ---- outfit
    fit = []
    if garden == 'morning':
        fit = straw_hat((.50, -.16, 1.80), .50, (.22, .42, 0), '#2F6FC4')
    elif garden == 'night':
        fit = headlamp(b, 1.62, cloth('strap', '#F2B134', '#E89A1C'), plastic('case', '#2C3570'), glow_mat('lamp', '#FFC04A', 7, '#FFF7DC'), .05, .17)
    else:
        fit = glasses(b, (-.385, .385), 1.07, .365, glow_mat('neon', '#22F0E2', 1.5, '#A8FFF6'), None, .034, .06)
    C.layer('outfit', fit, 50, V3(0, -.2, 1.7), 'bob', 2)
    C.layer('leaves', leaves+crown, 10, V3(0, 0, 1.74), 'sway', 6)
    C.layer('body', [body]+cr+hair, 20, V3(0, 0, 0), 'body', 0, None)
    C.face('main', 'body', 40, eyes, mouth, cr+hair)
    C.layer('arm_l', arms['arm_l'][0], 60, arms['arm_l'][1], 'drum_l', 26); C.layer('arm_r', arms['arm_r'][0], 60, arms['arm_r'][1], 'drum_r', 26)
    return C
CHARS = {'beet': beet}
