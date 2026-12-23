"""Night Soil: lo-fi hip-hop, 84 BPM, E flat major / C minor.  Fm9 | Bb13 | Ebmaj9 | Cm9 C7(b9)"""
from dsp import *
from g_morning import play, arp, seq, _ac
import g_morning as M
G = Garden('night', 'Night Soil', 84, .61, 'Eb major / C minor', [(0, 'Fm9'), (4, 'Bb13'), (8, 'Ebmaj9'), (12, 'Cm9'), (14, 'C7b9')],
           dict(size=.85, t60=1.5, damp=3400, low=280, pre=14))
def drum(tr, *a, **k): return M.drum(tr, *a, **k)
def dusty(tr, lp=7200, drive=1.5): tr.sat(drive, .12); tr.eq(('lp', lp, .6), ('ls', 75, .7, 2.5)); tr.wow(4, .5, 47, .025); return tr
def brush(v, k=0, d_=.13): n = ns(d_ * 1.6); r = rng('br', k); t = T(n) / d_; return eq(r.normal(size=n), ('bp', 3300, .6), ('hp', 900)) * np.where(t < .15, (t / .15) ** 1.5, np.exp(-(t - .15) * 4)) * v

def beet(n):
    kk = lambda v, k: kick(v, f0=140, f1=51, tau=.035, t60=.46, click=.22, drive=2.4, key=k, knock=.4)
    sn = lambda v, k: snare(v, 182, .15, .19, tone=.55, bright=3600, snap=.35, key=k)
    if n == 1:
        tr = Track(G, 'Dusty boots')
        drum(tr, G.pat('9.........7..... 9......5..8..... 9.........7..... 9......5..8....4', hum=4), kk, 'kick', 1)
        drum(tr, G.pat('....8.......8... ....8.......8... ....8.......8... ....8.......8...', lay=11), sn, 'snare', .75, rv=.18)
        drum(tr, G.pat('................ ................ ................ ..............5.', lay=8), lambda v, k: rim(v, k), 'rim', .5, rv=.3)
    elif n == 2:
        tr = Track(G, 'Ghosts in the bed')
        drum(tr, G.pat('9..4......7..5.. 9......6..8..... 9..4......7..5.. 9......6..8..6..', hum=5), kk, 'kick', 1)
        drum(tr, G.pat('....8..3.2..8..3 ....8..3.2..8.3. ....8..3.2..8..3 ....8..3.4..8.46', lay=11, hum=4), lambda v, k: sn(v, k) if v > .6 else snare(v, 196, .09, .11, tone=.65, bright=3000, snap=.2, key=k), 'snare', .78, rv=.18)
        drum(tr, G.pat('......5......... ......5........4 ......5......... ......5...5.....', lay=6), lambda v, k: rim(v, k), 'rim', .4, rv=.3)
    else:
        tr = Track(G, 'Heartbeat and slippers')
        drum(tr, G.pat('8.6.......7..... 8.6.......7..... 8.6.......7..... 8.6.............', hum=4), lambda v, k: kick(v, f0=90, f1=50, tau=.03, t60=.26, click=.05, drive=1.8, knock=.7, key=k), 'kick', 1)
        drum(tr, G.pat('....8..4....8..4 ....8..4....8.4. ....8..4....8..4 ....8..4........', lay=12, hum=5), lambda v, k: brush(v, k, .16 if v > .6 else .09), 'snare', .95, rv=.2)
        N_ = G.N; r = rng('swirl'); z = r.normal(size=N_); w = np.fft.irfft(np.fft.rfft(z) * (lambda f: np.exp(-((np.log2(np.maximum(f, 1) / 3000)) / .9) ** 2))(np.fft.rfftfreq(N_, 1 / SR)), N_)   # circular noise
        sw = (.5 - .5 * np.cos(2 * np.pi * 8 * np.arange(N_) / N_)) ** 1.6; tr.dry[0] += w * sw * .035 / w.std(); tr.dry[1] += w * sw * .035 / w.std()
        for i, (s, v) in enumerate([(56, .7), (57.5, .5), (59, .75), (60, .8), (61, .5), (62, .9)]):    # slippers go upstairs
            tr.add(wood(v, 330 * 2 ** (i / 12 * 2), key=i, t60=.05), G.time(s), .7, rv=.35); tr.hit(G.time(s), v, 'wood')
    if n == 3: tr.eq(('hs', 1500, .7, -5))
    dusty(tr); tr.comp(-14, 3, 14, 120); tr.reverb(.6, t60=.6, post=[('hp', 280)]); return tr

def peas(n):
    if n == 1:
        tr = Track(G, 'Half-asleep hats')
        drum(tr, G.pat('7...6...7...6... 7...6...7...6..3 7...6...7...6... 7...6...7...6...', lay=2, hum=5), lambda v, k: hat(v, .045, 6800, .45, k, .95), 'hat', 1, -.3, .1, who=0)
        drum(tr, G.pat('..4...4...4...4. ..4...4...4..... ..4...4...4...4. ..4...4...4.....', lay=6, hum=6), lambda v, k: hat(v, .035, 7600, .4, k + 7), 'hat', 1, .35, .1, who=2)
        drum(tr, G.pat('................ ..............6. ................ ..........5..46.', lay=6), lambda v, k: hat(v, .22, 6400, .45, k), 'open', .8, 0, .15, who=1)
    elif n == 2:
        tr = Track(G, 'Sand in the pod')
        drum(tr, G.pat('5263526352635263', lay=4, hum=6), lambda v, k: shaker(v, .085, 5600, k), 'shaker', 1, -.4, .1, who=0)
        ride = lambda v, k: modes([3170, 4420, 5870, 7440, 9010], [.9, .7, .5, .4, .3], [.5, .7, .8, .6, .4], ns(.7)) * .22 * v * np.linspace(1, 0, ns(.7)) ** 1.5
        drum(tr, G.pat('7...6..47...6... 7...6..47...6..4 7...6..47...6... 7...6..47...6.5.', lay=2, hum=5), ride, 'ride', .75, .35, .15, who=2)
        drum(tr, G.pat('....7.......7... ....7.......7... ....7.......7... ....7.......7.5.', lay=5), lambda v, k: hat(v, .03, 5200, .3, k + 11), 'hat', 1, 0, .08, who=1)
    else:
        tr = Track(G, 'Cricket quartet')
        for who, (lane, f, p) in enumerate([('7.......6....... 7.......6...5... 7.......6....... 7.......6...5.5.', 4186, -.7), ('...5.......5.... ...5.......5.... ...5.......5.... ...5......5.5...', 4699, .75), ('......4.......4. ......4......... ......4.......4. ......4.........', 5274, .1)]):
            drum(tr, G.pat(lane, key=who, hum=7), lambda v, k, f=f, who=who: cricket(v, f, 3 + (who == 0), .021 + .002 * who, k), 'cricket', .8, p, .5, who=who)
        drum(tr, G.pat('....6..3....6..3 ....6..3....6.3. ....6..3....6..3 ....6..3....6...', key=5, lay=8, hum=5), lambda v, k: shaker(v, .09, 5200, k), 'shaker', .7, 0, .12, who=1)
    tr.eq(('lp', 11500, .6)); tr.reverb(.6, t60=.8, damp=6000, post=[('hp', 2200)]); return tr

def carrot(n):
    if n == 1:
        tr = Track(G, 'Slow roots')
        play(tr, G.notes('F2@0*6.5!9 C2@10*1!5 F2@11*4!7 | Bb1@0*6.5!9 F2@10*1!5 Bb1@11*4!7 | Eb2@0*6.5!9 Bb1@10*1!5 Eb2@11*4!7 | C2@0*6.5!8 G2@7*1!5 C2@8*4!8 G2@12*2!6 E2@14*1.8!6', lay=6, hum=4), lambda q: upright(q), .9)
    elif n == 2:
        tr = Track(G, 'Night walk')
        play(tr, G.notes('F2@0*3.6!9 F2@3!3 Ab2@4*3.6!7 C3@8*3!8 C3@11!4 Ab2@12*3.6!7 | Bb2@0*3.6!9 Ab2@4*3!7 Ab2@7!3 F2@8*3.6!8 D2@12*2.6!7 F2@15!4 | Eb2@0*3.6!9 F2@4*3.6!7 G2@8*3!8 G2@11!4 Bb2@12*3.6!7 | C3@0*3.6!9 Bb2@4*3!7 G2@7!4 E2@8*3.6!8 G2@12*2!7 Bb2@14!5 C3@15!5', lay=5, hum=5), lambda q: upright(q, t60=1.8, bright=.55), .9)
    else:
        tr = Track(G, 'Bow-legged solo')
        q = G.notes('F2@0*3!9 C3>Eb3@3*2.6!8 C3@6*1!6 Ab2>G2>F2@7*4!7 C2@14*1.5!5 | Bb1@0*3!9 D3>F3@3*2.6!8 D3@6*1!6 C3>Bb2>Ab2@7*4!7 F2@14*1.5!5 | Eb2@0*3!9 Bb2>D3@3*2.6!8 Bb2@6*1!6 G2>F2>Eb2@7*4!7 G2@12!5 Bb2@13!5 D3@14*1.6!7 | C2@0*3!9 G2>Bb2@3*2.6!8 G2@6*1!6 E2@8*1.6!7 G2@10*1!6 G2>Bb2@11*2!8 G2@13!6 E2@14*1.7!7', lay=5, hum=5)
        for nt in q: tr.add(upright(nt, t60=2.2, bright=.7, glide=.11), nt.t, .9); tr.hit(nt.t, nt.vel, 'note', note=nt.m)
    tr.sat(1.3, .1); tr.eq(('lp', 3200, .6)); tr.comp(-17, 3, 14, 160); return tr

def onion(n):
    if n == 1:
        tr = Track(G, 'Humming in the dark')
        choir(tr, G.notes('F4+C5@6*9!7=moo | F4+D5@6*9!7=moo | G4+D5@6*9!7=moo | G4+Eb5@0*6!7=moo E4+Bb4@8*7!8=oh', lay=12, hum=5), rv=.42, vib=.26, vr=5.0, a=.12, rel=.25, bright=.3, breath=.07)
    elif n == 2:
        tr = Track(G, 'Doo-wop drizzle')
        choir(tr, G.notes('F4+C5@2!6=doo F4+C5@3!7=doo G4+C5+Eb5@6*4!8=wah G4+C5@12!6=doo F4+C5@14*1.6!7=oh | F4+D5@2!6=doo F4+D5@3!7=doo G4+D5+F5@6*4!8=wah G4+D5@12!6=doo F4+D5@14*1.6!7=oh | '
              'G4+Bb4@2!6=doo G4+Bb4@3!7=doo G4+Bb4+D5@6*4!8=wah G4+Bb4@12!6=doo F4+Bb4@14*1.6!7=oh | G4+C5@2!6=doo G4+C5@3!7=doo G4+C5+Eb5@5*2.6!8=wah Bb4+E5@8*2!7=dow G4+Db5@11!6=doo G4+Bb4@12*3.4!7=oom', lay=10, hum=5), layers=((0, 0), (-.08, -.6)), rv=.32, vib=.24, vr=5.1, bright=.42, breath=.06)
    else:
        tr = Track(G, 'Lullaby for a salad')
        q = G.notes('C5@2*1.6!6=doo Eb5@4*2.6!7=dah C5@7!5=ba G4@8*4.5!6=doo | Ab4@2!5=dah C5@3!6=ba D5@4*2.6!7=dah D5>F5:2@8*6!8=wah | G5@0*7.4!9=ah F5@8!6=la D5@9!6=la Bb4@10*4!6=oo | C5@2!6=ba Eb5@3!7=dah G5>Eb5:2.2@4*3!8=wah E5@8*2.7!7=oh Db5@11!6=la Bb4@12*3.6!6=mm', lay=14, hum=6)
        for i, nt in enumerate(q): choir(tr, [nt], key=i, solo=True, layers=((0, 0),), rv=.42, vib=.42, vr=5.2, scoop=.9, a=.03, rel=.18, bright=.42, breath=.10, sob=.35 if nt.step == 32 else 0)
        choir(tr, G.notes('G4@4*5!3=mm | F4@4*5!3=mm | Bb4@2*8!4=mm | G4@8*4!3=mm', lay=14, key='b'), key='bg', layers=((-.05, -.6), (.05, .6)), rv=.4, vib=.2, a=.2, rel=.3, bright=.2, mouth=False, low=0)
    tr.eq(('hp', 165), ('lp', 8500, .6), ('pk', 560, .8, -2.5), ('hs', 2200, .7, 3)); tr.comp(-16, 2.2, 14, 180); tr.reverb(.95, t60=1.7, post=[('hp', 320)]); return tr

VC = {0: 'C5 Eb5 G5 Ab5 C6', 16: 'D5 F5 G5 C6 D6', 32: 'D5 F5 G5 Bb5 D6', 48: 'D5 Eb5 G5 Bb5 D6', 56: 'Db5 E5 G5 Bb5 C6'}
def corn(n):
    pan = lambda nt, i: np.clip((nt.m - 80) / 10, -1, 1) * .6
    if n == 1:
        tr = Track(G, 'Kalimba kernels')
        a = seq('0:4!7 3:2!5 4:3!6 7:1!5 8:2!7 11:0!5 12:1!6'); b = seq('0:4!7 3:2!5 4:3!6 7:1!5 8:4!7 10:3!6 11:2!6 12:1!6 14:0!5')
        play(tr, arp(G, VC, [a, a, a, b], lay=4, hum=6), lambda q: mallet(float(mtof(q.m)), q.vel, ns(1.0), 5.43, 1.9, .03, .95), 1, pan, .3)
        for q in arp(G, VC, [a, a, a, b], lay=4, hum=6): x = eq(rng('kt', q.step).normal(size=ns(.02)), ('bp', 1700, 1)) * dec(ns(.02), .012); tr.add(x, q.t, .10 * q.vel, 0, .2)
    elif n == 2:
        tr = Track(G, 'Vibes, literally')
        q = G.notes('Eb5+G5@0*3!6 C6@3*1!6 F5@4*2!5 G5@6*1!5 Eb5@7*4!6 G5@12*1!5 Ab5@13*1!5 C6@14*2!6 | D5+F5@0*3!6 D6@3*1!7 C6@4*2!5 G5@6*1!5 F5@7*4!6 G5@12*1!5 C6@13*1!5 D6@14*2!6 | F5+G5@0*3!6 D6@3*1!7 Bb5@4*2!5 G5@6*1!5 F5@7*4!6 Bb5@12*1!5 C6@13*1!5 D6@14*2!6 | '
                    'Eb5+G5@0*3!6 D6@3*1!7 C6@4*2!5 G5@6*1!5 E5+Bb5@8*3!7 Db6@11*1!6 C6@12*2!6 Bb5@14*1!5 G5@15*1!5', lay=5, hum=6)
        vib = lambda x: (lambda f, n_: (op(np.full(n_, f)) * dec(n_, 2.2, .0015) + .16 * op(np.full(n_, f * 4)) * dec(n_, .5) + .05 * op(np.full(n_, f * 10)) * dec(n_, .08)) * adsr(n_, x.dur * 1.4, .001, 2, .9, .35) * x.vel)(float(mtof(x.m)), ns(x.dur * 1.4 + .5))
        play(tr, q, vib, 1, pan, .25); c = tr.lfo(48, .62, 1); c2 = tr.lfo(48, .62, 1, .35); tr.dry = tr.dry * np.stack([c, c2])
    else:
        tr = Track(G, 'Music box, slightly broken')
        # the spring runs down: a melody that skips, sticks on one tooth and is wound up again in bar 4
        q = G.notes('C6@0!7 G5@2!5 Ab5@4!6 C6@6!6 Eb6@8*2!8 D6@12!6 C6@14!5 | D6@0!7 G5@2!5 C6@4!6 D6@6!6 F6@8*2!8 F6@11!6 F6@13!5 F6@14!4 F6@15!3 | D6@0!7 Bb5@2!5 G5@4!6 Bb5@6!6 D6@9!7 Bb5@12!5 G5@15.4!4 | C6@0!7 G5@3!5 Eb6@6!6', lay=3, hum=9)
        mb = lambda x: bell(float(mtof(x.m)), x.vel, ns(1.3), 1.2, .9, 5.19, 1.004); play(tr, q, mb, 1, pan, .3)
        for i in range(13):          # winding key
            s = 56 + i * .5; tr.add(rim(.5, i, 2300 + 40 * i), G.time(56) + i * .5 * G.st, .20, .4, .2); tr.hit(G.time(56) + i * .5 * G.st, .3, 'wind')
        play(tr, [Note(G.time(s), s, .2, [(0, midi(m))], .75) for s, m in ((62, 'G5'), (62.5, 'Bb5'), (63, 'C6'), (63.5, 'E6'))], mb, 1, pan, .3); tr.wow(3, 1.6, 21, .12)
    tr.eq(('hp', 380), ('lp', 9500, .6), ('ls', 900, .7, -3), ('hs', 2200, .7, 3)); tr.reverb(.8, post=[('hp', 450)]); return tr

VP = {0: 'G3 Ab3 C4 Eb4', 16: 'G3 Ab3 C4 D4', 32: 'G3 Bb3 D4 F4', 48: 'G3 Bb3 C4 Eb4', 56: 'G3 Bb3 Db4 E4'}
def chord(tr, s, k, ln, v, gain=.6, rv=.25, roll=.012, lay=.006):
    t = G.time(s) + lay
    for i, x in enumerate(VP[k].split()): d_ = G.time(s + ln) - G.time(s); nn = ns(d_ + .4); tr.add(epiano(float(mtof(midi(x))), v * (.85 + .05 * i), nn, d_), t + i * roll, gain, (i - 1.5) * .28, rv)
    tr.hit(t, v, 'chord', note=midi(VP[k].split()[-1]))
def aubergine(n):
    if n == 1:
        tr = Track(G, 'Warm electric blanket')
        for s, ln, v in [(0, 10, .72), (11, 4.6, .5), (16, 10, .72), (27, 4.6, .5), (32, 10, .72), (43, 4.6, .5), (48, 7.6, .7), (56, 7.6, .74)]: chord(tr, s, max(k for k in VP if k <= s), ln, v)
        w = np.stack([tr.lfo(24, .55, 1), tr.lfo(24, .55, 1, .5)]); tr.dry *= w; tr.chorus(3, 7, 3, 2, .4)
    elif n == 2:
        tr = Track(G, 'Two-handed yawn')
        for s, ln, v in [(0, 2.4, .7), (3, 1, .45), (7, 3, .75), (13, .9, .4), (14, 2, .68), (18, 1, .45), (23, 3, .75), (29, .9, .4), (30, 2, .68), (34, 1, .45), (39, 3, .75), (45, .9, .4), (46, 2, .68), (50, 1.6, .5), (56, 2.6, .78), (59, 1, .45), (62, 1.8, .7)]:
            k = max(q for q in VP if q <= s + (2 if s in (14, 30, 46) else 0)); chord(tr, s, k, ln, v)
            if v > .67: nn = ns(ln * G.st + .4); tr.add(epiano(float(mtof(midi(VP[k].split()[-1]) + 5 if k not in (48, 56) else midi('G4'))), v * .55, nn, ln * G.st), G.time(s) + .06, .6, .4, .3)
        c = tr.tile(tr.lfo(2, 900, 2400)); tr.fx(lambda y: svf(y, c, .7)); tr.dry *= np.stack([tr.lfo(48, .8, 1), tr.lfo(48, .8, 1, .5)])
    else:
        tr = Track(G, 'Snoring under the moon')
        for k, ln in ((0, 16), (16, 16), (32, 16), (48, 8), (56, 8)):
            for x in VP[k].split():
                N_ = ns(ln * G.st + .5); t = T(N_) / (ln * G.st); c = 300 + 1100 * np.sin(np.pi * np.clip(t, 0, 1)) ** 1.5; bend = -.4 * np.exp(-T(N_) / .07) - 1.0 * np.clip((t - .94) / .1, 0, 1) ** 2
                tr.add(superpad(mtof(midi(x) + bend), N_, ln * G.st, c, .5, .4, .12, 4, 'tri', key=k) * 1.6 + superpad(mtof(midi(x) + bend), N_, ln * G.st, c, .5, .4, .12, 2, 'saw', key=k + 1) * .5, G.time(k), .5, rv=.35)
            tr.hit(G.time(k), .7, 'chord', note=midi(VP[k].split()[-1]))
        for b in range(4):
            t0 = G.time(b * 16 + .5); n_ = ns(6.5 * G.st); u = T(n_) / (6.5 * G.st); r = rng('snoreN', b); am = .3 + .7 * np.clip(np.sin(2 * np.pi * (22 + 4 * u) * T(n_)), 0, 1) ** 2
            tr.add(body(eq(r.normal(size=n_), ('lp', 1100)), [(360, 3, 1.6), (760, 4, 1.0)]) * am * np.sin(np.pi * u ** 1.5) ** 1.4, t0, .22, -.1, .15); tr.say(t0, 6 * G.st, 'a', .4); tr.hit(t0, .5, 'snore')
            t1 = G.time(b * 16 + 8.5); n_ = ns(.9); u = T(n_) / .9; x = eq(rng('exh', b).normal(size=n_), ('bp', 1500, .9)) * np.sin(np.pi * u ** .5) ** 1.5; tr.add(x, t1, .10, .1, .4)
            nm = ('C6', 'D6', 'Bb5', 'G5')[b]; f1 = float(mtof(midi(nm))); tr.add(gliss(f1 * 1.26, f1, .7, .4, vib=.01, a=.12), t1 + .05, .15, .1, .5); tr.say(t1, .8, 'o', .35)
        tr.chorus(2, 9, 5, 2, .5)
    tr.sat(1.2, .08); tr.eq(('hp', 170), ('pk', 340, .9, -3.5), ('hs', 4200, .7, -4)); tr.wow(4, .8, 53, .03); tr.comp(-18, 2, 20, 220); tr.reverb(.6, post=[('hp', 320)]); return tr

def chili(n):
    if n == 1:
        tr = Track(G, 'Muted and moody')
        play(tr, G.notes('C5@4!5 Eb5@5!6 Eb5>G5:.6@6*4.5!8 F5@11!5 Eb5@12*2.5!6 | D5@2!5 C5@3*3!5 | D5@4!5 F5@5!6 F5>Bb5:.7@6*4.5!8 G5@11!5 F5@12*2.5!6 | Eb5@2!5 D5@3!6 C5@4*3!6 Bb4@10!5 Db5@11!6 C5@12*3.4!7', lay=10, hum=6), lambda q: wahlead(q), 1, .2, .28, .2)
    elif n == 2:
        tr = Track(G, 'Midnight guitar')
        play(tr, G.notes('C5@0!7 Eb5@1!5 G5@2*2!8 F5@4!6 Eb5@5!6 C5@6*2!7 G5@9!6 Ab5@10!7 G5@11!6 Eb5>F5:.5@12*3!8 | D5@0!7 F5@1!5 G5@2*2!8 C6@4*2!8 Bb5@6!6 G5@7!6 F5@8*2!7 D5@11!5 F5@12!6 G5@13!6 F5>G5:.5@14*2!7 | '
             'Bb5@0*2!8 G5@2!6 F5@3!6 D5@4!6 Eb5@5!6 F5>G5:.5@6*3!8 D5@10!5 F5@11!6 G5@12!7 Bb5@13!7 C6@14*2!8 | D6>C6:1@0*3!9 Bb5@3!6 G5@4!6 Eb5@5!6 D5@6*2!7 E5@8!7 G5@9!6 Bb5@10!7 Db6@11!8 C6@12*3!8', lay=9, hum=7), lambda q: nylon(q, scoop=.25, bright=.6), 1, .2, .28, .16)
    else:
        tr = Track(G, 'Too hot to sleep')
        q = G.notes('G4>C5:.5@0*3.4!8 Eb5@4!6 C5@5!5 Eb5>F5>Eb5@6*4!8 C5@12*1.4!6 | Ab4>D5:.5@0*3.4!8 F5@4!6 D5@5!5 F5>G5>F5@6*4!8 D5@12*1.4!6 | Bb4>D5:.5@0*3!8 F5@3!6 G5@4!7 Bb5>G5:3@5*6!9 F5@12!6 D5@13*1.6!5 | C5@0!7 D5@1!6 Eb5@2!7 G5@3*3.6!9 E5>C5:1.6@8*3!8', lay=10, hum=6)
        for i, nt in enumerate(q):
            x = wahlead(nt, i, 420, 2300, 2.6, 'reed', rate=5.6 if nt.dur > .5 else None, vib=.35, scoop=.9, fall=.8 if nt.dur > .6 else 0); y = sat(x * 1.6, 2.2) * .5; tr.add(y, nt.t, 1, .2, .28, .16); tr.hit(nt.t, nt.vel, 'note', note=nt.m)
        s_ = steam(.8, 3.4 * G.st, 2600, 1300); tr.add(s_, G.time(60), .16, .1, .4); tr.hit(G.time(60), .5, 'steam')
    tr.eq(('hp', 360), ('lp', 7500, .6), ('ls', 800, .7, -4), ('pk', 1900, .8, 2)); tr.wow(5, .6, 59, .03); tr.delay(.38, 3, 5, .3, 2600, 500, rv=.3); tr.reverb(.75, post=[('hp', 420)]); return tr

def crackle(tr, amt=1.0):
    """Vinyl: hiss, ticks and a few pops, all placed on a ring so the surface noise has no seam"""
    N_ = G.N; r = rng('vinyl')
    for ch in range(2):
        z = r.normal(size=N_); f = np.fft.rfftfreq(N_, 1 / SR); h = np.fft.irfft(np.fft.rfft(z) * np.exp(-((np.log2(np.maximum(f, 1) / 1800)) / 1.6) ** 2), N_); tr.dry[ch] += .0016 * amt * h / h.std()
    for i in range(150):
        t = r.random() * G.sec; a = min(.09, .012 * r.pareto(1.8) + .008) * amt; n_ = ns(.004); tr.add(eq(r.normal(size=n_), ('bp', r.uniform(1400, 5200), 1.2)) * dec(n_, r.uniform(.001, .004)), t, a, r.uniform(-.8, .8))
def mushroom(n):
    if n == 1:
        tr = Track(G, 'Needle in the soil'); crackle(tr, 1.0)
        drum(tr, G.pat('....8.......8... ....8.......8... ....8.......8... ....8.......8...', lay=14, hum=4), lambda v, k: snap(v, k), 'snap', .55, -.4, .4)
        drum(tr, G.pat('.......5......4. .......5........ .......5......4. .......5..5..4..', lay=8, hum=5), lambda v, k: wood(v, 622.3 if k % 2 else 523.25, t60=.06), 'wood', .5, .5, .35)
    elif n == 2:
        tr = Track(G, 'Leaky watering can'); crackle(tr, .5)
        for s, m, v, p in [(1, 'G5', .6, -.6), (3, 'C6', .75, -.2), (6, 'G5', .5, .6), (10, 'Bb5', .7, .3), (13, 'C6', .5, -.5), (17, 'G5', .6, -.6), (19, 'D6', .75, -.2), (22, 'G5', .5, .6), (26, 'C6', .7, .3), (33, 'G5', .6, -.6), (35, 'D6', .75, -.2), (38, 'Bb5', .5, .6), (42, 'G5', .7, .3), (45, 'Bb5', .5, -.5), (49, 'G5', .6, -.6), (51, 'C6', .75, -.2), (58, 'Bb5', .7, .3), (59, 'G5', .5, .5), (61, 'C6', .8, -.4)]:
            tr.add(drop_(float(mtof(midi(m))) * .5, v), G.time(s) + .005, .8, p, .5); tr.hit(G.time(s), v, 'drop', note=midi(m) - 12)
        drum(tr, G.pat('..4...4..4....4. ..4...4..4....4. ..4...4..4....4. ..4...4..4..4.4.', lay=7, hum=6), lambda v, k: conga(v, 196., 'mute', k), 'conga', .9, .45, .2)
        drum(tr, G.pat('....7.......7... ....7.......7..5 ....7.......7... ....7.......7...', lay=13), lambda v, k: snap(v, k + 5), 'snap', .4, -.45, .4)
    else:
        tr = Track(G, 'Owl, frog, frog'); crackle(tr, .35)
        for s, k, f, v, p in [(4, 'owl', 'C5', .8, -.6), (7, 'owl', 'C5', .5, -.6), (8, 'owll', 'C5', .8, -.6), (14, 'frog', 150, .7, .7), (15, 'frog', 150, .5, .7), (20, 'frog', 112, .8, .4), (26, 'frog', 150, .6, .7), (27, 'frog', 150, .5, .7), (29, 'blub', 'G4', .7, 0), (30, 'blub', 'Bb4', .7, .1), (31, 'blub', 'C5', .7, .2), (36, 'owl', 'Bb4', .8, -.6), (39, 'owl', 'Bb4', .5, -.6), (40, 'owll', 'Bb4', .8, -.6), (46, 'frog', 150, .7, .7), (47, 'frog', 150, .5, .7), (52, 'frog', 112, .8, .4), (54, 'frog', 150, .7, .7), (56, 'frog', 112, .8, .4), (57, 'frog', 150, .7, .7), (58, 'frog', 200, .7, -.3), (62, 'plop', 'C5', .9, 0)]:
            t = G.time(s) + .008
            if k[:3] == 'owl': tr.add(owl(float(mtof(midi(f))), v, .16 if k == 'owl' else .5), t - .025, .7, p, .6)
            elif k == 'frog': tr.add(croak(v, f, .10 if f > 120 else .2, 38 if f > 120 else 28, key=s, bright=f / 140), t, .75, p, .3)
            elif k == 'blub': tr.add(bubble(float(mtof(midi(f))), v, .08), t, .6, p, .4)
            else: tr.add(drop_(float(mtof(midi(f))) * .5, v), t, 1.3, p, .5)
            tr.hit(t, v, k)
    tr.eq(('hp', 130), ('lp', 9000, .6)); tr.reverb(.8, post=[('hp', 350)]); return tr
PARTS = dict(beet=beet, peas=peas, carrot=carrot, onion=onion, corn=corn, aubergine=aubergine, chili=chili, mushroom=mushroom)
