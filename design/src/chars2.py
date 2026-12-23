from chars import *

def arm(nm, sh, el, wr, mat, r=.10, hand='open', ax=None, s_=1, size=1.0, up=V3(0, 0, 1), fwd=V3(0, -1, 0)):
    """tapered arm + chunky hand. hand 'grip' closes round ax, 'open' spreads three fingers and a thumb, 'fist' closes."""
    o = [tube(nm, [sh, el, wr], [r*1.12, r*.98, r*.92], mat, n=30, seg=20, noise=.005)]; q = size
    d = (Vector(wr)-Vector(el)).normalized(); h = Vector(wr)+d*.09*q; o.append(ell('palm', h, (.155*q, .13*q, .155*q), mat, noise=.03, seed=3))
    if hand == 'grip':
        ax = Vector(ax).normalized(); side = ax.cross(fwd).normalized()*s_
        for k in range(3):
            c = h+ax*(-.085+.088*k)*q+fwd*.10*q; o.append(tube('f', [c+side*.11*q-fwd*.02, c+side*.03*q+fwd*.055*q, c-side*.08*q+fwd*.02*q], [.056*q, .06*q, .052*q], mat, n=14, seg=14))
        o.append(tube('th', [h-side*.10*q, h-side*.12*q+fwd*.10*q+ax*.06*q, h-side*.05*q+fwd*.16*q+ax*.13*q], [.055*q, .055*q, .047*q], mat, n=14, seg=14))
    elif hand == 'fist':
        side = d.cross(fwd).normalized()*s_
        for k in range(3):
            c = h+side*(-.085+.085*k)*q+d*.05*q; o.append(tube('f', [c+d*.06*q, c+d*.07*q+fwd*.12*q, c-d*.03*q+fwd*.16*q], [.055*q, .058*q, .05*q], mat, n=14, seg=14))
        o.append(tube('th', [h+side*.13*q, h+side*.10*q+fwd*.14*q-d*.04*q, h-side*.02*q+fwd*.19*q-d*.05*q], [.052*q, .052*q, .046*q], mat, n=14, seg=14))
    else:
        side = d.cross(fwd).normalized()*s_
        for k, a in enumerate((-.42, 0, .42)):
            f = (d*math.cos(a)+side*math.sin(a)); o.append(tube('f', [h+f*.05*q, h+f*.17*q+fwd*.01, h+f*.27*q+fwd*.03*q], [.062*q, .06*q, .052*q], mat, n=14, seg=14))
        f = (-side*.85+d*.35).normalized(); o.append(tube('th', [h+f*.04*q, h+f*.14*q+fwd*.03*q, h+f*.21*q+fwd*.05*q+d*.03*q], [.056*q, .056*q, .047*q], mat, n=14, seg=14))
    return o

def face(C, fid, parent, z, body, b, x0, ez, dx, r, iris, iris2, lid, line, browm, lipm, mz, mw, ins, tong, tth=None, static=(), slant=0, op=60, half=26, low=-64,
         bz=None, bt=0, bw=.17, br=.042, barch=.05, gaze=.05, gz=-.03, pupil=.5, big=(1, 1), mo=(.55, .62), a='D', ah=.8, smile=(.8, .5), tilt=.0, teeth=(-.07, .07), tsize=(.065, .06), half_brow=-.02, kiss=.5, dep=.32, tl=.35, lashes=None):
    L = make_eye(fid+'L', b, x0-dx, ez, r*big[0], side=-1, slant=slant, open_psi=op, half_psi=half, low=low, gaze=(gaze, gz), iris=iris, iris2=iris2, lid=lid, line=line, pupil=pupil, ir=.78, tilt=tl)
    R = make_eye(fid+'R', b, x0+dx, ez, r*big[1], side=1, slant=slant, open_psi=op, half_psi=half, low=low, gaze=(-gaze, gz), iris=iris, iris2=iris2, lid=lid, line=line, pupil=pupil, ir=.78, tilt=tl)
    eyes = merge_states(L, R); bz = bz if bz is not None else ez+r*1.5
    if browm:
        for st, (d, ti, ar) in dict(open=(0, bt, barch), half=(half_brow, bt*.4-.02, barch*.8), closed=(-.05, bt*.4-.035, barch*.7), happy=(.04, bt*.4-.02, barch*1.3)).items():
            eyes[st] += [brow(b, x0-dx*1.03, bz+d, bw, br, browm, -ti, ar, name='bL'), brow(b, x0+dx*1.03, bz+d, bw, br, browm, ti, ar, name='bR')]
    if lashes:
        for st, zz in (('open', math.radians(op)), ('half', math.radians(half))):
            for s_, xx, rr in ((-1, x0-dx, r*big[0]), (1, x0+dx, r*big[1])):
                for k in range(3):
                    an = .55+.38*k; p, n = hit(b, xx, ez); q = p+V3(s_*math.cos(an)*rr*1.02, -rr*.42, math.sin(an)*rr*1.02*(.9 if st == 'open' else .5)+(0 if st == 'open' else .02))
                    eyes[st].append(tube('lash', [q, q+V3(s_*math.cos(an)*.07, -.02, math.sin(an)*.06+.03), q+V3(s_*math.cos(an)*.11, -.02, math.sin(an)*.10+.08)], [.026, .02, .008], lashes, n=12, seg=8))
    k = mw
    mouth = {'a': cut_mouth(body, b, x0, mz, outline(a, k, k*ah), dep, ins, lipm, tong, (tth, tsize[0], tsize[1], teeth) if tth else None, fid+'a', lipr=k*.13, tilt=tilt),
             'o': cut_mouth(body, b, x0, mz-.01, outline('round', k*mo[0], k*mo[1]), dep*.9, ins, lipm, None, None, fid+'o', lipr=k*.16),
             'm': [body]+line_mouth(b, x0, mz, k*.42, .015, line, k*.12, 'mm', wob=.0),
             'smile': [body]+line_mouth(b, x0, mz+.01, k*smile[0], k*smile[1], line, k*.12, 'ms', dimple=True, tilt=tilt)}
    C.face(fid, parent, z, eyes, mouth, static)

def common(pre, line='#2A0A12'):
    return dict(ins=inside_mat(pre+'ins'), tong=clay('tongue', '#FF7D8E', '#F2627B', rough=.3, coat=.5, bump=.05)), clay('tooth', '#FFF9EE', '#FFF3DE', rough=.18, coat=.7, sss=.1, bump=0), clay(pre+'line', line, line, rough=.4, bump=0)

# =================================================================== PEA TRIO
def pea(garden):
    C = Char('pea'); kw, tth, line = common('pea', '#12351A')
    pm = NT('pod'); al = pm.coord(); n = pm.noise(2, 4); c = pm.ramp(n, [(.3, '#2C8A3A'), (.7, '#57B544')]); pm.base(c).set(rough=.36, coat=.35, coatr=.2, sss=.2, ssc=.1, ssr=(.4, .9, .15)); pm.normal(pm.bump(pm.noise(26, 4), .14, .03)); podm = pm.m
    inn = clay('pod_in', '#A6DB62', '#C4EA84', rough=.4, coat=.2, sss=.3, ssr=(.5, .9, .2))
    # ---- pod: a long open boat with curled ends. front and back shell are two layers
    def shell(side, name, mat, top, lean):
        nu, nv = 90, 26; vs = []; at = []
        for i in range(nu+1):
            u = -1+2*i/nu; X = u*1.40; env = (1-abs(u)**3.2)**.55 if abs(u) < 1 else 0; lift = .50*abs(u)**2.6; bulge = 1+.10*math.cos((X)/.84*2*math.pi)
            for j in range(nv+1):
                t = j/nv; a = t*math.pi*.5*top; rr = .56*env*bulge
                y = side*rr*math.sin(a)*1.05; z = .40-rr*math.cos(a)*1.02+lift+side*0; vs.append((X, y-(.04 if side < 0 else -.0), z)); at.append(t)
        idx = np.arange((nu+1)*(nv+1)).reshape(nu+1, nv+1); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        o = mesh(name, vs, f, mat); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .07; m.offset = 0; m = o.modifiers.new('b', 'SUBSURF'); m.levels = m.render_levels = 1
        ed = [Vector(vs[idx[i, nv]]) for i in range(nu+1)][2:-2]; e = tube(name+'_lip', ed[::3]+[ed[-1]], [.03, .055, .06, .055, .03], mat, n=110, seg=14); return [o, e]
    front = shell(-1, 'podf', podm, 1.16, 0); back = shell(1, 'podb', inn, 1.55, 0)
    stem = [tube('st', [V3(1.33, 0, .90), V3(1.47, 0, 1.08), V3(1.43, 0, 1.28)], [.075, .055, .06], podm, n=24, seg=14), tube('tipc', [V3(-1.33, 0, .90), V3(-1.48, -.02, 1.06), V3(-1.42, -.05, 1.24), V3(-1.30, -.05, 1.17)], [.06, .035, .022, .012], podm, n=30, seg=12)]
    lm = leaf_mat('pealeaf', '#237A3B', '#6CC552', '#CDEB8E', ribw=.09)
    for sx, rot, ln in ((-1, -.95, .62), (1, .95, .62)):
        lf = leaf('pl', ln, .26, lm, loc=(sx*.98, .28, .98), rot=(-.1, rot, 0), ruffle=.02, waves=3, bend=.5, cup=.4); stem.append(lf)
    # ---- three heads
    heads = [(-.84, 1.07, .56, '#6CC23F', '#8ED957', 'l'), (0.0, 1.42, .60, '#4FAE3A', '#76CB4A', 'm'), (.84, 1.05, .56, '#93D14A', '#B4E565', 'r')]
    tm = clay('tendril', '#2F8F3C', '#58B548', rough=.35, coat=.3); browm = clay('pbrow', '#1F5E27', '#1F5E27', rough=.5); soil = soil_mat()
    fits = []
    for i, (x, z, r, c1, c2, nm) in enumerate(heads):
        t = NT('pea%d' % i); base = t.ramp(t.noise(1.8, 3), [(.3, c1), (.7, c2)]); base = blush(t, base, [(x-.36, z-.14, .14), (x+.36, z-.14, .14)], '#FF9E86', .75)
        t.base(base).set(rough=.30, coat=.45, coatr=.14, sss=.3, ssc=.12, ssr=(.5, .9, .2)); t.normal(t.bump(t.noise(20, 3), .08, .03)); hm = t.m
        g = lambda V, P, r=r, x=x, z=z: (r*np.sin((1-V)*np.pi)*(1+.012*np.sin(P*4)), z-.0+r*.97*np.cos((1-V)*np.pi)-.03*np.exp(-(np.sin((1-V)*np.pi)/.2)**2)*(V > .5), x+0*V, 0*V)
        h = revolve('head%d' % i, g, hm, 96, 64); bpy.context.view_layer.update(); b = bvh_of(h)
        top = V3(x, 0, z+r*.94)
        cur = {0: [(0, 0, 0), (-.05, -.02, .16), (-.20, -.05, .24), (-.28, -.06, .12), (-.19, -.06, .06), (-.14, -.06, .14)], 1: [(0, 0, 0), (.04, -.02, .20), (.20, -.05, .34), (.33, -.06, .22), (.24, -.06, .12), (.17, -.06, .20)], 2: [(0, 0, 0), (.02, 0, .16), (.14, -.03, .27), (.27, -.05, .19), (.20, -.05, .09), (.13, -.05, .15)]}[i]
        ten = [tube('ten', [top+V3(*q) for q in cur], [.045, .036, .030, .024, .018], tm, n=60, seg=12), leaf('tl', .20, .085, lm, loc=top+V3(.02, .02, .02), rot=(-.1, (.9 if i == 0 else -.9), 0), ruffle=0, thick=.014, bend=.6)]
        lid = clay('plid%d' % i, c1, c1, rough=.32, coat=.35, bump=0); lip = clay('plip%d' % i, c1, c2, rough=.32, coat=.35, bump=0)
        kwf = [dict(op=44, half=20, bt=-.02, smile=(.75, .45), teeth=(0,), gaze=.10), dict(op=66, half=26, bt=.0, teeth=(-.055, .055), gaze=.04, barch=.07), dict(op=58, half=24, bt=.035, slant=-6, smile=(.95, .62), teeth=(-.06, .045), gaze=-.10)][i]
        face(C, nm, 'head_%d' % (i+1), 24+i*4, h, b, x, z+.10, .215, .195, '#24441A', '#C5A23A', lid, line, browm, lip, z-.215, .175, kw['ins'], kw['tong'], tth, bz=z+.405, bw=.10, br=.030, tsize=(.048, .042), dep=.2, **kwf)
        C.faces[-1]['static'] = []
        C.layer('head_%d' % (i+1), [h]+ten, 22+i*4, V3(x, 0, z-r*.9), 'bob', 7)
        if garden == 'morning':
            fits += [ell('dummy', (x, 0, z), .01, hm)] if False else (straw_hat((x-.05, -.10, z+r*.80), .38, (.16, -.24, 0), '#E2453C') if i == 0 else daisy((x+.20, -.34, z+r*.80), .17, clay('petal', '#FFFDF6', '#FFF4E0', rough=.5, coat=0), clay('dcore', '#FFC21F', '#FFB000', bump=.6, scale=60), rot=(-.4, .0, .3)) if i == 1 else bow((x+.12, -.26, z+r*.86), .36, cloth('pbow', '#FF8FB3', '#FFFFFF', 'dots', scale=9), rot=(-.3, .25, .2)))
        elif garden == 'night':
            cols = [('#E4574F', '#FFF1DC'), ('#3D6FD9', '#FFF1DC'), ('#F2B134', '#FFF1DC')][i]; fits += beanie((x+.01, .05, z+r*.60), r*.84, cloth('bn%d' % i, cols[0], cols[0], knit=True), cloth('br%d' % i, cols[1], cols[1], knit=True), cloth('pm%d' % i, cols[1], cols[1]), rot=(.24, (-.12, .06, .12)[i], 0), h=.92)
        else:
            fits += glasses(b, (x-.215, x+.215), z+.10, .245, glow_mat('neon%d' % i, ['#FF4FC3', '#FFE14A', '#22F0E2'][i], 1.5, '#FFF6D8'), None, .024, .03, kind=['star', 'round', 'heart'][i], bridge=True)
        C.layers[-1]['fit'] = True
        if fits:
            C.layer('outfit_%d' % (i+1), fits, 25+i*4, V3(x, 0, z+r*.6), 'bob', 1.5, parent='head_%d' % (i+1)); fits = []
    bpy.context.view_layer.update(); bf = bvh_of(front[0])
    cr = crumbs(bf, 26, .30, soil, 8, (.016, .04), 1.0, .0)
    C.layer('back', back+stem, 10, V3(0, 0, 0), 'static', 0); C.layer('body', front+cr, 40, V3(0, 0, 0), 'body', 0, None)
    return C

# =================================================================== CARROT
def carrot(garden):
    C = Char('carrot'); kw, tth, line = common('car', '#4A1606')
    bendx = lambda z: .10*np.sin((z-.2)*1.15)
    def fn(V, P):
        z = -.25+2.40*V; r = (.36+.50*np.clip(V/.80, 0, 1)**1.05)*np.clip(1-np.clip((V-.66)/.34, 0, 1)**2.7, 0, 1)**.5*np.clip(V/.04, 0, 1)**.5
        z = z-.05*np.exp(-(r/.22)**2)*(V > .9)
        g = 0
        for zz, d, ph in ((.18, .03, 0), (.42, .026, 2), (.60, .022, 4.1), (.95, .018, 1), (1.78, .020, 3)): g = g+d*np.exp(-((z-zz-.02*np.sin(P*2+ph))/.022)**2)*(.35+.65*np.clip(np.sin(P+ph)*1.4+.3, 0, 1))
        return r*(1+.012*np.sin(P*3+1))-g, z, bendx(z), 0*z
    t = NT('carrot_skin'); co = t.coord(); base = t.ramp(t.noise(1.6, 4), [(.28, '#F2660E'), (.55, '#FF7F1F'), (.8, '#FF9A3A')])
    mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.4, 2.4, 22); t.l(co, mp.inputs[0]); st = t.noise(1.4, 3, .6, mp.outputs[0]); base = t.mix(t.math('MULTIPLY', t.ramp(st, [(.62, 0.0), (.72, 1.0)]), .35), base, '#C94A08')
    base = blush(t, base, [(-.50, 1.15, .18), (.64, 1.15, .18)], '#FF5B4A', .7)
    t.base(base).set(rough=.40, coat=.28, coatr=.2, sss=.28, ssc=.14, ssr=(1, .45, .12)); t.normal(t.bump(st, .10, .03, t.bump(t.noise(30, 4), .12, .03))); skin = t.m
    body = revolve('carrot', fn, skin, 180, 160); bpy.context.view_layer.update(); b = bvh_of(body); x0 = .08
    lid = clay('clid', '#EE6A12', '#F47A1E', rough=.38, coat=.25); lip = clay('clip', '#EE6410', '#F9782A', rough=.35, coat=.3); browm = clay('cbrow', '#A63C08', '#B84A10', rough=.5, bump=.3, scale=30)
    soil = soil_mat(); cr = crumbs(b, 22, .30, soil, 4, (.016, .04), .6, .0)
    face(C, 'main', 'body', 40, body, b, x0, 1.47, .275, .245, '#1D4A2E', '#7CCB5A', lid, line, browm, lip, 1.02, .22, kw['ins'], kw['tong'], tth, cr, op=38, half=14, bz=1.80, bw=.15, br=.042, bt=-.015, barch=.035, tilt=.12, teeth=(-.05, .06), tsize=(.055, .05), smile=(.95, .45), gaze=.08)
    # ---- fronds
    fm = clay('frond', '#2E8F3E', '#6BC24A', rough=.45, coat=.15, sss=.3, ssr=(.4, .9, .15)); g = np.random.default_rng(11); fr = []
    specs = [(-.95, 1.0), (-.55, 1.32), (-.12, 1.55), (.30, 1.48), (.72, 1.25), (1.1, .92), (-.30, 1.0), (.5, .95)]
    for k, (lean, ln) in enumerate(specs):
        ln *= .84; y = (-.12, .1, 0, .12, -.05, .08, -.16, -.15)[k]; p0 = V3(x0+.10*lean+.03, y*.5, 2.05); q = []
        for i in range(7):
            v = i/6; q.append(p0+V3(math.sin(lean*(.55+.7*v))*ln*v, y*v*1.6, math.cos(lean*(.55+.7*v))*ln*v*.92))
        fr.append(tube('fs', q, [.05, .036, .026, .014], fm, n=40, seg=12)); path = smooth_path(q, 60)
        for i in range(12, 60, 4):
            v = i/59; T = Vector(path[min(i+1, 59)]-path[i-1]).normalized(); c = Vector(path[i]); L = (.25*(1-abs(v-.55)*1.1)+.05)
            for s_ in (-1, 1):
                sd = T.cross(V3(0, -1, 0)).normalized()*s_; d = (sd*.85+T*.55).normalized(); e = c+d*L; fr.append(tube('fb', [c, c+d*L*.55+V3(0, -.02, 0), e], [.017, .02, .017], fm, n=8, seg=8))
                for w in (.45, .8):
                    m = c+d*L*w
                    for s2 in (-1, 1):
                        d2 = (d*.6+d.cross(V3(0, -1, 0)).normalized()*s2*.8).normalized(); fr.append(ell('fl', m+d2*.045, (.022, .022, .052), fm, rot=d2.to_track_quat('Z', 'Y').to_euler(), seg=10))
        fr.append(ell('ftip', path[-1], (.03, .03, .05), fm, seg=10))
    # ---- trowel bass
    wd = wood_mat('neck', '#C98A4B', '#8A5426'); stl = NT('steel'); stl.base(stl.ramp(stl.noise(3, 4), [(.3, '#B9C7CF'), (.7, '#E3ECEF')])).set(rough=.28, metal=.85); stl.normal(stl.bump(stl.noise(12, 4), .12, .03)); stl = stl.m
    red = plastic('grip', {'morning': '#2F6FC4', 'night': '#F2B134', 'greenhouse': '#FF4FC3'}[garden]); gold = metal('gold', '#E9B44C')
    e = link(bpy.data.objects.new('bass', None)); e.location = (x0-.02, -1.08, .60); e.rotation_euler = (.0, .92, 0)   # +z local = up the neck
    B = []; nu, nv = 25, 40; vs = []
    for j in range(nv+1):
        v = j/nv
        w = .335*math.sin(min(1, v/.62)*math.pi/2)**.75 if v < .62 else .335*(1-.10*((v-.62)/.38)**2)
        for i in range(nu+1): u = -1+2*i/nu; vs.append((u*w, -.10*(1-u*u)*-1+.0+.05, -.78+v*.86))
    idx = np.arange((nu+1)*(nv+1)).reshape(nv+1, nu+1); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); bl = mesh('blade', vs, f, stl, parent=e); m = bl.modifiers.new('s', 'SOLIDIFY'); m.thickness = .055; m = bl.modifiers.new('b', 'SUBSURF'); m.levels = m.render_levels = 1; B.append(bl)
    B.append(tube('rimb', [(-.33, .03, .07), (-.12, -.0, .10), (0, -.0, .11), (.12, -.0, .10), (.33, .03, .07)], [.04]*2, stl, n=30, seg=12, parent=e))
    B.append(tube('tang', [(0, 0, .02), (0, -.02, .30)], [.06, .055], stl, n=10, seg=16, parent=e)); B.append(tube('neck', [(0, -.02, .26), (0, -.02, .8), (0, -.02, 1.22)], [.075, .066, .085], wd, n=40, seg=20, parent=e, noise=.006)); B.append(ell('end', (0, -.02, 1.26), (.105, .105, .12), red, parent=e)); B.append(tube('fer', [(0, -.02, .27), (0, -.02, .36)], [.085]*2, red, n=8, seg=20, parent=e))
    for k, sx in enumerate((-.045, -.015, .015, .045)):
        B.append(tube('str', [(sx*1.5, -.035, -.42), (sx, -.11, .3), (sx*.9, -.115, 1.12)], [.0085]*2, gold, n=20, seg=8, parent=e)); B.append(ell('peg', ((-1)**k*.12, -.02, 1.02+.045*k), (.05, .03, .03), gold, parent=e, seg=14))
    B.append(rbox('bridge', (0, -.045, -.42), (.12, .035, .035), wd, .02, parent=e)); B.append(ell('pick', (0, .0, -.16), (.10, .05, .035), red, parent=e))
    armm = clay('carm', '#EE6A12', '#FB8428', rough=.4, coat=.25); mw = lambda *p: Vector((x0-.02, -1.08, .60))+Euler((0, .92, 0)).to_matrix() @ V3(*p)
    grip = mw(0, .06, .86); al = arm('arm_r', V3(x0+.62, -.30, .98), V3(1.12, -.62, .72), grip+V3(.06, .03, -.13), armm, .085, 'grip', Euler((0, .92, 0)).to_matrix() @ V3(0, 0, 1), 1, .92)
    pk = mw(.02, -.10, -.06); ar = arm('arm_l', V3(x0-.62, -.30, .95), V3(-.98, -.75, .72), pk+V3(-.24, -.05, .12), armm, .085, 'open', None, -1, .85)
    C.layer('leaves', fr, 10, V3(x0, 0, 2.05), 'sway', 7); C.layer('body', [body]+cr, 20, V3(0, 0, 0), 'body', 0, None)
    C.layer('prop', B, 55, V3(x0, -1.0, .6), 'nod', 3); C.layer('arm_r', al, 60, V3(x0+.62, -.30, .98), 'static', 0, 'prop'); C.layer('arm_l', ar, 61, V3(x0-.62, -.30, .95), 'pluck', 7)
    if garden == 'morning': fit = bandana(b, .86, cloth('cban', '#2F6FC4', '#FFFFFF', 'gingham', '#8FB6E6', 9), .0, .10, .34)
    elif garden == 'night': fit = scarf(b, .88, cloth('csc', '#3D6FD9', '#FFE9C9', 'stripes', scale=11), .11, .12, side=-1, ln=.42)
    else: fit = glasses(b, (x0-.285, x0+.285), 1.46, .285, plastic('cg', '#FF4FC3'), glass('cl', '#22D8F0', .38), .036, .06, kind='square')
    C.layer('outfit', fit, 50, V3(x0, -.6, 1.0), 'bob', 1.5); return C

# =================================================================== ONION
def onion(garden):
    C = Char('onion'); kw, tth, line = common('oni', '#4A1E0C')
    def prof(V, k=1.0):
        th = (1-V)*np.pi; z = .80+.92*np.cos(th); r = 1.03*np.sin(th)**.78
        neck = np.clip((z-1.30)/.42, 0, 1); z = z+.42*neck**2.0; r = np.where(V > .5, np.maximum(r*(1-.12*neck), .20*(V < .995)), r); return r*k, z
    def fn(V, P):
        r, z = prof(V); r = r*(1+.013*np.sin(P*9+z*1.2)+.009*np.sin(P*23)*np.clip(1.2-abs(z-.8), 0, 1)); return r, z, .05*np.clip(z-1.4, 0, 1)**1.2, 0*z
    t = NT('onion_skin'); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0]); ang = t.math('ARCTAN2', sep.outputs[0], t.math('MULTIPLY', sep.outputs[1], -1.0))
    lon = t.math('SINE', t.math('ADD', t.math('MULTIPLY', ang, 30.0), t.math('MULTIPLY', t.noise(2.5, 3), 3.0))); fine = t.math('SINE', t.math('MULTIPLY', ang, 83.0))
    base = t.ramp(t.noise(1.4, 4), [(.28, '#D9822B'), (.55, '#EDA246'), (.8, '#F8C06A')]); base = t.mix(t.math('MULTIPLY', t.ramp(t.math('ADD', t.math('MULTIPLY', lon, .5), .5), [(.72, 0.0), (.98, 1.0)]), .5), base, '#A9541A')
    base = t.mix(t.ramp(sep.outputs[2], [(.0, .55), (.30, 0.0)]), base, '#FBE3B4'); base = blush(t, base, [(-.62, .74, .21), (.62, .74, .21)], '#FF6F5E', .68)
    t.base(base).set(rough=t.ramp(t.noise(7, 3), [(.3, .24), (.7, .42)]), coat=.5, coatr=.12, sss=.3, ssc=.14, ssr=(1, .55, .2)); t.normal(t.bump(t.math('ADD', lon, t.math('MULTIPLY', fine, .5)), .16, .03)); skin = t.m
    body = revolve('onion', fn, skin, 220, 130); bpy.context.view_layer.update(); b = bvh_of(body)
    lid = clay('olid', '#DE8F38', '#E9A04A', rough=.34, coat=.35); lip = clay('olip', '#E08A3E', '#F0A052', rough=.32, coat=.4); browm = clay('obrow', '#8A4214', '#9A4E1C', rough=.5, bump=.3, scale=30)
    soil = soil_mat(); cr = crumbs(b, 22, .20, soil, 6, (.016, .04), .85, .0)
    face(C, 'main', 'body', 40, body, b, 0, 1.06, .335, .285, '#123E63', '#58C4E8', lid, line, browm, lip, .50, .25, kw['ins'], kw['tong'], tth, cr, op=62, half=22, bz=1.47, bw=.15, br=.036, bt=-.075, barch=.05, slant=10, ah=.95, teeth=(-.06, .06), tsize=(.058, .05), smile=(.75, .5), pupil=.46, lashes=line, half_brow=.02)
    # tears that well up in the lower lid
    # ---- sprouts
    sm = NT('sprout'); al = sm.attr('along').outputs['Fac']; sm.base(sm.ramp(al, [(.0, '#F3E3A6'), (.25, '#B9D862'), (.6, '#4FA944'), (1, '#2E8A3A')])).set(rough=.32, coat=.4, sss=.3, ssc=.1, ssr=(.5, .9, .2)); sm.normal(sm.bump(sm.noise(18, 2), .08, .03)); sm = sm.m
    lv = [tube('sp', [V3(.05+x, y, 1.98), V3(.06+x*1.6, y, 2.35), V3(.06+x*2.6+c*.35, y-.03, 2.35+h*.7), V3(.06+x*3+c, y-.05, 2.35+h)], [.10, .085, .06, .018], sm, n=50, seg=18) for x, y, h, c in ((-.07, .05, .72, -.34), (.06, .06, .92, .16), (0, -.06, .55, .52), (-.03, -.02, .98, -.04))]
    lv += [tube('dry', [V3(.05+math.sin(a)*.17, -math.cos(a)*.17, 1.98), V3(.05+math.sin(a)*.24, -math.cos(a)*.24, 2.14), V3(.05+math.sin(a)*.34, -math.cos(a)*.34, 2.22)], [.05, .035, .008], skin, n=14, seg=10) for a in (-1.2, -.35, .5, 1.3)]
    # ---- peel: papery petals open round the base
    pt = NT('peel'); mid = pt.attr('mid').outputs['Fac']; a2 = pt.attr('along').outputs['Fac']; c = pt.ramp(pt.math('ADD', pt.math('MULTIPLY', a2, .7), pt.math('MULTIPLY', pt.noise(4, 4), .4)), [(.2, '#E9A24A'), (.6, '#C8752A'), (1, '#9A4A18')]); ln = pt.math('SINE', pt.math('MULTIPLY', mid, 30.0)); c = pt.mix(pt.math('MULTIPLY', pt.ramp(ln, [(.6, 0.0), (1, 1.0)]), .35), c, '#8E4216')
    pt.base(c).set(rough=.36, coat=.35, sss=.35, ssc=.06, ssr=(1, .6, .25)); pt.normal(pt.bump(ln, .2, .02)); pt = pt.m; peel = {}
    for nm, items in (('peel_l', ((-1.25, .95, .42, .62), (-.72, .70, .36, .95))), ('peel_r', ((1.25, .95, .42, .62), (.72, .66, .36, 1.0)))):
        o = []
        for a, L, W, lean in items: o.append(leaf('pe', L, W, pt, loc=(math.sin(a)*.72, -math.cos(a)*.72, -.10), rot=(0, 0, 0), bend=.9, ruffle=.05, waves=2.5, cup=.55, thick=.022, seed=int(9+a*3), shape=.9)); o[-1].rotation_euler = (lean*.55, 0, a)
        peel[nm] = o
    armm = clay('oarm', '#E59A45', '#F0AE5C', rough=.36, coat=.35)
    al_ = arm('arm_l', V3(-.90, -.32, .62), V3(-1.22, -.62, .55), V3(-1.28, -.78, .92), armm, .085, 'open', None, -1, .92)
    ar_ = arm('arm_r', V3(.90, -.32, .56), V3(1.12, -.85, .30), V3(.78, -1.12, .30), armm, .085, 'open', None, 1, .88)
    C.layer('leaves', lv, 10, V3(.05, 0, 1.98), 'sway', 8); C.layer('body', [body]+cr, 20, V3(0, 0, 0), 'body', 0, None)
    C.layer('peel_l', peel['peel_l'], 52, V3(-.7, -.5, 0), 'peel_l', 9); C.layer('peel_r', peel['peel_r'], 52, V3(.7, -.5, 0), 'peel_r', 9)
    C.layer('arm_l', al_, 60, V3(-.90, -.32, .62), 'raise_l', 14); C.layer('arm_r', ar_, 61, V3(.90, -.32, .56), 'raise_r', 6)
    if garden == 'morning': dp, dn = hit(b, .30, 1.66); fit = daisy(dp+dn*.05, .27, clay('petal', '#FFFDF6', '#FFF0E4', rough=.5, coat=0), clay('dcore', '#FFC21F', '#FFB000', bump=.6, scale=60), rot=(-.5, .1, .45))
    elif garden == 'night': fit = headphones(b, 1.02, 1.95, plastic('muff', '#FFF1DC'), cloth('muffp', '#7E8CFF', '#6E7BF0'), None, .26)
    else:
        lampc = [glow_mat('p%d' % i, c, 1.5) for i, c in enumerate(('#FF4FC3', '#22F0E2', '#FFE14A'))]; fit = []
        for k in range(15):
            a = -1.45+2.9*k/14; p, n = rad(b, a, .205+.02*0); fit.append(ell('pearl', p+n*.07, (.062, .062, .062), lampc[k % 3], seg=20))
        fit = [o for o in fit]; 
        bp, bn = hit(b, .0, 1.62); cr_ = bow(bp+bn*.06, .62, plastic('obow', '#7B4DFF'), rot=(-.55, 0, 0)); fit += cr_
    C.layer('outfit', fit, 50, V3(.1, -.4, 1.6), 'bob', 2); return C

# =================================================================== CORN
def corn(garden):
    C = Char('corn'); kw, tth, line = common('cor', '#4A2606')
    ROW, COL = 15, 18; H = 2.50; Z0 = -.22
    def env(v): return .77*np.clip(1-np.clip((v-.40)/.62, 0, 1)**2.0*.50, 0, 1)*np.sqrt(np.clip(1-np.clip((v-.74)/.26, 0, 1)**2.6, 0, 1))*np.clip(v/.05, 0, 1)**.4
    def fn(V, P):
        row = V*ROW; off = (np.floor(row) % 2)*.5*0; fr = row-np.floor(row)-.5; col = P/(2*np.pi)*COL+off; fc = col-np.floor(col)-.5
        k = (1-np.clip(np.abs(fr*2), 0, 1)**4)**.5*(1-np.clip(np.abs(fc*2), 0, 1)**4)**.5; r = env(V); smooth = np.clip((1-V)/.04, 0, 1); return r*(1-.0)+(.115*k-.06)*smooth*np.minimum(1, r/.3), Z0+H*V+.0*k, .05*np.sin(V*2.2), 0*V
    cell = lambda V, P: (np.floor(V*ROW)*7.13+np.floor(P/(2*np.pi)*COL)*3.77) % 1.0
    def kern(V, P):
        fr = V*ROW % 1-.5; fc = P/(2*np.pi)*COL % 1-.5; return (1-np.clip(np.abs(fr*2), 0, 1)**3)*(1-np.clip(np.abs(fc*2), 0, 1)**3)
    t = NT('corn_skin'); ce = t.attr('cell').outputs['Fac']; kk = t.attr('kern').outputs['Fac']; base = t.ramp(ce, [(.0, '#FFB81C'), (.35, '#FFC933'), (.7, '#FFD75A'), (1, '#FFE486')]); base = t.mix(t.ramp(kk, [(.0, .85), (.35, 0.0)]), base, '#E08A10'); base = blush(t, base, [(-.50, 1.09, .20), (.60, 1.09, .20)], '#FF7F50', .62)
    t.base(base).set(rough=.22, coat=.55, coatr=.10, sss=.35, ssc=.10, ssr=(1, .6, .15)); t.normal(t.bump(t.noise(16, 2), .06, .03)); skin = t.m
    body = revolve('corn', fn, skin, 18*14, 15*13, attr={'cell': cell, 'kern': kern}); bpy.context.view_layer.update()
    # smooth proxy for face fitting so that eyes and mouth sit cleanly on the rows
    prox = revolve('cproxy', lambda V, P: (env(V)+.045, Z0+H*V, .05*np.sin(V*2.2), 0*V), skin, 96, 80); bpy.context.view_layer.update(); b = bvh_of(prox); bpy.data.objects.remove(prox); x0 = .05
    lid = clay('nlid', '#FFC02A', '#FFCE4A', rough=.28, coat=.45); lip = clay('nlip', '#FFB21E', '#FFC640', rough=.28, coat=.45); browm = clay('nbrow', '#A85A0A', '#B9680F', rough=.5, bump=.3, scale=30)
    soil = soil_mat(); cr = crumbs(b, 20, .22, soil, 5, (.016, .04), .72, .0)
    face(C, 'main', 'body', 40, body, b, x0, 1.40, .29, .27, '#3B1C57', '#A873E0', lid, line, browm, lip, .90, .26, kw['ins'], kw['tong'], tth, cr, op=72, half=26, low=-74, bz=1.80, bw=.14, br=.038, bt=.0, barch=.08, teeth=(-.075, .075), tsize=(.070, .062), smile=(.9, .62), pupil=.44, sink=.30)if False else None
    face(C, 'main', 'body', 40, body, b, x0, 1.40, .29, .27, '#3B1C57', '#A873E0', lid, line, browm, lip, .90, .26, kw['ins'], kw['tong'], tth, cr, op=72, half=26, low=-74, bz=1.80, bw=.14, br=.038, bt=.0, barch=.08, teeth=(-.075, .075), tsize=(.070, .062), smile=(.9, .62), pupil=.44)
    # ---- silk
    sk = clay('silk', '#E8A13A', '#FFE08A', rough=.35, coat=.4, sss=.3, bump=.05); g = np.random.default_rng(3); silk = []
    for k in range(54):
        a = g.uniform(0, 6.28); r0 = g.uniform(.02, .20); ln = g.uniform(.55, 1.0); sx = math.sin(a)*r0; sy = -math.cos(a)*r0; lean = sx*2.4+.55+g.normal()*.10; p0 = V3(x0+sx, sy, 2.20-r0*.25)
        silk.append(tube('sk', [p0, p0+V3(lean*.16, sy*.2, ln*.55), p0+V3(lean*.62, sy*.5-.04, ln*.80+g.uniform(-.06, .06)), p0+V3(lean*1.05+g.normal()*.05, sy*.6-.08, ln*.42+g.uniform(-.16, .1))], [.020, .026, .024, .013], sk, n=30, seg=9))
    # ---- husk: a cape of long leaves, two of them wave like arms
    hm = leaf_mat('husk', '#4C9A3C', '#A5D45E', '#DDF0A6', ribw=.05, vein=.12, rough=.42); hk = []
    def husk(a, L, W, lean, bend, seed, loc=None): o = leaf('hk', L, W, hm, loc=loc or (math.sin(a)*.62, -math.cos(a)*.62, -.22), bend=bend, ruffle=.035, waves=2.0, cup=.55, thick=.03, seed=seed, shape=.85); o.rotation_euler = (lean, 0, a); return o
    back = [husk(2.0, 2.15, .56, .34, .55, 1), husk(-2.0, 2.15, .56, .34, .55, 2), husk(2.7, 2.35, .56, .10, .2, 3), husk(-2.7, 2.30, .56, .10, .2, 8)]
    al_ = [husk(-1.30, 1.62, .46, .52, 1.0, 4), husk(-.78, .86, .40, .30, 1.1, 6)]; ar_ = [husk(1.30, 1.62, .46, .52, 1.0, 5), husk(.78, .80, .40, .30, 1.1, 7)]
    # ---- lit kernels, four rows for the arpeggio
    lits = []
    for j, rows in enumerate(((3, 4), (6, 7), (9, 10), (12, 13))):
        em = emit('lit%d' % j, ['#FF9E2C', '#FFD84A', '#FFF08A', '#FFFFFF'][j], 1.6); pt = []
        for r_ in rows:
            for c_ in range(COL):
                if (c_*5+r_*3+j) % 3 == 0: continue
                P = (c_+.5)/COL*2*np.pi; V = (r_+.5)/ROW; rr, zz, xx, yy = fn(np.array(V), np.array(P)); d = V3(math.sin(P), -math.cos(P), 0)
                if d.y > .1: continue
                p = V3(xx, 0, zz)+d*float(rr-.028); pt.append(ell('lk', p, (.105*float(env(np.array(V)))/.8, .05, .068), em, rot=(0, 0, P), seg=20))
        lits.append(pt)
    C.layer('leaves', silk, 10, V3(x0, 0, 2.05), 'sway', 6); C.layer('back', back, 8, V3(0, .3, 0), 'sway', 2); C.layer('body', [body]+cr, 20, V3(0, 0, 0), 'body', 0, None)
    for j, pt in enumerate(lits): C.layer('lit_%d' % (j+1), pt, 30+j, V3(0, 0, 0), 'lit', 0)
    C.layer('arm_l', al_, 60, V3(-.62, -.2, -.1), 'wave_l', 7); C.layer('arm_r', ar_, 60, V3(.62, -.2, -.1), 'wave_r', 7)
    if garden == 'morning': fit = band('hb', b, 1.96, .075, .04, cloth('sweat', '#E2453C', '#FFFFFF', 'zstripes', scale=46), tilt=.05); fit = [fit]
    elif garden == 'night': fit = fairy(b, (.62, .10), clay('wire', '#26433A', '#26433A'), [glow_mat('fb%d' % i, c, 5) for i, c in enumerate(('#FFC04A', '#FF7A4D', '#FFE79A'))], 11, 1.0, -1.57, .05)+beanie((x0, .02, 1.86), .52, cloth('nbn', '#D8436B', '#C93860', knit=True), cloth('nbr', '#FFF1DC', '#FFF1DC', knit=True), None, rot=(.12, .05, 0), h=.95) if False else fairy(b, (.66, .16), clay('wire', '#26433A', '#26433A'), [glow_mat('fb%d' % i, c, 5) for i, c in enumerate(('#FFC04A', '#FF7A4D', '#FFE79A'))], 11, 1.0, -1.57, .05)
    else: fit = glasses(b, (x0-.30, x0+.30), 1.39, .32, glow_mat('nneon', '#FF4FC3', 1.5), None, .032, .06, kind='star')
    C.layer('outfit', fit, 50, V3(x0, -.4, 1.4), 'bob', 1.5); return C

# =================================================================== AUBERGINE
def aubergine(garden):
    C = Char('aubergine'); kw, tth, line = common('aub', '#170624')
    ctr = lambda z: .20*np.clip((z-1.0)/1.3, 0, 1.2)**1.6
    def fn(V, P):
        th = (1-V)*np.pi; s = np.sin(th); z = 1.02+1.30*np.cos(th); k = np.clip((z-.75)/1.5, 0, 1); r = 1.02*s**.74*(1-.40*k**1.35); return r*(1+.014*np.sin(P*2+.5)), z, ctr(z), 0*z
    t = NT('aub_skin'); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0]); base = t.ramp(t.noise(1.3, 3), [(.28, '#45186E'), (.55, '#5B2390'), (.8, '#7433AE')])
    base = t.mix(t.ramp(t.math('MULTIPLY', sep.outputs[2], .4), [(.82, 0.0), (.96, .8)]), base, '#B98BD9'); base = blush(t, base, [(-.60, .92, .22), (.70, .92, .22)], '#E873C8', .6)
    t.base(base).set(rough=.26, coat=.8, coatr=.16, sss=.18, ssc=.12, ssr=(.7, .2, 1)); t.normal(t.bump(t.noise(5, 2), .04, .05)); skin = t.m
    body = revolve('aub', fn, skin, 180, 130); bpy.context.view_layer.update(); b = bvh_of(body); x0 = .06
    lid = clay('alid', '#6A2CA0', '#7A38B2', rough=.24, coat=.7, bump=.03); lip = clay('alip', '#6A2CA0', '#7E3BB6', rough=.24, coat=.7, bump=.03); browm = clay('abrow', '#26093F', '#2E0D4A', rough=.45)
    soil = soil_mat(); cr = crumbs(b, 22, .24, soil, 9, (.016, .04), .85, .0)
    face(C, 'main', 'body', 40, body, b, x0, 1.26, .305, .27, '#4B2A08', '#E9B949', lid, line, browm, lip, .74, .21, kw['ins'], kw['tong'], tth, cr, op=22, half=2, low=-58, bz=1.66, bw=.15, br=.036, bt=-.055, barch=.045, slant=6, teeth=(.0,), tsize=(.06, .045), smile=(.8, .42), pupil=.48, half_brow=.0, ah=.75)
    cm = NT('calyx'); cm.base(cm.ramp(cm.noise(3, 4), [(.3, '#3F7D34'), (.7, '#7DB34C')])).set(rough=.45, coat=.2, sss=.2, ssc=.08, ssr=(.4, .9, .15)); cm.normal(cm.bump(cm.noise(22, 4), .25, .03)); cm = cm.m
    # calyx star lying on the shoulder
    ZT = 2.30; cx = float(ctr(np.array(2.3))); vs = []; NR, NA = 26, 180
    for i in range(NR+1):
        for j in range(NA):
            a = 2*math.pi*j/NA; lobe = .34+.42*abs(math.cos(a*2.5+.35))**1.5; q = i/NR*lobe; X = math.sin(a)*q; Y = -math.cos(a)*q
            inv = b[1].inverted(); loc, n, _, _ = b[0].ray_cast(inv @ V3(cx+X*.82, Y*.82, 5), V3(0, 0, -1))
            zz = loc.z if loc else 1.2; lift = .035+.05*(i/NR)**3*(lobe-.3); nn = n if n else V3(0, 0, 1); vs.append((loc or V3(cx+X, Y, zz))+nn*lift)
    idx = np.arange((NR+1)*NA).reshape(NR+1, NA); f = np.stack([idx[:-1], idx[1:], np.roll(idx, -1, 1)[1:], np.roll(idx, -1, 1)[:-1]], -1).reshape(-1, 4)
    cal = mesh('cal', vs, f, cm); m = cal.modifiers.new('s', 'SOLIDIFY'); m.thickness = .06; m.offset = 0; m = cal.modifiers.new('b', 'SUBSURF'); m.levels = m.render_levels = 1
    stem = tube('stem', [V3(cx, 0, 2.28), V3(cx+.05, 0, 2.55), V3(cx+.22, -.03, 2.78), V3(cx+.40, -.05, 2.84)], [.15, .095, .085, .115], cm, n=40, seg=20, noise=.012)
    armm = clay('aarm', '#5B2390', '#6E2FA6', rough=.24, coat=.7, bump=.04)
    al_ = arm('arm_l', V3(-.84, -.36, .72), V3(-1.02, -.84, .40), V3(-.62, -1.12, .30), armm, .095, 'open', None, -1, .86); ar_ = arm('arm_r', V3(.90, -.36, .72), V3(1.08, -.84, .40), V3(.68, -1.12, .30), armm, .095, 'open', None, 1, .86)
    C.layer('body', [body]+cr, 20, V3(0, 0, 0), 'body', 0, None); C.layer('leaves', [cal, stem], 45, V3(cx, 0, 2.28), 'sway', 3)
    if garden == 'morning':
        mk = cloth('mask', '#8FD3F2', '#79C2E6'); fit = [band('ms', b, 1.80, .045, .03, cloth('mst', '#FFFFFF', '#F4F4F4'), tilt=.03)]
        for s_ in (-1, 1): p, n = hit(b, x0+.05+s_*.21, 1.82); fit.append(ell('mk', p+n*.05, (.25, .07, .17), mk, rot=(0, 0, math.atan2(n.x, -n.y)))); fit.append(tube('ml', [p+n*.115+V3(x, 0, -.02-.06*(1-(x/.11)**2)) for x in (-.11, -.05, 0, .05, .11)], [.014]*2, line, n=20, seg=8))
        p, n = hit(b, x0+.05, 1.81); fit.append(ell('mk', p+n*.05, (.12, .05, .10), mk))
    elif garden == 'night': fit = nightcap((cx-.02, .02, 2.02), .56, cloth('ncap', '#3D55C9', '#FFE9A8', 'dots', scale=5.2), cloth('ncb', '#FFF1DC', '#FFF1DC', knit=True), cloth('ncp', '#FFE9A8', '#FFE9A8'), rot=(.16, .05, 0), side=-1, ln=1.6)
    else: fit = glasses(b, (x0-.315, x0+.315), 1.25, .325, glow_mat('aneon', '#FFB13E', 1.5), None, .034, .06)
    C.layer('outfit', fit, 50, V3(cx, -.1, 2.0), 'bob', 2); C.layer('arm_l', al_, 60, V3(-.84, -.36, .72), 'hug_l', 5); C.layer('arm_r', ar_, 60, V3(.90, -.36, .72), 'hug_r', 5)
    if garden == 'night': C.layers = [l for l in C.layers if l['id'] != 'leaves']
    return C

# =================================================================== CHILI
def chili(garden):
    C = Char('chili'); kw, tth, line = common('chi', '#3A0404')
    # spine: sits upright, the tip whips over like a flame
    sp = smooth_path([(.10, 0, -.30), (.02, 0, .30), (-.10, 0, 1.0), (-.06, 0, 1.72), (.12, 0, 2.32), (.48, -.02, 2.82), (.96, -.05, 2.92), (1.20, -.06, 2.66)], 150)
    R = np.interp(np.linspace(0, 1, 150), [0, .06, .18, .34, .48, .60, .72, .84, .94, 1], [.70, .72, .75, .73, .65, .51, .35, .20, .10, .035])
    t = NT('chili_skin'); al = t.attr('along').outputs['Fac']; base = t.ramp(t.noise(1.5, 3), [(.28, '#C80F12'), (.55, '#E5231B'), (.8, '#F5402A')]); base = t.mix(t.ramp(al, [(.70, 0.0), (1, .85)]), base, '#FF9A1F'); base = blush(t, base, [(-.60, .95, .17), (.42, .95, .17)], '#FF8A5C', .7)
    t.base(base).set(rough=.16, coat=.95, coatr=.05, sss=.22, ssc=.12, ssr=(1, .25, .1)); t.normal(t.bump(t.noise(4, 2), .06, .05)); skin = t.m
    body = tube('chili', sp[::6], R[::6], skin, n=150, seg=96, noise=.012, seed=2); bpy.context.view_layer.update(); b = bvh_of(body); x0 = -.05
    lid = clay('hlid', '#D4181A', '#E0281E', rough=.22, coat=.7, bump=.03); lip = clay('hlip', '#D81C1A', '#EA3524', rough=.2, coat=.8, bump=.02); browm = clay('hbrow', '#5A0508', '#6B090C', rough=.45, bump=.2)
    soil = soil_mat(); cr = crumbs(b, 14, .16, soil, 5, (.016, .036), .7, .0)
    face(C, 'main', 'body', 40, body, b, -.09, 1.38, .265, .235, '#5B1A04', '#FFB52E', lid, line, browm, lip, .86, .245, kw['ins'], kw['tong'], tth, cr, op=46, half=16, low=-56, bz=1.655, bw=.165, br=.052, bt=.075, barch=.015, slant=-17, teeth=(-.12, .12), tsize=(.045, .075), smile=(.95, .42), tilt=.10, pupil=.40, ah=.7, half_brow=-.03)
    cm = NT('ccal'); cm.base(cm.ramp(cm.noise(3, 4), [(.3, '#2C8A3A'), (.7, '#6CC04A')])).set(rough=.34, coat=.4, sss=.2, ssc=.08, ssr=(.4, .9, .15)); cm.normal(cm.bump(cm.noise(22, 4), .16, .03)); cm = cm.m
    # ---- leaf ruff at the collar of the soil
    lm = leaf_mat('chl', '#1F7A36', '#63C04C', '#D6F0A0', ribw=.09); ruff = []
    for k, a in enumerate((-1.75, -1.05, -.36, .36, 1.05, 1.75)): o = leaf('rf', .52 if abs(a) > .5 else .44, .27, lm, loc=(-.02+math.sin(a)*.66+.06, -math.cos(a)*.66, -.10), bend=1.0, ruffle=.02, waves=2, cup=.4, thick=.025, seed=k); o.rotation_euler = (.62, 0, a); ruff.append(o)
    armm = clay('harm', '#D4181A', '#EA3322', rough=.2, coat=.8, bump=.03)
    al_ = arm('arm_l', V3(-.72, -.26, .74), V3(-1.20, -.50, .50), V3(-1.18, -.76, .82), armm, .080, 'fist', None, -1, .92); ar_ = arm('arm_r', V3(.58, -.26, .74), V3(1.08, -.50, .56), V3(1.14, -.76, .92), armm, .080, 'fist', None, 1, .92)
    C.layer('body', [body]+cr, 20, V3(0, 0, 0), 'body', 0, None); C.layer('leaves', ruff, 48, V3(0, -.3, 0), 'sway', 2)
    if garden == 'morning': fit = [band('hbd', b, 1.90, .085, .035, cloth('ban', '#FFFFFF', '#2F6FC4', 'zstripes', scale=60), tilt=.04)]+[tube('kt', [V3(-.60, -.05, 1.88), V3(-.85, -.10, 1.84), V3(-1.0+.08*i, -.12, 1.62-.10*i)], [.05, .075, .06], cloth('ban2', '#FFFFFF', '#2F6FC4', 'stripes', scale=6), n=20, seg=14) for i in (0, 1)]
    elif garden == 'night': fit = scarf(b, .43, cloth('hsc', '#6E7BF0', '#FFE9C9', 'stripes', scale=12), .10, .11, side=1, ln=.40)
    else: fit = goggles(b, 1.93, cloth('gst', '#2A1C66', '#2A1C66'), plastic('gfr', '#22D8E8'), glow_mat('gln', '#FF4FC3', 1.6, '#FFB6EA'), r=.17, gap=.24)
    C.layer('outfit', fit, 50, V3(0, -.3, 1.9), 'bob', 1.5); C.layer('arm_l', al_, 60, V3(-.76, -.26, .74), 'pump_l', 12); C.layer('arm_r', ar_, 60, V3(.66, -.26, .74), 'pump_r', 12); return C

# =================================================================== MUSHROOM
def mushroom(garden):
    C = Char('mushroom'); kw, tth, line = common('mus', '#3B2418')
    def fn(V, P):
        z = -.25+2.1*V; r = .72-.10*np.sin(np.clip((z)/1.75, 0, 1)*np.pi)**1.0+.10*np.clip((.35-z)/.5, 0, 1); r = r*np.clip(V/.05, 0, 1)**.4*np.clip((1-V)/.04, 0, 1)**.4; return r*(1+.012*np.sin(P*7)+.008*np.sin(P*17)), z, .0*z, 0*z
    t = NT('stem_skin'); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0]); mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, .9); t.l(co, mp.inputs[0]); fb = t.noise(2.2, 4, .6, mp.outputs[0])
    base = t.ramp(fb, [(.3, '#F2DDBE'), (.7, '#FFF4E0')]); base = t.mix(t.ramp(sep.outputs[2], [(.0, .7), (.35, 0.0)]), base, '#C9A27A'); base = blush(t, base, [(-.46, .80, .17), (.46, .80, .17)], '#FF9C8A', .75)
    t.base(base).set(rough=.55, coat=.1, sss=.35, ssc=.14, ssr=(1, .6, .4)); t.normal(t.bump(fb, .22, .03)); skin = t.m
    body = revolve('stem', fn, skin, 160, 110); bpy.context.view_layer.update(); b = bvh_of(body)
    lid = clay('mlid', '#EBD0AC', '#F2DCBC', rough=.5, coat=.1); lip = clay('mlip', '#E9B79A', '#F0C4A8', rough=.4, coat=.2); browm = clay('mbrow', '#8A6244', '#9A7050', rough=.6, bump=.3, scale=30)
    soil = soil_mat(); cr = crumbs(b, 22, .26, soil, 9, (.016, .04), .7, .0)
    face(C, 'main', 'body', 40, body, b, 0, 1.08, .275, .25, '#0E4A4A', '#46D1BE', lid, line, None, lip, .60, .20, kw['ins'], kw['tong'], tth, cr, op=78, half=30, low=-78, big=(1.14, .88), teeth=(.03,), tsize=(.075, .065), smile=(.85, -.0), pupil=.36, gaze=.16, mo=(.62, .72))
    sm = C.faces[0]['mouth']; sm['smile'] = [body]+line_mouth(b, 0, .61, .19, .06, line, .026, 'ms', dimple=False, wob=.035)
    # ---- cap: verdigris teal with cream flecks, tilted
    e = link(bpy.data.objects.new('cap', None)); e.location = (0, 0, 1.70); e.rotation_euler = (.10, -.10, 0)
    def cap(V, P):
        a = V; up = np.clip((a-.30)/.70, 0, 1); rr = np.where(a < .30, .45+(1.40-.45)*(a/.30)**.8, 1.40*np.clip(np.cos(up*np.pi/2), 0, 1)**.72); z = np.where(a < .30, .06-.10*np.sin(a/.30*np.pi/2), -.04+1.0*np.sin(up*np.pi/2)**.95); w = 1+.022*np.sin(P*5+1)*(rr/1.4)**2; return rr*w, z+.03*np.sin(P*3)*(rr/1.4)**3, 0*P, 0*P
    t = NT('cap_skin'); co = t.coord(); sep = t.n('ShaderNodeSeparateXYZ'); t.l(co, sep.inputs[0]); base = t.ramp(t.noise(1.5, 4), [(.28, '#0F8C8C'), (.55, '#1FB0A6'), (.8, '#4CCDB9')]); base = t.mix(t.ramp(sep.outputs[2], [(.62, 0.0), (.98, .75)]), base, '#0A6A78'); base = t.mix(t.ramp(sep.outputs[2], [(.0, .85), (.10, 0.0)]), base, '#BDEFE0')
    t.base(base).set(rough=.24, coat=.7, coatr=.08, sss=.2, ssc=.12, ssr=(.2, .8, .9)); t.normal(t.bump(t.noise(14, 3), .08, .03)); capo = revolve('cap', cap, t.m, 200, 120, e)
    gl = NT('gill'); sep = gl.n('ShaderNodeSeparateXYZ'); gl.l(gl.coord(), sep.inputs[0]); an = gl.math('SINE', gl.math('MULTIPLY', gl.math('ARCTAN2', sep.outputs[0], sep.outputs[1]), 70.0)); gl.base(gl.ramp(gl.math('ADD', gl.math('MULTIPLY', an, .5), .5), [(.2, '#C9A98C'), (.8, '#FFEBD3')])).set(rough=.6, sss=.2, ssc=.06); gl.normal(gl.bump(an, .5, .04))
    gills = revolve('gills', lambda V, P: (np.where(V < .5, 1.30*V*2, 1.30*(2-V*2)), np.where(V < .5, -.075+.03*V*2, -.0), 0*P, 0*P), gl.m, 96, 24, e)
    fm = clay('fleck', '#FFF6E2', '#FFEFD0', rough=.55, coat=.1, sss=.3, bump=.5, scale=34); g = np.random.default_rng(6); fl = []; bpy.context.view_layer.update(); bc = bvh_of(capo)
    for (x, z, r) in ((-.75, 2.15, .13), (-.22, 2.40, .17), (.42, 2.28, .14), (.95, 2.08, .11), (.12, 2.03, .10), (-1.12, 1.90, .09), (-.42, 1.96, .075), (.68, 1.90, .085), (1.18, 1.84, .06), (-.05, 2.65, .09), (.62, 2.56, .08), (-.62, 2.52, .075)):
        p, n = hit(bc, x, z)
        if p is None: continue
        fl.append(ell('fk', p+n*.01, (r, r*.85, r*.38), fm, rot=n.to_track_quat('Z', 'Y').to_euler(), noise=.10, seed=int(g.integers(99)), seg=30))
    skirt = torus('ring', lambda V, P: (.70+.05*np.cos(V*2*np.pi)+.05*np.sin(P*11)*np.clip(-np.sin(V*2*np.pi), 0, 1), .345+.07*np.sin(V*2*np.pi)+.012*np.sin(P*11), 0*P, 0*P), clay('skirt', '#FFEFD6', '#FFF8EA', rough=.5, sss=.3))
    # ---- acorn shakers
    armm = clay('marm', '#EFD6B4', '#FBE8CC', rough=.5, coat=.1); nut = clay('nut', '#B5702E', '#D28C42', rough=.25, coat=.6); cup = clay('cup', '#6E4424', '#8A5A32', rough=.7, bump=1.0, scale=26); tw_ = wood_mat(); A = {}
    for s_, nm in ((-1, 'arm_l'), (1, 'arm_r')):
        wr = V3(s_*1.12, -.86, .72); ax = V3(s_*.20, -.20, .95).normalized(); o = arm(nm, V3(s_*.62, -.30, .55), V3(s_*1.04, -.60, .40), wr, armm, .080, 'grip', ax, s_, .88); h = wr+V3(0, -.08, .07); o.append(tube('h', [h-ax*.14, h+ax*.26], [.034, .034], tw_, n=10, seg=12))
        c = h+ax*.40; q = ax.to_track_quat('Z', 'Y').to_euler(); o.append(ell('nut', c+ax*.05, (.165, .165, .20), nut, rot=q)); o.append(ell('cup', c-ax*.045, (.185, .185, .12), cup, rot=q, noise=.02)); o.append(ell('pt', c+ax*.25, (.03, .03, .05), nut, rot=q)); A[nm] = o
    C.layer('body', [body, skirt]+cr, 20, V3(0, 0, 0), 'body', 0, None); capl = [capo, gills]+fl
    if garden == 'morning':
        # a small snail rides on the cap
        sh = clay('shell', '#F2A65A', '#D9772E', rough=.25, coat=.6); sn = clay('snail', '#F6D9A8', '#EFC58A', rough=.3, coat=.4); p, n = hit(bc, .62, 2.38); c = p+V3(.02, .02, .10)
        capl += [tube('sb', [c+V3(-.24, -.04, -.03), c+V3(0, -.05, -.05), c+V3(.20, -.05, -.02), c+V3(.27, -.06, .12)], [.03, .07, .075, .065], sn, n=30, seg=14), tube('sh', [c+V3(math.cos(a)*(.17-.021*a)-.01, -.05-.012*a, math.sin(a)*(.17-.021*a)+.14) for a in np.linspace(-1.2, 6.6, 30)], [.075, .06, .035], sh, n=90, seg=16)]
        for dx in (-.03, .05): capl += [tube('st', [c+V3(.27+dx, -.07, .15), c+V3(.29+dx*1.6, -.08, .27)], [.014, .012], sn, n=8, seg=8), ell('se', c+V3(.29+dx*1.6, -.09, .29), .026, line, seg=12)]
    elif garden == 'night':
        lan = lantern((.98, -.95, 1.50), .20, glow_mat('lant', '#FFB13E', 6, '#FFF3C8'), metal('lfr', '#C99A4A', .35)); capl += lan+[tube('lh', [V3(.98, -.95, 1.70), V3(.98, -.92, 1.82)], [.012]*2, tw_, n=6, seg=8)]
    else:
        ne = [glow_mat('gd%d' % i, c, 1.5) for i, c in enumerate(('#22F0E2', '#FF4FC3', '#FFE14A'))]
        for o, k in zip(fl, range(99)): o.data.materials.clear(); o.data.materials.append(ne[k % 3])
    C.layer('cap', capl, 45, V3(0, 0, 1.55), 'bob', 6)
    C.layer('arm_l', A['arm_l'], 60, V3(-.62, -.30, .55), 'drum_l', 18); C.layer('arm_r', A['arm_r'], 60, V3(.62, -.30, .55), 'drum_r', 18); return C

CHARS.update(pea=pea, carrot=carrot, onion=onion, corn=corn, aubergine=aubergine, chili=chili, mushroom=mushroom)
