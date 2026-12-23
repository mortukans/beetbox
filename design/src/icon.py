"""App icon: puts the raw 3D renders on their backgrounds. Three concepts, dark and tinted version of the chosen one."""
import os, sys; import numpy as np
from PIL import Image, ImageFilter
R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bbx/icon'; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); N = 1024
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
def bg(c1, c2, ray, amt, cx=512, cy=560, n=18, ring=None):
    Y, X = np.mgrid[0:N, 0:N]; d = np.hypot(X-cx, Y-cy)/760; a = np.arctan2(Y-cy, X-cx); im = rgb(c1)*(1-np.clip(d, 0, 1)[..., None])+rgb(c2)*np.clip(d, 0, 1)[..., None]; s = np.clip((np.sin(a*n)+.12)*9, 0, 1)*np.clip(d*2.2-.35, 0, 1)*amt; im = im*(1-s[..., None])+rgb(ray)*s[..., None]
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA')
def put(b, name, shadow='#7A1030', dy=0, scale=1.0, glow=None):
    p = Image.open(f'{R}/{name}.png').convert('RGBA'); w = round(N*scale); p = p.resize((w, w), Image.LANCZOS); x = (N-w)//2; al = Image.new('L', (N, N)); al.paste(p.getchannel('A'), (x, dy+(N-w)))
    if glow: g = Image.new('RGBA', (N, N), tuple(int(v) for v in rgb(glow))+(0,)); g.putalpha(al.filter(ImageFilter.GaussianBlur(46)).point(lambda v: int(v*.75))); b.alpha_composite(g)
    s = Image.new('RGBA', (N, N), tuple(int(v) for v in rgb(shadow))+(0,)); s.putalpha(al.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v*.38))); b.alpha_composite(s, (0, 14)); l = Image.new('RGBA', (N, N)); l.paste(p, (x, dy+(N-w))); b.alpha_composite(l); return b.convert('RGB')
A_ = put(bg('#FFE27A', '#FFB21C', '#FFF2B8', .75), 'beet_day', '#8A3A10'); B_ = put(bg('#8FE3D0', '#2A9D8F', '#C9F6EA', .55), 'pea_day', '#0E4A40', dy=-40); C_ = put(bg('#7FD6F7', '#2F86D6', '#C6F0FF', .55), 'chili_day', '#12385E')
D_ = put(bg('#2E3A8C', '#10133A', '#4654B0', .5), 'beet_night', '#05061C', glow='#FF5C93')
a = f'{H}/assets/'; A_.save(a+'AppIcon-1024.png'); D_.save(a+'AppIcon-1024-dark.png')
t = np.asarray(put(Image.new('RGBA', (N, N), (12, 12, 14, 255)), 'beet_day', '#000000').convert('L')).astype(float); t = np.clip((t-10)*1.45, 0, 255).astype(np.uint8); Image.merge('RGB', [Image.fromarray(t)]*3).save(a+'AppIcon-1024-tinted.png')
q = H+'/icon_alternatives/'; os.makedirs(q, exist_ok=True); A_.save(q+'A_beet_sings_CHOSEN.png'); B_.save(q+'B_pea_trio.png'); C_.save(q+'C_chili.png')
S = Image.new('RGB', (1500, 460), '#888'); m = Image.new('L', (N, N)); from PIL import ImageDraw; ImageDraw.Draw(m).rounded_rectangle((0, 0, N-1, N-1), 230, fill=255)
for i, im in enumerate((A_, B_, C_, D_, Image.open(a+'AppIcon-1024-tinted.png'))): S.paste(im.resize((280, 280), Image.LANCZOS), (10+298*i, 10), m.resize((280, 280))); S.paste(im.resize((60, 60), Image.LANCZOS), (120+298*i, 330), m.resize((60, 60)))
S.save('/tmp/bbx/icons_sheet.png')
