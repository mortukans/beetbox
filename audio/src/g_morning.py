"""Morning Bed: sunny funk / house, 112 BPM, F major.  Bbmaj9 | C9 | Am7 | Dm9 F/A"""
from dsp import *
G = Garden('morning', 'Morning Bed', 112, .57, 'F major', [(0, 'Bbmaj9'), (4, 'C9'), (8, 'Am7'), (12, 'Dm9'), (14, 'F/A')],
           dict(size=.72, t60=1.05, damp=5200, low=260, pre=8))
PRE = dict(shaker=.021, spray=.03, cricket=.034)      # soft attacks start early so that their loudest moment is on the grid
def drum(tr, lane, fn, kind, gain=1, pan=0, rv=0, dl=0, rr=4, who=None):
    for t, st, v in lane:
        tr.add(fn(v, st % rr), t - PRE.get(kind, 0), gain, pan, rv, dl); k = {} if who is None else dict(who=who if isinstance(who, int) else who[st % len(who)]); tr.hit(t, v, kind, **k)
def play(tr, notes, fn, gain=1, pan=0, rv=0, dl=0, kind='note'):
    for i, nt in enumerate(notes):
        p = pan(nt, i) if callable(pan) else pan; tr.add(fn(nt), nt.t, gain, p, rv, dl); tr.hit(nt.t, nt.vel, kind, note=nt.m)
def arp(g, voic, pats, vel=1.0, lay=0, key=0, hum=2):
    """voic: {start step: 'C5 E5 ...'}, pats: per bar list of (step, voice index, length, velocity)"""
    out = []; ks = sorted(voic)
    for b in range(4):
        for (st, ix, ln, v) in pats[b % len(pats)]:
            s = b * 16 + st; k = max(q for q in ks if q <= s); vs = voic[k].split(); m = midi(vs[ix % len(vs)]) + 12 * (ix // len(vs)); t = g.time(s); r = rng('arp', g.id, key, s, ix)
            t1 = t + lay / 1000 + r.normal() * hum / 1000; out.append(Note(t1 if s else max(t1, .0006), s, (g.time(s + ln) - t) * .95, [(0, m)], v * vel * (1 + .06 * r.normal())))
    return out
def seq(s):
    """'0:0!7 2:1!5' -> arp pattern; step:index!velocity[*length]"""
    o = []
    for tok in s.split():
        m = re.fullmatch(r'([\d.]+):(\d+)!(\d)(?:\*([\d.]+))?', tok); o.append((float(m[1]), int(m[2]), float(m[4] or 1), int(m[3]) / 9))
    return o
# ---- mouth kit: drums made of vowels and breath
def mouth_kick(v, k=0): x = kick(v, f0=210, f1=52, t60=.26, click=.25, drive=1.8, knock=.6, key=k); r = rng('mk', k); n = len(x); return x + .5 * svf(osc('glot60', sweep(170, 80, .03, n)), sweep(900, 380, .04, n), 3, 'bp') * dec(n, .12) * v + .12 * eq(r.normal(size=n), ('bp', 500, 1)) * dec(n, .02) * v
def mouth_snare(v, k=0):
    n = ns(.2); r = rng('ms', k); z = r.normal(size=n); x = 1.1 * eq(z, ('bp', 1900, 1.4)) * dec(n, .10, .001) + .8 * eq(z, ('bp', 4200, 1.2)) * dec(n, .16, .012); x += .5 * svf(osc('glot60', sweep(260, 170, .02, n)), 900, 2, 'bp') * dec(n, .06); return x * v
def mouth_ts(v, k=0, d_=.07): n = ns(d_ * 1.4); r = rng('mt', k); return eq(r.normal(size=n), ('bp', 7400, 2.0), ('hp', 4500)) * dec(n, d_, .006) * v * 1.4
def lip_roll(v, dur, f0=95, f1=140, key=0):
    n = ns(dur + .03); t = T(n) / dur; f = f0 + (f1 - f0) * t; am = np.clip(np.sin(2 * np.pi * np.cumsum(24 + 6 * t) / SR), 0, 1) ** 1.5; r = rng('lip', key); x = osc('glot48', f) + .35 * r.normal(size=n)
    return body(eq(x, ('lp', 2600)), [(420, 3, 1.2), (1150, 3, .7)]) * am * adsr(n, dur, .02, .5, 1, .02) * v * .8

def beet(n):
    if n == 1:
        tr = Track(G, 'Four on the floor')
        drum(tr, G.pat('9...8...9...8... 9...8...9...8... 9...8...9...8..3 9...8...9..58.6.'), lambda v, k: kick(v, key=k), 'kick', 1.0)
        drum(tr, G.pat('....8.......8... ....8.......8... ....8.......8... ....8.......8...', lay=3), lambda v, k: clap(v, k), 'clap', .52, rv=.22)
        drum(tr, G.pat('....5.......5... ....5.......5... ....5.......5... ....5.......5..5', lay=1), lambda v, k: snare(v, 205, key=k, tone=.5), 'snare', .42, rv=.1)
        drum(tr, G.pat('................ ................ ................ .......3.....4.7'), lambda v, k: tom(v, [175, 131, 147, 220][k], .2), 'tom', .5, rv=.15)
    elif n == 2:
        tr = Track(G, 'Funky compost')
        drum(tr, G.pat('9..4..7...8..3.. 9..4..7..58..... 9..4..7...8..3.. 9..4..7..58.....'), lambda v, k: kick(v, f0=190, f1=53, t60=.3, click=.7, key=k), 'kick', 1.0)
        drum(tr, G.pat('....9..3.2..9..3 ....9..3.2..9.2. ....9..3.2..9..3 ....9..3.2..8.68', lay=2), lambda v, k: snare(v, 212, .13, .16, key=k, snap=.7, tone=.55 if v > .5 else .7), 'snare', .8, rv=.14)
        drum(tr, G.pat('................ ................ ................ ..........57.7..'), lambda v, k: tom(v, [175, 262, 220, 196][k], .22, key=k), 'tom', .6, rv=.12)
    else:
        tr = Track(G, 'Boots, cats, beets')
        drum(tr, G.pat('9.....7...8..... 9.....7..58..... 9.....7...8..... 9.....7..5......'), mouth_kick, 'kick', 1.0)
        drum(tr, G.pat('....9.......8... ....9.......8..3 ....9.......8... ....9...........', lay=3), mouth_snare, 'snare', .62, rv=.16)
        drum(tr, G.pat('..6..4.36..4..6. ..6..4.36..4..6. ..6..4.36..4..6. ..6..4.3........'), mouth_ts, 'hat', .34, rv=.05)
        tr.add(lip_roll(.9, 4.0 * G.st, 90, 150), G.time(58), .75, rv=.12); tr.hit(G.time(58), .8, 'lips'); tr.say(G.time(58), 4 * G.st, 'smile', .5)
        x = sing(Note(0, 62, .1, [(0, 57)], .9, 'ba'), size=1.05, vib=0, bright=.8); tr.add(x, G.time(62), .9, rv=.2); tr.hit(G.time(62), .9, 'voice')
    tr.eq(('pk', 300, 1.0, -3), ('ls', 75, .7, 2.5)).comp(-14, 2.5, 12, 80); tr.reverb(.7, t60=.5, src=tr.rv, post=[('hp', 300)]); return tr

def peas(n):
    pan = (-.45, 0.0, .45)
    if n == 1:
        tr = Track(G, 'Off-beat pods')
        drum(tr, G.pat('..8...8...8...8. ..8...8...8...8. ..8...8...8...8. ..8...8...8...8.'), lambda v, k: hat(v, .15, 7000, .45, k), 'open', 1, 0, .10, who=1)
        drum(tr, G.pat('5...4...5...4... 5...4...5...4..3 5...4...5...4... 5...4...5..34...'), lambda v, k: hat(v, .04, 8200, .5, k + 5, 1.06), 'hat', .8, -.45, who=0)
        drum(tr, G.pat('...3...3...3...3 ...3...3...3...3 ...3...3...3...3 ...3...3...3.555'), lambda v, k: hat(v, .035, 8800, .4, k + 9, 1.15), 'hat', .8, .45, who=2)
    elif n == 2:
        tr = Track(G, 'Shaker trio')
        drum(tr, G.pat('7354735473547354 7354735473547354 7354735473547354 7354735473546787', hum=3), lambda v, k: shaker(v, .075, 6600, k), 'shaker', 1, -.35, .05, who=0)
        drum(tr, G.pat('..7..4..7...7..4 ..7..4..7...7... ..7..4..7...7..4 ..7..4..7.......'), lambda v, k: hat(v, .05, 8000, .6, k), 'hat', .85, .4, .05, who=2)
        drum(tr, G.pat('......6.......8. ......6.......8. ......6.......8. ......6.....7.8.'), lambda v, k: hat(v, .2, 7200, .5, k + 3), 'open', .8, .05, .12, who=1)
    else:
        tr = Track(G, 'Pip, pip, pea')
        def pip(m, v, k): f = float(mtof(m)); n_ = ns(.075); return (op(sweep(f * .72, f, .009, n_)) * dec(n_, .06, .002) + .25 * op(sweep(f * 1.5, f * 2, .008, n_)) * dec(n_, .03)) * v
        for who, (lane, m) in enumerate([('8.....6...8..... 8.....6...8..... 8.....6...8..... 8.....6...8...8.', 'A6'), ('..6..8......7... ..6..8......7... ..6..8......7... ..6..8......7..8', 'C7'), ('...5...8......8. ...5...8......8. ...5...8......8. ...5...8.....8..', 'F7')]):
            drum(tr, G.pat(lane, key=who), lambda v, k, m=m: pip(midi(m), v, k), 'pip', .5, pan[who], .22, who=who)
        drum(tr, G.pat('5353535353535353', key=8), lambda v, k: shaker(v, .05, 7600, k), 'shaker', .85, 0, .04, who=(0, 2))
        drum(tr, G.pat('....6.......6... ....6.......6... ....6.......6... ....6.......6.9.', key=9), lambda v, k: hat(v, .12, 7600, .5, k), 'hat', .8, 0, .1, who=1)
    tr.reverb(.5, t60=.45, post=[('hp', 2500)]); return tr

def talk(nt, key=0, v1='o', v2='a', size=.92):
    """Bass through a mouth: vowels glide from v1 to v2, sine-ish sub stays untouched underneath"""
    n = ns(nt.dur + .09); f = curve(nt, n, glide=.09, key=key, scoop=.4, drift=.03, vib=.12, vdelay=.2); x = .7 * osc('saw', f) + .3 * osc('glot48', f); t = np.clip(T(n) / nt.dur, 0, 1); w = np.sin(np.pi * t ** .8)
    F, B, A = [np.stack([np.interp(w, [0, 1], [VOW[v1][i][k], VOW[v2][i][k]]) for k in range(5)]) for i in (0, 2, 1)]; F *= size; A = 10 ** (A / 20); o = np.empty(n); x = _ac(x); L.formants(x.ctypes.data_as(P), _ac(F).ctypes.data_as(P), _ac(B * 1.6).ctypes.data_as(P), _ac(A).ctypes.data_as(P), 5, n, o.ctypes.data_as(P))
    return (sat(o * 1.1, 1.8) * .8 + .55 * osc('tri', f) + .16 * ladder(x, 500, .1)) * adsr(n, nt.dur, .008, .4, .8, .07) * nt.vel
def _ac(x): return np.ascontiguousarray(x, dtype=np.float64)

def carrot(n):
    if n == 1:
        tr = Track(G, 'Garden walk')
        play(tr, G.notes('Bb1@0*3!9 Bb2@6*1.2!6 Bb1@8*2!8 F2@11*1!5 Bb2@14*1.4!7 | C2@0*3!9 C3@6*1.2!6 C2@8*2!8 G2@11*1!5 C3@14*1.4!7 | A1@0*3!9 A2@6*1.2!6 A1@8*2!8 E2@11*1!5 A2@14*1.4!7 | D2@0*3!9 D3@6*1.2!6 A1@8*2!8 C2@11*1!6 F2@12*1!7 G2@13*1!6 A2@14*1.7!8', lay=-1), lambda q: rubber_bass(q), .9)
    elif n == 2:
        tr = Track(G, 'Slap that root')
        play(tr, G.notes('Bb1@0*2!9 Bb1@3!4 Bb2@4!8 Bb1@6!7 Bb1@7!4 F2@8!7 G2@10!6 A2@11!6 Bb2@12!9 F2@14!5 D2@15!5 | C2@0*2!9 C2@3!4 C3@4!8 C2@6!7 C2@7!4 G2@8!7 A2@10!6 Bb2@11!6 C3@12!9 G2@14!5 E2@15!5 | '
             'A1@0*2!9 A1@3!4 A2@4!8 A1@6!7 E2@7!5 G2@8!7 A2@10*1.7!8 E2@13!5 G2@14!6 C2@15!6 | D2@0*2!9 D2@3!4 D3@4!8 A2@6!6 C3@7!6 A1@8*1.8!9 C2@10!6 F2@11!7 G2@12!6 A2@13!7 C3@14!8 A2@15!6', lay=-2), lambda q: slap(q), .9)
    else:
        tr = Track(G, 'The carrot speaks')
        ns_ = G.notes('Bb1>D2>F2:3@0*4.6!9 Bb2>F2@6*2!7 D2@10*1!6 Bb1>Bb2@11*3!8 | C2>E2>G2:3@0*4.6!9 C3>G2@6*2!7 Bb2@10*1!6 G2>C2@11*3!8 | A1>C2>E2:3@0*4.6!9 A2>E2@6*2!7 G2@10*1!6 A2>A1@11*3!8 | D2>F2>A2:3@0*4.6!9 D3>C3:1>A2:2@6*2.4!8 F2>C3:3>A1:6@9.5*6!9')
        for i, q in enumerate(ns_): tr.add(talk(q, i, 'o' if i % 4 else 'u', 'a' if i % 3 else 'e'), q.t, .9); tr.hit(q.t, q.vel, 'note', note=q.m); tr.say(q.t, q.dur * .5, 'o', .5, q.m); tr.say(q.t + q.dur * .5, q.dur * .45, 'a', .9, q.m)
    tr.comp(-16, 3, 10, 110); return tr

def onion(n):
    kw = dict(rv=.30)
    if n == 1:
        tr = Track(G, 'Oh, ah')
        choir(tr, G.notes('A4+C5@10*1.8!6=oh A4+D5@12*4.2!8=ah | G4+D5@10*1.8!6=oh Bb4+E5@12*4.2!8=ah | G4+E5@10*1.8!6=oh G4+C5@12*4.2!8=ah | F4+D5@10*1.8!7=oh A4+F5@12*4!9=ah', lay=6), **kw)
    elif n == 2:
        tr = Track(G, 'Backing onions')
        choir(tr, G.notes('F4+A4+D5@2*.9!7=ba F4+A4+D5@3*.9!5=dah F4+A4+D5@6*2.6!9=dah A4+C5+F5@11*.9!6=oh A4+C5+F5@13*2.5!8=ah | G4+Bb4+E5@2*.9!7=ba G4+Bb4+E5@3*.9!5=dah G4+Bb4+E5@6*2.6!9=dah G4+C5+E5@11*.9!6=oh G4+C5+D5@13*2.5!8=ah | '
              'E4+G4+C5@2*.9!7=ba E4+G4+C5@3*.9!5=dah E4+G4+C5@6*2.6!9=dah G4+C5+E5@11*.9!6=oh G4+C5+E5@13*2.5!8=ah | F4+A4+D5@2*.9!7=ba F4+A4+D5@3*.9!5=dah F4+A4+D5@6*1.6!9=dah F4+A4+C5@8*1.6!7=dah A4+C5+F5@10*1!8=ba A4+C5+F5@11*4.4!9=yeah', lay=4), layers=((0, 0), (-.07, -.6)), bright=.6, vib=.22, **kw)
    else:
        tr = Track(G, 'Somebody cut me')
        q = G.notes('A4>C5:1.5@0*5!8=waow A4@6*1.5!5=ah G4@8*3!5=oh | C5>E5:1.5@0*5!8=waow D5@6*1.5!5=ah C5@8*3!5=oh | E5>A5:2@0*9!9=wah G5@9*.9!7=ah E5@10*.9!7=ah C5@11*.9!6=ah A4@12*.9!6=ah G4@13*2!5=oh | F5>D5@0*3!8=ah C5>A4@4*3!6=oh A4@8*1!5=mm C5>F5:1@10*4!8=waow')
        for i, nt in enumerate(q): choir(tr, [nt], key=i, solo=True, layers=((0, 0), (.08, .35)), sob=.55 if nt.dur > .35 else 0, vib=.5, vr=6.3, scoop=1.2, fall=1.2 if nt.syl in ('oh', 'waow') else 0, breath=.08, bright=.65, **kw)
        for st, v in ((6.0, .5), (7.1, .7)):   # two quick sniffs in the hole of bar 4
            n_ = ns(.11); x = eq(rng('snf', st).normal(size=n_), ('bp', 2400, 1.4)) * np.linspace(0, 1, n_) ** 1.5 * np.minimum(1, (n_ - np.arange(n_)) / 300); tr.add(x, G.time(48 + st + 1), .30 * v, .1, .15)
    tr.eq(('hp', 170), ('pk', 700, .8, -2), ('hs', 2400, .7, 2)).comp(-16, 2.2, 12, 140); tr.reverb(.9, post=[('hp', 350)]); return tr

VC = {0: 'D5 F5 A5 C6 D6', 16: 'E5 G5 Bb5 C6 E6', 32: 'E5 G5 A5 C6 E6', 48: 'F5 A5 C6 D6 F6', 56: 'F5 A5 C6 F6 G6'}
def corn(n):
    pan = lambda nt, i: np.clip((nt.m - 80) / 10, -1, 1) * .65; mal = lambda q: mallet(float(mtof(q.m)), q.vel, ns(.55), idx=3.2 + 1.6 * q.vel, t60=.5 + .2 * q.vel)
    if n == 1:
        tr = Track(G, 'Eight kernels')
        a, b = seq('0:0!8 2:2!5 4:1!6 6:3!7 8:2!5 10:4!7 12:3!6 14:1!5'), seq('0:0!8 2:2!5 4:1!6 6:3!7 8:4!7 10:3!6 12:2!6 14:1!5 15:0!4')
        play(tr, arp(G, VC, [a, a, a, b]), mal, 1, pan, .22)
    elif n == 2:
        tr = Track(G, 'Marimba on the cob')
        a = seq('0:0!8 1:2!4 3:3!8 4:2!4 6:4!8 7:2!4 8:1!5 9:3!8 10:2!4 12:4!8 13:3!4 14:2!7 15:1!4'); b = seq('0:0!8 1:2!4 3:3!8 4:2!4 6:4!8 7:3!4 8:0!8 9:1!5 10:2!6 11:3!6 12:4!8 13:3!5 14:4!6 15:5!7')
        play(tr, arp(G, VC, [a, a, a, b]), mal, 1, pan, .2, .12); tr.delay(.5, 3, 3, .3)
    else:
        tr = Track(G, 'Popcorn'); r = rng('popcorn', 7)
        # heating up: 1 kernel in bar 1, a shower by bar 4. Hits stay on the 16th grid, tuned to the chord.
        lanes = ['8.....5...7.....', '7..5..6...8..4..', '7..6.5.7..6.75.6', '7.67757877876..8']
        for b, lane in enumerate(lanes):
            for i, c in enumerate(lane):
                if c == '.': continue
                s = b * 16 + i; vs = VC[max(k for k in VC if k <= s)].split(); m = midi(vs[(i * 3 + b * 2 + int(r.integers(0, 2))) % 5]); v = int(c) / 9; t = max(G.time(s) + r.normal() * .003, .0006); p = r.uniform(-.8, .8); f = float(mtof(m))
                tr.add(popcorn(v, f, s), t, .9, p, .25); tr.add(mallet(f, v, ns(.4), idx=1.5, t60=.32), t, .55, p, .2); tr.hit(t, v, 'pop', note=m)
                if v > .75 and b >= 2: tr.add(popcorn(v * .4, f * 2, s + 99), t + .045, .5, -p, .25)
    tr.eq(('hp', 420), ('ls', 900, .7, -3)); tr.reverb(.8, post=[('hp', 500)]); return tr

VP = {0: 'F3 A3 C4 D4', 16: 'E3 G3 Bb3 D4', 32: 'E3 G3 A3 C4', 48: 'F3 A3 C4 D4', 56: 'F3 A3 C4 F4'}
def aubergine(n):
    if n == 1:
        tr = Track(G, 'Slow sunshine')
        for (s, ln), top in zip([(0, 16), (16, 16), (32, 16), (48, 8), (56, 8)], ('F4', 'G4', 'G4', 'A4', 'G4')):
            for m in [midi(x) for x in VP[s].split()] + [midi(top)]:
                N_ = ns(ln * G.st + .5); c = 700 + 900 * np.sin(np.pi * np.clip(T(N_) / (ln * G.st + .3), 0, 1)) ** 1.2
                tr.add(superpad(mtof(m), N_, ln * G.st, c, .28, .45, .08, 5, 'saw', key=s), G.time(s), .5, rv=.35)
            tr.hit(G.time(s), .8, 'chord', note=midi(top))
        tr.chorus(3, 8, 4, 2, .5)
    elif n == 2:
        tr = Track(G, 'Lazy stabs')
        lane = [(3, 1.2, 7), (6, 2.4, 8), (11, 1.0, 5), (14, 2.0, 8)]
        for b in range(4):
            for st, ln, v in lane + ([(9, 1, 5)] if b == 3 else []):
                s = b * 16 + st; k = max(q for q in VP if q <= (s + 2 if st == 14 and b < 3 else s)); t = G.time(s) + .008
                if st == 14 and b == 3: k = 0       # push into bar 1
                for i, x in enumerate(VP[k].split()): m = midi(x); f = float(mtof(m)); d_ = ln * G.st; nn = ns(d_ + .35); tr.add(epiano(f, v / 9 * .9, nn, d_) + .35 * osc('organ', np.full(nn, f)) * adsr(nn, d_, .004, .2, .5, .05) * v / 9, t + i * .004, .6, (i - 1.5) * .3, .22)
                tr.hit(t, v / 9, 'chord', note=midi(VP[k].split()[-1]))
        w = tr.tile(tr.lfo(4, 700, 2100)); tr.fx(lambda y: svf(y, w, .8)); tr.chorus(4, 7, 3, 2, .6)
    else:
        tr = Track(G, 'Do not disturb')
        for b, s in enumerate((0, 16, 32, 48)):
            ks = [(s, 16)] if b < 3 else [(48, 8), (56, 8)]
            for (k, ln) in ks:
                for m in [midi(x) for x in VP[k].split()]:
                    N_ = ns(ln * G.st + .3); t = T(N_) / (ln * G.st); bend = -.8 * np.exp(-T(N_) / .05) - 1.6 * np.clip((t - .9) / .1, 0, 1) ** 2
                    c = 350 + 1500 * np.sin(np.pi * np.clip(t * 1.05, 0, 1)) ** 2; tr.add(superpad(mtof(m + bend), N_, ln * G.st * .97, c, .25, .18, .1, 4, 'pulse35', key=k), G.time(k), .5, rv=.3)
                tr.hit(G.time(k), .7, 'chord', note=midi(VP[k].split()[-1]))
            # snore: rattling breath in on beats 1-2, whistle out on beats 3-4
            t0 = G.time(s + 1); n_ = ns(6 * G.st); u = T(n_) / (6 * G.st); r = rng('snore', b); am = (.35 + .65 * np.clip(np.sin(2 * np.pi * (27 + 5 * u) * T(n_)), 0, 1) ** 2)
            x = body(eq(r.normal(size=n_), ('lp', 1400)), [(420, 3, 1.5), (900, 4, 1.0)]) * am * np.sin(np.pi * u ** 1.4) ** 1.3; tr.add(x, t0, .30, 0, .1); tr.say(t0, 5.5 * G.st, 'a', .45); tr.hit(t0, .5, 'snore')
            f1 = float(mtof(midi(('A5', 'G5', 'E5', 'F5')[b]))); w = gliss(f1 * 1.33, f1, .55, .5, vib=.012, a=.09); tr.add(w, G.time(s + 9.0), .20, .15, .4); tr.say(G.time(s + 9), .6, 'o', .35)
        tr.chorus(3, 8, 5, 2, .5)
    tr.eq(('hp', 170), ('pk', 320, .9, -3), ('hs', 5000, .7, -3)).comp(-18, 2, 20, 200); tr.reverb(.6, post=[('hp', 300)]); return tr

def chili(n):
    kw = dict(kind='note')
    if n == 1:
        tr = Track(G, 'Short fuse')
        play(tr, G.notes('F5@0*1.6!8 A5@3*2!9 G5@6*1!6 F5@7*1!7 D5@8*2!7 | C5@2*1!5 D5@3*2!7 F5@6*1!7 G5@8*3!8 | A5@0*1.6!8 C6@3*2!9 A5@6*1!6 G5@7*1!7 E5@8*2!7 | D5@0*1!6 F5@2*1!6 G5@3*1!7 A5@4*3!8 G5@9*1!6 F5@10*2.5!8'), lambda q: lead(q, wave='pulse30', second='saw', scoop=.3, cut=2000, env=4200, dtime=.14, sus=.6), 1, .18, .18, .15)
    elif n == 2:
        tr = Track(G, 'Extra hot')
        play(tr, G.notes('F5@0!8 F5@1!4 A5@3!8 Bb5>C6:.4@4*2!9 A5@6!6 G5@7!6 F5@8!7 G5@9!4 G5>A5:.4@10*2!7 D5@13!5 F5@14!6 | G5@0*2!8 E5@3!6 G5@4!7 A5>Bb5:.3@6!8 A5@7!6 G5@8*2!7 D5@11!5 E5@12!6 G5@14*1.7!7 | '
             'A5@0!8 A5@1!4 C6@3!8 C6>D6:.4@4*2!9 C6@6!6 A5@7!6 G5@8!7 A5@9!4 C6@10*2!8 G5@13!5 E5@14!6 | F5@0*2!8 A5@3!7 F5@4!6 E5@6!6 D5@7!6 F5@8!7 G5@9!6 A5@10!7 C6@11!8 C6>D6:.3@12!9 C6@13!6 A5@14!7 G5@15!5'), lambda q: lead(q, wave='saw', second='pulse20', cut=2100, env=4500, dtime=.09, sus=.5, res=.4, drive=2.2, vib=.12), 1, .18, .14, .16)
    else:
        tr = Track(G, 'Tantrum')
        q = G.notes('F5@0!7 F5@4!7 F5@8!7 F5@10!6 F5@12!7 F5@14!7 | G5@0!7 G5@2!6 G5@4!7 G5@6!6 G5@8!8 G5@9!6 G5@10!7 G5@11!6 G5@12!8 G5@13!6 G5@14!8 G5@15!7 | '
                    'A5@0!8 C6@1!6 A5@2!7 C6@3!6 A5@4!8 C6@5!6 A5@6!7 C6@7!7 C6@8!8 D6@9!7 C6@10!8 D6@11!7 D6@12!9 E6@13!8 D6@14!9 E6@15!9 | F6@0*1.5!9 C5@13*1!4 D5@14*1!4 F5@15*1!5')
        play(tr, q, lambda x: lead(x, wave='saw', second='square', cut=1000 + 26 * x.step, env=2200 + 25 * x.step, dtime=.07, sus=.45, res=.35, drive=1.6 + x.step / 28), .9, .18, .14, .1)
        g_ = gliss(float(mtof(89)), 260, 6.5 * G.st, .7, 'saw', .02); tr.add(ladder(g_, np.linspace(5200, 700, len(g_)), .35, 1.8), G.time(49.5), .55, .18, .2, .1); tr.say(G.time(48), 1.2 * G.st * 5, 'a', 1, 89)
        s_ = steam(.8, 4.2 * G.st, 7000, 3800); tr.add(s_, G.time(56), .28, 0, .3); tr.hit(G.time(56), .8, 'steam'); tr.say(G.time(56), 4 * G.st, 'smile', .7)
    tr.eq(('hp', 380), ('ls', 850, .7, -5), ('hs', 2600, .7, 3)).delay(.4, 3, 3, .28, 3400, 500, rv=.2); tr.reverb(.7, post=[('hp', 450)]); return tr

def mushroom(n):
    F3, C4, D4, G3 = 174.6, 261.6, 293.7, 196.
    if n == 1:
        tr = Track(G, 'Knock on wood')
        drum(tr, G.pat('......7....6.... ......7....6..4. ......7....6.... ......7....6.7.8'), lambda v, k: conga(v, C4, 'open', k), 'conga', .9, -.4, .18)
        drum(tr, G.pat('..............7. ...........4.... ..............7. ............6..5'), lambda v, k: conga(v, F3, 'open', k), 'conga', 1, -.55, .18)
        drum(tr, G.pat('...7......5..... ...7......5....4 ...7......5..... ...7......5.....'), lambda v, k: wood(v, 1046.5 if k % 2 else 880.), 'wood', .65, .55, .2)
    elif n == 2:
        tr = Track(G, 'Spore party')
        drum(tr, G.pat('5.4.8.4.5.4.7.77 5.4.8.4.5.4.7.77 5.4.8.4.5.4.7.77 5.4.8.4.5.7.7777'), lambda v, k: conga(v, C4, 'slap' if v > .82 else 'open' if v > .7 else 'mute', k), 'conga', .9, -.45, .15)
        drum(tr, G.pat('..............6. .......6......6. ..............6. .......6..6.....'), lambda v, k: conga(v, G3, 'open', k), 'conga', .9, -.6, .15)
        drum(tr, G.pat('7..6..7...6.6... 7..6..7...6.6... 7..6..7...6.6... 7..6..7...6.6.5.'), lambda v, k: cowbell(v, 523.25, .16), 'bell', .30, .5, .15)
        for s in (4, 20, 36, 52):           # guiro scrape
            for i in range(9): tr.add(wood(.25 + .05 * i, 2100 + 60 * i, t60=.015), G.time(s) + i * .013, .5, .3, .1)
            tr.hit(G.time(s), .5, 'scrape')
    else:
        tr = Track(G, 'What was that?')
        for s, k, f, v, p in [(3, 'boing', 'F4', .8, -.4), (10, 'cu', 'C6', .7, .5), (12, 'ck', 'A5', .7, .5), (18, 'croak', 0, .8, -.6), (19.5, 'croak', 0, .6, -.6), (24, 'bub', 'C5', .7, .3), (25, 'bub', 'E5', .7, .4), (26, 'bub', 'G5', .8, .5), (27, 'bub', 'C6', .8, .6),
                              (35, 'boing', 'A4', .8, -.4), (42, 'cu', 'C6', .7, .5), (44, 'ck', 'A5', .7, .5), (50, 'croak', 0, .8, -.6), (52, 'croak', 0, .7, .6), (54, 'croak', 0, .8, -.6), (55, 'croak', 0, .7, .6), (58, 'boingup', 'F4', .9, 0), (62, 'pop', 'F5', .9, 0)]:
            t = G.time(s); f_ = float(mtof(midi(f))) if f else 0
            if k == 'boing': tr.add(boing(f_, v), t, .55, p, .25)
            elif k == 'boingup': tr.add(boing(f_, v, up=True), t, .6, p, .25)
            elif k in ('cu', 'ck'): tr.add(owl(f_, v, .16 if k == 'cu' else .24), t, .55, p, .35)
            elif k == 'croak': tr.add(croak(v, 130 if s < 52 else 175, .13, key=s), t, .8, p, .2)
            elif k == 'bub': tr.add(bubble(f_, v), t, .6, p, .3)
            else: tr.add(popcorn(v, f_), t, 1, p, .3)
            tr.hit(t, v, k)
        drum(tr, G.pat('......5....4.... ......5....4.... ......5....4.... ......5.........'), lambda v, k: wood(v, 880), 'wood', .5, .5, .15)
    tr.eq(('hp', 140)); tr.reverb(.8, post=[('hp', 350)]); return tr
PARTS = dict(beet=beet, peas=peas, carrot=carrot, onion=onion, corn=corn, aubergine=aubergine, chili=chili, mushroom=mushroom)
