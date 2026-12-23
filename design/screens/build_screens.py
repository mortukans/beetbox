#!/usr/bin/env python3
"""Builds every design screen from the real assets and the app's own texts. usage: build_screens.py [lang] [names,...] [outdir]
Texts come from ios/tools/strings_*.txt, so a changed string changes the reference too."""
import asyncio, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../src')
from PIL import Image
import stage, art
from playwright.async_api import async_playwright
LG = sys.argv[1] if len(sys.argv) > 1 else 'en'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None; OUT = sys.argv[3] if len(sys.argv) > 3 else H+'/png'
TX = {}
for f in ('strings_1.txt', 'strings_2.txt', 'strings_plural.txt'):
    for l in open(f'{H}/../../ios/tools/{f}', encoding='utf8'):
        c = [x.strip() for x in l.split('¦')]
        if len(c) >= 7: TX[c[0]] = dict(de=c[1], fr=c[2], es=c[3], lv=c[4], pl=c[5], pt=c[6])
def t(k, *a):
    s = k if LG == 'en' else TX.get(k, {}).get(LG) or print('no text:', k) or k
    s = re.sub(r'%(\d)\$(@|lld)', lambda m: str(a[int(m.group(1))-1]), s); it = iter(a); return re.sub(r'%(@|lld)', lambda m: str(next(it)), s)
PR = dict(en=('$14.99', '$2.99', '$29.99'), de=('14,99 €', '2,99 €', '29,99 €')).get(LG, ('$14.99', '$2.99', '$29.99')); A = '../../assets/'
def ic(n, s=24): return f'<svg class="ic" width="{s}" height="{s}" viewBox="0 0 24 24">'+open(f'{H}/../assets/icons/{n}.svg').read().split('>', 1)[1].replace('#000', 'currentColor').strip()
def rb(n, s=44, st=''): return f'<div class="rb" style="width:{s}px;height:{s}px;{st}">{ic(n, round(s*.52))}</div>'
def sb(w=''): return f'<div class="sb {w}"><span class="t">9:41</span><i class="isl"></i><span class="r"><svg width="18" height="12" fill="currentColor"><rect y="8" width="3" height="4" rx="1"/><rect x="5" y="5.5" width="3" height="6.5" rx="1"/><rect x="10" y="3" width="3" height="9" rx="1"/><rect x="15" width="3" height="12" rx="1"/></svg><svg width="26" height="13"><rect x=".6" y=".6" width="21.8" height="11.8" rx="3.6" fill="none" stroke="currentColor" opacity=".45"/><rect x="2.2" y="2.2" width="18.6" height="8.6" rx="2.2" fill="currentColor"/><path d="M24 4.5v4c1-.3 1.5-1 1.5-2s-.5-1.700-1.500-2z" fill="currentColor" opacity=".5"/></svg></span></div><div class="home {w}"></div>'
ROLES = ['beet', 'pea', 'carrot', 'onion', 'corn', 'aubergine', 'chili', 'mushroom']
NAME = dict(beet='Beet', pea='Peas', carrot='Carrot', onion='Onion', corn='Corn', aubergine='Aubergine', chili='Chili', mushroom='Mushroom'); GN = dict(morning='Morning Bed', night='Night Soil', greenhouse='Greenhouse')
def shot(name, g, chars, px=3, **k):
    os.makedirs(H+'/img', exist_ok=True); p = f'{H}/img/{name}.jpg'
    if not os.path.exists(p) or 'fresh' in sys.argv: im = stage.scene(g, chars, px, **k); (extra[name](im, px) if name in extra else im).convert('RGB').save(p, quality=93, subsampling=0)
    return f'<img class="full" src="../img/{name}.jpg">'
def sprite(im, px, n, x, y, w, rot=0, op=1, add=False):
    s = Image.open(f'{H}/../assets/particles/{n}.png' if n.startswith('fx') else f'{H}/../assets/{n}.png').convert('RGBA'); s = s.resize((round(w*px), round(w*px*s.height/s.width)), Image.LANCZOS)
    if rot: s = s.rotate(-rot, Image.BICUBIC, expand=True)
    if op < 1: s.putalpha(s.getchannel('A').point(lambda v: int(v*op)))
    X, Y = round(x*px-s.width/2), round(y*px-s.height/2); l = Image.new('RGBA', im.size); l.paste(s, (X, Y)); im.alpha_composite(l); return im
def tint(im, px, n, x, y, w, col, rot=0, op=1):
    from PIL import ImageChops
    s = Image.open(f'{H}/../assets/particles/{n}.png').convert('RGBA'); a = s.getchannel('A'); s = ImageChops.multiply(s.convert('RGB'), Image.new('RGB', s.size, col)).convert('RGBA'); s.putalpha(a.point(lambda v: int(v*op))); s = s.resize((round(w*px),)*2, Image.LANCZOS).rotate(-rot, Image.BICUBIC, expand=True); l = Image.new('RGBA', im.size); l.paste(s, (round(x*px-s.width/2), round(y*px-s.height/2))); im.alpha_composite(l); return im
def air(im, px, seed, n, size, op):
    import random; r = random.Random(seed)
    for _ in range(n): sprite(im, px, 'fx_firefly', r.uniform(8, 394), r.uniform(200, 600), size*r.uniform(.7, 1.4), op=op*r.uniform(.5, 1))
    return im
def notes(im, px, L):
    for i, (x, y, w, c, r) in enumerate(L): tint(im, px, f'fx_note_{i % 4+1}', x, y, w, c, r)
    return im
def x_morning(im, px): return notes(im, px, [(148, 306, 22, '#FFFFFF', -12), (306, 300, 22, '#FFFFFF', 10), (30, 420, 24, '#FFD79A', -14), (262, 452, 26, '#FF9CBF', 14), (382, 470, 22, '#D6FF9A', 8)])
def x_night(im, px): return notes(air(im, px, 3, 20, 15, .95), px, [(112, 278, 22, '#B6F06A', -10), (300, 300, 22, '#FFE58A', 12), (136, 462, 24, '#FFB45C', -12), (374, 452, 24, '#FFE0B0', 12)])
def x_gh(im, px): return notes(air(im, px, 5, 12, 10, .6), px, [(28, 268, 24, '#FFF08A', -12), (300, 268, 22, '#FFB0E8', 10), (142, 452, 22, '#9CF7EA', -8), (258, 440, 24, '#FFE0A0', 12)])
def rays(im, px):
    lay = Image.new('RGBA', im.size)
    for i in range(10): r = Image.open(f'{H}/../assets/particles/fx_ray.png').convert('RGBA').resize((round(78*px), round(430*px)), Image.LANCZOS); c = Image.new('RGBA', (round(900*px),)*2); c.paste(r, (round(411*px), round(20*px))); c = c.rotate(-i*36-12, Image.BICUBIC); lay.alpha_composite(c, (0, 0), (round(249*px), round(-50*px)+round(0), 0, 0)) if False else lay.paste(Image.alpha_composite(lay.crop((0, round(20*px), im.width, im.height)), c.crop((round(249*px), 0, round(249*px)+im.width, im.height-round(20*px)))), (0, round(20*px)))
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v*.62))); im.alpha_composite(lay); return im
def x_water(im, px):
    sprite(im, px, 'watering_can', 236, 236, 150, 24)
    import random; r = random.Random(4)
    for i in range(24): k = r.random(); sprite(im, px, 'fx_drop', 306+r.uniform(-30, 34)*(.4+k), 262+k*190, 13, 8, 1-k*.4)
    return im
def x_combo(im, px):
    import random; r = random.Random(9); air(im, px, 8, 26, 16, 1)
    for i in range(16): sprite(im, px, 'fx_spark', r.uniform(20, 380), r.uniform(230, 560), r.uniform(16, 34))
    return notes(im, px, [(40, 262, 26, '#FFF08A', -12), (196, 250, 24, '#FFB0D0', 10), (362, 268, 26, '#BFF3E6', 14)])
extra = dict(morning=x_morning, night=x_night, greenhouse=x_gh, water=x_water, combo=x_combo, rec=x_night)
def tray(planted=(), locked=()): return '<div class="tray">'+''.join(f'<div class="{"pl" if r in planted else "lk" if r in locked else ""}"><img src="{A}packet_{r}.png">'+(f'<i class="bdg">{ic("done" if r in planted else "lock", 14)}</i>' if r in planted or r in locked else '')+'</div>' for r in ROLES)+'</div>'
def tools(off=False): o = 'opacity:.5;' if off else ''; return f'<div class="tools">{rb("shake", 50)}{rb("water", 60, "background:var(--sprout);color:var(--soil);"+o)}{rb("mixes", 50, o)}{rb("trash", 50, o)}</div>'
def bar(g, rec=True): return f'<div class="stagebar">{rb("garden")}<span class="d">{t(GN[g])}</span>{rb("record", 44, "background:var(--beet);color:#fff;"+("" if rec else "opacity:.5"))}</div>'
def stg(name, g, chars, more='', planted=None, locked=(), **k): return shot(name, g, chars, **k)+sb('w')+bar(g, bool(chars))+more+tools(not chars)+tray(planted if planted is not None else [c['id'] for c in chars.values()], locked)
B = art.BAND
def tabs(on): return '<div class="tabbar">'+''.join(f'<div class="{"on" if k == on else ""}">{ic(i, 26)}{t(n)}</div>' for k, i, n in (('g', 'garden', 'Gardens'), ('m', 'mixes', 'My mixes'), ('d', 'diary', 'Diary'), ('s', 'settings', 'Settings')))+'</div>'
AD = '<div class="adslot"><div><b>Ad</b>Test ad. AdMob banner 320 x 50</div></div>'
def faces(rs, s=26): return f'<div class="faces" style="font-size:{s}px">'+''.join(f'<img src="{A}seed_{r}.png" width="{s}" height="{s}">' for r in rs)+'</div>'
def gcard(g, mood, badge=''): return f'<div class="gcard"><img src="{A}garden_card_{g}.png"><div class="sh"></div><div class="w"><div class="d">{t(GN[g])}</div><p>{t(mood)}</p></div>{badge}</div>'
def gardens(): return sb()+f'<div class="page"><div class="h1" style="margin-bottom:18px">{t("Where to today?")}</div>'+gcard('morning', 'Sunny funk')+gcard('night', 'Slow beats by moonlight', f'<div class="pill">{ic("unlock", 16)}{t("%lld of 8 free", 5)}</div>')+gcard('greenhouse', 'Dreamy synths under glass', f'<div class="pill">{ic("lock", 16)}{t("Locked")}</div>')+'</div>'+tabs('g')
def mixrow(n, g, rs, d): return f'<div class="card" style="display:flex;gap:14px;align-items:center;padding:12px;margin-bottom:18px"><div style="position:relative;width:72px;height:72px;border-radius:18px;overflow:hidden;flex:none"><img src="{A}garden_card_{g}.png" style="height:72px;margin-left:-29px"><div class="abs" style="left:18px;top:18px">{rb("play", 36, "background:var(--cream);color:var(--soil)")}</div></div><div style="flex:1;min-width:0"><div class="d" style="font-size:18px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{t(n)}</div>{faces(rs)}<div class="sub" style="font-size:12px">{d}</div></div><div style="color:var(--soft);font-weight:800;letter-spacing:2px;width:30px;font-size:20px;line-height:1">•••</div></div>'
DT = dict(en=('Dec 23, 2026', 'Dec 21, 2026', 'Dec 17, 2026', 'December 17, 2026'), de=('23.12.2026', '21.12.2026', '17.12.2026', '17. Dezember 2026')).get(LG, ('Dec 23, 2026', 'Dec 21, 2026', 'Dec 17, 2026', 'December 17, 2026'))
rl = lambda g: [B[g][i]['id'] for i in range(7)]
def mixes(): return sb()+f'<div class="page"><div class="h1" style="margin-bottom:18px">{t("My mixes")}</div>'+mixrow('Sunday breakfast', 'morning', rl('morning'), DT[0])+mixrow('Rain on the shed', 'night', ['pea', 'onion', 'carrot', 'beet', 'mushroom'], DT[1])+mixrow('Tomatoes in space', 'greenhouse', rl('greenhouse'), DT[2])+f'<div class="sub" style="font-size:13px;text-align:center">{t("%lld free spots left", 0) if "%lld free spots left" in TX else "0 free spots left"}</div></div>'+AD+tabs('m')
CN = dict(morning_1='First light', morning_2='Onion soup', night_1='Moon pod', greenhouse_1='Warm glass')
def diary():
    s = sb()+f'<div class="page"><div class="h1">{t("Garden diary")}</div><div class="sub" style="margin:8px 0 4px">{t("%lld of 9 pages found", 4)}</div>'
    for g in GN: s += f'<div class="d" style="font-size:20px;font-weight:600;margin:12px 0 10px">{t(GN[g])}</div><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">'+''.join(f'<div style="text-align:center"><img src="{A}diary_{f"{g}_{i}" if f"{g}_{i}" in CN else "unknown"}.png" style="width:112px;display:block;filter:drop-shadow(0 2px 3px rgba(59,35,32,.22))"><div class="d" style="font-size:14px;font-weight:500;margin-top:5px;{"" if f"{g}_{i}" in CN else "color:var(--soft)"}">{t(CN[f"{g}_{i}"]) if f"{g}_{i}" in CN else "?"}</div></div>' for i in (1, 2, 3))+'</div>'
    return s+'</div>'+AD+tabs('d')
def sheet(under, body, h): return under+f'<div class="dim"></div><div class="sheet" style="height:{h}px">{body}</div><div class="home" style="z-index:9"></div>'
def paywall():
    ben = ''.join(f'<div style="display:flex;gap:14px;align-items:center;font-weight:500;margin-bottom:10px"><span style="color:var(--leaf)">{ic(i)}</span>{t(x)}</div>' for i, x in (('garden', 'Greenhouse and all of Night Soil'), ('mixes', 'As many mixes as you like'), ('audio', 'Every mix as a song file'), ('video', 'Films without the Beetbox mark'), ('ad', 'No ads')))
    def plan(n, p, note, on): return f'<div class="card" style="border-radius:20px;min-height:60px;display:flex;align-items:center;gap:12px;padding:8px 16px;margin-bottom:12px;{"outline:2.5px solid var(--beet);outline-offset:-1px" if on else ""}"><i style="width:24px;height:24px;border-radius:50%;border:{"7px solid var(--beet)" if on else "2px solid var(--line)"};flex:none"></i><div style="flex:1"><div class="d" style="font-size:17px;font-weight:600">{t(n)}</div>{f"<div class=sub style=font-size:13px>{note}</div>" if note else ""}</div><b style="font-weight:600">{p}</b></div>'
    return f'<img src="{A}paywall_band.png" class="abs" style="left:0;top:0;width:402px;height:250px"><div class="abs" style="left:0;top:190px;width:402px;height:60px;background:linear-gradient(transparent,var(--canvas))"></div>'+sb('w').replace('class="home w"', 'class="home"')+f'<div class="abs" style="right:16px;top:65px;z-index:9">{rb("close")}</div><div class="abs" style="left:20px;right:20px;top:246px"><div class="h1" style="margin-bottom:14px">{t("The whole garden")}</div>{ben}<div style="height:6px"></div>'+plan('Yearly', t('%@ per year', PR[0]), t('%lld days free first', 7), 1)+plan('Monthly', t('%@ per month', PR[1]), '', 0)+plan('Lifetime', t('%@ once', PR[2]), '', 0)+f'<div class="btn" style="margin-top:6px">{t("Start %lld days free", 7)}</div><div style="font-size:13px;text-align:center;margin-top:9px;line-height:1.3">'+t('Free for %lld days, then %@ per year. Renews until cancelled. Cancel any time in your Apple account.', 7, PR[0])+f'</div><div style="display:flex;justify-content:center;gap:34px;color:var(--link);font-weight:600;font-size:15px;margin-top:10px"><span>{t("Restore")}</span><span>{t("Terms")}</span><span>{t("Privacy")}</span></div></div>'
def settings():
    def grp(n, r): return f'<div class="d" style="font-size:16px;font-weight:600;color:var(--soft);margin:18px 0 8px 4px">{t(n)}</div><div class="card">{r}</div>'
    sw = lambda i, n, on=1: f'<div class="row">{ic(i)}<span>{t(n)}</span><i class="sw {"" if on else "no"}"></i></div>'; ln = lambda i, n: f'<div class="row">{ic(i)}<span>{t(n)}</span><b style="color:var(--soft)">{ic("chevron", 16)}</b></div>'
    return sb()+f'<div class="page"><div class="h1" style="margin-bottom:18px">{t("Settings")}</div><div style="background:var(--corn);color:var(--soil);border-radius:24px;height:84px;display:flex;align-items:center;gap:14px;padding:0 16px"><img src="{A}seed_beet.png" width="48"><div style="flex:1"><div class="d" style="font-size:20px;font-weight:700">Beetbox Pro</div><div style="font-size:13px;font-weight:500">{t("All gardens, all mixes, no ads")}</div></div>{ic("chevron", 18)}</div>'+grp('Sound', sw('mute', 'Follow the silent switch', 0)+sw('audio', 'Play along with other apps', 0)+sw('volume', 'Garden sounds'))+grp('Feel', sw('shake', 'Vibration')+sw('garden', 'Move the garden when tilted'))+grp('About', ln('grownup', 'Change the age answer')+ln('privacy', 'Privacy policy')+ln('terms', 'Terms')+ln('restore', 'Restore purchases'))+'</div>'+tabs('s')
def msg(pic, ti, tx, bt): return f'<div style="text-align:center;padding:0 24px"><img src="{A}{pic}.png" style="width:280px;height:240px;object-fit:contain"><div class="d" style="font-size:24px;font-weight:700;margin-top:14px">{t(ti)}</div><div class="sub" style="margin:12px 0 22px">{t(tx)}</div><div class="btn" style="width:300px;margin:0 auto">{t(bt)}</div></div>'
def act(i, n, on=0): return f'<div style="width:62px;text-align:center;font-size:11px;font-weight:600"><div style="display:flex;justify-content:center;margin-bottom:3px">{rb(i, 44, "background:var(--beet);color:#fff" if on else "background:var(--sunken)")}</div>{t(n)}</div>'
def solo():
    ch = {k: dict(v, dim=k != 5) for k, v in B['morning'].items()}; ch[5]['glow'] = .8
    return stg('solo', 'morning', ch, f'<div class="abs" style="left:63px;top:446px;display:flex;gap:6px;padding:8px;background:var(--surface);border-radius:26px;box-shadow:0 6px 16px rgba(59,35,32,.4)">{act("next", "Next tune")}{act("solo", "All", 1)}{act("mute", "Hide")}{act("harvest", "Harvest")}</div>')
def wheel():
    ys = [2005, 2006, 2007, 2008, 2009, 2010, 2011]; s = ''
    for i, y in enumerate(['2012', '2011', '– – – –', '', '']): pass
    rows = ['', '', '– – – –', '2026', '2025']; return '<div class="card" style="height:210px;position:relative;overflow:hidden"><div class="abs" style="left:10px;right:10px;top:86px;height:38px;border-radius:10px;background:var(--sunken)"></div>'+''.join(f'<div class="d abs" style="left:0;right:0;top:{86+(i-2)*38}px;line-height:38px;font-size:{24-abs(i-2)*2}px;font-weight:600;opacity:{1-abs(i-2)*.38}">{r}</div>' for i, r in enumerate(rows))+'</div>'
def S():
    m, n, g = B['morning'], B['night'], B['greenhouse']; free5 = ('aubergine', 'chili', 'mushroom')
    return {
 '01_first_seed': lambda: stg('empty', 'morning', {}, f'<div class="hint">{t("Tap a seed packet")}</div><div class="abs" style="left:4px;top:768px;width:58px;height:78px;border-radius:12px;border:3px solid var(--sprout)"></div>'),
 '02_stage_morning': lambda: stg('morning', 'morning', m, glow=.35), '03_stage_night': lambda: stg('night', 'night', n, glow=.4), '04_stage_greenhouse': lambda: stg('greenhouse', 'greenhouse', g, glow=.45),
 '05_stage_solo': solo, '06_stage_water': lambda: stg('water', 'morning', {k: dict(v, eyes='closed', mouth='m', sy=.86, sx=1.07, hop=0, tilt=(-2, 2)[k % 2]) for k, v in m.items() if k != 6}),
 '07_combo_found': lambda: stg('combo', 'greenhouse', {k: dict(v, eyes='happy', mouth='a', hop=13, tilt=(9, -9)[k % 2]) for k, v in g.items()}, f'<div class="card abs" style="left:20px;right:20px;top:117px;padding:12px;display:flex;gap:14px;align-items:center"><img src="{A}diary_greenhouse_1.png" width="58" height="74"><div><div style="font-size:13px;font-weight:600;color:var(--link)">{t("New page in your diary")}</div><div class="d" style="font-size:21px;font-weight:700">{t("Warm glass")}</div></div></div>', back=rays, glow=.9),
 '08_gardens': gardens, '09_my_mixes': mixes, '10_diary': diary,
 '11_diary_page': lambda: sheet(diary(), f'<img src="{A}diary_morning_1.png" style="height:210px"><div class="h2" style="margin:12px 0 10px">{t("First light")}</div><div style="font-size:17px">{dict(en="Beet, Carrot, and Corn", de="Rote Bete, Karotte und Mais").get(LG, "")}</div><div class="sub" style="font-size:13px;margin:12px 0 18px">{t("Found on %@", DT[3])}</div><div class="btn">{t("Hear it again")}</div>', 474),
 '12_record_sheet': lambda: sheet(stg('morning', 'morning', m, glow=.35), f'<div class="h2">{t("Record the band")}</div><div class="sub" style="margin:14px 0 18px">{t("It starts on the next bar. Keep playing, everything you do is part of it.")}</div><div style="display:flex;gap:10px;margin-bottom:18px">'+''.join(f'<div class="d" style="flex:1;height:54px;border-radius:18px;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:600;background:{"var(--beet);color:#fff" if s == 30 else "var(--surface)"}">{t("%lld s", s)}</div>' for s in (30, 45, 60))+f'</div><div class="btn" style="margin-bottom:23px">{ic("video")}{t("Record a film")}</div><div class="btn plain">{ic("audio")}{t("Only the sound")}</div>', 444),
 '13_recording': lambda: shot('rec', 'night', n, glow=.4)+f'<img class="abs" src="{A}beetbox_mark.png" style="left:16px;top:63px;height:34px"><div class="abs d" style="right:16px;top:61px;width:52px;height:52px;border-radius:50%;background:rgba(59,35,32,.6);color:var(--cream);font-size:17px;font-weight:700;display:flex;align-items:center;justify-content:center"><svg class="abs" style="inset:0" width="52" height="52"><circle cx="26" cy="26" r="21" fill="none" stroke="#FFF6E6" stroke-opacity=".35" stroke-width="4"/><circle cx="26" cy="26" r="21" fill="none" stroke="#FFC933" stroke-width="4" stroke-linecap="round" stroke-dasharray="82 132" transform="rotate(-90 26 26)"/></svg>11</div>',
 '14_film_ready': lambda: sheet(stg('night', 'night', n, glow=.4), f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px"><div class="h2">{t("Your film")}</div>{rb("close")}</div><div style="position:relative;width:193px;height:420px;margin:0 auto 18px;border-radius:24px;overflow:hidden"><img src="../img/rec.jpg" style="width:193px;height:420px"><div class="abs" style="left:66px;top:180px">{rb("play", 60, "background:rgba(255,246,230,.92);color:var(--soil)")}</div></div><div class="btn" style="margin-bottom:21px">{ic("share")}{t("Share the film")}</div><div class="btn plain">{ic("lock")}{t("Make a song file")}</div>', 730),
 '15_age_question': lambda: sb()+f'<div class="page" style="text-align:center"><div style="height:140px"></div><div class="d" style="font-size:30px;font-weight:700">{t("When were you born?")}</div><div class="sub" style="margin:16px 0">{t("Turn the wheel to your year. Beetbox remembers only an age group, not the year.")}</div>{wheel()}<div class="btn off abs" style="bottom:50px;left:0">{t("Continue")}</div></div>',
 '16_grown_up_check': lambda: sb()+f'<div class="abs" style="right:20px;top:66px">{rb("close")}</div><div class="page" style="text-align:center;top:150px"><div style="color:var(--beet);display:flex;justify-content:center">{ic("grownup", 56)}</div><div class="d" style="font-size:28px;font-weight:700;margin:14px 0 14px">{t("Ask a grown-up")}</div><div class="sub">{t("This part is for grown-ups. Solve the sum to go on.")}</div><div class="d" style="display:flex;gap:12px;justify-content:center;align-items:center;font-size:34px;font-weight:700;margin:18px 0 26px">7 × 14 =<div style="width:120px;height:64px;border-radius:18px;background:var(--sunken);line-height:64px">98</div></div><div class="btn">{t("Continue")}</div></div>',
 '17_paywall': paywall, '18_settings': settings,
 '19_visit_greenhouse': lambda: sheet(gardens(), f'<img src="{A}garden_card_greenhouse.png" style="width:362px;height:170px;object-fit:cover;border-radius:24px"><div class="h2" style="margin:14px 0 12px">{t("Visit the Greenhouse")}</div><div class="sub" style="margin-bottom:18px">{t("Watch one ad and the door stays open for 24 hours. With Pro it is always open.")}</div><div class="btn leaf" style="margin-bottom:21px">{ic("ad")}{t("Watch an ad for 24 hours")}</div><div class="btn plain">{ic("star")}{t("See Pro")}</div>', 540),
 '20_save_mix': lambda: sheet(stg('morning', 'morning', m, glow=.35), f'<div class="h2" style="margin-bottom:14px">{t("Save this mix")}</div><div style="display:flex;justify-content:center">{faces(rl("morning"), 40)}</div><div class="d" style="background:var(--sunken);border-radius:18px;height:56px;line-height:56px;margin:16px 0;font-size:20px;font-weight:600">{t("Sunday breakfast")}</div><div class="btn">{t("Save")}</div>', 400),
 '21_empty_mixes': lambda: sb()+f'<div class="page"><div class="h1" style="margin-bottom:44px">{t("My mixes")}</div>{msg("empty_mixes", "No mixes yet", "Plant a band you like and save it with the basket button.", "Go to the gardens")}</div>'+tabs('m'),
 '22_garden_quiet': lambda: shot('empty', 'morning', {})+sb('w')+bar('morning', False)+f'<div class="card abs" style="left:46px;width:310px;top:117px;padding:20px;text-align:center"><div class="d" style="font-size:20px;font-weight:700">{t("This garden stayed quiet")}</div><div class="sub" style="margin:8px 0 14px">{t("The sounds could not be opened.")}</div><div class="btn">{t("Try again")}</div></div><div style="opacity:.5">{tools(True)}{tray()}</div>',
 '23_night_free': lambda: stg('nightfree', 'night', {4: n[4], 5: n[5], 6: n[6]}, locked=free5),
}
DARK = ['08_gardens', '09_my_mixes', '10_diary', '17_paywall']
async def main():
    s = S(); jobs = [(k, '') for k in s]+[(k, 'dark') for k in DARK]; os.makedirs(OUT, exist_ok=True); hd = H+'/html'+('' if LG == 'en' else '_'+LG); os.makedirs(hd, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files']); c = await b.new_context(device_scale_factor=3, viewport=dict(width=402, height=874)); pg = await c.new_page()
        for k, d in jobs:
            n = k+('_dark' if d else '')
            if ONLY and n not in ONLY and k not in ONLY: continue
            open(f'{hd}/{n}.html', 'w', encoding='utf8').write(f'<!DOCTYPE html><html lang="{LG}"><meta charset="utf-8"><link rel="stylesheet" href="../ui.css"><body class="{d}">{s[k]()}</body></html>'); await pg.goto(f'file://{hd}/{n}.html'); await pg.wait_for_timeout(250); await pg.screenshot(path=f'{OUT}/{n}.png'); print(n, flush=True)
        await b.close()
if __name__ == '__main__': asyncio.run(main())
