"""Pictures made from finished layers: garden cards, paywall band, empty diary. Needs all renders."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter
import stage
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
def mk(c, **k): return dict(id=c, **k)
D = lambda a: {'arm_l': -a, 'arm_r': a}
BAND = {   # the demo bands of the app: same vegetables in the same holes, caught in the middle of a bar
 'morning': {0: mk('chili', mouth='a', tilt=5, rot={'arm_l': 14, 'arm_r': -14}), 1: mk('carrot', eyes='half', mouth='smile', tilt=-4, rot={'prop': 3}), 2: mk('corn', mouth='a', hop=5, rot={'arm_l': -7, 'arm_r': 7}, lit=3), 3: mk('mushroom', mouth='o', tilt=-3, hop=3, rot={'arm_l': 14, 'arm_r': 4}, off={'cap': (0, -3)}), 4: mk('onion', eyes='closed', mouth='a', sy=1.04, sx=.98, tilt=-3, rot={'arm_l': 12, 'peel_l': -7, 'peel_r': 7}), 5: mk('beet', mouth='a', hop=7, rot={'leaves': 3, 'arm_l': -16, 'arm_r': 4}), 6: mk('pea', mouth=dict(l='a', m='o', r='smile'), eyes=dict(l='open', m='open', r='happy'), off={'head_2': (0, -7), 'head_1': (0, -2)})},
 'night': {0: mk('aubergine', eyes='closed', mouth='o', tilt=6), 1: mk('pea', mouth=dict(l='smile', m='a', r='m'), eyes=dict(l='half', m='open', r='closed'), off={'head_1': (0, -5)}), 2: mk('corn', mouth='o', tilt=-3, lit=2), 3: mk('chili', eyes='half', mouth='a', tilt=-5, rot={'arm_l': 8, 'arm_r': -3}), 4: mk('carrot', eyes='half', mouth='smile', tilt=4, rot={'prop': -3}), 5: mk('beet', mouth='o', eyes='open', hop=3, rot={'arm_l': -4, 'arm_r': 18}), 6: mk('onion', eyes='closed', mouth='a', tilt=3, sy=1.05, sx=.97, rot={'arm_l': 14})},
 'greenhouse': {0: mk('corn', mouth='a', hop=5, lit=4, rot={'arm_l': -7, 'arm_r': 7}), 1: mk('aubergine', eyes='half', mouth='o', tilt=-5), 2: mk('pea', mouth=dict(l='a', m='smile', r='a'), off={'head_3': (0, -7)}), 3: mk('chili', mouth='a', tilt=-5, rot={'arm_l': 14, 'arm_r': -14}), 4: mk('carrot', mouth='o', tilt=4), 5: mk('onion', eyes='happy', mouth='a', sy=1.03, rot={'arm_l': 12}), 6: mk('beet', mouth='a', hop=8, rot={'arm_l': -14, 'arm_r': 6, 'leaves': -3})}}
def crop(g, chars, box, w, h, name, k=3, show=.45, pos=None):
    s = w*k/box[2]; im = stage.scene(g, chars, s, glow=show, pos=pos); im.crop(tuple(round(v*s) for v in (box[0], box[1], box[0]+box[2], box[1]+box[2]*h/w))).resize((w*k, h*k), Image.LANCZOS).convert('RGB').save(f'{A}/{name}.png')
def main():
    m = lambda g, i, src, **k: dict(BAND[g][src], **k)
    CP = [(238, 424, .72), (376, 424, .72), (308, 438, .86)]      # the band stands on the right, the words of the card lie on the left
    crop('morning', {0: mk('carrot', eyes='half', tilt=-4), 1: mk('mushroom', mouth='a', tilt=5), 2: mk('beet', mouth='a', rot={'arm_l': -14})}, (0, 222, 402), 362, 200, 'garden_card_morning', pos=CP)
    crop('night', {0: mk('aubergine', eyes='closed', mouth='o', tilt=-4), 1: mk('onion', eyes='closed', mouth='a', tilt=4), 2: mk('pea', mouth='a')}, (0, 222, 402), 362, 200, 'garden_card_night', pos=CP)
    crop('greenhouse', {0: mk('corn', mouth='a', lit=3), 1: mk('chili', mouth='a', tilt=-4), 2: mk('beet', mouth='smile', rot={'arm_r': 12})}, (0, 222, 402), 362, 200, 'garden_card_greenhouse', pos=CP)
    crop('greenhouse', BAND['greenhouse'], (0, 204, 402), 402, 250, 'paywall_band')
    o = Image.new('RGBA', (840, 719))
    for n, a, x, y, s in (('diary_unknown', -13, 40, 90, .92), ('diary_unknown', 11, 322, 74, .92), ('diary_morning_1', -1, 185, 20, 1.06)):
        p = Image.open(f'{A}/{n}.png').convert('RGBA'); p = p.resize((round(p.width*s), round(p.height*s)), Image.LANCZOS).rotate(a, Image.BICUBIC, expand=True); sh = Image.new('RGBA', p.size, (59, 35, 32, 0)); sh.putalpha(p.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v*.35))); o.alpha_composite(sh, (x+4, y+10)); o.alpha_composite(p, (x, y))
    o.save(f'{A}/empty_diary.png')
if __name__ == '__main__': main()
