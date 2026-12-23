"""Render loops to build/<garden>/<char>_<n>.npy (float64 stereo, normalised) + json metadata.  usage: render.py [garden[.char[.n]] ...]"""
import sys, os, json, time, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
BUILD = os.path.join(HERE, '..', 'build'); CHARS = 'beet peas carrot onion corn aubergine chili mushroom'.split()
ROLE = dict(beet='drums', peas='hats', carrot='bass', onion='voice', corn='arp', aubergine='pad', chili='lead', mushroom='perc')
# loudness targets in LUFS (stereo). A mix, not a row of equally loud tones: median about -21.
TARGET = dict(beet=-20.0, carrot=-21.5, onion=-22.5, chili=-23.0, aubergine=-24.5, corn=-24.5, mushroom=-25.0, peas=-27.5)
# highest true peak a loop may have (dBTP); together with TARGET this fixes the crest factor of each role
PEAK = dict(beet=-8.0, carrot=-11.0, onion=-13.0, chili=-13.0, aubergine=-14.5, corn=-13.0, mushroom=-12.5, peas=-14.5)
TRIM = {}      # filled from trims.json: per loop corrections decided in the mix rounds
if os.path.exists(HERE + '/trims.json'): TRIM = json.load(open(HERE + '/trims.json'))
# final role EQ, the same in all gardens; from the masking table in MEASUREMENTS.md
ROLE_EQ = dict(beet=[('hp', 32)], peas=[('hp', 2200), ('hs', 11000, .7, -2)], carrot=[('hp', 38), ('pk', 280, .9, -2)], onion=[('hp', 150)], corn=[('hp', 350)], aubergine=[('hp', 150)], chili=[('hp', 330)], mushroom=[('hp', 120)])
# side channel gain above 250 Hz: first pass measured only S/M -12 dB, narrower than usual for these styles
WIDE = dict(peas=1.7, corn=1.6, mushroom=1.4, chili=1.6, onion=1.4, aubergine=1.1)
MONO = {'beet', 'carrot'}
def gate_mouth(tr):
    """Sort, wrap into the loop, remove overlaps; derive simple shapes from the notes when nothing was sung"""
    g = tr.g; ev = sorted([[t % g.sec, d, s, o, n] for t, d, s, o, n in tr.mouth], key=lambda e: e[0]); out = []
    for i, e in enumerate(ev):
        nx = ev[(i + 1) % len(ev)][0] + (g.sec if i == len(ev) - 1 else 0); d = min(e[1], nx - e[0]) if len(ev) > 1 else e[1]
        if d >= .025: out.append(dict(t=round(e[0], 4), d=round(d, 4), shape=e[2], open=round(float(np.clip(e[3], 0, 1)), 2), note=None if e[4] is None else int(e[4])))
    return out
def derive_mouth(tr, char):
    h = sorted(tr.hits, key=lambda h: h['t']); sel = [x for x in h if x['kind'] not in ('hat', 'shaker', 'scrape')] or h
    if char == 'beet': sel = [x for x in h if x['kind'] in ('kick', 'snare', 'clap', 'tom')]
    m = {'kick': 'o', 'snare': 'a', 'clap': 'a', 'tom': 'o', 'open': 'smile', 'hat': 'smile', 'pip': 'o', 'pop': 'o', 'chord': 'o', 'bell': 'smile'}
    cyc = dict(corn=('smile', 'a', 'o'), chili=('a', 'smile', 'a', 'o'), carrot=('o', 'a'), mushroom=('o', 'smile'), aubergine=('o', 'm'), peas=('smile', 'o'), beet=('o', 'a'))[char]
    last = -9
    for i, x in enumerate(sel):
        if x['t'] - last < .07: continue
        nx = sel[i + 1]['t'] if i + 1 < len(sel) else tr.g.sec; d = min(max((nx - x['t']) * .75, .07), .11 if char == 'peas' else .22 if char in ('beet', 'corn', 'mushroom') else 1.6)
        tr.say(x['t'], d, m.get(x['kind'], cyc[i % len(cyc)]), .35 + .6 * x['v'], x.get('note')); last = x['t']
def energy(x, k):
    n = x.shape[1]; e = np.sqrt((x ** 2).sum(0).reshape(k, -1).mean(1)) if n % k == 0 else np.array([np.sqrt((s ** 2).sum(0).mean()) for s in np.array_split(x, k, 1)]); e = np.sqrt(e / e.max()); return [round(float(v), 3) for v in e]
def render(gid, char, n):
    mod = importlib.import_module('g_' + gid); g = mod.G; tr = mod.PARTS[char](n)
    x = tr._run(tr.dry, lambda y: eq(y, *ROLE_EQ[char]))
    if char in MONO: x = np.repeat(x.mean(0, keepdims=True), 2, 0)
    if char in WIDE:
        m_, s_ = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2; s_ = tr._run(np.stack([s_, s_]), lambda y: eq(y, ('hp', 250)))[0] * WIDE[char]; x = np.stack([m_ + s_, m_ - s_])
    x = x - x.mean(1, keepdims=True); key = f'{gid}.{char}.{n}'; tr_ = TRIM.get(f'{gid}.{char}', 0) + TRIM.get(key, 0); tg = TARGET[char] + tr_; x *= db(tg - lufs(x))
    for _ in range(4): x = ring_limit(x, PEAK[char] + tr_ - .3, 60 if char in ('beet', 'peas') else 90); x = x - x.mean(1, keepdims=True); x *= db(tg - lufs(x))
    x = ring_limit(x, PEAK[char] + tr_ + .3, 60, 6)
    sings = bool(tr.mouth) and char == 'onion'
    if not tr.mouth: derive_mouth(tr, char)
    meta = dict(id=key, character=char, variation=n, role=ROLE[char], title=tr.title, file=f'loops/{gid}/{char}_{n}.caf', channels=2, lufs=round(lufs(x), 2), true_peak_dbtp=round(true_peak(x), 2),
                energy=energy(x, 16), energy64=energy(x, 64), sings=sings, mouth=gate_mouth(tr), hits=sorted(tr.hits, key=lambda h: h['t']))
    d = f'{BUILD}/{gid}'; os.makedirs(d, exist_ok=True); np.save(f'{d}/{char}_{n}.npy', x.astype(np.float32)); json.dump(meta, open(f'{d}/{char}_{n}.json', 'w')); return x, meta
if __name__ == '__main__':
    want = sys.argv[1:] or ['morning', 'night', 'greenhouse']
    for w in want:
        p = w.split('.')
        for c in ([p[1]] if len(p) > 1 else CHARS):
            for n in ([int(p[2])] if len(p) > 2 else (1, 2, 3)):
                t = time.time(); x, m = render(p[0], c, n); print(f"{m['id']:24s} {time.time() - t:5.1f}s LUFS {m['lufs']:6.1f} TP {m['true_peak_dbtp']:6.1f} {m['title']}", flush=True)
