"""Watering build-up / drop per garden, and the UI sounds. One-shots: tails do not wrap."""
import sys, os, json, copy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import g_morning, g_night, g_greenhouse
from g_morning import drum
from g_greenhouse import simmons
MOD = dict(morning=g_morning, night=g_night, greenhouse=g_greenhouse); B = os.path.join(HERE, '..', 'build')
def oneshot(g): h = copy.copy(g); h.N = g.N * 2; h.sec = g.sec * 2; return h
def pour(dur, key=0, rise=True):
    """Water from a can: many small bubble chirps over a band of noise, density and pitch follow the stream"""
    n = ns(dur + .2); out = np.zeros((2, n)); r = rng('pour', key); t = 0.0
    while t < dur:
        u = t / dur; amp = (.25 + .75 * u) if rise else np.sin(np.pi * min(1, u * 1.05)) ** .5; f = r.uniform(420, 1500) * (1 + .9 * u * rise) ; b = bubble(f, r.uniform(.2, 1) * amp, r.uniform(.018, .06), r.uniform(1.3, 2.4)); i = int(t * SR); m = min(len(b), n - i); p = (r.uniform(-.8, .8) + 1) * np.pi / 4; out[0, i:i + m] += b[:m] * np.cos(p); out[1, i:i + m] += b[:m] * np.sin(p); t += r.exponential(.016 - .007 * u * rise)
    u = np.clip(T(n) / dur, 0, 1); e = ((.15 + .85 * u ** 1.5) if rise else np.sin(np.pi * u) ** .5) * (u < 1); e = smooth(e, 12)
    for c in (0, 1): out[c] += .5 * eq(r.normal(size=n), ('bp', 2600, .6), ('hp', 900)) * e * (1 + .4 * smooth(r.normal(size=n), 20) * 8)
    out[:, -400:] *= np.linspace(1, 0, 400); return out
PED = dict(morning=('C4', 'C5', 'C6'), night=('G3', 'G4', 'G5'), greenhouse=('E4', 'E5', 'E6'))
def build(gid):
    g = MOD[gid].G; h = oneshot(g); tr = Track(h, 'Watering'); st = g.st; L_ = 60 * st       # sound stops one beat before the drop
    tr.add(pour(L_, gid), 0, .30, rv=.1); n = ns(L_); u = T(n) / L_
    for c, p in ((0, -.7), (1, .7)): x = svf(rng('riser', c).normal(size=n), 260 * (9500 / 260) ** (u ** 1.3), 1.6, 'bp') * (.06 + .94 * u ** 2.2); x[-300:] *= np.linspace(1, 0, 300); tr.add(x, 0, .34, p, rv=.12)
    m0 = midi(PED[gid][0]); f = mtof(m0 + 12 * np.clip((u - .1) / .9, 0, 1) ** 1.6 * 2); pulse = .35 + .65 * (.5 + .5 * np.cos(2 * np.pi * np.cumsum(np.where(u < .5, 1, np.where(u < .8, 2, 4)) / (4 * st)) / SR)) ** 1.5
    tone = superpad(f, n, L_, 400 + 4200 * u ** 1.8, .3, .02, .22, 5, 'saw', key='b') * (.12 + .88 * u ** 1.6) * pulse; tone[:, -300:] *= np.linspace(1, 0, 300); tr.add(tone, 0, .42, rv=.2)
    roll = [(i * 4, .30 + .02 * i) for i in range(8)] + [(32 + 2 * i, .42 + .03 * i) for i in range(8)] + [(48 + i, .60 + .033 * i) for i in range(12)]
    for i, (s, v) in enumerate(roll): tr.add(snare(v, 190 + 1.6 * s, .1, .13, tone=.45, key=i % 5, snap=.4), g.time(s), .42 * v, 0, .2); tr.hit(g.time(s), v, 'snare')
    d = float(mtof(midi('D5') if gid != 'greenhouse' else midi('E5'))); tr.add(drop_(d * .5, .9), g.time(62), .5, 0, .9); tr.hit(g.time(62), .9, 'drop')     # the last drop falls into the silence
    tr.eq(('hp', 110), ('pk', 3200, .9, -2)); tr.reverb(.6, t60=.8); return finish(tr.dry[:, :g.N], -19.0, -5.0), tr
def drop(gid):
    M_ = MOD[gid]; g = M_.G; h = oneshot(g); tr = Track(h, 'Drop'); n = ns(1.1); sub = op(sweep(120, 40, .11, n)) * dec(n, .95, .001); tr.add(sat(sub, 1.6), 0, .8); tr.add(kick(1, t60=.4), 0, .7); tr.add(crash(1, 2.6 if gid != 'night' else 1.9, gid), 0, .40 if gid != 'night' else .25, rv=.2); tr.hit(0, 1, 'impact')
    for i in range(26):       # splash: drops fly outwards and up
        r = rng('spl', gid, i); tr.add(bubble(r.uniform(700, 2400), r.uniform(.3, 1), r.uniform(.02, .06), 1.8), .02 + r.exponential(.16), .28, r.uniform(-1, 1), .3)
    kk = sorted(M_.VC); vc = lambda s: M_.VC[max(k for k in kk if k <= s)].split()
    for b in range(4):        # sparkle falls through the chord, thinner in every bar
        ord_ = [4, 2, 3, 1, 2, 0, 1, 3] if b % 2 == 0 else [0, 2, 1, 3, 2, 4, 3, 1]
        for i in range(8): s = b * 16 + i * 2 + (1 if b > 1 and i % 2 else 0); m = midi(vc(s)[ord_[i]]) + (12 if gid != 'greenhouse' else 0); v = (.75 - .13 * b) * (1 - .04 * i); tr.add(bell(float(mtof(m)), v, ns(1.1), 1.0, 1.0, 3.0), g.time(s), .24, np.sin(i * 2.1) * .8, .4); tr.hit(g.time(s), v, 'spark', note=m)
    ch = [vc(0)[:3], vc(0)[:3], vc(32)[:3]]; lay = 10 if gid == 'night' else 0
    for (s, v), ms in zip(((0, .9), (6, .6), (32, .75)), ch):     # the whole bed shouts
        for j, m in enumerate(ms): 
            for q in (0, -12): nt = Note(g.time(s) + lay / 1000 + .004 * j, s, 2.4 * g.st, [(0, midi(m) + q)], v); tr.add(sing(nt, key=('hey', j, q), syl='hey', vib=0, scoop=1.5, bright=.7, fall=1.0, breath=.1), nt.t, .34, (j - 1) * .6, .35)
        tr.hit(g.time(s), v, 'hey')
    drum(tr, [(t, s, v * (1 - s / 80)) for t, s, v in g.pat('5.3.5.3353.353.35.3.5.3353.353.3 5.3.5.3353.353.35.3.5.3353.353.3')], lambda v, k: shaker(v, .055, 8200, k), 'shaker', .30, .2, .15)
    x = tr.reverb(.8).dry[:, :g.N].copy(); f = int(4 * g.st * SR); x[:, -f:] *= np.linspace(1, 0, f) ** 1.5; return finish(eq(x, ('hp', 32), ('pk', 3200, .9, -2)), -23.5, -8.0), tr
def finish(x, target, peak):
    for _ in range(3): x = x * db(target - lufs(x, False)); y = np.pad(x, ((0, 0), (0, 4096))); x = ring_limit(y, peak - .3, 60)[:, :x.shape[1]]
    x = x - 0; x[:, :8] *= np.linspace(0, 1, 8); return x

class U:      # free canvas for a UI sound
    def __init__(s, sec): s.g = Garden('ui', 'ui', 120, .5, '', [], dict(size=.6, t60=.6, damp=6000, low=300, pre=5)); s.tr = Track(s.g); s.n = ns(sec)
    def a(s, *a, **k): s.tr.add(*a, **k); return s
    def out(s, peak=-9., rv=.6, hp=120): s.tr.eq(('hp', hp)); s.tr.reverb(rv, post=[('hp', 350)]); x = s.tr.dry[:, :s.n].copy(); k = min(s.n // 3, 6000); x[:, -k:] *= np.linspace(1, 0, k) ** 1.5; x[:, :4] *= np.linspace(0, 1, 4); x -= 0; return x * db(peak - true_peak(np.pad(x, ((0, 0), (300, 300)))))
D5, D4, D6 = 587.33, 293.66, 1174.7
def crumble(dur, seed, f=1400): 
    n = ns(dur); r = rng('soil', seed); x = eq(r.normal(size=n) * (r.random(n) > .985) * 6 + .12 * r.normal(size=n), ('bp', f, .7)); return x * np.sin(np.pi * np.clip(T(n) / dur, 0, 1)) ** .7
def ui():
    o = {}
    for i, (f, v) in enumerate(((D4, 'ba'), (D4 * 1.122, 'bom'), (D4 * .891, 'dwee'))):     # soil cracks, stem squeezes up, POP, tiny "hup"
        u = U(.62); u.a(crumble(.16, i), 0, .35, -.2, .1); u.a(gliss(f * .45, f * 1.6, .13, .7, vib=0, a=.03), .05, .55, 0, .1); u.a(popcorn(1, f * 2.2, i), .185, .9, 0, .35); u.a(sing(Note(0, i, .10, [(0, 74), (.05, 77 - i)], .8), key=i, syl=v, vib=0, scoop=2.5, size=1.3, bright=.7), .20, .55, .1, .3); o[f'sprout_{i + 1}'] = u.out(-8)
    u = U(.55); u.a(gliss(D4 * 1.8, D4 * .42, .16, .8, a=.004), 0, .6, 0, .1).a(crumble(.22, 7, 900), .08, .5, .1, .1).a(tom(.9, 82, .16, .6), .15, .9, 0, .1).a(sing(Note(0, 0, .12, [(0, 70)], .6), key='pl', syl='oom', vib=0, scoop=-1, fall=5, size=1.25), .02, .4, 0, .2); o['pull'] = u.out(-8, hp=70)
    u = U(.45); u.a(crumble(.12, 8, 1100), 0, .4, 0, .1).a(gliss(D4 * .5, D4 * 1.7, .15, .8, a=.01), .03, .6, 0, .1).a(popcorn(.7, D5, 3), .17, .6, 0, .3); o['unpull'] = u.out(-9)
    u = U(.95); u.a(gliss(D4 * .8, D5 * 1.05, .20, .6, a=.02), 0, .5, 0, .1).a(crumble(.18, 9, 2400), .05, .35, -.3, .1).a(snap(.8, 5), .21, .5, 0, .3)
    for i in range(7): u.a(shaker(.6 - .06 * i, .05, 5200 + 300 * i, i), .22 + i * .038, .25, -.6 + .2 * i, .2)
    u.a(mallet(D5, .7, ns(.5), idx=2.5), .24, .45, 0, .4).a(mallet(D6, .7, ns(.5), idx=2.5), .33, .45, .2, .4); o['harvest'] = u.out(-9)
    u = U(1.7); u.a(pour(1.35, 'ui', False), 0, .6, 0, .15)
    for i, t in enumerate((1.36, 1.47, 1.55)): u.a(drop_(D5 * (1, .75, 1.5)[i] * .5, .7 - .15 * i), t, .6, .3 * (i - 1), .4)
    o['water'] = u.out(-10)
    u = U(.22); u.a(wood(.8, D5, t60=.05), 0, .8, 0, .15).a(wood(.7, D6, 1, .05), .055, .7, .1, .2); o['next'] = u.out(-12)
    u = U(.6); u.a(bell(D6, .5, ns(.5), .5, .6, 2.0), .06, .5, 0, .5).a(eq(rng('solo').normal(size=ns(.14)), ('bp', 4000, 1)) * np.linspace(0, 1, ns(.14)) ** 2, 0, .12, 0, .2); o['solo'] = u.out(-13)
    u = U(.55); u.a(mallet(D5, .7, ns(.4), idx=1.6), 0, .6, 0, .3).a(mallet(D6, .8, ns(.45), idx=1.6), .11, .6, 0, .4); o['record_start'] = u.out(-12)
    u = U(.55); u.a(mallet(D6, .7, ns(.4), idx=1.6), 0, .6, 0, .3).a(mallet(D5, .8, ns(.45), idx=1.6), .11, .6, 0, .4); o['record_stop'] = u.out(-12)
    for gid, notes in dict(morning='F5 A5 C6 D6 F6 A6 C7 F7', night='F5 G5 Bb5 C6 F6 G6 Bb6 C7', greenhouse='E5 A5 B5 C#6 E6 A6 B6 E7').items():
        u = U(2.4); ms = [midi(x) for x in notes.split()]
        for i, m in enumerate(ms): u.a(bell(float(mtof(m)), .55 + .04 * i, ns(1.5), 1.3, 1.2, 3.0), i * .055, .4, np.sin(i * 1.7) * .8, .5)
        for i in range(24): r = rng('shim', gid, i); u.a(bell(float(mtof(ms[int(r.integers(3, 8))] + 12)), r.uniform(.12, .35), ns(.6), .5, .6, 2.0), .45 + 1.2 * r.random() ** 1.3, .35, r.uniform(-1, 1), .6)
        for j, m in enumerate((ms[0] - 12, ms[1] - 12, ms[2] - 12)): u.a(sing(Note(0, j, 1.1, [(0, m)], .6), key=('cmb', j), syl='ah', a=.25, rel=.4, breath=.14, bright=.35), .12, .30, (j - 1) * .7, .6)
        o['combo_' + gid] = u.out(-9, .9, 250)
    u = U(2.2)
    for i, (t, f) in enumerate(((0, D4), (.10, D5), (.20, D5 * 1.0), (.30, D6))): u.a(popcorn(.8, f * 1.0, i), t, .6, (-.5, .5, -.2, .2)[i], .3).a(bell(f * 2, .6, ns(1.4), 1.2, 1.1, 3.0), t, .4, (.5, -.5, .2, -.2)[i], .5)
    for j, m in enumerate((62, 74)): u.a(sing(Note(0, j, .75, [(0, m)], .8), key=('yl', j), syl='yeah', scoop=2, bright=.6), .34, .5, (-.4, .4)[j], .5)
    o['unlock'] = u.out(-9, .8, 180); return o
if __name__ == '__main__':
    os.makedirs(B + '/fx', exist_ok=True); os.makedirs(B + '/ui', exist_ok=True)
    for gid in MOD:
        for nm, fn in (('build', build), ('drop', drop)):
            x, tr = fn(gid); np.save(f'{B}/fx/{gid}_{nm}.npy', x.astype(np.float32)); print(gid, nm, x.shape, 'LUFS', round(lufs(x, False), 1), 'TP', round(true_peak(x), 1), 'bars dB', [round(float(10 * np.log10((q ** 2).mean() + 1e-12)), 1) for q in np.array_split(x, 16, 1)])
    for k, x in ui().items(): np.save(f'{B}/ui/{k}.npy', x.astype(np.float32)); print(k, round(x.shape[1] / SR, 2), 's TP', round(true_peak(np.pad(x, ((0, 0), (300, 300)))), 1), 'cen', round(float((lambda X: (X * np.arange(len(X))).sum() / X.sum())(np.abs(np.fft.rfft(x.mean(0))) ** 2) * SR / x.shape[1])))
