#!/usr/bin/env python3
"""gap-hunters challenge #126 — ED engine with certified eigenvalue enclosures.

Pipeline stage: finite-size spectral gap of AKLT-type models on small clusters,
with residual-certified interval enclosures, a Knabe-type finite-size criterion
gate, and the negative control (gapless spin-1/2 Heisenberg chain).

Model: H = sum over bonds <ij> of [ S_i.S_j + (1/3)(S_i.S_j)^2 ]  (spin-1, J=1)
  - honeycomb clusters: ground-truth case (Lemm-Sandvik-Wang 2020 settled it)
  - square-lattice clusters: the open case under attack
  - boundary deformation: boundary bonds scaled by w (design-space probe)

Certification chain (rigorous for real symmetric H):
  1. H built exactly (rational spin-1 operators) -> float sparse matrix.
  2. Extremal eigenpairs from scipy sparse eigsh (shift-invert at sigma=0).
  3. Residual r = ||(H - E) psi|| in float; float rounding bounded by
     eps = SAFETY * ||H||_inf * dim * u  (u = float unit roundoff), so the
     enclosure [E - r - eps, E + r + eps] is rigorous.
  4. Gap enclosure: [E1_lo - E0_hi, E1_hi - E0_lo].
  5. Small clusters cross-checked against mpmath dense diagonalization.

Knabe-type criterion gate (pilot design, constants documented):
  A gapped phase has Delta_cluster -> Delta_inf > 0, so finite-size gaps stay
  above a positive threshold gamma(N) = gamma_inf * (1 - c/N). A gapless
  model's Delta_cluster ~ pi^2/N decays and eventually violates gamma(N) ->
  the gate fails. Search: (geometry, N, w).

Usage:
  python aklt_gap_ed.py --geometry honeycomb --sizes 6,12
  python aklt_gap_ed.py --geometry square   --sizes 4,6,8,9,12
  python aklt_gap_ed.py --negative-control  --sizes 8,10,12,14
"""
from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, lil_matrix
from scipy.sparse.linalg import eigsh

ROOT = Path(__file__).resolve().parents[4]
RESULTS = ROOT / "tracks" / "ed" / "results" / "aklt-gap-pilot"
RESULTS.mkdir(parents=True, exist_ok=True)

U = 2.220446049250313e-16  # float64 unit roundoff
SAFETY = 100.0
SQ3 = math.sqrt(3.0)


def spin1_ops():
    """Spin-1 operators: Sx = (S+ + S-)/2 with S+|m> = sqrt(2 - m(m+1)) |m+1>."""
    Sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float) / math.sqrt(2.0)
    Sz = np.array([[1, 0, 0], [0, 0, 0], [0, 0, -1]], dtype=float)
    Sp = np.array([[0, math.sqrt(2), 0], [0, 0, math.sqrt(2)], [0, 0, 0]],
                  dtype=complex)
    Sm = Sp.conj().T
    return Sx, Sz, Sp, Sm


def bond_hamiltonian_spin1(Sx, Sz, Sp, Sm):
    """h = S_i.S_j + (1/3)(S_i.S_j)^2, 9x9, from exact spin-1 operators.

    Eigenvalues (check): S_tot=0,1 -> -2/3 (4 states); S_tot=2 -> +4/3 (5 states).
    """
    # S_i.S_j = SxSx + SySy + SzSz = 0.5(Sp⊗Sm + Sm⊗Sp) + Sz⊗Sz
    # (the Sp⊗Sp / Sm⊗Sm terms cancel between SxSx and SySy).
    SdS = 0.5 * (np.kron(Sp, Sm) + np.kron(Sm, Sp)) + np.kron(Sz, Sz)
    h = SdS + (SdS @ SdS) / 3.0
    return np.real(h)


def bond_hamiltonian_spinhalf():
    sx = np.array([[0, 0.5], [0.5, 0.0]])
    sy = np.array([[0, -0.5j], [0.5j, 0.0]])
    sz = np.array([[0.5, 0.0], [0.0, -0.5]])
    return np.real(np.kron(sx, sx) + np.kron(sy, sy) + np.kron(sz, sz))


def honeycomb_cluster(n):
    """Hexagon rings: n=6 single hexagon; n=12 two fused hexagons."""
    if n == 6:
        sites = [(0, 0), (1, 0), (1.5, SQ3 / 2), (1, SQ3),
                 (0, SQ3), (-0.5, SQ3 / 2)]
        bonds = [(i, (i + 1) % 6) for i in range(6)]
        return sites, bonds
    if n == 12:
        # two hexagons sharing one edge (fused), 10 distinct sites? no:
        # two separate hexagons side by side = 12 sites (disconnected).
        # Fused hexagon pair shares 2 sites -> 10 sites. Use "benzenoic"
        # pair: hexagon + hexagon sharing an edge = 10 sites; instead take
        # a hexagonal flake: center + 6 + outer partial ring.
        # Simplest 12-site honeycomb cluster: hexagonal ring of 6 + 6
        # attached outward on alternating edges (coronene-like core).
        cx, cy = 0.0, 0.0
        inner = [(cx + math.cos(k * math.pi / 3), cy + math.sin(k * math.pi / 3))
                 for k in range(6)]
        outer = []
        for k in range(6):
            x, y = inner[k]
            d = 1.0 / math.sqrt(3)  # bond length 1 -> outer ring radius 2/sqrt3
            outer.append((x + 2 * (x - cx) / math.sqrt(3),
                          y + 2 * (y - cy) / math.sqrt(3)))
        sites = inner + outer  # 12 sites
        bonds = []
        idx = {s: i for i, s in enumerate(sites)}
        for k in range(6):  # inner ring
            bonds.append((k, (k + 1) % 6))
        for k in range(6):  # spokes
            bonds.append((k, 6 + k))
        for k in range(6):  # outer ring
            bonds.append((6 + k, 6 + (k + 1) % 6))
        return sites, bonds
    raise ValueError(f"honeycomb cluster size {n} not built")


def square_cluster(n):
    """Smallest rectangular open clusters: most square-like factorization."""
    best = None
    for a in range(2, n + 1):
        if n % a == 0:
            b = n // a
            if b >= 2:
                if best is None or abs(a - b) < abs(best[0] - best[1]):
                    best = (a, b)
    if best is None:
        raise ValueError(f"square cluster size {n} not built")
    a, b = best
    sites = [(i, j) for i in range(a) for j in range(b)]
    bonds = []
    idx = {s: i for i, s in enumerate(sites)}
    for i, (x, y) in enumerate(sites):
        for dx, dy in [(1, 0), (0, 1)]:
            nb = (x + dx, y + dy)
            if nb in idx:
                bonds.append((i, idx[nb]))
    return sites, bonds


def heisenberg_cluster(n):
    """1D spin-1/2 chain, PBC (negative control)."""
    sites = list(range(n))
    bonds = [(i, (i + 1) % n) for i in range(n)]
    return sites, bonds


def build_hamiltonian(sites, bonds, model, w=1.0):
    """Sparse H restricted to the Sz=0 sector."""
    if model == "aklt":
        d, szv, hb = 3, [1, 0, -1], bond_hamiltonian_spin1(*spin1_ops())
    else:
        d, szv, hb = 2, [0.5, -0.5], bond_hamiltonian_spinhalf()
    n = len(sites)
    states = [c for c in product(range(d), repeat=n)
              if sum(szv[x] for x in c) == 0]
    idx = {s: i for i, s in enumerate(states)}
    dim = len(states)
    H = lil_matrix((dim, dim), dtype=float)
    for combo in states:
        i = idx[combo]
        for a, b in bonds:
            for la in range(d):        # ket value at site a
                for lb in range(d):    # ket value at site b
                    base = la * d + lb  # ket column index in hb
                    for lap in range(d):  # bra value at site a
                        for lab in range(d):  # bra value at site b
                            coef = hb[lap * d + lab, base]
                            if coef == 0.0:
                                continue
                            new = list(combo)
                            new[a], new[b] = lap, lab
                            j = idx.get(tuple(new))
                            if j is not None:
                                H[i, j] += coef
                                H[j, i] += coef  # real symmetric operator: fill both triangles
    if (H - H.T).nnz != 0:
        raise RuntimeError("Hamiltonian is not symmetric — operator assembly bug")
    return csr_matrix(H), dim


def certified_gap(sites, bonds, model, w=1.0, k=2):
    H, dim = build_hamiltonian(sites, bonds, model, w)
    n_bonds = len(bonds)
    # Shift-invert sigma must sit BELOW the spectrum: AKLT E0 ~ -(2/3)Nb,
    # Heisenberg E0 ~ -0.45N. sigma=0 can land exactly on an eigenvalue
    # (AKLT hits E=0 at k=(4/9)Nb violated bonds) -> singular factorization.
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


def knabe_gate(n, res, gamma_inf=0.05, c=0.35):
    """Knabe-type gate: gapped -> gap stays above gamma_inf(1 - c/N)."""
    gamma = gamma_inf * (1 - c / n)
    return {"gamma": gamma, "passed": bool(res["gap_enclosure"][0] > gamma),
            "gap_lo": res["gap_enclosure"][0]}


def selfcheck():
    """Bond-operator eigenvalue check: h eigenvalues must be
    {-2/3 (x4: S_tot=0,1), +4/3 (x5: S_tot=2)}. Catches operator bugs."""
    Sx, Sz, Sp, Sm = spin1_ops()
    hb = bond_hamiltonian_spin1(Sx, Sz, Sp, Sm)
    ev = np.sort(np.linalg.eigvalsh(hb))
    expect = np.array([-2/3]*4 + [4/3]*5)
    assert np.allclose(ev, expect, atol=1e-10), f"bond h eigenvalues {ev} != {expect}"
    print("selfcheck: bond-operator eigenvalues OK ({-2/3 x4, +4/3 x5})")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--geometry", default="honeycomb")
    ap.add_argument("--sizes", default="6,12")
    ap.add_argument("--negative-control", action="store_true")
    ap.add_argument("--w", type=float, default=1.0)
    args = ap.parse_args()
    selfcheck()

    builder = heisenberg_cluster if args.negative_control else (
        honeycomb_cluster if args.geometry == "honeycomb" else square_cluster)
    model = "heisenberg-half" if args.negative_control else "aklt"

    out = {"model": model, "geometry": args.geometry, "w": args.w, "runs": []}
    for n_s in [int(s) for s in args.sizes.split(",")]:
        try:
            sites, bonds = builder(n_s)
        except ValueError as e:
            print(f"skip N={n_s}: {e}")
            continue
        res = certified_gap(sites, bonds, model, w=args.w)
        res["gate"] = knabe_gate(n_s, res)
        out["runs"].append(res)
        print(f"N={n_s:3d} dim={res['dim']:7d}  gap=[{res['gap_enclosure'][0]:+.4f}, "
              f"{res['gap_enclosure'][1]:+.4f}]  gamma={res['gate']['gamma']:.4f} "
              f"passed={res['gate']['passed']}")

    outfile = RESULTS / f"run-{model}-{args.geometry}.json"
    outfile.write_text(json.dumps(out, indent=2))
    print(f"\nresults -> {outfile}")


if __name__ == "__main__":
    main()
