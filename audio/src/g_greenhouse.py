"""Greenhouse: dreamy synthwave, 100 BPM, A major / F sharp minor.  F#m9 | Dmaj9 | A(add9) | Esus4 E"""
from dsp import *
from g_morning import play, arp, seq, drum
G = Garden('greenhouse', 'Greenhouse', 100, .50, 'A major / F# minor', [(0, 'F#m9'), (4, 'Dmaj9'), (8, 'Aadd9'), (12, 'Esus4'), (14, 'E')],
           dict(size=1.35, t60=2.3, damp=6500, low=300, pre=22))
def gated(v, k=0, f=182, hold=.17):
    """Snare into a big room that is switched off: the plateau is the sound"""
    n = ns(hold + .09); r = rng('gate', k); t = T(n); e = np.where(t < hold, 1 - .35 * t / hold, .65 * np.exp(-(t - hold) / .010)); s = snare(1, f, .2, .16, tone=.6, bright=6800, snap=.8, key=k); m = min(n, len(s)); o = np.zeros((2, n)); o[:, :m] += s[:m]
    for ch in (0, 1): o[ch] += .34 * eq(r.normal(size=n), ('bp', 1700, .5), ('hs', 6000, .7, 0)) * e * np.minimum(1, t / .012)
    return o * v
def simmons(v, m, k=0, t60=.45): f = float(mtof(m)); n = ns(t60 * 1.2); x = op(f * (1 + .9 * np.exp(-T(n) / .05))) * dec(n, t60, .001) + .3 * osc('tri', f * 1.5 * (1 + .9 * np.exp(-T(n) / .05))) * dec(n, t60 * .4); j = ns(.06); x[:j] += .25 * eq(rng('sim', k).normal(size=j), ('bp', 2200, .7)) * dec(j, .05); return sat(x * .9, 1.7) * v
def beet(n):
    kk = lambda v, k: kick(v, f0=230, f1=49, tau=.022, t60=.34, click=.8, drive=2.3, key=k, knock=.3)
    if n == 1:
        tr = Track(G, 'Neon heartbeat')
        drum(tr, G.pat('9.......8....... 9.......8..5.... 9.......8....... 9.......8..5..6.'), kk, 'kick', 1)
        drum(tr, G.pat('....9.......9... ....9.......9... ....9.......9... ....9.......9...'), gated, 'snare', .62, rv=.10)
        drum(tr, G.pat('................ ................ ................ .............6.7'), lambda v, k: simmons(v, 57 - 3 * (k % 2), k, .25), 'tom', .5, rv=.2)
    elif n == 2:
        tr = Track(G, 'Night drive')
        drum(tr, G.pat('9.....6.8..5.... 9.....6.8.5..5.. 9.....6.8..5.... 9.....6.8.5.....'), kk, 'kick', 1)
        drum(tr, G.pat('....9.......9..3 ....9.......9.3. ....9.......9..3 ....9.......7.77'), gated, 'snare', .62, rv=.10)
        drum(tr, G.pat('....6.......6... ....6.......6... ....6.......6... ....6.......6...', lay=6), lambda v, k: clap(v, k, 1500, .14), 'clap', .35, rv=.35)
        for s, m, v in [(29, 'A3', .6), (30, 'E3', .7), (31, 'B2', .7), (56, 'B3', .7), (57, 'B3', .5), (58, 'G#3', .7), (59, 'E3', .8)]: tr.add(simmons(v, midi(m), s, .28), G.time(s), .55, 0, .25); tr.hit(G.time(s), v, 'tom')
    else:
        tr = Track(G, 'Tom foolery')
        drum(tr, G.pat('9.......9....... 9.......9....... 9.......9....... 9.......9.......'), kk, 'kick', 1)
        drum(tr, G.pat('............9... ............9... ............9... ............9..5'), gated, 'snare', .62, rv=.12)
        for b, ms in enumerate((['F#3', 'C#3', 'A2', 'E3', 'F#3', 'C#3'], ['F#3', 'D3', 'A2', 'E3', 'F#3', 'D3'], ['E3', 'C#3', 'A2', 'B2', 'E3', 'C#3'], ['F#3', 'E3', 'B2', 'B2', 'E3', 'G#3'])):
            for s, m, v in zip((3, 4, 6, 7, 10, 11), ms, (.7, .85, .75, .6, .8, .7)): tr.add(simmons(v, midi(m), s, .36), G.time(b * 16 + s), .62, 0, .22); tr.hit(G.time(b * 16 + s), v, 'tom')
        for i, s in enumerate((61, 62, 63)): tr.add(simmons(.6 + .1 * i, midi('B2') + 0 * i, 70 + i, .2), G.time(s), .55, 0, .2); tr.hit(G.time(s), .7, 'tom')
    tr.eq(('pk', 280, 1, -3), ('ls', 75, .7, 3)); tr.comp(-13, 2.5, 14, 90); tr.reverb(.5, t60=.9, post=[('hp', 260)]); return tr

def peas(n):
    if n == 1:
        tr = Track(G, 'Straight and shiny')
        drum(tr, G.pat('5...5...5...5... 5...5...5...5... 5...5...5...5... 5...5...5...5...'), lambda v, k: hat(v, .04, 8400, .6, k), 'hat', 1, -.4, .05, who=0)
        drum(tr, G.pat('..8...8...8...8. ..8...8...8...8. ..8...8...8...8. ..8...8...8..68.'), lambda v, k: hat(v, .11, 7800, .6, k + 3), 'open', 1, .1, .12, who=1)
        drum(tr, G.pat('................ .............3.4 ................ .........3.4.5.6'), lambda v, k: hat(v, .03, 9200, .5, k + 8, 1.1), 'hat', 1, .5, .1, who=2)
    elif n == 2:
        tr = Track(G, 'Sixteen little hats')
        for t, s, v in G.pat('7353735373537353 7353735373537373 7353735373537353 7353735373757779'):
            d_ = .028 + .10 * (.5 - .5 * np.cos(2 * np.pi * s / 32)) ** 2; tr.add(hat(v, d_, 8000, .55, s % 4), t, 1, (-.5, 0, .5)[s % 3], .08); tr.hit(t, v, 'hat', who=s % 3)
        drum(tr, G.pat('....6.......6... ....6.......6... ....6.......6... ....6.......6...'), lambda v, k: shaker(v, .1, 6200, k), 'shaker', .9, 0, .1, who=1)
    else:
        tr = Track(G, 'Lawn sprinkler')
        # tss tss tss ... then the arm springs back: chk-chk-chk-chk, panning across the greenhouse
        for b in range(4):
            for i in range(6): s = b * 16 + i * 2; v = .55 + .05 * i; p = -.8 + i * .28; x = shaker(v, .10, 5600 + 350 * i, s % 5); tr.add(x, G.time(s) - .03, 1.0, p, .15); tr.add(hat(v * .7, .03, 8500, .6, i), G.time(s), .8, p, .1); tr.hit(G.time(s), v, 'spray', who=i % 3)
            for i in range(8): s = b * 16 + 12 + i * .5; v = .75 - .05 * i; p = .8 - i * .22; tr.add(shaker(v, .028, 7600 - 200 * i, i, back=True), G.time(s), 1.15, p, .15); tr.hit(G.time(s), v, 'back', who=2 - i % 3)
    tr.reverb(.45, t60=.9, post=[('hp', 2600)]); return tr

def sbass(nt, key=0, cut=520, env=1700, dtime=.09, res=.3, wave='saw', wob=None):
    n = ns(nt.dur + .08); f = curve(nt, n, glide=.07, key=key, drift=.02); x = .5 * osc(wave, f * 1.0029) + .5 * osc(wave, f * .9971, .41) + .45 * osc('square', f * .5 if nt.m > 47 else f, .1) + .4 * osc('tri', f); c = cut + env * nt.vel ** 1.5 * np.exp(-T(n) / dtime)
    if wob: c = c + wob[1] * (.5 - .5 * np.cos(2 * np.pi * wob[0] * T(n))) ** 1.5
    return ladder(x * .5, c, res, 1.8) * adsr(n, nt.dur, .003, .5, .75, .045) * nt.vel ** .8
def carrot(n):
    R = ['F#2', 'D2', 'A1', 'E2']
    if n == 1:
        tr = Track(G, 'Pulse of the glasshouse')
        play(tr, G.notes(' | '.join(' '.join(f'{r}@{i * 2}*1.7!{v}' for i, v in enumerate((9, 6, 7, 6, 8, 6, 7, 6))) if b < 3 else 'E2@0*1.7!9 E2@2*1.7!6 E2@4*1.7!7 E2@6*1.7!6 E2@8*1.7!8 E2@10*1.7!6 G#2@12*1.7!7 E2@14*1.7!7' for b, r in enumerate(R)), hum=1), lambda q: sbass(q), .9)
    elif n == 2:
        tr = Track(G, 'Gallop, carrot, gallop'); bars = []
        for b, r in enumerate(R):
            o = r[:-1] + str(int(r[-1]) + 1); pt = [(0, r, 9), (2, r, 5), (3, o, 7), (4, r, 7), (6, r, 5), (7, o, 7), (8, r, 8), (10, r, 5), (11, o, 7), (12, r, 7), (13, r, 4), (14, o, 8), (15, r, 5)]
            if b == 1: pt[-3:] = [(13, 'E2', 5), (14, 'F#2', 7), (15, 'A2', 6)]
            if b == 3: pt[-6:] = [(10, 'G#2', 6), (11, 'E3', 7), (12, 'B2', 7), (13, 'G#2', 6), (14, 'E2', 8), (15, 'E2', 6)]
            bars.append(' '.join(f'{m}@{s}*.85!{v}' for s, m, v in pt))
        play(tr, G.notes(' | '.join(bars), hum=1), lambda q: sbass(q, dtime=.06, cut=600, env=2300, res=.35), .9)
    else:
        tr = Track(G, 'Wobble root')
        q = G.notes('F#2@0*5.8!9 F#2>C#3:1>F#2:4@6*5!8 E2@12*2!7 C#2@14*1.8!7 | D2@0*5.8!9 D2>A2:1>D2:4@6*5!8 F#2@12*2!7 E2@14*1.8!7 | A1@0*5.8!9 A1>E2:1>A2:3@6*5!8 E2@12*2!7 C#2@14*1.8!7 | E2@0*5.8!9 E2>B2:1>E2:4@6*5!8 G#2@12!7 B2@13!7 E3>E2:.6@14*1.8!9')
        b16 = 1 / G.st
        for i, nt in enumerate(q): rate = (b16 / 2, b16 / 3, b16 / 4, b16 / 2)[i % 4]; tr.add(sbass(nt, i, 260, 500, .1, .55, 'saw', wob=(rate, 1500)), nt.t, .9); tr.hit(nt.t, nt.vel, 'note', note=nt.m)
    tr.comp(-16, 3, 8, 100); return tr

def onion(n):
    if n == 1:
        tr = Track(G, 'Fog choir')
        choir(tr, G.notes('G#4+C#5@0*7!5=oh C#5+E5@8*7.8!7=ah | A4+C#5@0*7!5=oh A4+F#5@8*7.8!7=ah | A4+C#5@0*7!5=oh B4+E5@8*7.8!7=ah | A4+E5@0*7!6=oh G#4+E5@8*7.8!8=ah', lay=5), rv=.5, vib=.24, vr=5.2, a=.14, rel=.35, bright=.35, breath=.12)
    elif n == 2:
        tr = Track(G, 'Cut-up choir'); chop = '7.5.8..68.5.7.6.'
        ch = {0: ('A4+C#5+E5', 'A4+C#5+F#5'), 1: ('A4+D5+F#5', 'A4+D5+E5'), 2: ('A4+C#5+E5', 'B4+C#5+E5'), 3: ('A4+B4+E5', 'G#4+B4+E5')}
        for b in range(4):
            bars = [''] * 4; syl = ['ah', 'oh', 'ah', 'ah', 'oh', 'ah', 'oh', 'ah', 'oh']; j = 0; tk = []
            lane = chop if b < 3 else '7.5.8..68.7.8888'
            for i, c in enumerate(lane):
                if c != '.': tk.append(f'{ch[b][i >= 8]}@{i}*.85!{c}={("ba", "ga", "dah", "doo")[j % 4] if i % 4 == 0 else ("ah", "oh")[j % 2]}'); j += 1
            bars[b] = ' '.join(tk); choir(tr, G.notes(' | '.join(bars), hum=0), layers=((0, 0), (.06, .5)), rv=.28, dl=.12, vib=.1, scoop=.1, bright=.6, a=.006, rel=.035, breath=.05)
        tr.delay(.45, 3, 3, .35, 4200, 600, rv=.2)
    else:
        tr = Track(G, 'Power ballad')
        q = G.notes('C#5@0*3!7=nah E5@3*1!6=nah E5>F#5:1@4*7!8=wah E5@12*1.8!6=ah C#5@14*1.8!6=oh | C#5@0*3!7=nah F#5@3*1!7=nah F#5>A5:1@4*8!9=wah F#5@13*1!6=ah E5@14*1.8!6=ah | E5@0*1.8!7=yeah C#5@2*1.8!6=ah B4@4*3!6=oh C#5@8*1!6=nah E5@9*1!7=nah A5>B5:1.2@10*5.8!9=wah | B5>A5:3@0*5.6!9=ah F#5@6*1.8!7=ah G#5>E5:3@8*7!8=waow', lay=4)
        for i, nt in enumerate(q): choir(tr, [nt], key=i, solo=True, layers=((0, 0), (.07, .45), (-.07, -.45)), rv=.42, dl=.15, vib=.55, vr=5.9, scoop=.8, bright=.62, breath=.07, rel=.2, sob=.3 if nt.m >= 81 else 0, fall=.8 if nt.syl == 'waow' else 0)
        tr.delay(.4, 6, 3, .3, 3600, 600, rv=.3)
    tr.eq(('hp', 170), ('pk', 700, .8, -2.5), ('hs', 2400, .7, 3)); tr.comp(-16, 2.2, 12, 160); tr.reverb(.9, post=[('hp', 380)]); return tr

VC = {0: 'C#5 E5 G#5 A5 C#6 F#6', 16: 'D5 F#5 A5 C#6 E6 F#6', 32: 'C#5 E5 A5 B5 C#6 E6', 48: 'B4 E5 A5 B5 E6 F#6', 56: 'B4 E5 G#5 B5 E6 F#6'}
def corn(n):
    pan = lambda nt, i: (-.65, -.2, .2, .65)[i % 4]
    sq = lambda q, c=2400, d_=.10: (lambda n_, f: ladder(.5 * osc('square', f) + .3 * osc('saw', f * 1.004, .3), c + 3200 * q.vel ** 2 * np.exp(-T(n_) / .07), .25, 1.2) * adsr(n_, q.dur, .002, d_ * 2, .35, .09) * q.vel)(ns(q.dur + .18), np.full(ns(q.dur + .18), float(mtof(q.m))))
    def up(ns_):      # round 5: an octave higher, out of the way of voice and lead
        for q in ns_: q.pts = [(t, m + 12) for t, m in q.pts]
        return ns_
    if n == 1:
        tr = Track(G, 'Kernel arpeggiator')
        a = seq('0:0!8 2:1!5 4:2!6 6:3!5 8:4!8 10:3!5 12:2!6 14:1!5'); b = seq('0:0!8 2:1!5 4:2!6 6:3!5 8:4!8 10:5!6 12:4!6 13:3!5 14:2!6 15:1!5')
        play(tr, up(arp(G, VC, [a, a, a, b], hum=1)), sq, 1, pan, .22, .22); tr.delay(.5, 3, 6, .35, 3800, 500, rv=.15)
    elif n == 2:
        tr = Track(G, 'Star chart')
        a = seq('0:0!8 1:2!4 2:4!6 3:1!7 4:3!4 5:5!6 6:0!7 7:2!4 8:4!7 9:1!7 10:3!5 11:5!6 12:4!8 13:2!4 14:3!6 15:1!5')
        play(tr, up(arp(G, VC, [a], hum=1)), lambda q: sq(q, 2200, .06), 1, pan, .2, .14); c = tr.tile(tr.lfo(1, 2300, 9000)); tr.fx(lambda y: svf(y, c, .8)); tr.delay(.42, 3, 3, .3, 3600, 600, rv=.2)
    else:
        tr = Track(G, 'Corn crystals')
        # cascades fall from the roof, each a different length: 5, 7, 6 and 9 notes, then one far answer
        for b, (st, cnt, dirn) in enumerate([(0, 5, -1), (2, 7, 1), (0, 6, -1), (0, 9, 1)]):
            vs = VC[(0, 16, 32, 48)[b]].split()
            for i in range(cnt):
                s = b * 16 + st + i; kk = VC[max(k for k in VC if k <= s)].split(); j = (5 - i if dirn < 0 else i) % 6; m = midi(kk[j]) + (12 if dirn > 0 and i > 5 else 0); v = .8 - .05 * i if dirn < 0 else .45 + .05 * i
                x = bell(float(mtof(m)), v, ns(1.6), 1.5, 1.3, 3.0); tr.add(x, G.time(s), .8, np.sin(i * 1.3) * .8, .35, .25); tr.hit(G.time(s), v, 'note', note=m)
            for s2, k2 in ((11, 4), (14, 2)): s = b * 16 + s2; kk = VC[max(k for k in VC if k <= s)].split(); m = midi(kk[k2]); tr.add(bell(float(mtof(m)), .55, ns(1.8), 1.8, .9, 2.0), G.time(s), .8, .5 if s2 == 11 else -.5, .4, .3); tr.hit(G.time(s), .55, 'note', note=m)
        tr.delay(.5, 3, 6, .4, 4200, 700, rv=.3)
    tr.eq(('hp', 450), ('ls', 1000, .7, -4), ('hs', 2500, .7, 3)); tr.reverb(.8, post=[('hp', 550)]); return tr

VP = {0: 'E3 G#3 A3 C#4 E4', 16: 'F#3 A3 C#4 E4', 32: 'E3 A3 B3 C#4 E4', 48: 'E3 A3 B3 E4 F#4', 56: 'E3 G#3 B3 E4 F#4'}
SEG = ((0, 16), (16, 16), (32, 16), (48, 8), (56, 8))
def aubergine(n):
    if n == 1:
        tr = Track(G, 'Purple horizon')
        for k, ln in SEG:
            for x in VP[k].split():
                N_ = ns(ln * G.st + .9); c = 800 + 1500 * np.sin(np.pi * np.clip(T(N_) / (ln * G.st + .5), 0, 1)) ** 1.3; tr.add(superpad(mtof(midi(x)), N_, ln * G.st, c, .35, .8, .13, 5, 'saw', key=k), G.time(k), .45, rv=.4)
            tr.hit(G.time(k), .8, 'chord', note=midi(VP[k].split()[-1]))
        tr.chorus(5, 6, 4, 3, .8)
    elif n == 2:
        tr = Track(G, 'Breathing machine')
        for k, ln in SEG:
            for x in VP[k].split() + [VP[k].split()[1].replace('3', '4')]: N_ = ns(ln * G.st + .2); tr.add(superpad(mtof(midi(x)), N_, ln * G.st, 1900, .02, .12, .16, 5, 'saw', key=k + 1), G.time(k), .45, rv=.25)
        c = tr.tile(tr.lfo(2, 1100, 3000)); tr.fx(lambda y: svf(y, c, .9)); tr.chorus(5, 6, 4, 2, .6); tr.duck(.88, 4, .42, 1.6)
        for i in range(16): tr.hit(G.time(i * 4 + 2), .8, 'chord', note=midi(VP[max(k for k in VP if k <= i * 4)].split()[-1]))
    else:
        tr = Track(G, 'Dreaming backwards')
        for k, ln in SEG:
            for x in VP[k].split():
                L_ = ln * G.st; N_ = ns(L_ + .05); u = np.clip(T(N_) / L_, 0, 1); e = np.where(u < .97, (np.exp(3.2 * u) - 1) / (np.exp(3.2) - 1), 0); e = smooth(e, 6); y = superpad(mtof(midi(x) + .35 * np.sin(2 * np.pi * u * ln / 8) * u), N_, L_, 500 + 2600 * u ** 2, .01, .03, .15, 4, 'pulse25', key=k + 2) * e; tr.add(y, G.time(k), .6, rv=.5)
                # quiet bed under the swell so the chord is never gone
                tr.add(superpad(mtof(midi(x)), ns(L_ + .4), L_, 650, .2, .35, .1, 3, 'saw', key=k + 3), G.time(k), .20, rv=.3)
            tr.hit(G.time(k), .4, 'chord', note=midi(VP[k].split()[-1])); tr.hit(G.time(k + ln * .75), .9, 'swell', note=midi(VP[k].split()[-1])); tr.say(G.time(k + ln * .45), ln * .5 * G.st, 'a', .8, midi(VP[k].split()[-1]))
        for b in (1, 3): f = float(mtof(midi('E5' if b == 1 else 'B4'))); w = sing(Note(0, 0, .9, [(0, midi('E5') if b == 1 else midi('B4'))], .5, 'waow'), size=.95, vib=.1, scoop=3, fall=5, breath=.2, bright=.2); tr.add(w, G.time(b * 16 + 1), .5, -.2, .5)
        tr.chorus(4, 7, 5, 3, .7)
    tr.eq(('hp', 170), ('pk', 330, .9, -3.5), ('hs', 5500, .7, -3)); tr.comp(-18, 2, 25, 220); tr.reverb(.65, post=[('hp', 320)]); return tr

def chili(n):
    if n == 1:
        tr = Track(G, 'Hero on a small stem')
        play(tr, G.notes('C#5@0*3.6!7 E5@4*3.6!7 F#5@8*4.6!8 E5@14*1.7!6 | F#5@0*3.6!8 E5@4*1.8!6 C#5@6*1.8!6 A4@8*6!7 | B4@0*3.6!7 C#5@4*3.6!7 E5@8*3.6!8 A5@12*3.6!8 | A5>B5:.6@0*5.6!9 A5@6*1.8!7 G#5@8*7!8'), lambda q: lead(q, wave='saw', second='saw', det=.16, cut=2300, env=2600, dtime=.35, res=.2, a=.012, sus=.8, rel=.16, vib=.22, scoop=.35), 1, .15, .3, .25)
    elif n == 2:
        tr = Track(G, 'Sunset shredder')
        play(tr, G.notes('F#5@0!8 A5@1!6 C#6@2!7 A5@3!6 F#5@4!7 E5@5!6 C#5@6!6 E5@7!7 E5>F#5:.5@8*3.6!9 C#5@12!6 E5@13!6 F#5@14!7 A5@15!7 | A5@0!8 F#5@1!6 E5@2!6 F#5@3!6 D5@4!7 E5@5!6 F#5@6!7 A5@7!7 B5>C#6:.5@8*3.6!9 A5@12!6 F#5@13!6 E5@14!7 C#5@15!6 | '
             'E5@0!8 C#5@1!6 B4@2!6 C#5@3!6 E5@4!7 A5@5!7 B5@6!7 C#6@7!8 B5>C#6:.5@8*2.8!9 B5@11!6 A5@12!7 E5@13!6 C#5@14!6 E5@15!6 | B5@0!8 A5@1!6 F#5@2!7 E5@3!6 F#5@4!7 A5@5!6 B5@6*1.8!8 B5@8!8 G#5@9!7 E5@10!6 G#5@11!7 B5@12!8 E6>B5:1.5@13*3!9', hum=1), lambda q: lead(q, wave='pulse25', second='saw', cut=2300, env=4200, dtime=.1, sus=.6, res=.32, drive=2.0, rel=.07, vib=.25), 1, .15, .2, .2)
    else:
        tr = Track(G, 'Overheating')
        # a kettle: slow siren over three bars, held just before boiling, pressure let out in bar 4
        q = G.notes('C#5@0*1.6!6 C#5@3*1.6!6 E5@6*3!7 C#5@10!5 E5@11!6 F#5@12*3!7 | F#5@0*1.6!7 F#5@3*1.6!7 A5@6*3!8 F#5@10!6 A5@11!7 B5@12*3!8 | A5@0!8 B5@1!7 C#6@2!8 A5@3!7 B5@4!8 C#6@5!8 E6@6!8 C#6@7!8 B5@8!8 C#6@9!8 E6@10!9 C#6@11!8 E6@12!9 F#6@13!9 E6@14!9 F#6@15!9 | B4@10!4 E5@11!4 G#5@12!5 B5@13*2.6!6')
        play(tr, q, lambda x: lead(x, wave='square', second='saw', cut=900 + 30 * x.step, env=2000, dtime=.1, sus=.6, res=.4, drive=1.6 + x.step / 32, vib=.3 + x.step / 90), .9, .15, .2, .22)
        g_ = gliss(float(mtof(90)), 220, 5.5 * G.st, .6, 'pulse35', .025); tr.add(ladder(g_, np.linspace(6000, 600, len(g_)), .4, 1.6), G.time(48), .5, .15, .3, .2); tr.hit(G.time(48), 1, 'burst'); tr.add(steam(.9, 7 * G.st, 6800, 3200), G.time(50), .26, 0, .4); tr.hit(G.time(50), .7, 'steam')
    tr.eq(('hp', 360), ('ls', 850, .7, -5), ('hs', 2400, .7, 3)); tr.chorus(4, 7, 3, 2, .35); tr.delay(.42, 3, 6, .35, 3400, 550, rv=.25); tr.reverb(.75, post=[('hp', 480)]); return tr

def fmperc(v, f, k=0, t60=.2, ratio=1.71, idx=3.): n = ns(t60 * 1.3); fr = np.full(n, f); return op(fr, op(fr * ratio) * idx * dec(n, t60 * .3)) * dec(n, t60, .0008) * v
def pew(v, f0, f1, d_=.16): n = ns(d_ * 1.3); return osc('pulse35', sweep(f0, f1, d_ * .28, n)) * dec(n, d_, .002) * v * .6
def mushroom(n):
    if n == 1:
        tr = Track(G, 'Condensation')
        for s, m, v, p in [(3, 'B5', .6, -.7), (6, 'E5', .5, .6), (11, 'F#5', .6, .3), (14, 'B5', .45, -.4), (19, 'A5', .6, -.7), (22, 'E5', .5, .6), (27, 'F#5', .6, .3), (35, 'B5', .6, -.7), (38, 'E5', .5, .6), (43, 'C#5', .6, .3), (46, 'E5', .45, -.4), (51, 'B5', .6, -.7), (54, 'F#5', .5, .6), (59, 'E5', .6, .3), (61, 'B5', .5, 0), (62, 'E6', .5, .5)]:
            tr.add(fmperc(v, float(mtof(midi(m))), s, .16, 2.76, 1.8), G.time(s), .6, p, .55, .3); tr.hit(G.time(s), v, 'drip', note=midi(m))
        drum(tr, G.pat('.......6........ .......6......5. .......6........ .......6..6.....'), lambda v, k: conga(v, 220., 'open', k), 'conga', .7, -.5, .4)
        drum(tr, G.pat('..........7..... ..........7..... ..........7..... ..........7...7.'), lambda v, k: rim(v, k, 1480), 'rim', .4, .5, .5); tr.delay(.45, 3, 3, .4, 3000, 500, rv=.3)
    elif n == 2:
        tr = Track(G, 'Metal ladybirds')
        for lane, f, r_, p, g_ in [('8..5..7...5..7.. 8..5..7...5..7.. 8..5..7...5..7.. 8..5..7...5.7.7.', 659.3, 1.71, .5, .55), ('.4..6...4..6...4 .4..6...4..6...4 .4..6...4..6...4 .4..6...4..6....', 493.9, 2.41, -.5, .6), ('..........6...6. ............6..6 ..........6...6. ........6..6..6.', 330., 1.41, -.1, .75)]:
            drum(tr, G.pat(lane, key=f, hum=1), lambda v, k, f=f, r_=r_: fmperc(v, f, k, .13, r_, 2.6), 'metal', g_, p, .25, .1)
        drum(tr, G.pat('....5.......5... ....5.......5..4 ....5.......5... ....5.......5.44'), lambda v, k: clap(v, k, 1700, .1), 'clap', .4, 0, .4); tr.delay(.35, 3, 3, .3, 3400, 500)
    else:
        tr = Track(G, 'Robot frog on patrol')
        for s, k, a, v, p in [(2, 'pew', (1800, 330), .7, -.6), (6, 'bot', 185, .8, .3), (7, 'bot', 185, .6, .3), (10, 'bot', 247, .8, .3), (14, 'pew', (900, 2400), .5, .6), (18, 'pew', (1800, 330), .7, -.6), (22, 'bot', 185, .8, .3), (23, 'bot', 220, .7, .3), (26, 'bot', 294, .8, .3), (28, 'bub', 659, .6, -.3), (29, 'bub', 740, .6, 0), (30, 'bub', 988, .7, .3), (34, 'pew', (1800, 330), .7, -.6), (38, 'bot', 185, .8, .3), (39, 'bot', 185, .6, .3), (42, 'bot', 247, .8, .3), (46, 'pew', (900, 2400), .5, .6), (50, 'pew', (2400, 330), .7, -.6), (51, 'pew', (2200, 300), .6, 0), (52, 'pew', (2000, 280), .6, .6), (56, 'bot', 165, .8, -.3), (57, 'bot', 208, .8, 0), (58, 'bot', 247, .8, .3), (60, 'boing', 330, .9, 0)]:
            t = G.time(s)
            if k == 'pew': tr.add(pew(v, *a), t, .5, p, .35, .3)
            elif k == 'bot': n_ = ns(.15); y = osc('square', np.full(n_, float(a))) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 40 * T(n_)))); y = smooth(y, .15); y = body(svf(y, 700 + 500 * np.sin(np.pi * T(n_) / .15), 3, 'bp'), [(2100, 5, .4)]) * adsr(n_, .11, .004, .2, .9, .02) * v; tr.add(y, t, .9, p, .25, .1)
            elif k == 'bub': tr.add(bubble(a, v), t, .6, p, .4, .2)
            else: tr.add(boing(float(a), v, up=True), t, .6, p, .3)
            tr.hit(t, v, k)
        drum(tr, G.pat('....6.......6... ....6.......6... ....6.......6... ....6...........'), lambda v, k: clap(v, k, 1600, .1), 'clap', .45, 0, .4); tr.delay(.4, 3, 3, .35, 3200, 500)
    tr.eq(('hp', 140), ('pk', 3000, 1, -1.5)); tr.reverb(.75, post=[('hp', 420)]); return tr
PARTS = dict(beet=beet, peas=peas, carrot=carrot, onion=onion, corn=corn, aubergine=aubergine, chili=chili, mushroom=mushroom)
