#!/usr/bin/env python3
"""Draws a vegetable the way CharacterPainter does (same transforms, same data), to judge pivots, amplitudes and mouths without the app.
usage: python3 reference/render_band.py morning beet 0 out.png      (garden, vegetable, tune 0-2; 12 moments of one bar; needs Pillow)"""
import json
import math
import pathlib
import sys

from PIL import Image

import ref_core as ref

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PX, PAD = 2, 40


def mat(a, b):
    """a first, then b; matrices as (a, b, c, d, tx, ty) like CGAffineTransform."""
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
            a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5])


def move(x, y): return (1, 0, 0, 1, x, y)
def scale(x, y): return (x, 0, 0, y, 0, 0)
def rot(deg): r = math.radians(deg); return (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
def turn(deg, p): return mat(mat(move(-p[0], -p[1]), rot(deg)), move(*p))


def local(layer, role, pose, energy, hits, beat):
    m, amp, p = layer["motion"], layer["amp"], layer["pivot"]
    if m == "sway": return turn(pose[4] * amp / 6, p)
    side = 1 if m == "drum_l" else -1
    if m.startswith("drum"):
        if role == "carrot": return turn(amp * (hits[0] - hits[1]), p)
        if role == "onion": return turn(side * amp * energy, p)
        if role == "corn": return turn(side * amp * math.sin(2 * math.pi * beat) * energy, p)
        if role == "aubergine": return turn(side * amp * math.sin(math.pi * beat / 4), p)
        if role == "chili": return turn(side * amp * (.5 + .5 * math.cos(math.pi * beat + (math.pi if side > 0 else 0))) * energy, p)
        return turn(side * amp * (hits[0] if side > 0 else max(hits[1], hits[2] * .6)), p)
    if m == "bob":
        tail = layer["id"].split("_")[-1]
        h = hits[int(tail) - 1] if tail.isdigit() else (.5 - .5 * math.cos(2 * math.pi * beat)) * energy
        return move(0, -amp * h)
    if m == "nod": return turn(amp * energy * math.sin(math.pi * beat), p)
    return move(0, 0)


def paste(canvas, folder, name, frame, matrix, opacity=1.0):
    if not frame: return
    im = Image.open(folder / f"{name}.png").convert("RGBA")
    # picture pixel -> canvas point -> output pixel
    full = mat(mat(mat(scale(frame[2] / im.width, frame[3] / im.height), move(frame[0], frame[1])), matrix), mat(move(PAD, PAD), scale(PX, PX)))
    a, b, c, d, tx, ty = full
    det = a * d - b * c
    inverse = (d / det, -c / det, (c * ty - d * tx) / det, -b / det, a / det, (b * tx - a * ty) / det)
    out = im.transform(canvas.size, Image.AFFINE, inverse, Image.BICUBIC)
    if opacity < 1: out.putalpha(out.getchannel("A").point(lambda v: int(v * opacity)))
    canvas.alpha_composite(out)


def main(garden, role, tune, out):
    folder = ROOT / "design/assets/characters" / garden
    rig = json.loads((ROOT / "design/assets/rig.json").read_text())["characters"][role]["gardens"][garden]
    loops = json.loads((ROOT / "audio/loops.json").read_text())
    info = next(g for g in loops["gardens"] if g["id"] == garden)
    loop = next(l for l in info["loops"] if l["character"] == ("peas" if role == "pea" else role) and l["variation"] == int(tune) + 1)
    clock = ref.Clock(info["samples_per_loop"])
    mouths, lanes = ref.track(loop, role, clock.spb)
    flows = ref.smooth(loop["energy64"])
    layers = {l["id"]: l for l in rig["layers"]}
    sheet = Image.new("RGB", ((160 + 2 * PAD) * PX * 6, (220 + 2 * PAD) * PX * 2))
    for k in range(12):
        beat = 8 + k / 3 + .02
        i = int(beat % 16 * 4)
        energy, flow = loop["energy64"][i], flows[i]
        hits = [lane[int(beat % 16 * 32)] for lane in lanes]
        pose = ref.singing(role, 0, beat, energy, flow)
        pivot = (80, 196)
        body = mat(mat(mat(move(-80, -196), scale(pose[1], pose[2])), rot(pose[3])), move(pivot[0], pivot[1] - pose[0]))

        def place(layer_id):
            if layer_id is None: return body
            l = layers[layer_id]
            return mat(local(l, role, pose, energy, hits, beat), place(l["parent"]) if l["parent"] else body)
        canvas = Image.new("RGBA", ((160 + 2 * PAD) * PX, (220 + 2 * PAD) * PX), (118, 160, 130, 255) if garden == "morning" else (45, 50, 100, 255))
        items = [(l["z"], l["id"], l) for l in rig["layers"]] + [(f["z"] + .5, f["parent"], f) for f in rig["faces"]]
        for _, name, item in sorted(items, key=lambda x: x[0]):
            if "eyes" in item:
                index = rig["faces"].index(item)
                shape, amount = mouths[int(beat % 16 * 32)]
                if role == "pea" and hits[index] < .12: shape = "smile"
                paste(canvas, folder, item["eyes"]["open"]["image"], item["eyes"]["open"]["frame"], place(name))
                paste(canvas, folder, item["mouth"][shape]["image"], item["mouth"][shape]["frame"], place(name))
            elif name == "glow": paste(canvas, folder, item["image"], item["frame"], place(name), min(1, energy * .75) * .5)
            elif name.startswith("lit"): paste(canvas, folder, item["image"], item["frame"], place(name), hits[int(name[-1]) - 1])
            else: paste(canvas, folder, item["image"], item["frame"], place(name))
        sheet.paste(canvas.convert("RGB"), (k % 6 * canvas.width, k // 6 * canvas.height))
    sheet.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
