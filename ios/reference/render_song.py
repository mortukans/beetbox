#!/usr/bin/env python3
"""Mixes a song exactly as SongArranger and MixPlan describe it, from the real loops, to hear and measure the arrangement
without the app. usage: python3 reference/render_song.py morning a0.b0.c0.d0.e0.f0.g0 out.wav      (needs numpy, scipy, ffmpeg)
"""
import json
import pathlib
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

import ref_core as ref

AUDIO = pathlib.Path(__file__).resolve().parent.parent / "App/Resources/Sound"
ENTRANCE = ["beet", "carrot", "pea", "aubergine", "corn", "mushroom", "chili", "onion"]


def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AUDIO / name), "-f", "f32le", "-ac", "2", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def main(garden, code, out):
    data = json.loads((AUDIO / "loops.json").read_text())
    info = next(g for g in data["gardens"] if g["id"] == garden)
    clock, frames = ref.Clock(info["samples_per_loop"]), info["samples_per_loop"]
    slots = {ref.ROLES["abcdefgh".index(c[0])]: int(c[1]) for c in code.split(".") if c != "-"}
    singers = [r for r in ENTRANCE if r in slots]
    bars = np.floor(64 / clock.spb / 4)
    step = 2 if (len(singers) - 1) * 2 + 15 <= bars else 1
    water = np.ceil(((len(singers) - 1) * step * 4 + 8) / 16) * 16
    end = water + 16 + 36
    total = int(end * frames / 16)
    beats = np.arange(0, total, 64) / frames * 16                      # gains every 64 frames
    band = np.zeros((total, 2), np.float32)
    for number, role in enumerate(singers):
        name = "peas" if role == "pea" else role
        loop = load(f"loops/{garden}/{name}_{slots[role] + 1}.caf")
        assert len(loop) == frames
        gain = [ref.lane_gain(clock, [(number * step * 4.0, 1.0)], b) for b in beats]
        line = np.repeat(np.asarray(gain, np.float32), 64)[:total, None]
        band += np.resize(loop, (total, 2)) * line
    effect = np.repeat(np.array([ref.water_effect(clock, water, b)[2] for b in beats], np.float32), 64)[:total, None]
    band *= effect
    for name, at in (("build", water), ("drop", water + 16)):
        sound, start = load(info["fx"][name]), int(at * frames / 16)
        band[start:start + len(sound)] += sound[:total - start]
    fade = np.clip((end - np.arange(total) / frames * 16) / 4, 0, 1)
    band *= (fade * fade * (3 - 2 * fade)).astype(np.float32)[:, None]
    peak = np.abs(band).max()
    over = (np.abs(band).max(axis=1) > 0.891).mean()
    loud = [20 * np.log10(np.sqrt((band[int(b * frames / 16):int((b + 16) * frames / 16)] ** 2).mean()) + 1e-9) for b in np.arange(0, end - 15, 16)]
    print(f"{garden}: {end:.0f} beats, {total / 44100:.1f} s, {len(singers)} singers, peak {20 * np.log10(peak):.1f} dBFS, "
          f"{over * 100:.3f} % of samples for the limiter, RMS per loop " + " ".join(f"{x:.0f}" for x in loud))
    wavfile.write(out, 44100, np.clip(band * 0.891, -1, 1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
