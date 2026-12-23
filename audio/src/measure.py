"""Mastering-style measurements of build/*.npy.  measure.py [combos] -> prints tables, writes build/measure.json"""
import sys, os, json, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from render import CHARS, BUILD
import g_morning, g_night, g_greenhouse
GS = {m.G.id: m.G for m in (g_morning, g_night, g_greenhouse)}
BANDS = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]
def load(g, c, n): return np.load(f'{BUILD}/{g}/{c}_{n}.npy').astype(float)
def meta(g, c, n): return json.load(open(f'{BUILD}/{g}/{c}_{n}.json'))
def bands(x):
    X = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(0); f = np.fft.rfftfreq(x.shape[1], 1 / SR); return np.array([X[(f >= a) & (f < b)].sum() for a, b in BANDS]) / x.shape[1] ** 2 * 2
def d_(p): return 10 * np.log10(p + 1e-14)
def seam(x):
    """AR(24) model of the last 3000 samples predicts the first 3 samples of the loop. Error in dBFS, and the same error at 200 places inside the loop (95th percentile)"""
    y = np.concatenate([x[0], x[0][:64]]); N = x.shape[1]
    def err(i):
        s = y[i - 3000:i] if i <= N else None; o = 24; r = np.correlate(s, s, 'full')[2999:3000 + o]; r[0] *= 1 + 1e-9; from_ = np.linalg.solve(np.array([[r[abs(a - b)] for b in range(o)] for a in range(o)]) + 1e-15 * np.eye(o), r[1:o + 1]); return np.abs([y[i + k] - np.dot(from_, y[i + k - o:i + k][::-1]) for k in range(3)]).max()
    # reference: the same error around the other three bar lines, where the loop is one uninterrupted rendering. A splice click would stick out above it.
    ref = [err(int(N * b // 4 + o)) for b in (1, 2, 3) for o in range(-600, 601, 100)]; return 20 * np.log10(err(N) + 1e-9), 20 * np.log10(max(ref) + 1e-9)
SCALE = dict(morning=[5, 7, 9, 10, 0, 2, 4], night=[3, 5, 7, 8, 10, 0, 2], greenhouse=[9, 11, 1, 2, 4, 6, 8])
def chroma_ok(x, g, seg):
    """share of tonal energy (100-2500 Hz spectral peaks) that sits on allowed pitch classes, over the 5 chord segments"""
    ok = tot = 0
    for (a, b, allowed) in seg:
        y = x.mean(0)[int(a * g.beat):int(b * g.beat)]; X = np.abs(np.fft.rfft(y * np.hanning(len(y)), 2 ** 19)); f = np.fft.rfftfreq(2 ** 19, 1 / SR); m = (f > 100) & (f < 2500); X, f = X[m], f[m]
        pk = np.where((X[1:-1] > X[:-2]) & (X[1:-1] > X[2:]) & (X[1:-1] > X.max() * .03))[0] + 1; mm = 69 + 12 * np.log2(f[pk] / 440); pc = np.round(mm).astype(int) % 12; e = X[pk] ** 2; tot += e.sum(); ok += e[np.isin(pc, allowed)].sum()
    return ok / tot
def onsets(x, g, hits):
    """For every written hit: time of the steepest energy rise within +-35 ms, against the swung grid"""
    h = signal.sosfilt([bq('hp', 700)], x.mean(0)); e = np.sqrt(np.convolve(h ** 2, np.ones(64) / 64, 'same')); d = np.maximum(np.diff(np.concatenate([e, e[:4000]]), n=1), 0); d = np.convolve(d, np.ones(88), 'same'); out = []
    for q in hits:
        i = int(q['t'] * SR); a = max(i - 1500, 0); w = d[a:i + 1500]
        if len(w) and w.max() > 0: st = np.array([g.time(k) for k in range(64)]); t = (a + w.argmax()) / SR; k = np.abs(st - q['t']).argmin(); out.append((k, (t - st[k]) * 1000))
    return out
def pitch_err(x, g, hits):
    """written note against the strongest partial near it, 40-190 ms after the onset; share within 40 cents"""
    e = []; y = np.concatenate([x.mean(0)] * 2); f = np.fft.rfftfreq(2 ** 17, 1 / SR)
    for h in hits:
        if h.get('note') is None or h['kind'] == 'swell': continue
        a = int((h['t'] + .04) * SR); w = y[a:a + 6600]; X = np.abs(np.fft.rfft(w * np.hanning(6600), 2 ** 17)); f0 = 440 * 2 ** ((h['note'] - 69) / 12); m = (f > f0 * .92) & (f < f0 * 1.085); e.append(1200 * np.log2(f[m][X[m].argmax()] / f0))
    return np.array(e)
def main(ncombo=400):
    res = {}; rows = []
    for gid, g in GS.items():
        S = SCALE[gid]; seg = [(0, 4, S), (4, 8, S), (8, 12, S), (12, 14, S), (14, 16, ([0, 1, 4, 5, 7, 8, 10] if gid == 'night' else S))]
        for c in CHARS:
            for n in (1, 2, 3):
                x, m = load(gid, c, n), meta(gid, c, n); b = bands(x); se, sr = seam(x); rms = 10 * np.log10((x ** 2).mean() + 1e-15); tp = true_peak(x); cc = 10 * np.log10((((x[0] - x[1]) ** 2).mean() + 1e-14) / ((x[0] + x[1]) ** 2).mean()); f = np.fft.rfftfreq(x.shape[1], 1 / SR); X = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(0); cen = (X * f).sum() / X.sum()
                ch = chroma_ok(x, g, seg) if c in ('carrot', 'onion', 'corn', 'aubergine', 'chili') else None
                on = [o[1] for o in onsets(x, g, m['hits'])] if c in ('beet', 'peas', 'corn', 'mushroom') else []
                pe = pitch_err(x, g, m['hits']) if ch is not None else np.array([])
                r = dict(id=m['id'], n=x.shape[1], ok=x.shape[1] == g.N, dc=float(20 * np.log10(np.abs(x.mean(1)).max() + 1e-12)), seam=float(se), seam_ref=float(sr), lufs=lufs(x), tp=tp, crest=float(tp - rms), width=float(cc), cen=float(cen), bands=[float(v) for v in d_(b)], chroma=ch, cents=float(np.median(np.abs(pe))) if len(pe) else None, tuned=float((np.abs(pe) < 40).mean()) if len(pe) else None, onset=float(np.median(on)) if on else None, onset_mad=float(np.median(np.abs(np.array(on) - np.median(on)))) if on else None)
                res[m['id']] = r
                print(f"{r['id']:23s} N{'ok' if r['ok'] else 'BAD'} dc{r['dc']:5.0f} seam{se:5.0f}/{sr:4.0f} L{r['lufs']:6.1f} TP{tp:6.1f} cr{r['crest']:5.1f} S/M{cc:5.0f} cen{cen:6.0f} | " + ' '.join(f'{v:4.0f}' for v in r['bands']) + f" | {'' if ch is None else f'{ch:.3f} {r['cents']:.0f}c {r['tuned']:.2f}'} {'' if not on else f'on {r['onset']:+.0f}±{r['onset_mad']:.0f}ms'}")
    combos(ncombo, res); json.dump(res, open(BUILD + '/measure.json', 'w'), indent=1)
def combos(k, res):
    for gid, g in GS.items():
        X = {(c, n): load(gid, c, n) for c in CHARS for n in (1, 2, 3)}; r = rng('combo', gid); out = []
        for i in range(k):
            sz = 7 if i % 2 == 0 else int(r.integers(2, 8)); cs = r.permutation(CHARS)[:sz]; pick = [(c, int(r.integers(1, 4))) for c in cs]; s = sum(X[p] for p in pick); out.append((20 * np.log10(np.abs(s).max()), lufs(s), sz, pick, (np.abs(s) > db(-1)).mean()))
        a = np.array([(o[0], o[1], o[2], o[4]) for o in out]); f7 = a[:, 2] == 7; worst = out[a[:, 0].argmax()]
        tp7 = [true_peak(sum(X[p] for p in out[i][3])) for i in np.argsort(-a[:, 0])[:12]]
        b = np.mean([10 ** (bands(sum(X[p] for p in o[3])) * 0) * bands(sum(X[p] for p in o[3])) for o in out[:40:2]], 0)
        rr = dict(n=k, peak_max=float(a[:, 0].max()), tp_max=float(max(tp7)), peak7_med=float(np.median(a[f7, 0])), over0=float((a[:, 0] > 0).mean()), lufs7=float(np.median(a[f7, 1])), lufs7_min=float(a[f7, 1].min()), lufs7_max=float(a[f7, 1].max()), worst=[f'{c}_{n}' for c, n in worst[3]], bands=[float(v) for v in d_(b)]); res['combo.' + gid] = rr
        REF = np.array([-6, 0, -2, -3, -4.5, -6.5, -9, -11, -14]) + (np.array([0, 0, 0, 0, 0, 0, -2, -4, -5]) if gid == 'night' else 0)
        print(gid, f"combos {k}: sample peak max {rr['peak_max']:.1f} TP {rr['tp_max']:.1f}, median 7-voice {rr['peak7_med']:.1f}, over 0 dB {100 * rr['over0']:.0f}%, LUFS of 7: {rr['lufs7_min']:.1f}..{rr['lufs7']:.1f}..{rr['lufs7_max']:.1f} worst {rr['worst']}"); print('   mix bands dB', ' '.join(f'{v:5.1f}' for v in rr['bands'] - np.mean(np.array(rr['bands'])[1:6])), '| target', ' '.join(f'{v:5.1f}' for v in REF - REF[1:6].mean()))
def masking():
    """1/3-octave spectra per role (mean of its 3 loops). For every role: where it stands highest above the SUM of the other seven, and the share of its own
    energy in bands where it is within 3 dB of that sum or above, i.e. audible without tricks in a full garden"""
    fc = 1000 * 2.0 ** (np.arange(-13, 13) / 3); out = {}
    for gid, g in GS.items():
        M = {}
        for c in CHARS:
            p = 0
            for n in (1, 2, 3): x = load(gid, c, n); X = (np.abs(np.fft.rfft(x, axis=1)) ** 2).sum(0) / g.N ** 2; f = np.fft.rfftfreq(g.N, 1 / SR); p = p + np.array([X[(f >= a / 2 ** (1 / 6)) & (f < a * 2 ** (1 / 6))].sum() for a in fc]) / 3
            M[c] = p
        tot = sum(M.values())
        for c in CHARS: s = 10 * np.log10(M[c] / (tot - M[c] + 1e-15) + 1e-9); own = M[c] / M[c].sum(); i = np.argmax(np.where(own > .03, s, -99)); out[f'{gid}.{c}'] = dict(best_hz=float(fc[i]), above=float(s[i]), free=float(own[s > -3].sum()))
        print(gid, ' | '.join(f"{c} {out[f'{gid}.{c}']['best_hz']:.0f}Hz {out[f'{gid}.{c}']['above']:+.0f}dB {100 * out[f'{gid}.{c}']['free']:.0f}%" for c in CHARS))
    return out
if __name__ == '__main__': masking(); main(int(sys.argv[1]) if len(sys.argv) > 1 else 400)
