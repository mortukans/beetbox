"""Three 40 s example mixes per garden, made the way the app plays: loops on one clock, characters enter on bar lines, watering, one master limiter."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import *
from dsp import _a, _p
OUT = os.path.join(HERE, '..', 'demo'); PRE = 0.0
# plan: lines "bar character variation" (0 = harvest); 'W' = start watering (4 bars), 'c' = combo shimmer
A = '''0 beet 1;1 carrot 1;3 peas 1;5 aubergine 1;7 onion 1;9 corn 1;11 chili 1;13 mushroom 1'''
PLANS = dict(
 morning=[(19, '1_growing', '0 beet 1;1 peas 1;2 carrot 1;4 aubergine 1;6 onion 1;8 corn 1;10 chili 1;12 beet 2;13 mushroom 1;14 carrot 2;16 peas 2'),
          (19, '2_watering', '0 beet 2;0 carrot 2;0 aubergine 2;1 peas 2;2 onion 2;4 corn 2;6 mushroom 2;8 W;12 c;12 chili 2;12 peas 1;16 corn 0'),
          (19, '3_surprises', '0 beet 3;1 carrot 3;2 peas 3;4 aubergine 3;6 mushroom 3;8 onion 3;12 mushroom 0;12 corn 3;14 onion 0;14 chili 3;16 beet 1')],
 night=[(14, '1_growing', '0 mushroom 1;1 beet 1;2 carrot 1;3 aubergine 1;4 peas 1;6 onion 1;8 chili 1;10 corn 1;11 beet 2'),
        (14, '2_watering', '0 beet 2;0 carrot 2;0 aubergine 2;0 peas 2;2 corn 2;3 onion 2;4 W;8 c;8 chili 2;10 mushroom 2;12 onion 0'),
        (14, '3_surprises', '0 beet 3;0 peas 3;1 aubergine 3;2 carrot 3;3 mushroom 3;5 onion 3;9 corn 3;9 mushroom 1;10 chili 3;10 onion 0;11 beet 1')],
 greenhouse=[(17, '1_growing', '0 aubergine 1;1 beet 1;2 carrot 1;3 peas 1;5 corn 1;7 chili 1;10 onion 1;11 beet 2;12 mushroom 1;13 carrot 2'),
             (17, '2_watering', '0 beet 2;0 carrot 2;0 aubergine 2;1 peas 2;2 corn 2;4 onion 2;6 W;10 c;10 chili 2;12 mushroom 2;14 onion 0'),
             (17, '3_surprises', '0 carrot 3;1 beet 3;2 peas 3;3 aubergine 3;4 corn 3;6 onion 3;10 mushroom 3;12 onion 0;12 chili 3;14 beet 2')])
def mix(gid, bars, plan):
    g = GS[gid]; bar = g.N // 4; n = bars * bar; band = np.zeros((2, n)); over = np.zeros((2, n + 4 * bar + SR * 3)); env = {}; cur = {}; f = int(.010 * SR)
    ev = [e.strip().split(' ') for e in plan.split(';')]; full = {}
    for e in ev:
        b = int(e[0]) * bar
        if e[1] == 'W':
            x = np.load(f'{BUILD}/fx/{gid}_build.npy'); y = np.load(f'{BUILD}/fx/{gid}_drop.npy'); over[:, b:b + g.N] += x; over[:, b + g.N:b + 2 * g.N] += y; full['w'] = b; w = np.load(f'{BUILD}/ui/water.npy'); over[:, b:b + w.shape[1]] += w * .7
        elif e[1] == 'c': x = np.load(f'{BUILD}/ui/combo_{gid}.npy'); over[:, b:b + x.shape[1]] += x * .6
        else: cur.setdefault(e[1], []).append((b, int(e[2])))
    for c, l in cur.items():
        for i, (b, v) in enumerate(l):
            e = l[i + 1][0] if i + 1 < len(l) else n
            if v == 0: continue
            x = load(gid, c, v); idx = np.arange(b, min(e + f, n)) % g.N; s = x[:, idx].copy(); s[:, :f] *= np.linspace(0, 1, f); 
            if e < n: s[:, -f:] *= np.linspace(1, 0, f)
            band[:, b:b + len(idx)] += s
            if i == 0 and b > 0: p = np.load(f'{BUILD}/ui/sprout_{1 + len(c) % 3}.npy'); over[:, b:b + p.shape[1]] += p * .45
    if 'w' in full:
        b = full['w']; u = np.arange(g.N) / g.N; hp = np.stack([svf(ch, 20 * 25 ** u, .75, 'hp') for ch in band[:, b:b + g.N]]); m = np.ones(g.N); m[-g.beat:] = 0; m[-g.beat - f:-g.beat] = np.linspace(1, 0, f); band[:, b:b + g.N] = hp * m
    x = band + over[:, :n]; k = int(1.6 * SR); x[:, -k:] *= np.linspace(1, 0, k) ** 1.6; x = x * db(PRE); a, b_ = _a(x[0]).copy(), _a(x[1]).copy(); gr = L.limiter(_p(a), _p(b_), n, db(-1.8), 220, 60.); return np.stack([a, b_]), 20 * np.log10(gr)
def write(x, path, codec):
    pcm = (np.clip(x, -1, 1).T * 32767).round().astype('<i2').tobytes(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '44100', '-ac', '2', '-i', '-'] + codec + [path], input=pcm, check=True)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); res = {}
    for gid, l in PLANS.items():
        for bars, nm, plan in l:
            x, gr = mix(gid, bars, plan); p = f'{OUT}/{gid}_{nm}.m4a'; write(x, p, ['-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart']); np.save(f'{BUILD}/demo_{gid}_{nm[0]}.npy', x.astype(np.float32)); b = d_(bands(x)); sm = 10 * np.log10(((x[0] - x[1]) ** 2).mean() / ((x[0] + x[1]) ** 2).mean())
            r = dict(sec=x.shape[1] / SR, lufs=lufs(x, False), tp=true_peak(x), gr=float(gr), width=float(sm), bands=[float(v) for v in b - b[1:6].mean()]); r['plr'] = r['tp'] - r['lufs']; res[f'{gid}_{nm}'] = r
            print(f"{gid}_{nm:14s} {r['sec']:.1f}s LUFS {r['lufs']:.1f} TP {r['tp']:.1f} PLR {r['plr']:.1f} max limiter {gr:.1f} dB S/M {sm:.0f} | " + ' '.join(f'{v:5.1f}' for v in r['bands']))
    json.dump(res, open(BUILD + '/demo.json', 'w'), indent=1)
