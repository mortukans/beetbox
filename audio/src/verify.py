"""Checks the DELIVERED files against loops.json, not the build folder: frames, seam, silence, schema, loudness by ffmpeg's ebur128 as a second opinion"""
import sys, os, json, subprocess, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure import *; from export import caf_info, ROOT
J = json.load(open(ROOT + '/loops.json')); bad = []; dl = []; n = 0
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').reshape(-1, 2).T / 32767.0
for G_ in J['gardens']:
    g = GS[G_['id']]; assert len(G_['loops']) == 24 and G_['samples_per_loop'] == g.N == 16 * G_['samples_per_beat']; H = {}
    for m in G_['loops']:
        x = dec(f"{ROOT}/{m['file']}"); i = caf_info(open(f"{ROOT}/{m['file']}", 'rb').read()); n += 1
        if x.shape != (2, g.N) or i['valid'] != g.N or i['prime'] != 0: bad.append((m['id'], 'frames', x.shape, i))
        s, r = seam(x); 
        if s > -50 and s > r: bad.append((m['id'], 'seam', s, r))
        if abs(x.mean(1)).max() > 1e-4: bad.append((m['id'], 'dc'))
        h = hash(x.tobytes()); 
        if h in H: bad.append((m['id'], 'same audio as', H[h]))
        H[h] = m['id']
        o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-stream_loop', '1', '-i', f"{ROOT}/{m['file']}", '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; dl.append(float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]) - m['lufs'])
        if len(m['energy']) != 16 or len(m['energy64']) != 64 or max(m['energy']) != 1 or min(m['energy']) < 0: bad.append((m['id'], 'energy'))
        ev = m['mouth']
        for a, b in zip(ev, ev[1:] + ([dict(t=ev[0]['t'] + G_['duration'])] if ev else [])):
            if a['t'] + a['d'] > b['t'] + 1e-3: bad.append((m['id'], 'mouth overlap', a, b))
            if a['shape'] not in ('a', 'o', 'm', 'smile') or not 0 <= a['open'] <= 1: bad.append((m['id'], 'mouth', a))
        if not ev or not m['hits'] or any(not (0 <= q['t'] < G_['duration'] and 0 <= q['v'] <= 1) for q in m['hits']): bad.append((m['id'], 'events'))
        if m['character'] == 'peas' and any('who' not in q for q in m['hits']): bad.append((m['id'], 'who'))
    for k in ('build', 'drop'):
        x = dec(f"{ROOT}/{G_['fx'][k]}"); assert x.shape[1] == g.N
for u in J['ui']: assert dec(f"{ROOT}/{u['file']}").shape[1] == u['samples']
print(n, 'loops checked, problems:', bad or 'none'); print('our LUFS vs ffmpeg ebur128: max difference %.2f LU, mean %.2f' % (max(map(abs, dl)), np.mean(dl)))
size = sum(os.path.getsize(os.path.join(d, f)) for k in ('loops', 'fx', 'ui') for d, _, fs in os.walk(f'{ROOT}/{k}') for f in fs); print('total MB', round(size / 1e6, 2)); json.dump(dict(problems=[str(b) for b in bad], loops=n, ebur_max=max(map(abs, dl)), mb=size / 1e6), open(BUILD + '/verify.json', 'w'))
sys.exit(bool(bad))
