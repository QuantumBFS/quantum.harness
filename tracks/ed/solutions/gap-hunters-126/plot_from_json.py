#!/usr/bin/env python3
"""Regenerate the design-space figure from the scored run JSON (full data)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RESULTS = Path("tracks/ed/results/aklt-gap-beyond")
d = json.load(open(RESULTS / "run-knabe-design-search.json"))
runs = d["runs"]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for key, color, marker in [("square_aklt", "C0", "s"),
                          ("honeycomb_aklt", "C2", "o"),
                          ("heisenberg_control", "C3", "^")]:
    xs = [r["n_sites"] for r in runs[key]]
    lo = [r["gap_enclosure"][0] for r in runs[key]]
    hi = [r["gap_enclosure"][1] for r in runs[key]]
    axes[0].fill_between(xs, lo, hi, alpha=0.25, color=color)
    axes[0].plot(xs, lo, marker, color=color, label=key)
axes[0].set_xscale("log", base=2)
axes[0].set_xlabel("cluster size N (log2)")
axes[0].set_ylabel("certified gap enclosure")
axes[0].set_title("finite-size gaps: gapped AKLT vs gapless control")
axes[0].legend(fontsize=7)

# separating region: strict gate (0 points) — show the excluded band instead
G = np.array([s["gamma_inf"] for s in d["gate_grid"]])
C = np.array([s["c"] for s in d["gate_grid"]])
S = np.array([s["separating"] for s in d["gate_grid"]], dtype=float)
sc = axes[1].scatter(G, C, c=S, cmap="coolwarm", vmin=0, vmax=1, s=28)
axes[1].set_xlabel("gamma_inf")
axes[1].set_ylabel("c")
axes[1].set_title("separating-gate region (strict gate: empty)")
fig.colorbar(sc, ax=axes[1], label="separates (1) / not (0)")

# annotate the impossibility band
h_bind = max(r["gap_enclosure"][0] for r in runs["heisenberg_control"])
s_bind = min(r["gap_enclosure"][0] for r in runs["square_aklt"])
axes[1].axhline(h_bind, color="C3", ls="--", lw=1)
axes[1].text(0.02, h_bind + 0.015, "Heisenberg binding gap 0.5227\n(gamma(8) must exceed)", fontsize=7, color="C3")
axes[1].axhline(s_bind, color="C0", ls="--", lw=1)
axes[1].text(0.02, s_bind - 0.075, "square binding gap 0.3901\n(gamma(10) must stay below)", fontsize=7, color="C0")
fig.tight_layout()
fig.savefig(RESULTS / "gap_design_space.png", dpi=140)
print("figure ->", RESULTS / "gap_design_space.png")
