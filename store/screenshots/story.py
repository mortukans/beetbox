"""App Store story screenshots for Beetbox: real app captures in device frames, captions, and the game's own art.
   python -I store/screenshots/story.py <iphone captures dir> <ipad captures dir>
Writes store/screenshots/story-iphone/ (1320x2868) and story-ipad/ (2064x2752), PNG without alpha."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from scipy import ndimage

H_ = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(H_, '..', '..'))
A = os.path.join(ROOT, 'design', 'assets')
F7 = os.path.join(ROOT, 'design', 'fonts', 'DynaPuff_700Bold.ttf')
F6 = os.path.join(ROOT, 'design', 'fonts', 'DynaPuff_600SemiBold.ttf')
CAP_IPHONE, CAP_IPAD = sys.argv[1], sys.argv[2]

CREAM = (255, 246, 230); INK = (59, 35, 32); BEET = (176, 24, 79); NIGHT = (27, 31, 75); WHITE = (255, 255, 255)

def font(path, size): return ImageFont.truetype(path, size)
def art(name, h=None, w=None):
    im = Image.open(os.path.join(A, name)).convert('RGBA')
    if h: im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    elif w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    return im

def gradient(size, top, bottom, mid=None):
    w, h = size
    y = np.linspace(0, 1, h)[:, None]
    stops = [(0, top), (1, bottom)] if mid is None else [(0, top), (0.5, mid), (1, bottom)]
    out = np.zeros((h, 1, 3))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (y >= p0) & (y <= p1)
        k = np.clip((y - p0) / (p1 - p0), 0, 1)
        for ch in range(3): out[:, :, ch] = np.where(m, c0[ch] + (c1[ch] - c0[ch]) * k, out[:, :, ch])
    img = np.repeat(out, w, axis=1).astype(np.uint8)
    return Image.fromarray(img, 'RGB').convert('RGBA')

def blobs(c, specs):
    layer = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for x, y, r, col in specs: d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    c.alpha_composite(layer)

# characters cut from the band picture
band = Image.open(os.path.join(ROOT, 'store', 'web-assets', 'band.png')).convert('RGBA')
al = np.array(band)[:, :, 3]; colsum = (al > 20).sum(axis=0)
cuts = [0] + [g - 45 + int(np.argmin(colsum[g - 45:g + 45])) for g in (160, 325, 487, 640, 850, 990, 1200)] + [band.width]
def main_part(c):
    arr = np.array(c); lab, n = ndimage.label(arr[:, :, 3] > 8)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes))
        arr[:, :, 3] = np.where(lab == keep, arr[:, :, 3], 0)
    im = Image.fromarray(arr); return im.crop(im.getbbox())
CH = dict(zip(['onion', 'mushroom', 'carrot', 'corn', 'beet', 'aubergine', 'peas', 'chili'],
              [main_part(band.crop((cuts[i], 0, cuts[i + 1], band.height))) for i in range(8)]))
def char(name, h, flip=False):
    im = CH[name]; im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def shadowed(c, im, x, y, blur=26, off=(0, 26), alpha=95):
    sh = Image.new('RGBA', (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh.paste((40, 10, 20, 255), (2 * blur, 2 * blur), a)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (int(x - 2 * blur + off[0]), int(y - 2 * blur + off[1])))
    c.alpha_composite(im, (int(x), int(y)))

def put(c, im, x, y, rot=0, shadow=True):
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    (shadowed if shadow else (lambda c_, i, x_, y_: c_.alpha_composite(i, (int(x_), int(y_)))))(c, im, x - im.width / 2, y - im.height / 2)

def device(capture_path, w, ipad=False):
    scr = Image.open(capture_path).convert('RGBA')
    sw = w; sh = int(scr.height * w / scr.width)
    scr = scr.resize((sw, sh), Image.LANCZOS)
    r = int(w * (0.045 if ipad else 0.105)); bez = int(w * (0.022 if ipad else 0.028))
    m = Image.new('L', (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), r, fill=255)
    scr.putalpha(m)
    body = Image.new('RGBA', (sw + 2 * bez, sh + 2 * bez), (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle((0, 0, body.width - 1, body.height - 1), r + bez, fill=(26, 18, 22, 255))
    body.alpha_composite(scr, (bez, bez))
    return body

def captions(c, title, sub, color=INK, subcolor=None, top=None, tsize=None, ssize=None, small=None):
    W = c.width; d = ImageDraw.Draw(c)
    tsize = tsize or int(W * 0.104); ssize = ssize or int(W * 0.05)
    top = top if top is not None else int(c.height * 0.08)
    y = top
    for line in title.split('\n'):
        f = font(F7, tsize); tw = d.textlength(line, font=f)
        d.text(((W - tw) / 2, y), line, font=f, fill=color); y += int(tsize * 1.12)
    y += int(ssize * 0.35)
    f = font(F6, ssize); tw = d.textlength(sub, font=f)
    d.text(((W - tw) / 2, y), sub, font=f, fill=subcolor or color)
    y += int(ssize * 1.3)
    if small:
        f = font(F6, int(ssize * 0.72)); tw = d.textlength(small, font=f)
        d.text(((W - tw) / 2, y), small, font=f, fill=subcolor or color)
        y += int(ssize * 0.9)
    return y

def notes(c, pts, h):
    for i, (x, y, rot) in enumerate(pts):
        put(c, art(f'particles/fx_note_{i % 4 + 1}.png', h=h), x, y, rot, shadow=False)

def save(c, folder, name):
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        if f.startswith(name[:2]): os.remove(os.path.join(folder, f))
    c.convert('RGB').save(os.path.join(folder, name + '.png'))
    print(folder.split(os.sep)[-1], name)

# ------------------------------------------------------------------ iPhone 6.9"
def iphone():
    W, Hh = 1320, 2868; out = os.path.join(H_, 'story-iphone'); cap = lambda n: os.path.join(CAP_IPHONE, n + '.jpg')
    DW = 930; DTOP = 930

    # 1 Plant a seed
    c = gradient((W, Hh), (255, 226, 160), CREAM)
    blobs(c, [(1180, 300, 330, (255, 201, 51, 90)), (120, 2500, 460, (182, 227, 106, 110))])
    captions(c, 'Plant a seed.', 'One tap, and a veggie starts to sing.')
    dv = device(cap('01_first_seed'), DW); put(c, dv, W / 2, DTOP + dv.height / 2)
    put(c, art('packet_beet.png', h=430), 230, 1250, 14)
    put(c, art('sprout_1.png', h=300), 1150, 1380, -6, shadow=False)
    put(c, char('beet', 520), 1080, 2020, -8)
    notes(c, [(905, 1700, 12), (1235, 1690, -14), (1175, 1560, 6)], 120)
    save(c, out, '01_plant_a_seed')

    # 2 Grow a band
    c = gradient((W, Hh), (255, 214, 120), CREAM)
    blobs(c, [(150, 380, 300, (255, 122, 26, 60)), (1220, 2550, 420, (182, 227, 106, 110))])
    captions(c, 'Grow a band.', '8 singing veggies. Everything fits.')
    dv = device(cap('02_stage_morning'), DW); put(c, dv, W / 2, DTOP + dv.height / 2)
    put(c, char('carrot', 420, flip=True), 150, 1480, 8)
    put(c, char('chili', 460), 1175, 1300, -8)
    put(c, char('peas', 330), 1160, 2330, -6)
    put(c, char('onion', 400), 160, 2380, 6)
    notes(c, [(230, 1140, -10), (1110, 1000, 14), (300, 2080, 8)], 110)
    save(c, out, '02_grow_a_band')

    # 3 Play it
    c = gradient((W, Hh), (214, 240, 176), CREAM)
    blobs(c, [(1200, 360, 300, (35, 128, 74, 50)), (100, 2600, 420, (255, 201, 51, 80))])
    captions(c, 'Tap. Hold. Swipe.', 'New tunes, solos and harvest.')
    dv = device(cap('05_stage_solo'), DW); put(c, dv, W / 2, DTOP + dv.height / 2)
    put(c, char('beet', 380), 1150, 1460, -10)
    notes(c, [(1050, 1190, 10), (1240, 1230, -8)], 110)
    save(c, out, '03_play')

    # 4 Water and drop
    c = gradient((W, Hh), (196, 232, 255), CREAM)
    blobs(c, [(140, 420, 280, (120, 200, 255, 80)), (1220, 2600, 400, (182, 227, 106, 100))])
    captions(c, 'Water them...', '...and wait for the drop.')
    dv = device(cap('06_stage_water'), DW); put(c, dv, W / 2, DTOP + dv.height / 2)
    put(c, art('watering_can.png', h=440), 1080, 1040, 18)
    for x, y, h in ((890, 1250, 70), (930, 1360, 56), (860, 1440, 62), (950, 1520, 48)):
        put(c, art('particles/fx_drop.png', h=h), x, y, 0, shadow=False)
    put(c, char('mushroom', 400), 170, 2350, 8)
    save(c, out, '04_water')

    # 5 Three gardens
    c = gradient((W, Hh), (255, 196, 140), NIGHT, mid=(106, 90, 205))
    blobs(c, [(1150, 330, 160, (255, 246, 200, 70))])
    captions(c, '3 gardens,\n3 moods.', 'Funk, moonlit beats, neon synths.', color=WHITE,
             small='Greenhouse and all of Night Soil with Pro')
    w3 = 640
    for name, x, y, rot in (('02_stage_morning', 310, 1900, 9), ('04_stage_greenhouse', 1010, 1900, -9), ('03_stage_night', 660, 1760, 0)):
        dv = device(cap(name), w3); put(c, dv, x, y, rot)
    save(c, out, '05_gardens')

    # 6 Secrets
    c = gradient((W, Hh), (74, 40, 150), (40, 22, 90))
    blobs(c, [(1180, 380, 300, (232, 70, 127, 60)), (120, 2500, 420, (106, 90, 205, 90))])
    captions(c, 'Find 9 secret\nshows.', 'Each one fills your garden diary.', color=WHITE)
    dv = device(cap('07_combo_found'), DW); put(c, dv, W / 2, 1040 + dv.height / 2)
    for n, x, y, rot in (('diary_morning_1.png', 170, 1350, -12), ('diary_night_1.png', 1160, 1650, 11), ('diary_greenhouse_1.png', 190, 2240, 8), ('diary_unknown.png', 1150, 2420, -9)):
        put(c, art(n, h=420), x, y, rot)
    save(c, out, '06_secrets')

    # 7 Record and share
    c = gradient((W, Hh), (196, 30, 92), (124, 14, 55))
    blobs(c, [(1180, 340, 300, (255, 246, 230, 40)), (100, 2620, 420, (255, 201, 51, 60))])
    captions(c, 'Record it.\nShare it.', 'Films of 30, 45 or 60 seconds.', color=CREAM)
    dv = device(cap('13_recording'), DW); put(c, dv, W / 2, 1040 + dv.height / 2)
    put(c, char('chili', 440), 1160, 1600, -10)
    put(c, char('corn', 360, flip=True), 160, 2320, 8)
    notes(c, [(250, 1500, -12), (1100, 1270, 10), (200, 1980, 6)], 110)
    save(c, out, '07_share')

# ------------------------------------------------------------------ iPad 13"
def ipad():
    W, Hh = 2064, 2752; out = os.path.join(H_, 'story-ipad'); cap = lambda n: os.path.join(CAP_IPAD, n + '.png')
    DW = 1400; DTOP = 900
    def frame(name, title, sub, top, bottom, capture, color=INK, extra=None, mid=None, small=None):
        c = gradient((W, Hh), top, bottom, mid=mid)
        captions(c, title, sub, color=color, tsize=140, ssize=72, small=small)
        if capture:
            dv = device(cap(capture), DW, ipad=True); put(c, dv, W / 2, DTOP + dv.height / 2)
        if extra: extra(c)
        save(c, out, name)
    frame('01_grow_a_band', 'Plant a seed.\nGrow a band.', '8 singing veggies. Everything fits.', (255, 214, 120), CREAM, 'ipad_morning',
          extra=lambda c: (put(c, char('carrot', 520, flip=True), 230, 1500, 8), put(c, char('chili', 560), 1850, 1400, -8),
                           put(c, art('packet_beet.png', h=480), 240, 2300, 12), put(c, char('peas', 420), 1830, 2380, -6)))
    frame('02_water', 'Water them...', '...and wait for the drop.', (196, 232, 255), CREAM, 'ipad_morning',
          extra=lambda c: (put(c, art('watering_can.png', h=560), 1680, 1080, 18), put(c, char('mushroom', 480), 260, 2350, 8)))
    def fan(c):
        for name, x, y, rot in (('ipad_morning', 560, 1850, 8), ('ipad_greenhouse', 1500, 1850, -8), ('ipad_night', 1032, 1700, 0)):
            dv = device(cap(name), 980, ipad=True); put(c, dv, x, y, rot)
    frame('03_gardens', '3 gardens, 3 moods.', 'Sunny funk, moonlit beats, neon synths.', (255, 196, 140), NIGHT, None, color=WHITE,
          extra=fan, mid=(106, 90, 205), small='Greenhouse and all of Night Soil with Pro')
    frame('04_secrets', 'Find 9 secret shows.', 'Each one fills a page in your diary.', (74, 40, 150), (40, 22, 90), 'ipad_diary', color=WHITE,
          extra=lambda c: (put(c, art('diary_morning_1.png', h=520), 250, 1500, -12), put(c, art('diary_night_1.png', h=520), 1820, 1800, 11)))
    frame('05_pick_a_garden', 'Where to today?', 'Morning Bed, Night Soil or the Greenhouse.', (255, 226, 160), CREAM, 'ipad_gardens',
          extra=lambda c: (put(c, char('beet', 560), 1830, 2250, -8), put(c, char('onion', 460), 230, 2300, 8)))

iphone(); ipad()
