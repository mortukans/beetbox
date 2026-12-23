"""Beetbox synth library: tables, voices, drums, effects, the circular track. Deterministic, numpy + our own C core."""
import ctypes, os, re, subprocess, zlib
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
_so = os.path.join(HERE, '..', 'build', 'libsynth.so')
_c = os.path.join(HERE, 'synth.c')
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(_c):
    os.makedirs(os.path.dirname(_so), exist_ok=True)
    subprocess.check_call(['gcc', '-O3', '-ffast-math', '-shared', '-fPIC', _c, '-lm', '-o', _so])
L = ctypes.CDLL(_so)
P, I, D = ctypes.POINTER(ctypes.c_double), ctypes.c_int, ctypes.c_double
for name, res, args in [
    ('wt_osc', D, [P, I, D, P, I, P]), ('pm_op', None, [P, P, D, D, I, P]), ('svf', None, [P, P, D, I, I, P]),
    ('ladder', None, [P, P, P, D, I, P]), ('formants', None, [P, P, P, P, I, I, P]),
    ('pluck', None, [P, P, I, D, D, D, D, I, P]), ('modes', None, [P, P, P, P, I, I, P]),
    ('chorus', None, [P, P, P, P, I, I, D, D, D, I, D]), ('wow', None, [P, P, I, I, D, D, D, D]),
    ('delay_fx', None, [P, P, P, P, I, I, I, D, D, D, I]), ('fdn', None, [P, P, P, P, I, I, D, D, D, D, D, D]),
    ('comp', D, [P, P, I, D, D, D, D, D, D]), ('limiter', D, [P, P, I, D, I, D]), ('smooth', None, [P, I, D])]:
    f = getattr(L, name); f.restype = res; f.argtypes = args
def _a(x): return np.ascontiguousarray(x, dtype=np.float64)
def _p(x): return x.ctypes.data_as(P)
def rng(*key): return np.random.default_rng(zlib.crc32(repr(key).encode()))
def mtof(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
def db(x): return 10 ** (np.asarray(x) / 20)
_N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(s):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', s)
    return 12 * (int(m[3]) + 1) + _N[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]

# ---------------------------------------------------------------- band-limited tables
TS = 4096
def _spec(kind):
    k = np.arange(TS // 2 + 1); k1 = np.maximum(k, 1); s = np.zeros(len(k), complex)
    if kind == 'saw': s = -1j * 1.0 / k1
    elif kind == 'square': s = np.where(k % 2 == 1, -1j / k1 * 1.3, 0)
    elif kind == 'tri': s = np.where(k % 2 == 1, -1j / k1 ** 2 * (-1.0) ** ((k - 1) // 2), 0)
    elif kind.startswith('pulse'):
        w = int(kind[5:]) / 100; s = 1.0 / k1 * np.sin(np.pi * k * w) * np.exp(-1j * np.pi * k * w) * 1.4
    elif kind == 'organ':
        for h, a in [(1, 1), (2, .7), (3, .45), (4, .3), (6, .16), (8, .1)]: s[h] = -1j * a
    elif kind == 'reed':     # harmonica / accordion: strong odd harmonics, slow roll-off, a formant hump
        s = -1j * np.where(k % 2 == 1, 1, .55) / k1 ** 1.15 * (1 + 1.2 * np.exp(-((k - 6) / 3.) ** 2))
    elif kind.startswith('glot'):  # derivative of a Rosenberg glottal pulse; 'glot60' = open quotient 60 %
        oq = int(kind[4:]) / 100; t = np.arange(TS) / TS; to, tc = oq * .68, oq
        g = np.where(t < to, .5 * (1 - np.cos(np.pi * t / to)), np.where(t < tc, np.cos(np.pi / 2 * (t - to) / (tc - to)), 0))
        s = np.fft.rfft(np.diff(g, append=g[0])); s /= np.abs(s[1])
    s = np.asarray(s, complex).copy(); s[0] = 0
    return s
_tabs = {}
def table(kind, fmax):
    q = int(np.ceil(6 * np.log2(max(fmax, 20) / 20))); key = (kind, q)
    if key not in _tabs:
        K = min(int(19000 / (20 * 2 ** (q / 6))), TS // 2 - 8); K = max(K, 1)
        s = _spec(kind); k = np.arange(len(s)); t0 = .8 * K
        s *= np.where(k <= t0, 1, np.where(k <= K, np.cos(np.pi / 2 * (k - t0) / max(K - t0, 1)) ** 2 + .02, 0)); s[K + 1:] = 0
        w = np.fft.irfft(s, TS) * TS / 2; w /= np.sqrt(np.mean(w ** 2)) * 1.6
        _tabs[key] = _a(np.concatenate([w[-1:], w, w[:3]]))
    return _tabs[key]
def osc(kind, f, phase=0.0):
    f = _a(f); o = np.empty(len(f)); L.wt_osc(_p(f), len(f), phase % 1.0, _p(table(kind, f.max())), TS, _p(o)); return o
def op(f, mod=None, fb=0.0, phase=0.0):
    f = _a(f); o = np.empty(len(f)); m = None if mod is None else _a(mod)
    L.pm_op(_p(f), None if m is None else _p(m), fb, phase, len(f), _p(o)); return o
def _arr(c, n): return _a(np.broadcast_to(np.asarray(c, float), (n,)))
def svf(x, cut, q=.707, mode='lp'):
    x = _a(x); c = _arr(cut, len(x)); o = np.empty(len(x))
    L.svf(_p(x), _p(c), q, dict(lp=0, bp=1, hp=2, notch=3)[mode], len(x), _p(o)); return o
def ladder(x, cut, res=.2, drive=1.0):
    x = _a(x); c = _arr(cut, len(x)); r = _arr(res, len(x)); o = np.empty(len(x)); L.ladder(_p(x), _p(c), _p(r), drive, len(x), _p(o)); return o
def pluck(f, exc, damp=.3, t60=2.0, stiff=.0, pick=.2):
    f = _a(f); exc = _a(exc); o = np.empty(len(f)); L.pluck(_p(f), _p(exc), len(exc), damp, t60, stiff, pick, len(f), _p(o)); return o
def modes(fr, t60, amp, n, ph=None):
    fr = _a(fr); t60 = _a(np.broadcast_to(t60, fr.shape)); amp = _a(np.broadcast_to(amp, fr.shape)); ph = _a(np.zeros(len(fr)) if ph is None else ph)
    o = np.empty(n); L.modes(_p(fr), _p(t60), _p(amp), _p(ph), len(fr), n, _p(o)); return o
def smooth(x, ms): x = _a(x).copy(); L.smooth(_p(x), len(x), ms); return x
def sat(x, drive=1.0, bias=0.0):
    """4x oversampled tanh; bias adds even harmonics (tube-like), DC removed later by the track high-pass"""
    y = signal.resample_poly(x, 4, 1, axis=-1); y = (np.tanh(drive * y + bias) - np.tanh(bias)) / np.tanh(drive) * 1.0
    return signal.resample_poly(y, 1, 4, axis=-1)
# ---- static EQ (RBJ biquads)
def bq(kind, f, q=.707, g=0.0):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; a = np.sin(w) / 2 / q; c = np.cos(w); s = 2 * np.sqrt(A) * a
    if kind == 'lp': b0, b1, b2, a0, a1, a2 = (1 - c) / 2, 1 - c, (1 - c) / 2, 1 + a, -2 * c, 1 - a
    elif kind == 'hp': b0, b1, b2, a0, a1, a2 = (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + a, -2 * c, 1 - a
    elif kind == 'pk': b0, b1, b2, a0, a1, a2 = 1 + a * A, -2 * c, 1 - a * A, 1 + a / A, -2 * c, 1 - a / A
    elif kind == 'ls': b0, b1, b2, a0, a1, a2 = A * (A + 1 - (A - 1) * c + s), 2 * A * (A - 1 - (A + 1) * c), A * (A + 1 - (A - 1) * c - s), A + 1 + (A - 1) * c + s, -2 * (A - 1 + (A + 1) * c), A + 1 + (A - 1) * c - s
    elif kind == 'hs': b0, b1, b2, a0, a1, a2 = A * (A + 1 + (A - 1) * c + s), -2 * A * (A - 1 + (A + 1) * c), A * (A + 1 + (A - 1) * c - s), A + 1 - (A - 1) * c + s, 2 * (A - 1 - (A + 1) * c), A + 1 - (A - 1) * c - s
    elif kind == 'bp': b0, b1, b2, a0, a1, a2 = a, 0, -a, 1 + a, -2 * c, 1 - a
    return [b0 / a0, b1 / a0, b2 / a0, 1, a1 / a0, a2 / a0]
def eq(x, *bands): return signal.sosfilt(np.array([bq(*b) for b in bands]), x, axis=-1)

# ---------------------------------------------------------------- envelopes and pitch
def T(n): return np.arange(n) / SR
def ns(sec): return max(int(sec * SR), 8)
def adsr(n, gate, a=.005, d_=.1, s=.6, r=.08):
    t = T(n); x = np.minimum(1, (1 - np.exp(-3 * t / a)) / (1 - np.exp(-3)))
    e = np.where(t < a, x, s + (1 - s) * np.exp(-np.maximum(t - a, 0) / (d_ / 3)))
    g = min(int(gate * SR), n - 1); e = e.copy(); e[g:] = e[g] * np.exp(-(t[g:] - t[g]) / (r / 4.5))
    k = min(64, n); e[-k:] *= np.linspace(1, 0, k); return e
def dec(n, t60, a=.0005):
    t = T(n); e = np.exp(-6.9 * t / t60) * np.minimum(1, t / a); k = min(64, n); e[-k:] *= np.linspace(1, 0, k); return e
def sweep(f0, f1, tau, n): return f1 + (f0 - f1) * np.exp(-T(n) / tau)

class Note:
    __slots__ = 't step dur pts vel syl extra'.split()
    def __init__(s, t, step, dur, pts, vel, syl=''): s.t, s.step, s.dur, s.pts, s.vel, s.syl = t, step, dur, pts, vel, syl
    @property
    def m(s): return s.pts[0][1]
def curve(nt, n, glide=.045, vib=0.0, vr=5.4, vdelay=.18, scoop=0.0, key=0, drift=.04, fall=0.0):
    """Pitch curve in Hz: legato glides, scoop into the note, delayed vibrato, slow random drift, fall-off at the end"""
    t = T(n); m = np.full(n, float(nt.pts[0][1]))
    for (ta, ma) in nt.pts[1:]:
        k = 1 / (1 + np.exp(-(t - ta) / (glide / 6))); m += (ma - m) * k
    if scoop: m += -scoop * np.exp(-t / .035)
    if vib: m += vib * np.sin(2 * np.pi * vr * t + .4) * np.clip((t - vdelay) / .25, 0, 1)
    if drift: r = rng('drift', key, nt.step, nt.m); m += drift * np.sin(2 * np.pi * (.7 + r.random()) * t + 6 * r.random())
    if fall: m -= fall * np.clip((t - nt.dur * .75) / (nt.dur * .4), 0, 2) ** 2
    return mtof(m)

# ---------------------------------------------------------------- garden and score notation
class Garden:
    def __init__(s, id, name, bpm, swing, key, chords, rev, **k):
        s.id, s.name, s.bpm, s.swing, s.key, s.chords, s.rev = id, name, bpm, swing, key, chords, rev
        s.N = 16 * 60 * SR // bpm; assert 16 * 60 * SR % bpm == 0
        s.beat = s.N // 16; s.st = s.N / 64 / SR; s.sec = s.N / SR; s.__dict__.update(k)
    def time(s, step):
        i = int(np.floor(step)); f = step - i
        off = lambda k: (2 * s.swing - 1) if k % 2 else 0.0       # odd 16ths come late
        return (i + f + off(i) * (1 - f) + off(i + 1) * f) * s.st
    def notes(s, text, lay=0.0, hum=2.0, key=0, gate=.92):
        """'F4@0*2!8=dah F4>G4@... | ...'  note@step(in bar)*length!velocity(1-9)=syllable; F4>A4:1 glides to A4 after 1 step"""
        out = []; bars = text.split('|'); assert len(bars) == 4, len(bars)
        for b, bar in enumerate(bars):
            for tok in bar.split():
                m = re.fullmatch(r'([^@]+)@([\d.]+)(?:\*([\d.]+))?(?:!(\d(?:\.\d)?))?(?:=(\w+))?', tok); assert m, tok
                st = b * 16 + float(m[2]); ln = float(m[3] or 1); v = float(m[4] or 7) / 9
                t0 = s.time(st); dur = (s.time(st + ln) - t0) * gate
                r = rng('hum', s.id, key, tok, b); jit = r.normal() * hum / 1000
                for part in m[1].split('+'):
                    pts = []
                    for i, g in enumerate(part.split('>')):
                        nm, _, at = g.partition(':'); pts.append(((s.time(st + float(at)) - t0) if at else (0.0 if i == 0 else dur * .35), midi(nm)))
                    out.append(Note(t0 + lay / 1000 + jit if st else max(lay / 1000 + jit, .0006), st, dur, pts, v * (1 + .05 * r.normal()), m[5] or ''))
        return out
    def pat(s, text, lay=0.0, hum=2.0, key=0):
        """Drum lane: 4 bars of 16 characters, '.' rest, 1-9 velocity"""
        g = text.replace('|', ' ').split(); g = ''.join(g); assert len(g) in (16, 64), len(g); g = g * (64 // len(g))
        off = lambda i: s.time(i) + lay / 1000 + rng('p', s.id, key, i).normal() * hum / 1000
        return [(off(i) if i else max(off(i), .0006), i, int(c) / 9 * (1 + .06 * rng('v', s.id, key, i).normal())) for i, c in enumerate(g) if c != '.']

# ---------------------------------------------------------------- circular track
class Track:
    def __init__(s, g, title=''):
        s.g, s.title = g, title; s.dry = np.zeros((2, g.N)); s.rv = np.zeros((2, g.N)); s.dl = np.zeros((2, g.N)); s.hits = []; s.mouth = []
    def add(s, x, t, gain=1.0, pan=0.0, rv=0.0, dl=0.0, bus=None):
        x = np.asarray(x); i = int(round(t * SR)) % s.g.N
        if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)]) * np.sqrt(2) * .7071
        n = x.shape[1]; x = x * gain
        if i + n <= s.g.N: idx = slice(i, i + n); put = lambda b, y: b.__setitem__((slice(None), idx), b[:, idx] + y)
        else:
            pad = np.zeros((2, -(-(i + n) // s.g.N) * s.g.N)); pad[:, i:i + n] = x; x = pad.reshape(2, -1, s.g.N).sum(1); put = lambda b, y: b.__iadd__(y)
        put(s.dry if bus is None else bus, x)
        if rv: put(s.rv, x * rv)
        if dl: put(s.dl, x * dl)
    def hit(s, t, v, kind, **k): s.hits.append(dict(t=round(t % s.g.sec, 4), v=round(float(min(1, v)), 3), kind=kind, **k))
    def say(s, t, dur, shape, op_, note=None): s.mouth.append([t, dur, shape, op_, note])
    # effects see two passes of the loop, the second pass is kept: all tails wrap exactly
    def _run(s, x, fn, post=4096):
        N = s.g.N; y = np.concatenate([x, x, x[..., :post]], -1); return fn(_a(y))[..., N:2 * N]
    def fx(s, fn): s.dry = s._run(s.dry, lambda y: np.stack([fn(_a(y[0])), fn(_a(y[1]))])); return s
    def fx2(s, fn): s.dry = s._run(s.dry, fn); return s
    def eq(s, *b): s.dry = s._run(s.dry, lambda y: eq(y, *b)); return s
    def sat(s, drive, bias=0.0, level=1.0): k = level / (np.abs(s.dry).max() + 1e-9); s.dry = s._run(s.dry * k, lambda y: sat(y, drive, bias)) / k; return s
    def chorus(s, cyc=4, base=9, depth=4, voices=2, mix=.6):
        def f(y): o = np.empty_like(y); L.chorus(_p(y[0].copy()), _p(y[1].copy()), _p(o[0]), _p(o[1]), y.shape[1], s.g.N, cyc, base, depth, voices, mix); return o
        def g(y):
            a, b, o1, o2 = _a(y[0]).copy(), _a(y[1]).copy(), np.empty(y.shape[1]), np.empty(y.shape[1]); L.chorus(_p(a), _p(b), _p(o1), _p(o2), y.shape[1], s.g.N, cyc, base, depth, voices, mix); return np.stack([o1, o2])
        s.dry = s._run(s.dry, g); return s
    def wow(s, c1=5, ms1=.8, c2=61, ms2=.05):
        def f(y): o = np.empty(len(y)); L.wow(_p(y), _p(o), len(y), s.g.N, c1, ms1, c2, ms2); return o
        return s.fx(f)
    def comp(s, thr=-18, ratio=3, att=8, rel=90, makeup=0, knee=6):
        k = 1 / (np.abs(s.dry).max() + 1e-9)
        def f(y): a, b = _a(y[0]).copy(), _a(y[1]).copy(); L.comp(_p(a), _p(b), len(a), thr, ratio, knee, att, rel, makeup); return np.stack([a, b])
        s.dry = s._run(s.dry * k, f) / k; return s
    def reverb(s, wet=1.0, size=None, t60=None, damp=None, low=None, pre=None, src=None, post=()):
        p = dict(s.g.rev); 
        for k, v in dict(size=size, t60=t60, damp=damp, low=low, pre=pre).items():
            if v is not None: p[k] = v
        def f(y):
            a, b = _a(y[0]).copy(), _a(y[1]).copy(); o = np.empty(len(a)), np.empty(len(a))
            L.fdn(_p(a), _p(b), _p(o[0]), _p(o[1]), len(a), s.g.N, p['size'], p['t60'], p['damp'], p['low'], p['pre'], 6.0); y = np.stack(o); return eq(y, *post) if post else y
        s.dry = s.dry + wet * s._run(s.rv if src is None else src, f); return s
    def delay(s, wet=.5, l=3, r=3, fb=.35, lp=4200, hp=350, ping=True, rv=0.0):
        tl, tr = int(round(l * s.g.N / 64)), int(round(r * s.g.N / 64))
        def f(y):
            a, b = _a(y[0]).copy(), _a(y[1]).copy(); o = np.empty(len(a)), np.empty(len(a))
            L.delay_fx(_p(a), _p(b), _p(o[0]), _p(o[1]), len(a), tl, tr, fb, lp, hp, int(ping)); return np.stack(o)
        w = s._run(s.dl, f) * wet; s.dry = s.dry + w
        if rv: s.rv = s.rv + w * rv
        return s
    def duck(s, depth=.6, every=4, rel=.22, shape=2.0, offset=0):
        """The pump of a side-chain compressor, drawn as a curve so it is there even without the kick"""
        t = ((np.arange(s.g.N) / SR - offset * s.g.st) % (every * s.g.st)); e = np.clip(t / rel, 0, 1); e = e ** shape * (3 - 2 * e ** 1)
        e = np.clip(e, 0, 1); k = 1 - depth * (1 - e); a = np.minimum(1, t / .004); prev = 1.0; k = prev * (1 - a) + k * a
        s.dry = s.dry * k; return s
    def lfo(s, cycles, lo, hi, phase=0.0): return lo + (hi - lo) * (.5 - .5 * np.cos(2 * np.pi * (cycles * np.arange(s.g.N) / s.g.N + phase)))
    def tile(s, c): return np.concatenate([c, c, c[:4096]])

# ---------------------------------------------------------------- voices (one note in, samples out)
def body(x, peaks): return x + sum(g * svf(x, f, q, 'bp') for f, q, g in peaks)
def rubber_bass(nt, key=0, cut=900, env=2200, res=.35, drive=2.2, wave='saw', sub=.6, rel=.05, dtime=.16, glide=.05, sus=.55, a=.003):
    n = ns(nt.dur + rel * 2.2); f = curve(nt, n, glide=glide, key=key, drift=.03)
    x = .62 * osc(wave, f) + .3 * osc('square', f * 1.003, .3) + sub * osc('tri', f, .0)
    kt = f / 110.0; c = cut * kt ** .35 * (.55 + .5 * nt.vel) + env * nt.vel ** 1.5 * np.exp(-T(n) / dtime)
    y = ladder(x * .55, c, res, drive); e = adsr(n, nt.dur, a, .35, sus, rel)
    return y * e * nt.vel ** .8
def slap(nt, key=0):
    r = rng('slap', key, nt.step); y = rubber_bass(nt, key, cut=600, env=3400, res=.25, dtime=.05, drive=2.6, sus=.45)
    k = ns(.03); c = eq(r.normal(size=k), ('bp', 2600, 1.2)) * dec(k, .02); y[:k] += c * .35 * nt.vel ** 2; return y
def upright(nt, key=0, t60=2.6, bright=.45, glide=.06):
    n = ns(min(nt.dur + .12, 3)); f = curve(nt, n, glide=glide, scoop=.35, key=key, drift=.02, vib=.10, vr=4.7, vdelay=.25); r = rng('up', key, nt.step, nt.m)
    k = int(SR / f[0]); ex = signal.lfilter([1 - .55], [1, -.55], r.normal(size=k)) * np.hanning(k) ** .4; ex = eq(ex, ('lp', 900 + 2600 * nt.vel * bright, .7))
    y = pluck(f, ex, damp=.52 - .2 * bright, t60=t60, stiff=.18, pick=.13)
    y = y / (np.abs(y).max() + 1e-9); y += .55 * osc('tri', f) * dec(n, 1.4, .012)
    y = body(y, [(98, 3, .35), (205, 4, .3), (420, 3, .35), (780, 3, .3), (1500, 2, .25)])
    kn = ns(.05); y[:kn] += eq(r.normal(size=kn), ('bp', 320, 1.5)) * dec(kn, .04) * .25 * nt.vel
    e = adsr(n, nt.dur, .004, 1.6, .5, .07); return y * e * nt.vel * .6
def nylon(nt, key=0, t60=1.8, bright=.5, glide=.04, scoop=0.0, n_extra=.25, vib=.12):
    n = ns(nt.dur + n_extra); f = curve(nt, n, glide=glide, scoop=scoop, key=key, vib=vib, vr=5.2, vdelay=.16, drift=.015); r = rng('ny', key, nt.step, nt.m)
    k = int(SR / f[0]); ex = r.normal(size=k) * np.hanning(k) ** .3; ex = eq(ex, ('lp', 1500 + 5500 * bright * nt.vel, .7))
    y = pluck(f, ex, damp=.42 - .25 * bright, t60=t60, stiff=.05, pick=.21); y /= np.abs(y).max() + 1e-9
    y = body(y, [(110, 4, .3), (215, 5, .4), (420, 4, .25), (1900, 1.5, .25)]); return y * adsr(n, nt.dur, .001, 2.0, .7, .12) * nt.vel * .7
def mallet(f, vel, n, ratio=3.93, idx=2.4, bright=.05, t60=.7, tone=1.0):
    """FM marimba / kalimba / vibraphone family"""
    f = np.broadcast_to(np.asarray(f, float), (n,)); m = op(f * ratio) * idx * vel * dec(n, bright * 6, .0002); c = op(f, m) * dec(n, t60, .001)
    h = op(f * 1.0 * tone * 2.0) * .12 * dec(n, t60 * .5, .001); return (c + h) * vel
def bell(f, vel, n, t60=1.6, idx=1.6, ratio=3.5, det=1.003):
    f = np.broadcast_to(np.asarray(f, float), (n,)); e = dec(n, t60, .001)
    a = op(f, op(f * ratio) * idx * vel * dec(n, t60 * .35)) + .6 * op(f * det, op(f * ratio * 1.41) * idx * .5 * vel * dec(n, t60 * .2)); return a * e * vel * .6
def epiano(f, vel, n, gate, key=0):
    """Tine piano: sine carrier with 1:1 bark, 14:1 tine transient, slight asymmetry like a pickup"""
    f = np.full(n, f); e = adsr(n, gate, .002, 1.9, .35, .16); bark = op(f, None, .0) * (.35 + 1.25 * vel ** 1.6) * dec(n, 1.5)
    x = op(f * 1.0007, bark) * e + .10 * op(f * 14.02) * dec(n, .22) * vel ** 2 + .22 * op(f * 2.001) * dec(n, .9) * vel
    y = x + .22 * x * x; y -= np.mean(y); return y * vel * .6
def superpad(f, n, gate, cut, a=.5, r=.7, det=.09, voices=5, wave='saw', key=0, res=.1):
    """Detuned stack, stereo"""
    out = np.zeros((2, n)); g = rng('pad', key, round(float(np.max(f)), 1)); fa = np.broadcast_to(np.asarray(f, float), (n,))
    for v in range(voices):
        c = (v / (voices - 1) * 2 - 1) if voices > 1 else 0; x = osc(wave, fa * 2 ** (det * c / 12 * (1 + .1 * g.random())) * (1 + .0008 * np.sin(2 * np.pi * (.3 + .2 * g.random()) * T(n) + 6 * g.random())), g.random())
        p = (c * .8 + 1) * np.pi / 4; out[0] += x * np.cos(p); out[1] += x * np.sin(p)
    e = adsr(n, gate, a, 1.5, .85, r) / np.sqrt(voices); return np.stack([ladder(out[0] * .5, cut, res), ladder(out[1] * .5, cut, res)]) * e * 1.6
def lead(nt, key=0, wave='saw', cut=2200, env=2500, dtime=.18, res=.3, a=.004, sus=.7, rel=.1, vib=.18, vr=5.6, vdelay=.16, glide=.05, scoop=.0, det=.06, drive=1.4, noise=.0, fall=0.0, second=None, d_=.25):
    n = ns(nt.dur + rel * 2); f = curve(nt, n, glide=glide, vib=vib, vr=vr, vdelay=vdelay, scoop=scoop, key=key, fall=fall)
    x = .6 * osc(wave, f * 2 ** (det / 24)) + .5 * osc(second or wave, f * 2 ** (-det / 24), .37)
    if noise: x = x + noise * rng('ln', key, nt.step).normal(size=n) * dec(n, .12)
    c = cut * (f / 700) ** .4 * (.6 + .5 * nt.vel) + env * nt.vel ** 1.4 * np.exp(-T(n) / dtime)
    return ladder(x * .5, c, res, drive) * adsr(n, nt.dur, a, d_, sus, rel) * nt.vel ** .9
def wahlead(nt, key=0, lo=500, hi=1900, q=2.2, wave='pulse30', rate=None, **k):
    """Muted-horn talk: narrow band-pass opening and closing with each note"""
    n = ns(nt.dur + .16); f = curve(nt, n, glide=k.get('glide', .06), vib=k.get('vib', .22), vr=5.0, vdelay=.2, scoop=k.get('scoop', .5), key=key, fall=k.get('fall', 0))
    x = osc(wave, f) * .6 + .4 * osc('saw', f, .2); t = T(n) / max(nt.dur, .05); w = np.sin(np.pi * np.clip(t, 0, 1) ** .6) ** .8
    if rate: w = w * (.6 + .4 * np.sin(2 * np.pi * rate * T(n)))
    c = lo + (hi - lo) * w * (.5 + .5 * nt.vel); y = svf(x, c, q, 'bp') + .25 * svf(x, c * 2.6, 3, 'bp') + .18 * svf(x, 700, .7, 'lp')
    return y * adsr(n, nt.dur, .018, .3, .8, .09) * nt.vel ** .9

# ---------------------------------------------------------------- singing
#         F1   F2    F3    F4    F5      gains dB                 bandwidths
VOW = {'a': ((800, 1220, 2800, 3650, 4900), (0, -3, -10, -14, -24), (85, 95, 130, 160, 220)),
       'e': ((520, 1850, 2650, 3600, 4900), (0, -7, -9, -13, -23), (70, 100, 130, 160, 220)),
       'i': ((330, 2250, 3050, 3750, 4900), (0, -10, -10, -13, -23), (60, 100, 140, 170, 220)),
       'o': ((480, 840, 2750, 3500, 4900), (0, -5, -16, -19, -30), (70, 85, 130, 160, 220)),
       'u': ((350, 700, 2550, 3400, 4900), (0, -9, -21, -24, -34), (60, 80, 130, 160, 220)),
       'm': ((270, 1050, 2150, 3200, 4700), (-7, -28, -34, -40, -50), (75, 180, 200, 250, 300)),
       'n': ((290, 1500, 2500, 3300, 4700), (-7, -28, -32, -38, -50), (75, 180, 200, 250, 300)),
       'l': ((380, 1150, 2850, 3500, 4900), (-5, -14, -24, -28, -40), (80, 120, 160, 200, 250)),
       'd': ((280, 1850, 2850, 3600, 4900), (-14, -18, -24, -28, -38), (90, 140, 180, 200, 250)),
       'b': ((250, 800, 2300, 3400, 4900), (-14, -22, -32, -36, -46), (90, 140, 180, 200, 250)),
       'g': ((270, 2000, 2400, 3500, 4900), (-14, -16, -22, -28, -38), (90, 140, 180, 200, 250))}
#  syllable: list of (phoneme, share: seconds if >0, or 'v' for the held part), onset noise (freq, q, dur, level)
SYL = {'ah': ([('a', 'v')], ('h', .045, .075)), 'oh': ([('o', 'v')], ('h', .03, .055)), 'oo': ([('u', 'v')], ('h', .04, .055)),
       'dah': ([('d', .02), ('a', 'v')], (3600, .012, .5)), 'doo': ([('d', .02), ('u', 'v')], (3200, .012, .45)), 'dee': ([('d', .02), ('i', 'v')], (3800, .012, .4)),
       'ba': ([('b', .022), ('a', 'v')], (700, .010, .5)), 'bom': ([('b', .022), ('o', 'v'), ('m', .10)], (600, .010, .5)), 'bah': ([('b', .022), ('a', 'v')], (700, .010, .5)),
       'la': ([('l', .06), ('a', 'v')], None), 'wah': ([('u', .05), ('a', 'v')], None), 'waow': ([('u', .05), ('a', 'v'), ('u', .16)], None), 'yeah': ([('i', .04), ('e', .08), ('a', 'v')], None),
       'mm': ([('m', 'v')], None), 'moo': ([('m', .14), ('u', 'v')], None), 'moh': ([('m', .12), ('o', 'v')], None), 'mah': ([('m', .10), ('a', 'v')], None), 'nah': ([('n', .07), ('a', 'v')], None),
       'hey': ([('e', 'v'), ('i', .12)], ('h', .05, .15)), 'dow': ([('d', .02), ('a', 'v'), ('u', .14)], (3400, .012, .5)), 'dwee': ([('d', .02), ('u', .05), ('i', 'v')], (3400, .012, .4)), 'ga': ([('g', .025), ('a', 'v')], (2000, .016, .5)),
       'oom': ([('u', 'v'), ('m', .12)], None), 'ooh': ([('u', .07), ('o', 'v'), ('u', .12)], ('h', .04, .055))}
MOUTH = {'a': 'a', 'e': 'smile', 'i': 'smile', 'o': 'o', 'u': 'o', 'm': 'm', 'n': 'm', 'l': 'a', 'd': 'a', 'b': 'm', 'g': 'a'}
def sing(nt, key=0, size=1.14, vib=.32, vr=5.7, vdelay=.22, scoop=.6, breath=.05, a=.03, rel=.12, bright=.5, glide=.07, sob=0.0, fall=0.0, jit=.05, syl=None, detune=0.0, vibn=1.0):
    n = ns(nt.dur + rel * 1.8); t = T(n); r = rng('sing', key, nt.step, nt.m); seq, on = SYL[syl or nt.syl or 'ah']
    f = curve(nt, n, glide=glide, vib=vib * vibn, vr=vr * (1 + .04 * r.normal()), vdelay=vdelay, scoop=scoop, key=key, drift=.05, fall=fall)
    j = smooth(r.normal(size=n), 6) * 12; f = f * 2 ** ((jit * j / 3 + detune) / 12)
    if sob: f = f * 2 ** (sob * np.sin(2 * np.pi * 7.2 * t) * np.clip(t / .2, 0, 1) / 12)
    # source: relaxed + pressed glottal shapes, breath noise modulated by the glottal cycle
    ph = r.random(); s1, s2 = osc('glot72', f, ph), osc('glot48', f, ph); b = np.clip(bright * (.5 + .7 * nt.vel), 0, 1)
    src = (1 - b) * s1 + b * s2; nz = r.normal(size=n); src = src + breath * nz * (.6 + .5 * s1)
    # formant path
    fixed = sum(d for _, d in seq if d != 'v'); hold = max(nt.dur - fixed, .03); scale = min(1, nt.dur * .8 / fixed) if fixed > nt.dur * .8 else 1
    times, ps = [], []; c = 0
    for p, d in seq: d = hold if d == 'v' else d * scale; times.append((c, c + d)); ps.append(p); c += d
    F, B, A = np.empty((5, n)), np.empty((5, n)), np.empty((5, n))
    tr = .022
    for k in range(5):
        kf, kb, ka, kt = [], [], [], []
        for (t0, t1), p in zip(times, ps):
            v = VOW[p]; w = min(tr, (t1 - t0) * .35)
            for tt in (t0 + w, t1 - w): kt.append(tt); kf.append(v[0][k] * size * (1 + .02 * r.normal() * 0)); kb.append(v[2][k]); ka.append(v[1][k])
        F[k], B[k], A[k] = np.interp(t, kt, kf), np.interp(t, kt, kb), 10 ** (np.interp(t, kt, ka) / 20)
    F[0] = np.maximum(F[0], f * 1.04); F[1] = np.maximum(F[1], F[0] * 1.25)          # sopranos tune the jaw to the note
    o = np.empty(n); src = _a(src); L.formants(_p(src), _p(_a(F)), _p(_a(B)), _p(_a(A)), 5, n, _p(o))
    e = adsr(n, nt.dur, a if not on or on[0] == 'h' else .006, .5, .82, rel); o *= e
    if on:
        if on[0] == 'h':
            k = ns(on[1] * 2.2); h = r.normal(size=k) * np.hanning(k) ** .7; h = eq(h, ('bp', 1500 * size, .8)) * on[2] * 1.4; m = min(k, n); o[:m] += h[:m] * nt.vel
        else:
            k = ns(on[1] * 2.5); h = eq(r.normal(size=k), ('bp', on[0], 1.3)) * dec(k, on[1] * 2) * on[2]; m = min(k, n); o[:m] += h[:m] * nt.vel
    return o * nt.vel ** .85 * .6
def mouth_of(tr, nt, syl=None):
    seq, _ = SYL[syl or nt.syl or 'ah']; fixed = sum(d for _, d in seq if d != 'v'); c = nt.t; hold = max(nt.dur - fixed, .03)
    for p, d in seq:
        d = hold if d == 'v' else d
        if d >= .03: tr.say(c, d, MOUTH[p], (.15 if MOUTH[p] == 'm' else .55 + .45 * min(1, nt.vel)), nt.m)
        c += d
def choir(tr, notes, key=0, layers=((0, 0), (-.06, -.55), (.07, .55)), rv=.25, dl=0.0, gain=1.0, mouth=True, low=.95, solo=False, **k):
    """low: the top line doubled an octave down. Below 400 Hz the harmonics are dense enough to draw the formants, so the vowel becomes readable.
    solo: the lower octave carries the tune, the written octave is only a halo"""
    top = {}
    for nt in notes: top[nt.step] = max(top.get(nt.step, 0), nt.m)
    for nt in notes:
        for i, (det, pan) in enumerate(layers):
            r = rng('ch', key, i, nt.step, nt.m); x = sing(nt, key=(key, i), detune=det, size=k.get('size', 1.14) * (1 + .035 * (i - 1) * (len(layers) > 1)), **{a: b for a, b in k.items() if a != 'size'})
            tr.add(x, nt.t + (0 if i == 0 else r.uniform(.002, .018)), gain=gain * (1 if i == 0 else .62) / np.sqrt(len(layers)) * (.26 if solo else 1.0 if low else 1.3), pan=pan, rv=rv, dl=dl)
        if low and top[nt.step] == nt.m:
            lo = Note(nt.t, nt.step, nt.dur, [(a, b - 12) for a, b in nt.pts], nt.vel, nt.syl); kk = {a: b for a, b in k.items() if a != 'size'}
            for j, (det, pan) in enumerate(((0, 0),) if not solo else ((0, 0), (.05, .3))): tr.add(sing(lo, key=(key, 'lo', j), detune=det, size=k.get('size', 1.14) * (.99 - .04 * j), **kk), nt.t + .006 * j, gain * low * (1.25 if j == 0 else .45), pan, rv, dl)
        if top[nt.step] == nt.m:
            tr.hit(nt.t, nt.vel, 'voice', note=nt.m)
            if mouth: mouth_of(tr, nt)

# ---------------------------------------------------------------- drums
def kick(vel=1, f0=170, f1=48, tau=.028, t60=.42, click=.5, drive=2.2, bend2=.012, key=0, knock=.35):
    n = ns(t60 * 1.15); f = f1 + (f0 - f1) * np.exp(-T(n) / tau) + 260 * np.exp(-T(n) / .0035) * click; x = op(f, phase=.0) * dec(n, t60, .0012)
    x += knock * op(sweep(f1 * 4.6, f1 * 3.3, .01, n)) * dec(n, .07); r = rng('kick', key); k = ns(.012); x[:k] += click * .5 * eq(r.normal(size=k), ('bp', 3400, .8)) * dec(k, .008)
    return sat(x * .8, drive * (.6 + .4 * vel)) * vel
def snare(vel=1, f=188, t60=.16, nt60=.2, tone=.6, bright=5200, snap=.5, key=0, low=420):
    n = ns(max(t60, nt60) * 1.2); r = rng('sn', key); ft = sweep(f * 1.6, f, .012, n); b = (op(ft) + .55 * op(ft * 1.72, phase=.2) + .2 * op(ft * 2.6)) * dec(n, t60)
    z = r.normal(size=n); w = eq(z, ('hp', low * 3), ('lp', bright * 1.7), ('pk', bright * .55, .8, 4)) * (dec(n, nt60) + .5 * dec(n, nt60 * .25))
    k = ns(.006); y = tone * b + (1 - tone) * .8 * w; y[:k] += snap * eq(r.normal(size=k), ('hp', 2500)) * dec(k, .005); return sat(y * .9, 1.6) * vel
def clap(vel=1, key=0, f=1300, t60=.18, spread=.010, q=1.1):
    n = ns(t60 * 1.6); r = rng('clap', key); e = np.zeros(n); t = T(n)
    for i, g in enumerate([.7, .85, .6, 1.0]): s = i * spread * (1 + .15 * r.normal()); e += g * np.where(t >= s, np.exp(-(t - s) / (.0035 if i < 3 else t60 / 6.9)), 0)
    x = np.stack([eq(r.normal(size=n), ('bp', f * (1 + .06 * c), q), ('hp', 600), ('pk', f * 2.1, 1.5, 5)) for c in (-1, 1)]) * e; return x * vel * .8
_HM = np.array([2.0, 3.0, 4.16, 5.43, 6.79, 8.21]) * 205.3 / 1.0
def hat(vel=1, t60=.05, hp=7600, metal=.5, key=0, tone=1.0, att=.0004):
    n = ns(t60 * 1.3 + .01); r = rng('hat', key); m = sum(osc('square', np.full(n, f * tone * 1.0), r.random()) for f in _HM); m = eq(m, ('bp', 9200 * tone ** .3, .8)) * .5
    x = metal * m + (1 - metal) * r.normal(size=n) * .8; return eq(x, ('hp', hp, .8), ('hp', hp * .6)) * dec(n, t60, att) * vel
def shaker(vel=1, dur=.07, f=6800, key=0, back=False):
    n = ns(dur * 1.5); t = T(n) / dur; e = np.where(t < .35, (np.clip(t / .35, 0, 1)) ** 2.2, np.exp(-(t - .35) * 5.5)) if not back else np.exp(-t * 4) * np.minimum(1, t / .12); e = e.copy(); e[-32:] *= np.linspace(1, 0, 32)
    r = rng('shk', key); x = r.normal(size=n) * (1 + .8 * (r.random(n) > .93)); return eq(x, ('bp', f, 1.1), ('hp', 3500)) * e * vel * 1.4
def tom(vel=1, f=110, t60=.4, bend=.5, key=0, noise=.12, att=.001):
    n = ns(t60 * 1.2); ft = f * (1 + bend * np.exp(-T(n) / .04)); x = op(ft) * dec(n, t60, att) + .28 * op(ft * 1.51) * dec(n, t60 * .45) + .12 * op(ft * 2.3) * dec(n, t60 * .2)
    k = ns(.05); x[:k] += noise * eq(rng('tom', key).normal(size=k), ('bp', f * 9, .8)) * dec(k, .03); return sat(x * .8, 1.4) * vel
def conga(vel=1, f=262, kind='open', key=0):
    r = rng('cga', key, kind); t60 = dict(open=.3, mute=.09, slap=.10, heel=.06)[kind]; n = ns(.36 if kind == 'open' else .16); ft = f * (1 + .10 * np.exp(-T(n) / .018))
    x = op(ft) * dec(n, t60, .001) + .3 * op(ft * 1.506) * dec(n, t60 * .5) + .16 * op(ft * 2.44) * dec(n, t60 * .3); k = ns(.03)
    x[:k] += dict(open=.18, mute=.25, slap=1.1, heel=.3)[kind] * eq(r.normal(size=k), ('bp', 2100 if kind == 'slap' else 900, .9)) * dec(k, .02)
    return x * vel * (1.0 if kind != 'heel' else .7)
def wood(vel=1, f=880, key=0, t60=.07): n = ns(.14); return modes([f, f * 2.42, f * 4.1, f * 1.5], [t60, t60 * .6, t60 * .35, t60 * .4], [1, .4, .2, .25], n) * np.minimum(1, T(n) / .0006) * vel
def rim(vel=1, key=0, f=1720): n = ns(.07); x = modes([f, f * .29, f * 1.63], [.03, .05, .018], [1, .7, .5], n); return sat(x, 1.5) * vel * np.minimum(1, T(n) / .0004)
def cowbell(vel=1, f=562, t60=.22): n = ns(t60 * 1.3); x = osc('square', np.full(n, f)) + osc('square', np.full(n, f * 1.504), .2); return eq(x, ('bp', f * 2.9, 1.2), ('hp', 500)) * (dec(n, t60) * .6 + dec(n, .03) * .6) * vel
def snap(vel=1, key=0): n = ns(.12); r = rng('snap', key); x = eq(r.normal(size=n), ('bp', 2300, 2.6)) * dec(n, .055) + .5 * eq(r.normal(size=n), ('bp', 1250, 5)) * dec(n, .04); return x * vel * 1.6
def crash(vel=1, t60=1.8, key=0):
    n = ns(t60); r = rng('crash', key); fr = np.sort(r.uniform(2200, 13000, 60)); L_ = modes(fr, r.uniform(.4, 1, 60) * t60, r.uniform(.2, 1, 60) * .08, n, r.random(60) * 6); R_ = modes(fr * 1.004, r.uniform(.4, 1, 60) * t60, r.uniform(.2, 1, 60) * .08, n, r.random(60) * 6)
    z = np.stack([eq(r.normal(size=n), ('hp', 4500)) for _ in (0, 1)]) * dec(n, t60 * .7, .002) * .35; e = np.ones(n); e[-400:] = np.linspace(1, 0, 400); return (np.stack([L_, R_]) + z) * vel * e
# ---------------------------------------------------------------- odd garden sounds
def boing(f, vel=1, n=None, up=False, key=0):
    n = n or ns(.55); t = T(n); m = 7 * np.exp(-t / .22) * np.sin(2 * np.pi * 13 * t * (1 + .6 * t)); f_ = mtof(69 + 12 * np.log2(f / 440) + m * (1 if up else -1) * .55); x = op(f_, 1.4 * op(f_ * 2.01) * dec(n, .4)); return x * dec(n, .55, .002) * vel * .8
def bubble(f, vel=1, dur=.07, rise=1.9): n = ns(dur); t = T(n) / dur; ft = f * (1 + (rise - 1) * t ** 1.6); return op(ft) * np.sin(np.pi * np.clip(t, 0, 1)) ** .6 * np.exp(-1.3 * t) * vel
def drop_(f, vel=1): n = ns(.22); t = T(n); ft = f * (1 + .9 * (1 - np.exp(-t / .035))); return (op(ft) * dec(n, .16, .003) + .25 * op(ft * 2.0) * dec(n, .05, .002)) * vel
def croak(vel=1, f=110, dur=.22, rate=34, key=0, bright=1.0):
    n = ns(dur + .05); t = T(n); ft = f * (1 + .25 * t / dur); x = osc('glot48', ft); a = (.5 + .5 * np.cos(2 * np.pi * rate * np.maximum(t - .008, 0))) ** 2; x = body(svf(x, 620 * bright, 4, 'bp'), [(1350 * bright, 6, .8), (2500 * bright, 5, .35)]) * a; return x * adsr(n, dur, .012, .4, .9, .03) * vel * 1.6
def owl(f, vel=1, dur=.3, key=0): n = ns(dur + .15); t = T(n); ft = f * (1 - .06 * np.exp(-t / .05)) * (1 + .004 * np.sin(2 * np.pi * 6 * t)); r = rng('owl', key, f); x = op(ft) + .13 * op(ft * 2) + .05 * op(ft * 3); x += .10 * svf(r.normal(size=n), ft * 1.02, 9, 'bp') * 2; return x * adsr(n, dur, .05, .4, .85, .13) * vel * .7
def cricket(vel=1, f=4300, pulses=3, gap=.022, key=0):
    n = ns(gap * pulses + .02); t = T(n); e = np.zeros(n)
    for i in range(pulses): s = i * gap; e += np.where((t >= s) & (t < s + gap * .72), np.sin(np.pi * np.clip((t - s) / (gap * .72), 0, 1)) ** 1.2, 0) * (.6 + .4 * i / pulses)
    return (op(np.full(n, f * 1.0) * (1 - .015 * t / t[-1])) + .12 * op(np.full(n, f * 2.01))) * e * vel
def popcorn(vel=1, f=900, key=0): n = ns(.09); r = rng('pop', key, round(f)); x = op(sweep(f * 2.4, f, .008, n)) * dec(n, .05, .0008); k = ns(.012); x[:k] += .5 * eq(r.normal(size=k), ('bp', 3200, .8)) * dec(k, .009); return x * vel
def steam(vel=1, dur=.6, f0=7000, f1=3000, key=0): n = ns(dur); t = T(n) / dur; r = rng('steam', key); x = np.stack([svf(r.normal(size=n), f0 + (f1 - f0) * t, 1.3, 'bp') for _ in (0, 1)]); e = np.minimum(1, t / .04) * (1 - t) ** 1.4; return x * e * vel
def gliss(f0, f1, dur, vel=1, wave=None, vib=0, a=.02): n = ns(dur + .05); t = np.clip(T(n) / dur, 0, 1); f = f0 * (f1 / f0) ** (t ** 1.1) * (1 + vib * np.sin(2 * np.pi * 6.5 * T(n))); x = op(f) + .15 * op(f * 2) if wave is None else osc(wave, f); return x * adsr(n, dur, a, .4, .85, .04) * vel

# ---------------------------------------------------------------- loudness (BS.1770-4) and true peak
_K = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]])
def _kw():   # coefficients re-derived for 44.1 kHz
    f0, G, Q = 1681.974450955533, 3.999843853973347, .7071752369554196; K = np.tan(np.pi * f0 / SR); Vh = 10 ** (G / 20); Vb = Vh ** .4996667741545416; a0 = 1 + K / Q + K * K
    s1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0, 1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, .5003270373238773; K = np.tan(np.pi * f0 / SR); a0 = 1 + K / Q + K * K; return np.array([s1, [1, -2, 1, 1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]])
_KW = _kw()
def lufs(x, loop=True):
    y = np.concatenate([x, x], 1) if loop else x; z = signal.sosfilt(_KW, y, axis=-1); z = z[:, x.shape[1]:] if loop else z
    z = np.concatenate([z, z[:, :17640]], 1) if loop else z
    c = np.concatenate([[0], np.cumsum((z ** 2).sum(0))]); w, h = 17640, 4410; i = np.arange(0, len(c) - 1 - w, h); p = (c[i + w] - c[i]) / w + 1e-15; l = -.691 + 10 * np.log10(p)
    g = p[l > -70]; 
    if not len(g): return -99.0
    th = -.691 + 10 * np.log10(g.mean()) - 10; g = p[(l > -70) & (l > th)]; return float(-.691 + 10 * np.log10(g.mean()))
def true_peak(x): return float(20 * np.log10(np.abs(signal.resample_poly(np.concatenate([x[:, -256:], x, x[:, :256]], 1), 4, 1, axis=-1)).max() + 1e-12))

def ring_limit(x, ceil_db, rel=45, clip=1.5):
    """Peak control for one loop: a soft clipper takes the first dBs of a transient (inaudible on drums), a look-ahead limiter the rest. Runs on a ring."""
    c = db(ceil_db); N = x.shape[1]; y = np.concatenate([x[:, -22050:], x, x[:, :4096]], 1); y = signal.resample_poly(y, 4, 1, axis=1); k = c * db(clip); a = np.abs(y); y = np.where(a > .6 * k, np.sign(y) * (.6 * k + .4 * k * np.tanh((a - .6 * k) / (.4 * k))), y); y = signal.resample_poly(y, 1, 4, axis=1)
    l, r = _a(y[0]).copy(), _a(y[1]).copy(); L.limiter(_p(l), _p(r), len(l), c, 66, rel); return np.stack([l, r])[:, 22050:22050 + N]
