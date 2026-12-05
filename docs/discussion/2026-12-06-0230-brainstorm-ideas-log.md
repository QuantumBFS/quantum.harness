# Ideas Session — 2026-12-06 02:30 (Track 5 capstone, challenge #126)

Mentor: WorkBuddy automation (unattended run; default decisions stated inline).
Student context: gap-hunters team, Track 2 reproduction complete
(AKLT spectral-gap ED engine, negative control passed).

## Direction chosen (from the survey KB .knowledge/ed-aklt-gap/)

The pilot's honest gate finding: a raw threshold γ(N) = γ_inf(1 − c/N)
cannot separate gapped AKLT from gapless Heisenberg at laptop sizes — the
chain's Δ·N ≈ 6.2 stays above any threshold the honeycomb ground truth
clears until N ≳ 100. The survey KB (NOTES.md, "Key bottlenecks")
confirms this is the field's known obstruction, and challenge #126 names
the fix: separation must come from the *criterion design space* — cluster
geometry, bond weightings, boundary terms, model deformations.

## Minimum viable experiment (the "beyond" attempt)

**Question.** Does a separating Knabe-type gate exist in the threshold
family γ(N; γ_inf, c, α) = γ_inf·(1 − c/N^α) at laptop-accessible sizes?

**Runs.**
1. Square AKLT, w = 1.0, N ∈ {4, 6, 8, 9, 10, 12} — the open case.
2. Boundary-deformation probe: square AKLT, w ∈ {0.8, 0.9, 1.1, 1.2},
   N ∈ {6, 8, 9, 10} — does boundary weighting move finite-size gaps?
3. Honeycomb calibration, N ∈ {6, 8, 10} — settled case; gate should clear.
4. Negative control: spin-1/2 Heisenberg chain, N ∈ {8, 10, 12, 14} —
   gate must fail.

**Gate family search.** Grid γ_inf ∈ {0.02, 0.05, 0.1, 0.2} ×
c ∈ {0.2, 0.35, 0.5, 0.8} × α ∈ {1, 1.5, 2}. A candidate is
*separating* iff every square-AKLT run passes AND every Heisenberg run
fails. Honeycomb runs are a sanity floor (not required to pass — the
criterion is model-specific — but recorded).

**Success.** ≥1 separating candidate, with the negative control
proving the gate has teeth.

**Kill criterion.** No separating candidate after the full grid search →
stop, and report the separation frontier (the honest negative result:
which (γ_inf, c, α) regions are excluded, and where the boundary sits).

## Why this is the right scope

- It directly continues the calibrated engine from Track 2 — no new
  machinery, so every number stays regenerable from the committed script.
- It is the discrete search over proof strategies that #126 describes as
  "precisely what an autonomous agent can grind on".
- Even the negative outcome is publishable per the challenge's own
  "Why this may lead to research output" (sharper finite-size criteria /
  certified bounds for deformed models).

## Phase 3 wrap-up

Direction: threshold-family design-space search on the square-lattice
AKLT gap problem. Action items: run the grid, plot the frontier, ship the
challenge report. Recommended reading: Lemm–Sandvik–Wang 2020 (the
calibration target's deciding inequality) and Knabe 1988 (the criterion
skeleton).
