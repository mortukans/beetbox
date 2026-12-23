"""build/*.npy -> ALAC 16 bit in CAF, then an independent check of every file (own CAF parser + decode), then loops.json"""
import sys, os, json, glob, struct, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import *; from g_morning import G as _; from render import CHARS
ROOT = os.path.abspath(os.path.join(HERE, '..'))
def pcm16(x, key): return np.clip(np.round(x * 32767), -32768, 32767).astype('<i2')      # no dither: the material never sits near one LSB for long, and dither cost 17 % file size
def chunks(b):
    assert b[:4] == b'caff'; o = 8; out = {}
    while o < len(b):
        t = b[o:o + 4].decode(); n = struct.unpack('>q', b[o + 4:o + 12])[0]; n = len(b) - o - 12 if n < 0 else n; out[t] = (o + 12, n); o += 12 + n
    return out
def caf_info(b):
    c = chunks(b); o = c['desc'][0]; sr, fmt, fl, bpp, fpp, ch, bits = struct.unpack('>d4sIIIII', b[o:o + 32]); po = c['pakt'][0]; np_, valid, prime, rem = struct.unpack('>qqii', b[po:po + 24]); return dict(sr=sr, fmt=fmt.decode(), fpp=fpp, ch=ch, packets=np_, valid=valid, prime=prime, rem=rem, pakt=po, chunks=list(c))
def write_caf(x, path, key):
    q = pcm16(x, key); os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', '44100', '-ac', str(q.shape[0]), '-i', '-', '-c:a', 'alac', '-sample_fmt', 's16p', '-map_metadata', '-1', '-fflags', '+bitexact', path], input=q.T.tobytes(), check=True)
    b = bytearray(open(path, 'rb').read()); i = caf_info(b); n = q.shape[1]; want = (n, 0, i['packets'] * i['fpp'] - n)
    if (i['valid'], i['prime'], i['rem']) != want: struct.pack_into('>qii', b, i['pakt'] + 8, *want); open(path, 'wb').write(b)       # exact valid-frame count for Core Audio
    i = caf_info(open(path, 'rb').read()); assert i['valid'] == n and i['packets'] == -(-n // i['fpp']) and i['valid'] + i['prime'] + i['rem'] == i['packets'] * i['fpp'], (path, i, n)
    d = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').reshape(-1, q.shape[0]).T
    assert d.shape == q.shape and (d == q).all(), path; return i, len(b)
if __name__ == '__main__':
    J = dict(version=1, sample_rate=SR, steps_per_bar=16, bars=4, beats=16, master=dict(pre_gain_db=0.0, ceiling_dbtp=-1.0, no_limiter_gain_db=None), gardens=[], ui=[]); tot = 0; rep = {}
    for gid, g in GS.items():
        G_ = dict(id=gid, name=g.name, tempo=g.bpm, samples_per_loop=g.N, samples_per_beat=g.beat, duration=round(g.sec, 6), swing=g.swing, key=g.key, chords=[dict(beat=b, name=n) for b, n in g.chords], fx={}, loops=[])
        for c in CHARS:
            for n in (1, 2, 3): m = meta(gid, c, n); i, s = write_caf(load(gid, c, n), f"{ROOT}/{m['file']}", m['id']); tot += s; assert i['valid'] == g.N; rep[m['file']] = dict(frames=i['valid'], packets=i['packets'], remainder=i['rem'], bytes=s); G_['loops'].append(m)
        for k in ('build', 'drop'): i, s = write_caf(np.load(f'{BUILD}/fx/{gid}_{k}.npy').astype(float), f'{ROOT}/fx/{gid}_{k}.caf', gid + k); tot += s; assert i['valid'] == g.N; G_['fx'][k] = f'fx/{gid}_{k}.caf'; rep[G_['fx'][k]] = dict(frames=i['valid'], bytes=s)
        J['gardens'].append(G_)
    for p in sorted(glob.glob(f'{BUILD}/ui/*.npy')): k = os.path.basename(p)[:-4]; x = np.load(p).astype(float); i, s = write_caf(x, f'{ROOT}/ui/{k}.caf', k); tot += s; J['ui'].append(dict(id=k, file=f'ui/{k}.caf', duration=round(x.shape[1] / SR, 4), channels=2, samples=x.shape[1])); rep[f'ui/{k}.caf'] = dict(frames=i['valid'], bytes=s)
    try: R = json.load(open(BUILD + '/measure.json')); J['master']['no_limiter_gain_db'] = -round(max(R['combo.' + g]['tp_max'] for g in GS) + 1.0, 1)
    except Exception: pass
    json.dump(J, open(ROOT + '/loops.json', 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(rep, open(BUILD + '/export.json', 'w'), indent=1)
    print(len(rep), 'files, decoded bit-exact, total', round(tot / 1e6, 2), 'MB; json', os.path.getsize(ROOT + '/loops.json') // 1024, 'kB'); print(i)
