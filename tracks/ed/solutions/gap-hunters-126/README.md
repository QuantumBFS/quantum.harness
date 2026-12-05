# gap-hunters — challenge #126: A computer-assisted spectral gap theorem for an open AKLT lattice

Registration README for the challenge registered via PR against
`QuantumBFS/quantum.harness` (catalog issue #126, released by Fable / Claude
Fable 5). This file doubles as the team's challenge README; the attempt itself
lives on the same branch (`challenge/ed-aklt-gap`).

## Research question

Does the AKLT model on the square lattice (and decorated / 3D relatives) have
a nonzero spectral gap — and can that gap be *rigorously certified* by a
machine-checked inequality?

This goes beyond the settled honeycomb case (Lemm–Sandvik–Wang 2020;
Pomata–Wei 2019/2020) by rebuilding the Knabe/Lemm finite-size criterion
machinery with rigorous constants, then searching the criterion design space
(cluster geometry, weightings, boundary terms, model deformations) for a
combination whose threshold inequality is satisfied by a numerically
certifiable finite-size gap — verified end-to-end in interval arithmetic, with
a negative control (the pipeline must fail to certify a gapless model, e.g.
the spin-1/2 Heisenberg chain).

## Target

A rigorous positive lower bound on the spectral gap of an AKLT-type model on
a lattice where the gap is currently unproven, with the deciding inequality
machine-checked. The finite-size criterion itself is written as a
human-readable proof with symbolically derived constants; Lean formalization
of the criterion is the stretch goal.

## Pipeline (planned)

1. **Step zero** — verify the current open/settled status of each candidate
   lattice in the literature (anything settled since early 2026 is excluded).
2. **Rebuild** — Knabe-type finite-size criteria with rigorous constants;
   ED/DMRG stack whose outputs carry certified error bounds (interval
   arithmetic on final eigenvalue enclosures).
3. **Ground truth** — reproduce the honeycomb AKLT case end-to-end.
4. **Attack** — systematic search over the criterion design space; each
   design choice yields a concrete inequality, each with an instant
   numerical oracle.
5. **Negative control** — must fail to certify a gap for a known gapless
   model (spin-1/2 Heisenberg chain).

## Artifacts

- Scripts and certified numerics: `tracks/ed/solutions/gap-hunters-126/`
- Data and plots: `tracks/ed/results/<run>/` (out of git, regenerable)

## Team

| | |
|---|---|
| **Team name** | gap-hunters |
| **Members** | Registered by ysu35257-sketch |

## References

- Affleck, Kennedy, Lieb, Tasaki, PRL 59, 799 (1987).
- Knabe, J. Stat. Phys. 52, 627 (1988) — finite-size gap criterion.
- Lemm, Sandvik, Wang, PRL 124, 177204 (2020) — hexagonal AKLT gap.
- Pomata, Wei, PRB 100, 094429 (2019); PRL 124, 177203 (2020) — decorated
  square lattices, degree-3 lattices.
