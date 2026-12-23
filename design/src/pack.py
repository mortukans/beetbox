"""Seed packets and the Beetbox mark: paper built in HTML, portraits from the character layers."""
import asyncio, base64, io, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
import compose
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); FONT = os.path.abspath(A+'/../fonts/DynaPuff_700Bold.ttf')
b64 = lambda im: (lambda b: (im.save(b, 'PNG'), 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
# panel colour, darker tone, crop centre x,y and width on the canvas (pt), eyes, mouth, step pattern of the role
P = dict(beet=('#FFD35C', '#F2AE2E', 80, 114, 124, 'open', 'a', '10001000'), pea=('#FF9E86', '#F0745C', 80, 134, 146, 'open', 'a', '11111111'), carrot=('#4DBFA8', '#2A957F', 84, 96, 112, 'open', 'smile', '10010010'), onion=('#8F82E8', '#6A5ACD', 80, 124, 126, 'open', 'o', '10000110'),
         corn=('#E45C92', '#BE2C67', 82, 110, 124, 'open', 'a', '10110101'), aubergine=('#CDEB84', '#9CCB4C', 84, 112, 122, 'half', 'smile', '11110000'), chili=('#86D3F2', '#4FAEDB', 82, 104, 124, 'open', 'smile', '01101100'), mushroom=('#FFAE5C', '#F2852B', 80, 112, 136, 'open', 'a', '00100101'))
def html(c):
    if c == 'back': pan, dk = '#B6E36A', '#7FBF45'; art = '<svg style="position:absolute;left:21px;top:34px" width="44" height="44" viewBox="0 0 24 24">'+open(A+'/icons/garden.svg').read().split('>',1)[1].replace('#000','#FFF6E6'); dots = '10101010'
    else:
        pan, dk, cx, cy, w, e, m, dots = P[c]; im = compose.pose('morning', c, e, m); R = compose.RES; h = w*1.12; im = im.crop((round((cx+30-w/2)*R), round((cy+30-h/2)*R), round((cx+30+w/2)*R), round((cy+30+h/2)*R))); art = f'<img class="art" src="{b64(im)}">'
    rays = ''.join(f'<i style="transform:rotate({k*22.5}deg)"></i>' for k in range(16)); seq = ''.join(f'<b class="{"on" if d == "1" else ""}"></b>' for d in dots)
    return f'''<div class="p"><div class="paper"><div class="crimp"></div><div class="hole"></div><div class="panel" style="background:radial-gradient(circle at 50% 46%,{pan},{dk})"><div class="rays">{rays}</div></div>{art}<div class="seq" style="background:{dk}">{seq}</div><div class="sh"></div></div></div>'''
CSS = '''*{margin:0;box-sizing:border-box}body{background:transparent}.p{width:92px;height:124px;padding:2px 3px 4px}
.paper{position:relative;width:86px;height:118px;border-radius:5px;background:linear-gradient(100deg,#FFFAEE,#FFF1D8 60%,#F3DFBB);box-shadow:0 1.5px 2.5px rgba(59,35,32,.42),inset 0 0 0 .6px rgba(120,80,50,.25);overflow:hidden}
.crimp{position:absolute;inset:0 0 auto;height:11px;background:repeating-linear-gradient(90deg,rgba(120,80,50,.20) 0 1.1px,rgba(255,255,255,.55) 1.1px 2.4px,transparent 2.4px 3.4px);border-bottom:.8px solid rgba(120,80,50,.35)}
.hole{position:absolute;left:39px;top:3px;width:8px;height:5px;border-radius:3px;background:rgba(59,35,32,.42);display:none}
.panel{position:absolute;left:4px;right:4px;top:15px;bottom:17px;border-radius:9px;overflow:hidden;box-shadow:inset 0 0 0 1px rgba(255,255,255,.45),inset 0 -8px 12px rgba(0,0,0,.10)}
.rays{position:absolute;left:39px;top:42px}.rays i{position:absolute;left:-7px;top:-90px;width:14px;height:90px;transform-origin:50% 100%;background:linear-gradient(rgba(255,255,255,.34),rgba(255,255,255,.05));clip-path:polygon(0 0,100% 0,50% 100%)}
.art{position:absolute;left:1px;top:7px;width:84px;filter:drop-shadow(0 1.4px 1.6px rgba(59,35,32,.35));-webkit-mask:linear-gradient(#000 0 0);clip-path:inset(0 0 0 0)}
.seq{position:absolute;left:4px;right:4px;bottom:4px;height:14px;border-radius:7px;display:flex;align-items:center;justify-content:space-between;padding:0 6px;box-shadow:0 -1px 0 rgba(255,255,255,.35) inset}.seq b{width:5px;height:5px;border-radius:3px;background:rgba(255,255,255,.36)}.seq b.on{background:#FFF9EA;box-shadow:0 .6px 1px rgba(0,0,0,.35);transform:scale(1.35)}
.sh{position:absolute;inset:0;background:linear-gradient(105deg,rgba(255,255,255,.34) 0,transparent 16%,transparent 78%,rgba(90,50,30,.16) 100%)}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); c = await b.new_context(device_scale_factor=4, viewport=dict(width=92, height=124)); pg = await c.new_page()
        for k in list(P)+['back']: await pg.set_content(f'<style>{CSS}</style>{html(k)}'); await pg.wait_for_timeout(120); await pg.screenshot(path=f'{A}/packet_{k}.png', omit_background=True)
        im = compose.pose('morning', 'beet', 'open', 'a'); R = compose.RES; im = im.crop((22*R, 34*R, 198*R, 234*R)); f = base64.b64encode(open(FONT, 'rb').read()).decode()
        await pg.set_viewport_size(dict(width=118, height=34)); await pg.set_content(f'''<style>@font-face{{font-family:D;src:url(data:font/ttf;base64,{f})}}*{{margin:0}}body{{background:transparent}}.m{{margin:2px;width:114px;height:28px;border-radius:15px;background:#FFF6E6;box-shadow:0 1px 2.5px rgba(27,20,40,.4);position:relative}}.m img{{position:absolute;left:2px;bottom:1px;height:31px}}.m span{{position:absolute;left:34px;top:3.4px;font:700 17.5px D;color:#B0184F}}</style><div class="m"><img src="{b64(im)}"><span>Beetbox</span></div>'''); await pg.wait_for_timeout(300); await pg.screenshot(path=f'{A}/beetbox_mark.png', omit_background=True); await b.close()
asyncio.run(main())
