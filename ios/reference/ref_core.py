"""Independent Python version of the BeetboxCore algorithms. Written from the rules, not translated line by line:
gains are worked out from an event list instead of lanes with fades, the stage is a plain dictionary.
make_fixtures.py turns the results into JSON, the Swift tests must reach the same numbers.
"""
import math

ROLES = ["beet", "pea", "carrot", "onion", "corn", "aubergine", "chili", "mushroom"]
DUTY = {"beet": "rhythm", "pea": "rhythm", "mushroom": "rhythm", "carrot": "bass",
        "onion": "melody", "corn": "melody", "aubergine": "melody", "chili": "melody"}
GARDENS = ["morning", "night", "greenhouse"]
FILL = [5, 1, 2, 4, 6, 0, 3]
FADE_START, FADE_END, LEAD = 0.042, 0.010, 0.075
MASK = (1 << 64) - 1


# Time -------------------------------------------------------------------------------------------------------------

def boundary(beat, grid, lead):
    return math.ceil((beat + lead) / grid - 1e-9) * grid


def restart_base(beat):
    return math.ceil(max(0, beat) / 16 - 1e-9) * 16


class Clock:
    def __init__(self, loop_frames, rate=44100):
        self.loop_frames, self.rate = loop_frames, rate
        self.spb = loop_frames / 16 / rate
        self.lead = LEAD / self.spb
        self.f0, self.f1 = FADE_START / self.spb, FADE_END / self.spb


# Volume: a list of (beat, value). ------------------------------------------------------------------------------------

def ramp(clock, beat, change):
    a, b = change - clock.f0, change - clock.f1
    return min(1.0, max(0.0, (beat - a) / (b - a)))


def plan_value(events, value, at):
    """Later plans cancel what was planned for the same time or later."""
    kept = [e for e in events if e[0] < at]
    if (kept[-1][1] if kept else 0.0) != value:
        kept.append((at, value))
    return kept


def lane_gain(clock, events, beat):
    level = 0.0
    for at, value in events:
        level += (value - level) * ramp(clock, beat, at)
    return level


# Stage --------------------------------------------------------------------------------------------------------------

class Stage:
    def __init__(self, garden, clock):
        self.garden, self.clock = garden, clock
        self.holes = [None] * 7
        self.solo = None
        self.voices = {(r, v): [] for r in ROLES for v in range(3)}
        self.gates = {r: [] for r in ROLES}
        self.water_start = None

    def here(self, role):
        for i, p in enumerate(self.holes):
            if p and p["role"] == role and p["leaves"] is None:
                return i
        return None

    def grid(self, now, beats):
        return boundary(now, beats, self.clock.lead)

    def _gates(self, at, only=None):
        for p in self.holes:
            if p and p["leaves"] is None and (only is None or p["role"] == only):
                is_open = not p["pulled"] and self.solo in (None, p["role"])
                when = at if only else max(at, p["enters"])
                self.gates[p["role"]] = plan_value(self.gates[p["role"]], 1.0 if is_open else 0.0, when)

    def _voice(self, role, voice, at):
        for v in range(3):
            self.voices[role, v] = plan_value(self.voices[role, v], 1.0 if v == voice else 0.0, at)

    def plant(self, role, now, hole=None, voice=0, start=None):
        if self.here(role) is not None:
            return ["there", self.here(role)]
        free = [i for i in FILL if self.holes[i] is None or self.holes[i]["leaves"] is not None]
        if hole not in free:
            if not free:
                return ["full"]
            hole = free[0]
        self.holes = [None if p and p["role"] == role else p for p in self.holes]
        at = self.grid(now, 4) if start is None else start
        self.holes[hole] = dict(role=role, voice=voice, enters=at, pulled=False, leaves=None)
        self._voice(role, voice, at)
        if self.solo:
            self.solo = None
            self._gates(at)
        self._gates(at, role)
        return ["planted", hole]

    def next_voice(self, hole, now):
        p = self.holes[hole]
        p["voice"] = (p["voice"] + 1) % 3
        self._voice(p["role"], p["voice"], p["enters"] if now < p["enters"] else max(p["enters"], self.grid(now, 4)))

    def pull(self, hole, now):
        p = self.holes[hole]
        at = max(p["enters"], self.grid(now, 1))
        p["pulled"] = not p["pulled"]
        if p["pulled"] and self.solo == p["role"]:
            self.solo = None
            self._gates(at)
        self._gates(at, p["role"])

    def set_solo(self, role, now):
        self.solo = role
        at = self.grid(now, 1)
        if role:
            self.holes[self.here(role)]["pulled"] = False
        self._gates(at)

    def harvest(self, hole, now):
        p = self.holes[hole]
        at = self.grid(now, 1)
        p["leaves"] = at
        if self.solo == p["role"]:
            self.solo = None
            self._gates(at)
        self.gates[p["role"]] = plan_value(self.gates[p["role"]], 0.0, at)

    def water(self, now):
        self.water_start = self.grid(now, 4)

    def settle(self, beat):
        self.holes = [None if p and p["leaves"] is not None and beat >= p["leaves"] else p for p in self.holes]

    def gain(self, role, voice, beat):
        return lane_gain(self.clock, self.gates[role], beat) * lane_gain(self.clock, self.voices[role, voice], beat)


# Watering ------------------------------------------------------------------------------------------------------------

def water_effect(clock, start, beat):
    drop, end = start + 16, start + 32
    if beat >= drop:
        shine = max(0.0, 1 - (beat - drop) / 8)
        return [20.0, 0.0, 1 + 0.1 * shine if beat < end else 1.0]
    t = (beat - start) / 16 if beat >= start else 0.0
    silence, back = ramp(clock, beat, drop - 1), ramp(clock, beat, drop)
    level = (1 - 0.12 * t) * (1 - silence)
    return [20.0 if back > 0 else 20 * 25 ** t, 0.22 * t * t * (1 - back), level + (1.1 - level) * back]


# Random and mixes ----------------------------------------------------------------------------------------------------

class SplitMix:
    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & MASK
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(self, n):
        return self.next() % max(1, n)

    def shuffled(self, items):
        a = list(items)
        for i in range(len(a) - 1, 0, -1):
            j = self.below(i + 1)
            a[i], a[j] = a[j], a[i]
        return a


def code(garden, slots):
    """slots: list of None or (role, voice, pulled)"""
    cells = ["-" if s is None else "abcdefgh"[ROLES.index(s[0])] + str(s[1]) + ("x" if s[2] else "") for s in slots]
    return "B1" + garden[0] + ":" + ".".join(cells)


def surprise(garden, allowed, seed):
    r = SplitMix(seed)
    pool = [x for x in ROLES if x in allowed]
    picked = []
    for duty in ("rhythm", "bass", "melody"):
        c = [x for x in pool if DUTY[x] == duty]
        if c:
            picked.append(c[r.below(len(c))])
    size = min([4, 5, 5, 6, 6, 7][r.below(6)], len(pool), 7)
    rest = r.shuffled([x for x in pool if x not in picked])
    picked += rest[:max(0, size - len(picked))]
    slots = [None] * 7
    for role, hole in zip(picked, r.shuffled(range(7))):
        slots[hole] = (role, r.below(3), False)
    return slots


# Secret combinations --------------------------------------------------------------------------------------------------

COMBOS = {
    "morning_1": [("beet", None), ("carrot", None), ("corn", None)],
    "morning_2": [("onion", 1), ("aubergine", None), ("mushroom", None)],
    "morning_3": [("beet", 2), ("pea", 2), ("chili", 2)],
    "night_1": [("pea", None), ("carrot", None), ("onion", None)],
    "night_2": [("beet", None), ("onion", 2), ("corn", 1)],
    "night_3": [("aubergine", 1), ("chili", None), ("mushroom", 2)],
    "greenhouse_1": [("beet", None), ("corn", None), ("aubergine", None)],
    "greenhouse_2": [("pea", None), ("carrot", 2), ("chili", 1)],
    "greenhouse_3": "full bed",
}


def matching(garden, singers):
    """singers: dict role -> voice"""
    out = []
    for name, need in COMBOS.items():
        if not name.startswith(garden):
            continue
        ok = len(singers) >= 7 if need == "full bed" else all(r in singers and v in (None, singers[r]) for r, v in need)
        if ok:
            out.append(name)
    return out


# Movement ------------------------------------------------------------------------------------------------------------
#          hop land height squash sway angle stretch lag
STYLE = {"beet": (1, 0, 13, .13, 4, 3.0, .05, .12), "pea": (.5, 0, 6, .06, 2, 4.5, .04, .08),
         "carrot": (2, 0, 12, .11, 4, 7.0, .06, .20), "onion": (2, 0, 5, .05, 8, 4.0, .14, .25),
         "corn": (.5, 0, 5, .05, 1, 3.4, .05, .10), "aubergine": (4, 0, 5, .06, 8, 7.5, .09, .30),
         "chili": (1, 0, 11, .10, 2, 8.0, .08, .10), "mushroom": (1, .5, 9, .09, 4, 5.5, .05, .16)}


def pose(style, beat, energy, flow):
    hop, land, height, squash, sway, angle, stretch, lag = style
    drive = .35 + .65 * min(max(flow, 0), 1)
    p = (beat / hop - land) % 1
    bump = ((1 + math.cos(2 * math.pi * p)) / 2) ** 3
    sy = 1 - squash * drive * bump + stretch * energy
    lean = angle * drive * math.sin(2 * math.pi * beat / sway)
    late = angle * drive * math.sin(2 * math.pi * (beat - lag) / sway)
    whip = 17.5 * squash * drive * bump * (-1 if angle < 0 else 1)
    return [4 * p * (1 - p) * height * drive, 1 / math.sqrt(sy), sy, lean, (late - lean) * 1.6 + whip]


def singing(role, hole, beat, energy, flow, dance=0.0):
    own = pose(STYLE[role], beat, energy, flow)
    if dance <= 0:
        return own
    other = pose((1, 0, 20, .12, 2, 10 if hole % 2 == 0 else -10, .03, .12), beat, 1, 1)
    return [a + (b - a) * min(1, dance) for a, b in zip(own, other)]


def pop(t):
    if t <= 0:
        return 0.0
    if t >= 2:
        return 1.0
    s = 1 - math.exp(-4.2 * t) * math.cos(2.1 * math.pi * t)
    k = min(1, max(0, (t - 1.5) / .5))
    return s + (1 - s) * k


def lids(role, face, seconds):
    i = ROLES.index(role)
    x = max(0, seconds) + i * 1.7 + face * .63
    n = int(x // 5)
    r = SplitMix((n * 31 + i * 3 + face) & MASK)
    first = .2 + 1.9 * r.below(1000) / 1000
    second = first + (.28 if r.below(3) == 0 else 2.5)
    for start in (first, second):
        t = x - n * 5 - start
        if 0 <= t < .18:
            return "half" if t < .045 or t > .135 else "closed"
    return "open"


def smooth(energy64):
    return [sum(energy64[(i + o) % 64] * (4 - abs(o)) for o in range(-3, 4)) / 16 for i in range(64)]


# Loop grid for the pictures -------------------------------------------------------------------------------------------

def track(loop, role, spb):
    """Same grid as LoopTrack: 512 steps with (shape, open) and four hit lanes."""
    n = 512
    mouth = [("smile", 0.0)] * n
    sung = set()
    for e in loop["mouth"]:
        a = round_half_up(e["t"] / spb * 32)
        for k in range(min(n, max(2, round_half_up(e["d"] / spb * 32)))):
            mouth[(a + k) % n] = (e["shape"], e["open"])
            sung.add((a + k) % n)
    if sung:
        for i in range(n):
            if i in sung:
                continue
            left = next(k for k in range(1, n + 1) if (i - k) % n in sung)
            right = next(k for k in range(1, n + 1) if (i + k) % n in sung)
            if left + right - 1 <= 16:
                mouth[i] = ("m", 0.0)
    lanes = [[0.0] * n for _ in range(4)]
    notes = sorted({h["note"] for h in loop["hits"] if h.get("note") is not None})
    for number, h in enumerate(loop["hits"]):
        if role == "pea":
            lane = min(max(h.get("who", number % 3), 0), 2)
        elif role == "corn":
            lane = notes.index(h["note"]) % 4 if h.get("note") is not None else number % 4
        elif role == "beet":
            lane = 0 if h["kind"].startswith("kick") else 1 if h["kind"].startswith(("snare", "clap", "rim")) else 2
        else:
            lane = 3 if h["kind"] == "steam" else number % 2
        a = round_half_up(h["t"] / spb * 32)
        for k in range(32):
            i = (a + k) % n
            lanes[lane][i] = max(lanes[lane][i], min(max(h["v"], 0), 1) * math.exp(-k / (32 * .22)))
    return mouth, lanes


def round_half_up(x):
    return int(math.floor(x + .5))
