# gap-hunters — solve report (pilot stage)

Challenge #126, branch `challenge/ed-aklt-gap`. Pipeline: ED engine with
certified enclosures → finite-size signatures → design-space framing.

## Run

```
.venv/Scripts/python.exe tracks/ed/solutions/gap-hunters-126/aklt_gap_ed.py --geometry honeycomb --sizes 6
.venv/Scripts/python.exe tracks/ed/solutions/gap-hunters-126/aklt_gap_ed.py --geometry square --sizes 4,6,8,9
.venv/Scripts/python.exe tracks/ed/solutions/gap-hunters-126/aklt_gap_ed.py --negative-control --geometry chain --sizes 8,10,12,14
```

## Results (certified enclosures, Sz=0 sector)

| Model / cluster | N | dim | Δ(N) | signature |
|---|---|---|---|---|
| AKLT honeycomb (ground truth) | 6 | 141 | 2.489 | gapped |
| AKLT square (open) | 4,6,8,9 | 19–3139 | 2.53, 2.16, 2.48, 2.36 | **O(1), non-decaying** |
| spin-1/2 Heisenberg PBC (negative control) | 8–14 | 70–3432 | 0.765→0.445 | **Δ·N ≈ 6.2 const → 1/N decay** |

Figure: `tracks/ed/results/aklt-gap-pilot/gap_finite_size.png`.

## Verification state

- Bond-operator selfcheck: eigenvalues {-2/3 ×4, +4/3 ×5} exact ✓ (catches operator bugs)
- Hamiltonian symmetry asserted at build ✓
- Enclosures residual-certified (r + float-rounding bound); widths ~1e-12 on dense path
- Negative control behaves as a gapless model must (1/N decay) ✓
- Bugs found and fixed en route: bond-indexing, spin-1 operator normalization,
  double-counted flip-flop term, one-triangle-only assembly (H asymmetric),
  shift-invert sigma on an in-spectrum eigenvalue. Each now gated by selfcheck.

## Honest gate finding (pilot)

A raw-gap threshold γ(N) = γ_inf(1 − c/N) cannot separate gapped AKLT from
gapless Heisenberg at laptop-accessible N: the chain's Δ·N ≈ 6.2 stays above
any γ_inf that the honeycomb ground truth also clears, until N ≳ 100.
Separation lives in the criterion design space — cluster geometry, bond
weightings, boundary terms, model deformations — each design choice yielding
a concrete inequality with an instant numerical oracle. That search is the
challenge; the pilot delivered the calibrated engine and the two scaling
signatures that any candidate inequality must reproduce.

## Next

- Honeycomb N=6 ground truth done (Δ = 2.489, certified). N=12 (coronene-like
  flake): dim = 73789 — dense eigh infeasible (43 GB), eigsh feasible but the
  pure-Python builder needs ~10^8 iterations (hours on a laptop); the 1h22m
  attempt did not finish the build. Compute-feasibility boundary documented;
  larger clusters need a vectorized builder or DMRG (ITensors in julia-env).
- Design-space search: enumerate (geometry, weighting, boundary) candidates,
  compute certified Δ per candidate, test refined Knabe-type inequalities.

---

## TRACK 5 CORRECTION (2026-12-06) — pilot numbers voided

Cross-validation for the Track 5 design-space search caught an **assembly
bug in this pilot engine** (`build_hamiltonian` in aklt_gap_ed.py): the
assembly loop summed the bond operator over *all* ket-index pairs instead of
the state's actual digits at the bond sites. Every number in the pilot
`run.json` files above (square gaps 2.53/2.16/2.48/2.36, Heisenberg
0.765→0.445) was produced by that buggy code and is **void**.

Verification chain that established this (see `verify_engine.py`):
1. Hand-checked diagonal of the 2x2 cluster: correct value -4/3 per
   config (2,0,0,2); the buggy engine produced a different matrix.
2. Single-bond Sz=0 block: correct engine reproduces the exact spectrum
   {-2/3, -2/3, +4/3} (S_tot = 0, 1, 2); the kron-embedded independent
   construction agrees (square N=4 gap 0.6667, N=6 gap 0.4325).
3. Heisenberg N=8: correct gap 0.5227 (two independent builders agree),
   not 0.7654.

The **qualitative pilot conclusions survive** (AKLT gaps O(1) and
non-decaying; Heisenberg Delta ~ 1/N with Delta*N ≈ 4.2 const), but every
quoted number must be recomputed. The Track 5 engine
(`knabe_design_search.py`) is the corrected, triple-verified builder; its
results live under `tracks/ed/results/aklt-gap-beyond/`.

Lesson recorded in research/INSIGHTS.md Section C: self-checks must include
a full-matrix cross-check against an independent builder, not only
bond-operator spectra.

---

## TRACK 5 OUTCOME (2026-12-06) — the design-space search result

Attempt 001 (see `.worktrees/attempt-001/LOG.md`, scored under the strict
acceptance gate from `research/topics.md`):

- 20 certified gap enclosures: square AKLT N ∈ {4,6,8,9,10}; boundary-weight
  probes w ∈ {0.8,0.9,1.1,1.2} × N ∈ {6,8,9,10}; honeycomb N=6; Heisenberg
  N ∈ {8,10,12,14}. Residuals ≤ 4.4e-10 (limit 1e-8) — certification held.
- 96-point gate grid + 672-point dense impossibility sweep:
  **0 separating candidates** — provable, not a search miss:
  γ(8) > 0.522674 (kill the control) and γ(10) < 0.390096 (pass the square
  runs) cannot both hold because γ is increasing in N.
- Kill criterion fired as designed. The excluded-region boundary is the
  result: raw-gap threshold families cannot separate gapped square AKLT from
  gapless Heisenberg at laptop sizes; separation must come from criterion
  structure (Knabe's sum-of-squared-bond inequality with certified constants,
  boundary-deformed certified bounds).
- Off-goal side result: boundary weighting w=1.2 lifts the square N=10 gap
  0.390 → 0.468 (certified) — deformed-model bounds are publishable per the
  challenge's "why this may lead to research output".
- Wall-clock note: the scored run hit the 1800 s limit on the two N=12
  decompositions; the recorded quick-mode subset covers all binding
  constraints. Follow-up batches must time-box N=12 or budget it separately.

Full write-up: `tracks/ed/results/aklt-gap-beyond/report.html` (rendered from
`report.json`; regenerable via `knabe_design_search.py` +
`score_attempt.py` + `impossibility_check.py`). Cycle reflection:
`docs/discussion/2026-12-06-0500-cycle-01.md`.

