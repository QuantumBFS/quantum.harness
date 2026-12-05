#!/usr/bin/env python3
"""Fourth check (proper): kron-built AKLT clusters via outer-product embedding.

A two-site operator hb on sites (a,b) is placed as
    sum_{i,j} hb[i,j] * (|i><i| at a) (x) ... (|j><j| at b)
with identities elsewhere — works for ANY bond, adjacent or not.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aklt_gap_ed import square_cluster


def aklt_kron(sites, bonds):
    Sx = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]) / np.sqrt(2)
    Sz = np.diag([1.0, 0.0, -1.0])
    Sp = np.array([[0, np.sqrt(2), 0], [0, 0, np.sqrt(2)], [0, 0, 0]],
                  dtype=complex)
    Sm = Sp.conj().T
    SdS = 0.5 * (np.kron(Sp, Sm) + np.kron(Sm, Sp)) + np.kron(Sz, Sz)
    hb = np.real(SdS + SdS @ SdS / 3)
    d = 3
    n = len(sites)
    H = np.zeros((d ** n, d ** n))
    eye = np.eye(d)
    for a, b in bonds:
        for i in range(d):
            for j in range(d):
                coef = hb[i * d + j, i * d + j]  # diagonal part
                if coef != 0.0:
                    ops = [eye for _ in range(n)]
                    ops[a] = np.eye(d)  # placeholder, set below
        # full assembly: for each (i,j) pair, embed |i><j| at a and b
        for i in range(d):
            for j in range(d):
                for k in range(d):
                    for l in range(d):
                        coef = hb[i * d + j, k * d + l]
                        if coef == 0.0:
                            continue
                        ops = [eye for _ in range(n)]
                        ea = np.zeros((d, d))
                        ea[i, k] = 1.0
                        eb = np.zeros((d, d))
                        eb[j, l] = 1.0
                        ops[a] = ea
                        ops[b] = eb
                        op = np.array([[1.0]])
                        for o in ops:
                            op = np.kron(op, o)
                        H += coef * op
    mask = []
    for s in range(d ** n):
        digs = [(s // d ** i) % d for i in range(n)]
        if sum((1, 0, -1)[x] for x in digs) == 0:
            mask.append(s)
    sub = H[np.ix_(mask, mask)]
    return sub, len(mask)


for name, builder, n in [("square N=4", square_cluster, 4),
                         ("square N=6", square_cluster, 6)]:
    sites, bonds = builder(n)
    sub, dim = aklt_kron(sites, bonds)
    ev = np.linalg.eigvalsh(sub)
    print(f"kron-embedded AKLT {name}: gap = {ev[1]-ev[0]:.10f}  dim {dim}")
