#!/usr/bin/env python3
"""Plot finite-size spectral gaps: AKLT square clusters (gapped) vs
spin-1/2 Heisenberg chain (gapless negative control). Reads the ED run
JSONs, writes a PNG into the run directory."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).resolve().parents[4] / "tracks" / "ed" / "results" / "aklt-gap-pilot"


def load(name):
    return json.loads((RESULTS / name).read_text())


def main():
    aklt = load("run-aklt-square.json")["runs"]
    heis = load("run-heisenberg-half-chain.json")["runs"]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    n_a = [r["n_sites"] for r in aklt]
    g_a = [r["gap_mid"] for r in aklt]
    n_h = [r["n_sites"] for r in heis]
    g_h = [r["gap_mid"] for r in heis]

    ax.plot(n_a, g_a, "o-", color="#c0392b", label="AKLT square clusters (gapped)")
    ax.plot(n_h, g_h, "s-", color="#2471a3", label="spin-1/2 Heisenberg chain (gapless)")
    ax.set_xlabel("cluster size N")
    ax.set_ylabel("spectral gap $\Delta(N)$")
    ax.set_title("Finite-size gap: gapped vs gapless signature")
    ax.legend()
    ax.grid(alpha=0.3)
    # guide: gapless ~ k/N through the Heisenberg points
    kappa = g_h[0] * n_h[0]
    ax.plot([8, 14], [kappa / 8, kappa / 14], "--", color="#2471a3",
            alpha=0.4, label=r"gapless guide $\sim k/N$")
    fig.tight_layout()
    out = RESULTS / "gap_finite_size.png"
    fig.savefig(out, dpi=150)
    print(f"plot -> {out}")


if __name__ == "__main__":
    main()
