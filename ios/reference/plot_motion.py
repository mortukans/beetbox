"""Draws the movement curves of all vegetables, to judge them by eye.   usage: python3 plot_motion.py out.png"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ref_core import ROLES, singing

fig, axes = plt.subplots(8, 1, figsize=(13, 17), sharex=True)
beats = [i / 60 for i in range(8 * 60 + 1)]
for ax, role in zip(axes, ROLES):
    # A loudness curve with a hit on every beat, as in the real loops.
    values = [singing(role, 0, b, 0.25 + 0.7 * (1 - b % 1) ** 2, 0.55) for b in beats]
    ax.plot(beats, [v[0] for v in values], color="#B0184F", label="lift pt")
    ax.plot(beats, [(v[2] - 1) * 100 for v in values], color="#2F9E5B", label="height %")
    ax.plot(beats, [v[3] for v in values], color="#6A5ACD", label="lean deg")
    ax.plot(beats, [v[4] for v in values], color="#FF7A1A", lw=.8, label="leaves deg")
    ax.set_ylabel(role); ax.grid(alpha=.3)
axes[0].legend(ncol=4, loc="upper right"); fig.tight_layout(); fig.savefig(sys.argv[1], dpi=70)
