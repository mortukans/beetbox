"""Checks of the synth core itself: tuning, aliasing, reverb decay, voice pitch, loudness meter."""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from dsp import *
from dsp import _p, _a
def pitch(x, f):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)), 2 ** 20)); fr = np.fft.rfftfreq(2 ** 20, 1 / SR); m = (fr > f * .94) & (fr < f * 1.06); return float(1200 * np.log2(fr[m][X[m].argmax()] / f))
n = 44100
for m in (36, 48, 60, 72, 84):
    f = float(mtof(m)); e = rng(1).normal(size=int(SR / f))
    print(m, 'cents pluck', [round(pitch(pluck(np.full(n, f), e, d, 2., s, .2), f), 1) for d, s in ((.2, 0), (.5, .18), (.3, .05))], 'osc', round(pitch(osc('saw', np.full(n, f)), f), 1))
f = np.full(n, 1864.66); X = np.abs(np.fft.rfft(osc('saw', f) * np.blackman(n))); h = np.zeros(len(X), bool)
for k in range(1, 12): h[int(1864.66 * k) - 6:int(1864.66 * k) + 8] = 1
print('alias floor dB', round(20 * np.log10(X[~h][:20000].max() / X.max()), 1))
x = np.zeros((2, 176400)); x[:, 0] = 1; o = np.empty(176400), np.empty(176400); a, b = _a(x[0]).copy(), _a(x[1]).copy(); t = time.time()
L.fdn(_p(a), _p(b), _p(o[0]), _p(o[1]), 176400, 378000, 1., 1.5, 6000., 150., 10., 6.); print('fdn s', round(time.time() - t, 3))
print('fdn decay', [(s, round(10 * np.log10((o[0][int(s * SR):int(s * SR) + 4000] ** 2).mean()), 1)) for s in (.1, .5, 1, 1.5, 2)])
for syl in ('ah', 'oh', 'mm', 'doo', 'waow'):
    t = time.time(); y = sing(Note(0, 0, .5, [(0, 72)], .8, syl)); print(syl, 'time', round(time.time() - t, 3), 'peak', round(np.abs(y).max(), 2), 'cents', round(pitch(y[8000:20000], float(mtof(72))), 1))
s = np.sin(2 * np.pi * 997 * np.arange(88200) / SR) * db(-20); print('LUFS of a -20 dBFS stereo sine (EBU: -20.0)', round(lufs(np.stack([s, s])), 2))
