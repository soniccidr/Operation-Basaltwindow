#!/usr/bin/env python3
"""Render the GitHub repo banner for Operation Basaltwindow."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

rng = np.random.default_rng(3)
W, H = 12.8, 3.6
fig = plt.figure(figsize=(W, H), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")

# dark gradient background
grad = np.linspace(0, 1, 256).reshape(1, -1)
ax.imshow(grad, extent=[0, 1, 0, 1], aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list("bg", ["#070b16", "#0f1e3d", "#0b1220"]))
ax.set_xlim(0, 1); ax.set_ylim(0, 1)

# faint waterfall of random spectral energy (upper strip)
wf = rng.random((30, 220)) ** 3
ax.imshow(wf, extent=[0.0, 1.0, 0.80, 1.0], aspect="auto", cmap="viridis", alpha=0.30, zorder=1)

# OFDM-ish spectrum "haystack" traced across the middle
xf = np.linspace(0.03, 0.97, 500)
band = (np.abs(xf - 0.5) < 0.33).astype(float)
spec = band * (0.10 + 0.02 * rng.standard_normal(500)) + 0.012 * rng.standard_normal(500)
spec = np.convolve(spec, np.ones(6) / 6, mode="same")
ax.plot(xf, 0.16 + spec * 1.4, color="#38bdf8", lw=1.6, alpha=0.85, zorder=2)
ax.fill_between(xf, 0.16, 0.16 + spec * 1.4, color="#38bdf8", alpha=0.12, zorder=1)

# 16-QAM constellation clusters on the right
cx, cy, sc = 0.855, 0.52, 0.052
for i in (-3, -1, 1, 3):
    for q in (-3, -1, 1, 3):
        px = cx + i * sc + rng.standard_normal(26) * 0.010
        py = cy + q * sc + rng.standard_normal(26) * 0.018
        ax.scatter(px, py, s=6, c="#22d3ee", alpha=0.55, edgecolors="none", zorder=3)
ax.scatter([], [])

# title + subtitle
ax.text(0.045, 0.60, "OPERATION BASALTWINDOW", fontsize=40, fontweight="bold",
        color="#f1f5f9", family="DejaVu Sans", zorder=5)
ax.text(0.047, 0.40, "Conquer the RF Spectrum", fontsize=20, color="#38bdf8",
        family="DejaVu Sans", zorder=5)
ax.text(0.048, 0.24, "IQ & QAM demodulation  ·  GNU Radio + SDRangel  ·  LTE · DVB · Wi-Fi",
        fontsize=12.5, color="#94a3b8", family="DejaVu Sans", zorder=5)
ax.text(0.048, 0.10, "RF Range  —  Part 2 (follow-on to Coldferry)",
        fontsize=10.5, color="#64748b", style="italic", family="DejaVu Sans", zorder=5)

fig.savefig("/home/claude/basaltwindow/assets/banner.png", dpi=100,
            facecolor="#0b1220", bbox_inches=None)
print("wrote assets/banner.png")
