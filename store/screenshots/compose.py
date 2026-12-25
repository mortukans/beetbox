#!/usr/bin/env python3
"""Composes the seven App Store frames, 1320 x 2868 px, opaque.

  python3 compose.py                                  both languages, design reference UI from ui/<lang>/
  python3 compose.py --lang en --captures ~/captures  real simulator captures instead

--captures DIR: PNG or JPG files in DIR/en, DIR/de or DIR itself, iPhone with Dynamic Island, light mode, no ads, status bar 9:41:
  02_stage_morning 03_stage_night 04_stage_greenhouse 06_stage_water 07_combo_found 13_recording
A missing name falls back to the reference UI and is listed at the end. That list must be empty before submission (guideline 2.3.3).
Needs playwright, pillow and Google Chrome (set CHROME if it is not found). The band of frame 2 comes from design/assets/characters."""
import argparse, base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.normpath(H+'/../../design'); sys.path.insert(0, D+'/src')
if os.name == 'nt':  # file:// URLs need /D:/... on Windows
    H = H.replace('\\', '/'); D = D.replace('\\', '/')
import compose as rig          # design/src/compose.py puts a vegetable together from its layers
ap = argparse.ArgumentParser(); ap.add_argument('--captures'); ap.add_argument('--lang', choices=['en', 'de']); ap.add_argument('--png', action='store_true', help='PNG instead of JPEG'); o = ap.parse_args()
CHROME = os.environ.get('CHROME') or next((p for p in ['/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe'] if os.path.exists(p)), None)
LOC = dict(en='en-US', de='de-DE'); L = 'en'; missing = set()
T = dict(en=[('Plant a seed.<br>Hear it sing.', 'Everything always sounds good together'), ('Meet the band', 'Eight vegetables, eight jobs'), ('Water them.<br>Wait for the drop.', 'Build up, hold your breath, jump'), ('Slow beats<br>by moonlight', 'Night Soil, 84 BPM'), ('Find nine<br>secret shows', 'Each one fills a page in your diary'), ('Neon grows in<br>the Greenhouse', 'Free for a day with one ad, or with Pro'), ('Film your band', 'And never an ad while music plays')],
         de=[('Säen.<br>Und es singt.', 'Hier passt immer alles zusammen'), ('Das ist die Band', 'Acht Gemüse, acht Aufgaben'), ('Gieß die Band.<br>Warte auf den Drop.', 'Spannung, Luft anhalten, springen'), ('Langsame Beats<br>im Mondlicht', 'Nachterde, 84 BPM'), ('Finde neun<br>geheime Shows', 'Jede füllt eine Seite im Tagebuch'), ('Neon wächst im<br>Gewächshaus', 'Einen Tag frei mit einer Werbung oder mit Pro'), ('Film deine Band', 'Und nie Werbung, während Musik läuft')])
N = dict(en=dict(beet='Beet', pea='Peas', carrot='Carrot', onion='Onion', corn='Corn', aubergine='Aubergine', chili='Chili', mushroom='Mushroom'), de=dict(beet='Rote Bete', pea='Erbsen', carrot='Karotte', onion='Zwiebel', corn='Mais', aubergine='Aubergine', chili='Chili', mushroom='Pilz'))
J = dict(en=dict(beet='drums', pea='shakers', carrot='bass', onion='voice', corn='bells', aubergine='chords', chili='lead', mushroom='odd sounds'), de=dict(beet='Schlagzeug', pea='Shaker', carrot='Bass', onion='Stimme', corn='Glöckchen', aubergine='Akkorde', chili='Melodie', mushroom='Seltsames'))
def ui(n):
    if o.captures:
        for d in (f'{o.captures}/{L}', o.captures):
            for e in ('png', 'jpg'):
                p = os.path.abspath(os.path.expanduser(f'{d}/{n}.{e}'))
                if os.path.exists(p): return 'file://'+p
    missing.add(f'{L}/{n}'); return f'file://{H}/ui/{L}/{n}.jpg'
def b64(im): b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
full = lambda n: f'<img src="{ui(n)}" style="position:absolute;left:0;top:0;width:440px;height:956px;object-fit:cover;object-position:bottom">'
def sign(i, y, rot=-1.5, w=372, fs=43):
    a, b = T[L][i]; return f'<div class="sign" style="top:{y}px;width:{w}px;left:{(440-w)/2}px;transform:rotate({rot}deg)"><div class="fit" style="font:700 {fs}px/1.04 Dyna">{a}</div><p>{b}</p></div>'
def dev(n, x, y, w, rot=0):
    h = w*874/402; b = w*.026; r = w*.137
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w+2*b:.1f}px;height:{h+2*b:.1f}px;border-radius:{r+b:.1f}px;background:linear-gradient(135deg,#6b4a44,#1f1210 16%,#1f1210 84%,#54392f);transform:rotate({rot}deg);box-shadow:0 0 0 1.500px #7a5a50,0 26px 50px rgba(30,12,20,.5),0 6px 14px rgba(30,12,20,.3)"><img src="{ui(n)}" style="position:absolute;left:{b:.1f}px;top:{b:.1f}px;width:{w}px;height:{h:.1f}px;object-fit:cover;border-radius:{r:.1f}px"></div>'
def veg(g, c, x, y, w, rot=0, eyes='open', mouth='smile', r=None, lab=False, lx=0, ly=0):
    im = rig.pose(g, c, eyes, mouth, r); box = im.getbbox(); k = w/(160*rig.RES); im2 = im.crop(box); s = f'<img src="{b64(im2)}" style="position:absolute;left:{x+box[0]*k-30*4*k:.1f}px;top:{y+box[1]*k-30*4*k:.1f}px;width:{im2.width*k:.1f}px;transform:rotate({rot}deg);filter:drop-shadow(0 8px 9px rgba(40,18,16,.38))">'
    return s+(f'<div class="tag" style="left:{x+w/2-60+lx}px;top:{y+w*1.24+ly}px"><b>{N[L][c]}</b><i>{J[L][c]}</i></div>' if lab else '')
def scene(g, *names, dy=0): 
    s = ''
    import json; fr = json.load(open(f'{D}/assets/backgrounds/{g}/{g}_frames.json')); k = 440/402
    for n in names: x, y, w, h = fr[n]; s += f'<img src="file://{D}/assets/backgrounds/{g}/{g}_{n}.png" style="position:absolute;left:{x*k}px;top:{y*k+dy}px;width:{w*k}px;height:{h*k}px">'
    return s
def pageimg(n, x, y, w, rot): return f'<img src="file://{D}/assets/diary_{n}.png" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);filter:drop-shadow(0 10px 12px rgba(20,8,30,.45))">'
def f1(): return full('02_stage_morning')+sign(0, 126)
def f2():
    bg = scene('morning', 'sky', 'back', 'mid', dy=-60)+'<div style="position:absolute;left:0;right:0;top:372px;bottom:0;overflow:hidden">'+f'<img src="file://{D}/assets/backgrounds/morning/morning_bed.png" style="position:absolute;left:-60px;top:-60px;width:560px;height:740px;object-fit:fill"></div>'
    v = [('mushroom', 8, 196, 150, 'open', 'a', {}, 0, 0), ('chili', 148, 170, 158, 'open', 'smile', {'arm_l': 12, 'arm_r': -4}, 0, 0), ('corn', 284, 188, 152, 'open', 'a', {}, 0, 0), ('aubergine', -4, 404, 160, 'half', 'smile', {}, 0, 0), ('carrot', 138, 392, 164, 'open', 'smile', {}, 0, 0), ('onion', 284, 402, 158, 'closed', 'a', {'arm_l': 12}, 0, 0), ('beet', 14, 628, 206, 'open', 'a', {'arm_l': -16}, 0, 0), ('pea', 222, 640, 204, 'open', 'a', {}, 0, 0)]
    return bg+''.join(veg('morning', c, x, y, w, 0, e, m, r, True, lx, ly) for c, x, y, w, e, m, r, lx, ly in v)+sign(1, 48, -1.5, 380, 47)
def f3(): return scene('morning', 'sky', 'back', 'mid', 'bed', 'front')+'<div style="position:absolute;inset:0;background:linear-gradient(rgba(255,226,140,.10),rgba(255,214,120,.30) 45%,rgba(60,30,20,.45))"></div>'+dev('06_stage_water', 62, 236, 300, 2.5)+f'<img src="file://{D}/assets/watering_can.png" style="position:absolute;left:-16px;top:300px;width:214px;transform:rotate(24deg);filter:drop-shadow(0 12px 14px rgba(20,50,40,.4))">'+''.join(f'<img src="file://{D}/assets/particles/fx_drop.png" style="position:absolute;left:{x}px;top:{y}px;width:{w}px">' for x, y, w in ((176, 470, 34), (150, 520, 26), (196, 548, 30), (166, 600, 22), (204, 640, 26)))+veg('morning', 'onion', 262, 690, 196, 6, 'happy', 'a', {'arm_l': 14})+sign(2, 48, 1.5)
def f4(): return full('03_stage_night')+sign(3, 126, 1.5)
def f5(): return scene('greenhouse', 'sky', 'back', 'mid', 'bed', 'front')+'<div style="position:absolute;inset:0;background:linear-gradient(rgba(58,32,124,.05),rgba(27,20,70,.55) 70%)"></div>'+pageimg('night_1', -26, 330, 170, -14)+pageimg('morning_2', 300, 300, 168, 13)+dev('07_combo_found', 74, 238, 278, -2)+pageimg('greenhouse_1', -20, 660, 196, -9)+pageimg('diary_unknown'.replace('diary_', ''), 286, 700, 160, 10)+sign(4, 48)
def f6(): return full('04_stage_greenhouse')+sign(5, 126, -1.5)
def f7(): return scene('night', 'sky', 'back', 'mid', 'bed', 'front')+'<div style="position:absolute;inset:0;background:linear-gradient(rgba(27,31,75,0) 30%,rgba(20,18,50,.62) 80%)"></div>'+dev('13_recording', 84, 206, 300, 3)+veg('night', 'beet', -22, 650, 216, -5, 'happy', 'a', {'arm_l': -18})+veg('night', 'pea', 262, 716, 190, 5, 'open', 'a')+sign(6, 48, -1.5, 380, 45)
FR = dict(zip(('01_plant_a_seed', '02_meet_the_band', '03_water', '04_night_soil', '05_secret_shows', '06_greenhouse', '07_film'), (f1, f2, f3, f4, f5, f6, f7)))
CSS = f'''@font-face{{font-family:Dyna;font-weight:700;src:url(file://{D}/fonts/DynaPuff_700Bold.ttf)}}@font-face{{font-family:Dyna;font-weight:600;src:url(file://{D}/fonts/DynaPuff_600SemiBold.ttf)}}*{{box-sizing:border-box;margin:0}}body{{width:440px;height:956px;overflow:hidden;position:relative;background:#A9DCF2}}
.sign{{position:absolute;background:#FFF6E6;border-radius:34px;padding:19px 18px 17px;text-align:center;color:#B0184F;box-shadow:0 7px 0 #E2C795,0 20px 30px rgba(30,14,20,.35)}}.sign p{{font:600 18.500px/1.25 Inter,-apple-system,sans-serif;color:#3B2320;margin-top:8px;letter-spacing:-.01em;text-wrap:balance}}.fit{{white-space:nowrap;letter-spacing:-.01em}}
.tag{{position:absolute;width:120px;text-align:center}}.tag b{{display:inline-block;font:700 16px/1 Dyna;color:#3B2320;background:#FFF6E6;border-radius:12px;padding:5px 10px 6px;box-shadow:0 3px 0 #D9BC88}}.tag i{{display:block;font:600 13.500px/1.2 Inter,sans-serif;color:#FFF6E6;margin-top:5px;text-shadow:0 1px 3px #2a1210,0 0 6px #2a1210}}'''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--allow-file-access-from-files']); pg = b.new_context(device_scale_factor=3, viewport=dict(width=440, height=956)).new_page()
    for L in ([o.lang] if o.lang else ['en', 'de']):
        d = f'{H}/{LOC[L]}'; os.makedirs(d, exist_ok=True)
        for n, f in FR.items():
            t = f'{H}/_frame.html'; open(t, 'w', encoding='utf8').write(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}</style><body>{f()}</body>'); pg.goto('file://'+t); pg.wait_for_timeout(400)
            pg.evaluate("document.querySelectorAll('.fit').forEach(e=>{let s=parseFloat(getComputedStyle(e).fontSize);while(e.scrollWidth>e.clientWidth&&s>24){s-=1;e.style.fontSize=s+'px'}})")
            im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); assert im.size == (1320, 2868)
            for old in (f'{d}/{n}.png', f'{d}/{n}.jpg'):
                if os.path.exists(old): os.remove(old)
            im.save(f'{d}/{n}.png') if o.png else im.save(f'{d}/{n}.jpg', quality=94, subsampling=0); print(LOC[L], n)
    b.close(); os.remove(f'{H}/_frame.html')
print('Still design reference, not a capture:', ', '.join(sorted(missing)) or 'nothing')
