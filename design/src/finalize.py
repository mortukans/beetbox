"""Collects the render results into rig.json, stage.json and colors.json. Run after every render batch."""
import json, os, glob
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); SINK = 10
COL = dict(beet=('#B0184F', '#FF5C93'), pea=('#4FAE3A', '#B6F06A'), carrot=('#FF7A1A', '#FFB45C'), onion=('#E39A45', '#FFD79A'), corn=('#FFC933', '#FFF08A'), aubergine=('#5B2390', '#B98BFF'), chili=('#E0261C', '#FF7A4D'), mushroom=('#1FB0A6', '#8CF5E4'))
# (character, layer) -> motion, amount. Positive turns clockwise on the left lane, the app mirrors the right one
MO = {('beet', 'arm_l'): ('drum_l', -24), ('beet', 'arm_r'): ('drum_r', -24), ('mushroom', 'arm_l'): ('drum_l', 18), ('mushroom', 'arm_r'): ('drum_r', 18), ('carrot', 'arm_l'): ('drum_l', 7), ('carrot', 'arm_r'): ('static', 0), ('onion', 'arm_l'): ('drum_l', 14), ('onion', 'arm_r'): ('drum_r', 6),
      ('onion', 'peel_l'): ('drum_l', -9), ('onion', 'peel_r'): ('drum_r', -9), ('corn', 'arm_l'): ('drum_l', -7), ('corn', 'arm_r'): ('drum_r', -7), ('aubergine', 'arm_l'): ('drum_l', 5), ('aubergine', 'arm_r'): ('drum_r', 5), ('chili', 'arm_l'): ('drum_l', 12), ('chili', 'arm_r'): ('drum_r', 12)}
down = lambda f: [f[0], round(f[1]+SINK, 2), f[2], f[3]]
rig = dict(version=1, canvas=dict(w=160, h=220, pxPerPt=4), groundY=196, characters={}); miss = []
for c, (col, gl) in COL.items():
    R = rig['characters'][c] = dict(color=col, glow=gl, body_pivot=[80, 196], gardens={})
    for g in ('morning', 'night', 'greenhouse'):
        p = f'{A}/characters/{g}/{g}_{c}.json'
        if not os.path.exists(p): miss.append(g+'/'+c); continue
        J = json.load(open(p)); L = []
        for l in J['layers']:
            m, a = MO.get((c, l['id']), (l['motion'], l['amp'])); L.append(dict(id=l['id'], image=l['image'], z=l['z'], pivot=[80, 196] if l['id'] in ('body', 'glow') and c != 'x' else [l['pivot'][0], round(l['pivot'][1]+SINK, 2)], frame=down(l['frame']), parent=None if l['id'] == 'body' else l['parent'], motion=m, amp=a, blend=l.get('blend', 'normal')))
        F = [dict(id=f['id'], parent=f['parent'], z=f['z'], eyes={k: dict(image=v['image'], frame=down(v['frame'])) for k, v in f['eyes'].items()}, mouth={k: dict(image=v['image'], frame=down(v['frame'])) for k, v in f['mouth'].items()}) for f in J['faces']]
        R['gardens'][g] = dict(layers=L, faces=F)
json.dump(rig, open(f'{A}/rig.json', 'w'), indent=1)
HOLES = [(56, 428, .72), (152, 420, .72), (250, 420, .72), (346, 428, .72), (76, 616, .95), (201, 630, .95), (326, 616, .95)]; st = dict(version=1, reference=dict(w=402, h=874), gardens={}, sprites={})
for g in ('morning', 'night', 'greenhouse'):
    p = f'{A}/backgrounds/{g}/{g}_frames.json'; fr = json.load(open(p)) if os.path.exists(p) else {}; lay = []
    for n, px in (('sky', 2), ('back', 5), ('mid', 9), ('bed', 0), ('front', 4)):
        if n in fr: lay.append(dict(id=n, image=f'{g}_{n}', frame=fr[n], parallax=px))
        else: miss.append(f'{g}_{n}')
    G = dict(layers=lay, holes=[dict(index=i, x=x, y=y, scale=s, clipY=round(y+15*s, 1)) for i, (x, y, s) in enumerate(HOLES)])
    if 'hole_back' in fr: G['hole'] = dict(back=dict(image=f'{g}_hole_back', frame=fr['hole_back']), front=dict(image=f'{g}_hole_front', frame=fr['hole_front']))
    st['gardens'][g] = G
SP = {'watering_can': (120, 100), 'packet_back': (92, 124), 'beetbox_mark': (118, 34), 'sprout_1': (160, 220), 'sprout_2': (160, 220), 'sprout_3': (160, 220), 'fx_ray': (52, 380), 'empty_mixes': (180, 154), 'empty_diary': (180, 154), 'error_garden': (180, 154), 'paywall_band': (402, 250), 'diary_unknown': (150, 190)}
for c in COL: SP['seed_'+c] = (28, 28); SP['packet_'+c] = (92, 124)
for f in glob.glob(f'{A}/particles/*.png'): SP.setdefault(os.path.basename(f)[:-4], (24, 24))
for g in ('morning', 'night', 'greenhouse'):
    SP['garden_card_'+g] = (362, 200)
    for i in (1, 2, 3): SP[f'diary_{g}_{i}'] = (150, 190)
st['sprites'] = {k: dict(w=v[0], h=v[1]) for k, v in sorted(SP.items())}; json.dump(st, open(f'{A}/stage.json', 'w'), indent=1)
json.dump({'light': dict(canvas='#FFF6E6', surface='#FFFFFF', sunken='#F5E6CB', line='#EBD7B5', ink='#3B2320', inkSoft='#7A5A50', beet='#B0184F', beetShade='#7C0E37', onBeet='#FFFFFF', link='#B0184F', leaf='#23804A', sprout='#B6E36A', corn='#FFC933', carrot='#FF7A1A', soil='#3B2320', night='#1B1F4B', dusk='#6A5ACD', cream='#FFF6E6'),
 'dark': dict(canvas='#15183A', surface='#232858', sunken='#1B1F4B', line='#343A72', ink='#FFF6E6', inkSoft='#C3BEE4', beet='#E8467F', beetShade='#A62457', onBeet='#FFFFFF', link='#FF8DB2', leaf='#7BD095')}, open(f'{A}/colors.json', 'w'), indent=1)
names = set(os.path.basename(f)[:-4] for f in glob.glob(f'{A}/**/*.png', recursive=True)); need = [l['image'] for c in rig['characters'].values() for g in c['gardens'].values() for l in g['layers']]+[q['image'] for c in rig['characters'].values() for g in c['gardens'].values() for f in g['faces'] for k in ('eyes', 'mouth') for q in f[k].values()]+list(SP)
print('missing sets:', miss, '\nmissing files:', sorted(set(need)-names))
