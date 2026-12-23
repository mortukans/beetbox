#!/usr/bin/env python3
"""Writes Core/Tests/BeetboxCoreTests/Fixtures/*.json from ref_core.py and checks the rules on the way.
usage: python3 reference/make_fixtures.py        (no packages needed)
"""
import json
import math
import pathlib
import random

import ref_core as ref

OUT = pathlib.Path(__file__).resolve().parent.parent / "Core/Tests/BeetboxCoreTests/Fixtures"
LOOPS = {"morning": 378000, "night": 504000, "greenhouse": 423360}


def write(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=None, separators=(",", ":")) + "\n")


def r(x):
    return round(x, 6)


def transport():
    cases = []
    for beat in (0, 0.01, 0.9, 0.95, 3.8, 3.87, 4, 7.999, 15.9, 16, 123.4):
        for grid in (1, 4, 16):
            for lead in (0, 0.14):
                cases.append([beat, grid, lead, ref.boundary(beat, grid, lead)])
    return {"boundaries": cases, "restarts": [[b, ref.restart_base(b)] for b in (-3, 0, 0.2, 15.9, 16, 16.1, 100)]}


def stage():
    """Random evenings in the garden. After each step the volume of every loop is sampled around the next two bars."""
    runs = []
    for seed in range(12):
        rnd = random.Random(seed)
        garden = ref.GARDENS[seed % 3]
        clock = ref.Clock(LOOPS[garden])
        s = ref.Stage(garden, clock)
        now, steps = 0.0, []
        for number in range(26):
            s.settle(now)
            here = [i for i, p in enumerate(s.holes) if p and p["leaves"] is None]
            ops = ["plant"] * (4 if len(here) < 6 else 1) + (["next", "next", "pull", "harvest", "solo"] if here else [])
            op = rnd.choice(ops)
            step = {"now": r(now), "op": op}
            now_ = step["now"]
            if op == "plant":
                step["role"] = rnd.choice(ref.ROLES)
                if number == 0:
                    step["start"] = 0.0
                if rnd.random() < .4:
                    step["hole"] = rnd.randrange(7)
                step["result"] = s.plant(step["role"], now_, hole=step.get("hole"), start=step.get("start"))
            else:
                step["hole"] = rnd.choice(here)
                role = s.holes[step["hole"]]["role"]
                if op == "next":
                    s.next_voice(step["hole"], now_)
                elif op == "pull":
                    s.pull(step["hole"], now_)
                elif op == "harvest":
                    s.harvest(step["hole"], now_)
                elif s.solo == role:
                    step["op"] = "unsolo"
                    s.set_solo(None, now_)
                else:
                    s.set_solo(role, now_)
            samples = []
            for _ in range(5):
                at = r(now_ + rnd.random() * 9)
                if rnd.random() < .5:       # often right inside a fade
                    at = r(math.ceil(at) - rnd.uniform(clock.f1 * .8, clock.f0 * 1.1))
                for role in ref.ROLES:
                    for voice in range(3):
                        g = s.gain(role, voice, at)
                        if g > 0:
                            samples.append([at, ref.ROLES.index(role), voice, r(g)])
                samples.append([at, -1, 0, r(sum(s.gain(x, v, at) for x in ref.ROLES for v in range(3)))])
            step["samples"] = samples
            step["code"] = ref.code(garden, [(p["role"], p["voice"], p["pulled"]) if p and p["leaves"] is None else None for p in s.holes])
            steps.append(step)
            now += rnd.choice([.05, .3, .9, 1.7, 3.1, 4.4])
        runs.append({"garden": garden, "loopFrames": LOOPS[garden], "steps": steps})
    return runs


def water():
    clock = ref.Clock(LOOPS["morning"])
    beats = [0, 7.9, 8, 10, 15, 20, 22.9, 22.95, 22.99, 23.2, 23.9, 23.95, 23.99, 24, 24.5, 28, 32, 39.9, 40, 60]
    return [[b] + [r(x) for x in ref.water_effect(clock, 8, b)] for b in beats]


def mixes():
    out = []
    night = ["beet", "pea", "carrot", "onion", "corn"]
    for seed in range(60):
        garden = ref.GARDENS[seed % 3]
        allowed = night if garden == "night" else ref.ROLES
        slots = ref.surprise(garden, allowed, seed * 7919)
        duties = {ref.DUTY[s[0]] for s in slots if s}
        assert duties == {"rhythm", "bass", "melody"} and len({s[0] for s in slots if s}) == sum(s is not None for s in slots) >= 4
        out.append({"garden": garden, "free": garden == "night", "seed": seed * 7919, "code": ref.code(garden, slots)})
    return out


def combos():
    rnd, out = random.Random(5), []
    for number in range(150):
        garden = ref.GARDENS[number % 3]
        singers = {x: rnd.randrange(3) for x in rnd.sample(ref.ROLES, rnd.choice([3, 5, 6, 7]))}
        out.append({"garden": garden, "singers": [[ref.ROLES.index(k), v] for k, v in singers.items()], "found": ref.matching(garden, singers)})
    for name, need in ref.COMBOS.items():       # the exact solution, and one that misses by one loop
        parts = {x: 0 for x in ref.ROLES[:7]} if need == "full bed" else {x: 0 if v is None else v for x, v in need}
        for change in (0, 1):
            singers = {x: (v + change) % 3 for x, v in parts.items()}
            garden = name.split("_")[0]
            out.append({"garden": garden, "singers": [[ref.ROLES.index(k), v] for k, v in singers.items()], "found": ref.matching(garden, singers)})
    # Every combination can be found, and no picture stays empty.
    assert {f for c in out for f in c["found"]} == set(ref.COMBOS)
    return out


def motion():
    rnd = random.Random(3)
    poses = []
    for _ in range(160):
        role, hole, beat, e, f = rnd.choice(ref.ROLES), rnd.randrange(7), r(rnd.random() * 40), r(rnd.random()), r(rnd.random())
        dance = rnd.choice([0, 0, .5, 1])
        poses.append([ref.ROLES.index(role), hole, beat, e, f, dance] + [r(x) for x in ref.singing(role, hole, beat, e, f, dance)])
    for role in ref.ROLES:              # no jumps, and the same after four bars
        last = None
        for i in range(16 * 240 + 1):
            p = ref.singing(role, 1, i / 240, .5, .5)
            assert last is None or max(abs(a - b) for a, b in zip(p, last)) < .7, (role, i, p, last)
            last = p
        assert all(abs(a - b) < 1e-6 for a, b in zip(last, ref.singing(role, 1, 0, .5, .5)))
    names = ["open", "half", "closed"]
    lids = [[ref.ROLES.index(x), face, r(t / 50), names.index(ref.lids(x, face, t / 50))]
            for x, face in (("beet", 0), ("pea", 2), ("chili", 0)) for t in range(0, 900)]
    closed = sum(1 for x in lids if x[3]) / len(lids)
    assert .03 < closed < .12, closed
    return {"poses": poses, "pops": [[r(t / 10), r(ref.pop(t / 10))] for t in range(-1, 24)], "lids": [x for x in lids if x[3] or x[2] * 50 % 25 < 1]}


def demo_loop(role, spb, seed):
    """A small invented loop with notes over the seam, close notes and rests."""
    rnd = random.Random(seed)
    mouth, hits, t = [], [], rnd.random() * .4
    while t < 16 * spb:
        d = rnd.choice([.08, .15, .4, .9])
        mouth.append({"t": r(t), "d": r(d), "shape": rnd.choice("aom"), "open": r(rnd.random()), "note": rnd.choice([60, 62, 65, 67, 70])})
        hits.append({"t": r(t), "v": r(.3 + .7 * rnd.random()), "kind": rnd.choice(["kick", "snare", "hat", "steam"]), "note": rnd.choice([60, 62, 65, 67, 70])})
        if role == "pea":
            hits[-1]["who"] = rnd.randrange(3)
            hits[-1]["note"] = None
        t += d + rnd.choice([.02, .1, .3, .8])
    return {"character": "peas" if role == "pea" else role, "variation": 1, "file": "x.caf", "channels": 1,
            "energy64": [r(rnd.random()) for _ in range(64)], "mouth": mouth, "hits": hits}


def tracks():
    out = []
    shapes = ["smile", "m", "a", "o"]
    for seed, role in enumerate(["beet", "pea", "corn", "onion", "mushroom"]):
        clock = ref.Clock(LOOPS["morning"])
        loop = demo_loop(role, clock.spb, seed)
        mouth, lanes = ref.track(loop, role, clock.spb)
        out.append({"role": role, "secondsPerBeat": clock.spb, "loop": loop, "shapes": [shapes.index(m[0]) for m in mouth],
                    "open": [r(m[1]) for m in mouth], "lanes": [[r(x) for x in lane[::7]] for lane in lanes],
                    "flow": [r(x) for x in ref.smooth(loop["energy64"])]})
    return out


def main():
    write("transport.json", transport())
    write("stage.json", stage())
    write("water.json", water())
    write("surprise.json", mixes())
    write("combos.json", combos())
    write("motion.json", motion())
    write("tracks.json", tracks())
    for f in sorted(OUT.glob("*.json")):
        print(f"{f.name:16} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
