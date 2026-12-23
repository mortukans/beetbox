"""Spectrogram + waveform sheets of build/*.npy into pictures/.  pictures.py garden [char ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FB = np.geomspace(40, 16000, 200)
def spec(x, g, W=2048, hop=None):
    hop = hop or g.N // 640; y = np.concatenate([x[-W // 2:], x, x[:W]]); idx = np.arange(0, g.N, hop); w = np.hanning(W); Y = np.stack([np.abs(np.fft.rfft(y[i:i + W] * w, 4096)) for i in idx], 1); f = np.fft.rfftfreq(4096, 1 / SR); k = np.searchsorted(f, FB); return 20 * np.log10(Y[np.clip(k, 1, 2047)] / W * 4 + 1e-7)
def panel(ax, x, g, title, ev=None):
    s = spec(x.mean(0) if x.ndim > 1 else x, g); mx = s.max(); ax.imshow(s, origin='lower', aspect='auto', cmap='magma', vmin=mx - 65, vmax=mx, extent=[0, 64, 0, 200], interpolation='nearest')
    ax.set_yticks([np.searchsorted(FB, v) for v in (100, 300, 1000, 3000, 10000)], ['100', '300', '1k', '3k', '10k'], fontsize=6); ax.set_xticks(range(0, 65, 4), [''] * 17); ax.set_title(title, fontsize=8, pad=2)
    for b in range(0, 64, 16): ax.axvline(b, color='c', lw=.5)
    e = np.abs(x).max(0) if x.ndim > 1 else np.abs(x); e = e[:len(e) // 1280 * 1280].reshape(1280, -1).max(1); ax.plot(np.linspace(0, 64, 1280), 30 * e / e.max(), color='#7ff', lw=.5)
    for m in ev or []: ax.plot([m['t'] / g.st, (m['t'] + m['d']) / g.st], [196, 196], color=dict(a='#f44', o='#4af', m='#888', smile='#fd3')[m['shape']], lw=3)
def main():
    out = os.path.join(HERE, '..', 'pictures'); os.makedirs(out, exist_ok=True); gid = sys.argv[1]; g = GS[gid]; cs = sys.argv[2:] or CHARS
    fig, ax = plt.subplots(len(cs), 3, figsize=(19, 2.1 * len(cs) if len(cs) > 3 else 4 * len(cs)), squeeze=False)
    for i, c in enumerate(cs):
        for n in (1, 2, 3): m = meta(gid, c, n); panel(ax[i][n - 1], load(gid, c, n), g, f"{m['id']}  {m['title']}  {m['lufs']} LUFS", m['mouth'])
    plt.tight_layout(pad=.4); p = f"{out}/{gid}_{'all' if not sys.argv[2:] else '_'.join(cs)}.png"; plt.savefig(p, dpi=88); print(p)
if __name__ == '__main__': main()
def demos():
    fig, ax = plt.subplots(9, 1, figsize=(16, 20))
    for a, (gid, i) in zip(ax, [(g, i) for g in GS for i in (1, 2, 3)]):
        x = np.load(f'{BUILD}/demo_{gid}_{i}.npy').astype(float); W = 4096; m = x.mean(0); idx = np.arange(0, len(m) - W, 1400); f = np.fft.rfftfreq(W, 1 / SR); Y = np.stack([np.abs(np.fft.rfft(m[j:j + W] * np.hanning(W))) for j in idx], 1); s = 20 * np.log10(Y[np.clip(np.searchsorted(f, FB), 1, W // 2 - 1)] + 1e-3); a.imshow(s, origin='lower', aspect='auto', cmap='magma', vmin=s.max() - 70, vmax=s.max(), extent=[0, len(m) / SR, 0, 200]); a.set_yticks([np.searchsorted(FB, v) for v in (100, 1000, 10000)], ['100', '1k', '10k']); a.set_title(f'{gid} demo {i}', fontsize=9, pad=2)
        e = np.abs(x).max(0); k = len(e) // 1500; e = e[:k * 1500].reshape(1500, k).max(1); a.plot(np.linspace(0, len(m) / SR, 1500), 60 * e, color='#7ff', lw=.6)
    plt.tight_layout(pad=.4); plt.savefig(os.path.join(HERE, '..', 'pictures', 'demos.png'), dpi=80)
