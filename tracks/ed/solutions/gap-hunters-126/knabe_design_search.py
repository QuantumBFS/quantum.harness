#!/usr/bin/env python3
"""gap-hunters challenge #126 — Track 5 capstone: Knabe-type gate design-space search.

Continues the Track 2 pilot engine (aklt_gap_ed.py): certified eigenvalue
enclosures via residual + float-rounding bound. This run searches the
threshold family

    gamma(N; gamma_inf, c, alpha) = gamma_inf * (1 - c / N**alpha)

over (geometry, boundary weight w) for a SEPARATING gate: passes every
square-lattice AKLT run and fails every spin-1/2 Heisenberg run (negative
control), at laptop-accessible sizes.

Design axes:
  - square AKLT, w = 1.0,        N in {4,6,8,9,10,12}   (open case)
  - boundary-weight probe,        w in {0.8,0.9,1.1,1.2}, N in {6,8,9,10}
  - honeycomb AKLT (calibration), N in {6,12}             (settled case)
  - Heisenberg chain (control),   N in {8,10,12,14}       (must fail)

Boundary bond = bond with >=1 endpoint on the cluster edge; its bond
Hamiltonian is scaled by w. Certification chain identical to the pilot:
[E - r - eps, E + r + eps] per eigenvalue, gap enclosure from both.

Usage:
  python knabe_design_search.py            # full search
  python knabe_design_search.py --quick    # skip N=12 (dense/slow)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

ROOT = Path(__file__).resolve().parents[4]
RESULTS = ROOT / "tracks" / "ed" / "results" / "aklt-gap-beyond"
RESULTS.mkdir(parents=True, exist_ok=True)

U = 2.220446049250313e-16
SAFETY = 100.0

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aklt_gap_ed import (  # noqa: E402
    honeycomb_cluster, heisenberg_cluster, selfcheck, square_cluster,
    spin1_ops, bond_hamiltonian_spin1, bond_hamiltonian_spinhalf,
)


def build(sites, bonds, model, w=1.0):
    """Full assembly with boundary weighting; see module docstring."""
    if model == "aklt":
        d, szv, hb = 3, [1, 0, -1], bond_hamiltonian_spin1(*spin1_ops())
        # square_cluster -> tuples of ints; honeycomb_cluster -> tuples of floats
        geometry = "square" if sites and isinstance(sites[0], tuple) \
            and all(isinstance(v, (int, np.integer)) for s in sites
                    for v in s) else "honeycomb"
    else:
        d, szv, hb = 2, [0.5, -0.5], bond_hamiltonian_spinhalf()
        geometry = "chain"
    n = len(sites)
    states = [s for s in range(d ** n)
              if sum(szv[(s // d ** i) % d] for i in range(n)) == 0]
    states = np.array(states, dtype=np.int64)
    dim = len(states)
    lookup = np.full(d ** n, -1, dtype=np.int64)  # state -> basis index
    lookup[states] = np.arange(dim)

    if geometry == "square":
        a = max(int(x) for x, _ in sites) + 1
        b = max(int(y) for _, y in sites) + 1
        edge = {(x, y) for x, y in sites
                if x in (0, a - 1) or y in (0, b - 1)}
    elif geometry == "honeycomb":
        edge = set(sites[6:])  # builder: inner ring first, outer ring after
    else:
        edge = set()  # 1D chain PBC: no boundary weighting

    rows, cols, vals = [], [], []
    for bi, (ia, ib) in enumerate(bonds):
        wb = w if ((geometry != "chain") and
                   (sites[ia] in edge or sites[ib] in edge)) else 1.0
        da, db = d ** ia, d ** ib
        sa = (states // da) % d
        sb = (states // db) % d
        for la in range(d):
            mla = sa == la
            if not mla.any():
                continue
            idx_a = np.where(mla)[0]
            ssa = states[idx_a]
            for lb in range(d):
                mlb = (ssa // db) % d == lb
                if not mlb.any():
                    continue
                idx = idx_a[np.where(mlb)[0]]
                sss = ssa[mlb]
                base = sss - la * da - lb * db
                for lap in range(d):
                    for lab in range(d):
                        coef = hb[lap * d + lab, la * d + lb]
                        if coef == 0.0:
                            continue
                        new = base + lap * da + lab * db
                        j = lookup[new]
                        rows.append(idx)
                        cols.append(j)
                        vals.append(np.full(len(idx), coef * wb))
    rows = np.concatenate(rows)
    cols = np.concatenate(cols)
    vals = np.concatenate(vals)
    H = coo_matrix((vals, (rows, cols)), shape=(dim, dim)).tocsr()
    H = ((H + H.T) * 0.5).tocsr()  # symmetrize (assembly adds both triangles)
    if (np.abs(H - H.T)).max() > 1e-9:
        raise RuntimeError("Hamiltonian not symmetric — assembly bug")
    return H, dim


def certified_gap(sites, bonds, model, w=1.0, k=2):
    """Certified gap enclosure; same chain as the pilot engine."""
    H, dim = build(sites, bonds, model, w)
    n_bonds = len(bonds)
    sigma = -2.0 * n_bonds if model == "aklt" else -0.6 * len(sites)
    norm_inf = np.abs(H).sum(axis=1).max()
    eps = SAFETY * norm_inf * dim * U
    if dim <= 3000:
        vals, vecs = np.linalg.eigh(H.toarray())
    else:
        vals, vecs = eigsh(H, k=k, sigma=sigma, which="LM", tol=1e-10)
        order = np.argsort(vals)
        vals, vecs = vals[order], vecs[:, order]
    E0, E1 = float(vals[0]), float(vals[1])
    Hf = H.toarray() if dim <= 3000 else H
    r0 = np.linalg.norm(Hf @ vecs[:, 0] - E0 * vecs[:, 0])
    r1 = np.linalg.norm(Hf @ vecs[:, 1] - E1 * vecs[:, 1])
    gap_lo = (E1 - r1 - eps) - (E0 + r0 + eps)
    gap_hi = (E1 + r1 + eps) - (E0 - r0 - eps)
    return {
        "n_sites": len(sites), "dim": dim,
        "E0": E0, "E1": E1,
        "residual0": float(r0), "residual1": float(r1), "eps": float(eps),
        "gap_enclosure": [float(gap_lo), float(gap_hi)],
        "gap_mid": float((gap_lo + gap_hi) / 2),
    }


def gate(n, res, gamma_inf, c, alpha):
    gamma = gamma_inf * (1.0 - c / n ** alpha)
    return {"gamma_inf": gamma_inf, "c": c, "alpha": alpha,
            "gamma": gamma,
            "passed": bool(res["gap_enclosure"][0] > gamma),
            "gap_lo": res["gap_enclosure"][0]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true",
                    help="skip N=12 runs (slow sparse path)")
    args = ap.parse_args()
    selfcheck()

    runs = {"square_aklt": [], "w_probe": [], "honeycomb_aklt": [],
            "heisenberg_control": []}

    def run_case(key, builder, model, ns, w=1.0, tag=""):
        for n in ns:
            try:
                sites, bonds = builder(n)
            except ValueError as e:
                print(f"skip {key} N={n}: {e}")
                continue
            res = certified_gap(sites, bonds, model, w=w)
            res["w"] = w
            res["tag"] = tag
            runs[key].append(res)
            print(f"{key:18s} N={n:3d} dim={res['dim']:7d} "
                  f"gap=[{res['gap_enclosure'][0]:+.4f}, "
                  f"{res['gap_enclosure'][1]:+.4f}] w={w}")

    # 1. open case
    run_case("square_aklt", square_cluster, "aklt",
             [4, 6, 8, 9, 10] + ([] if args.quick else [12]))
    # 2. boundary-weight probe
    for w in (0.8, 0.9, 1.1, 1.2):
        run_case("w_probe", square_cluster, "aklt", [6, 8, 9, 10],
                 w=w, tag=f"w={w}")
    # 3. calibration (settled case)
    run_case("honeycomb_aklt", honeycomb_cluster, "aklt",
             [6] + ([] if args.quick else [12]))
    # 4. negative control (must fail any separating gate)
    run_case("heisenberg_control", heisenberg_cluster,
             "heisenberg-half", [8, 10, 12, 14])

    # gate-family grid search
    grid = [(g, c, a) for g in (0.02, 0.05, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9)
            for c in (0.2, 0.35, 0.5, 0.8) for a in (1.0, 1.5, 2.0)]
    square = runs["square_aklt"]
    heisenberg = runs["heisenberg_control"]
    honey = runs["honeycomb_aklt"]
    search = []
    for g_inf, c, alpha in grid:
        sq_pass = all(gate(r["n_sites"], r, g_inf, c, alpha)["passed"]
                      for r in square)
        h_pass = all(gate(r["n_sites"], r, g_inf, c, alpha)["passed"]
                     for r in heisenberg)
        sep = sq_pass and not h_pass
        hm_pass = all(gate(r["n_sites"], r, g_inf, c, alpha)["passed"]
                      for r in honey)
        search.append({"gamma_inf": g_inf, "c": c, "alpha": alpha,
                       "square_all_pass": sq_pass,
                       "heisenberg_all_pass": h_pass,
                       "separating": sep,
                       "honeycomb_all_pass": hm_pass})
        if sep:
            print(f"SEPARATING GATE: gamma_inf={g_inf} c={c} alpha={alpha}")

    n_sep = sum(1 for s in search if s["separating"])
    print(f"\ngrid: {len(grid)} candidates, separating: {n_sep}")

    out = {"engine": "knabe_design_search (Track 5 capstone)",
           "runs": runs, "gate_grid": search,
           "n_separating": n_sep}
    outfile = RESULTS / "run-knabe-design-search.json"
    outfile.write_text(json.dumps(out, indent=2))
    print(f"results -> {outfile}")

    # plot
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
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
        # frontier: separating region in (gamma_inf, c)
        G = np.array([s["gamma_inf"] for s in search])
        C = np.array([s["c"] for s in search])
        S = np.array([s["separating"] for s in search], dtype=float)
        sc = axes[1].scatter(G, C, c=S, cmap="coolwarm", vmin=0, vmax=1,
                             s=28)
        axes[1].set_xlabel("gamma_inf")
        axes[1].set_ylabel("c")
        axes[1].set_title("separating-gate region (red = separates)")
        fig.colorbar(sc, ax=axes[1], label="separates (1) / not (0)")
        fig.tight_layout()
        fig.savefig(RESULTS / "gap_design_space.png", dpi=140)
        print(f"figure -> {RESULTS / 'gap_design_space.png'}")
    except Exception as e:  # pragma: no cover
        print(f"plot skipped: {e}")


if __name__ == "__main__":
    main()
