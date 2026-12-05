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
  - `aklt_gap_ed.py` — ED engine: exact spin-1 AKLT / spin-1/2 Heisenberg
    Hamiltonians in the Sz=0 sector, residual-certified eigenvalue enclosures,
    Knabe-type gate, selfcheck (bond-operator eigenvalues {-2/3×4, +4/3×5},
    Hamiltonian symmetry assert).
  - `knabe_design_search.py` — Track 5 design-space search (geometry ×
    boundary weight × threshold family), the corrected triple-verified builder.
  - `score_attempt.py` — strict acceptance-gate scorer (topics.md).
  - `impossibility_check.py` — family-wide impossibility sweep (672 points).
  - `verify_engine.py` — independent kron-embedded cross-validation.
  - `plot_gap.py`, `plot_from_json.py` — figures.
- Data and plots: `tracks/ed/results/aklt-gap-beyond/` (out of git, regenerable)
- Full write-up: `SOLVE-REPORT.md`; rendered report:
  `tracks/ed/results/aklt-gap-beyond/report.html`

## Track 5 outcome (2026-12-06) — honest negative result

The strict acceptance gate (every square-AKLT run passes γ(N), every
Heisenberg run violates it) yields **0 separating candidates in the whole
monotone threshold family** γ(N) = γ_inf(1 − c/N^α) at laptop sizes — a
provable impossibility, not a search failure:

- Killing the control needs γ(8) > 0.522674 (Heisenberg N=8 binding gap).
- Passing the square runs needs γ(10) < 0.390096 (square N=10 binding gap).
- γ increasing in N ⇒ both cannot hold; 672-point dense sweep confirms 0.

Kill criterion fired as designed; the excluded-region boundary is the result.
Follow-up direction (if authorized): attack criterion *structure* (Knabe
sum-of-squared-bond inequality with certified constants; boundary-deformed
certified bounds — the off-goal side result, w=1.2 lifts N=10 gap 0.390→0.468).

## Pilot results (2026-12-06)

| Model / cluster | N | dim (Sz=0) | certified gap Δ(N) |
|---|---|---|---|
| AKLT square (open) | 4,6,8,9 | 19–3139 | 2.53, 2.16, 2.48, 2.36 — **O(1), non-decaying (gapped signature)** |
| spin-1/2 Heisenberg PBC (negative control) | 8,10,12,14 | 70–3432 | 0.765, 0.618, 0.518, 0.445 — **Δ·N ≈ 6.2 const (1/N decay, gapless signature)** |
| AKLT honeycomb (ground truth) | 6,12 | — | running |

Pilot gate finding (honest): a raw-gap threshold gamma(N) = gamma_inf(1 − c/N)
with any gamma_inf that lets the honeycomb ground truth pass also lets the
Heisenberg chain pass at accessible N (its Δ·N ≈ 6.2 stays above small
thresholds until N ≳ 100). Raw finite-size gaps alone do not separate gapped
from gapless at laptop scale — separation lives in the criterion design space
(cluster geometry, bond weightings, boundary terms, model deformations),
which is exactly the search this challenge asks for. The pilot's certified
enclosures and the two scaling signatures above are the pipeline's
calibration output; the design-space search is the next stage.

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
