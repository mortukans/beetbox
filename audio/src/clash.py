"""Composition check from the written score (not from audio): notes outside the scale, and semitone clashes between two characters that sound together
for longer than one 16th step on any of the 9 x 28 pairings of a garden. Notes are logged by monkeypatching the note sources."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsp, g_morning, g_night, g_greenhouse, collections
LOG = []
_n = dsp.Garden.notes
def notes(s, *a, **k): r = _n(s, *a, **k); LOG.extend(r); return r
dsp.Garden.notes = notes
def wrap(mod):
    f = g_morning.arp.__wrapped__ if hasattr(g_morning.arp, '__wrapped__') else g_morning.arp
    def arp(*a, **k): r = f(*a, **k); LOG.extend(r); return r
    arp.__wrapped__ = f; mod.arp = arp
class Dummy:      # skip all synthesis
    def __getattr__(s, k): return lambda *a, **q: s
S = dict(morning={5, 7, 9, 10, 0, 2, 4}, night={3, 5, 7, 8, 10, 0, 2}, greenhouse={9, 11, 1, 2, 4, 6, 8}); N = 'C C# D D# E F F# G G# A A# B'.split(); total = 0
for mod in (g_morning, g_night, g_greenhouse):
    wrap(mod); g = mod.G; sc = {}
    for c in ('carrot', 'onion', 'corn', 'chili'):
        for n in (1, 2, 3): LOG.clear(); mod.PARTS[c](n); sc[c, n] = [(q.t % g.sec, q.dur, q.pts[-1][1], q.step, q.vel) for q in LOG]
    for n in (1, 2, 3): sc['onion low', n] = [(t, d, m - 12, st, v) for t, d, m, st, v in sc['onion', n] if m == max(q[2] for q in sc['onion', n] if q[3] == st)]      # the octave the choir really sings
    sc['aubergine', 0] = []; ks = sorted(mod.VP); 
    for i, k in enumerate(ks): e = ks[i + 1] if i + 1 < len(ks) else 64; sc['aubergine', 0] += [(g.time(k), g.time(e) - g.time(k), dsp.midi(x), k, .8) for x in mod.VP[k].split()]
    for (c, n), l in sc.items():
        for t, d, m, st, v in l:
            ok = set(S[g.id]); 
            if g.id == 'night' and st >= 56: ok = {0, 1, 4, 5, 7, 8, 10}
            if m % 12 not in ok: print(g.id, c, n, 'out of scale', N[m % 12], 'bar', int(st // 16) + 1, 'step', st % 16)
    cl = collections.Counter()
    for a, la in sc.items():
        for b, lb in sc.items():
            if a[0] >= b[0] or a[0][:5] == b[0][:5]: continue
            for t, d, m, st, v in la:
                for t2, d2, m2, st2, v2 in lb:
                    ov = min(t + d, t2 + d2) - max(t, t2); iv = abs(m - m2)
                    if ov > 1.6 * g.st and iv % 12 in (1, 11) and iv in (1, 13) and not any(p[2] % 12 == (m if b[0] == 'aubergine' else m2) % 12 and p[0] <= max(t, t2) < p[0] + p[1] for p in sc['aubergine', 0] if 'aubergine' in (a[0], b[0])): cl[f"{a[0]}{a[1]} {N[m % 12]}{m // 12 - 1} x {b[0]}{b[1]} {N[m2 % 12]}{m2 // 12 - 1}"] += 1; total += 1; print(f"{g.id}: bar {int(max(st, st2) // 16) + 1} step {max(st, st2) % 16:g}: {a[0]}.{a[1]} {N[m % 12]}{m // 12 - 1} x {b[0]}.{b[1]} {N[m2 % 12]}{m2 // 12 - 1} for {ov / g.st:.1f} steps")
print('semitone / minor-9th clashes longer than 1.6 steps:', total)
