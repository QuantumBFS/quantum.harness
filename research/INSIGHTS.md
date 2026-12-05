# INSIGHTS — challenge #126 design-space search

## Section A — the criterion skeleton (selected)

Knabe-type criteria reduce the infinite-lattice gap to a finite-cluster
inequality; the reduction is a theorem, the verification is certified
numerics. The honeycomb case (Lemm–Sandvik–Wang) is the calibration target:
a 36-spin cut-out verified by DMRG gives Delta > 0.006.

## Section B — the separation obstruction (selected)

A raw threshold gamma(N) = g_inf (1 - c/N) cannot separate gapped AKLT from
gapless Heisenberg at laptop sizes: the chain's Delta*N stays roughly
constant (~4.2 at N=8-14 with the corrected engine) above any threshold the
honeycomb ground truth clears. Separation must come from criterion design
(weights, geometry, boundary terms) — this is the search's object.

## Section C — engine-integrity lesson (selected, discovered this run)

Cross-validation caught an assembly bug in the Track 2 pilot engine
(aklt_gap_ed.py): its build loop summed the bond operator over all ket-index
pairs instead of the state's actual digits, voiding pilot run.json. The
Track 5 engine is triple-verified (hand diagonal, single-bond exact
spectrum, kron-embedded independent construction). Lesson: self-checks must
include a full-matrix cross-check against an independent builder, not only
bond-operator spectra.

## Section D — deformed-model bounds (context)

Certified gap bounds for boundary-deformed AKLT clusters (w != 1) are
publishable per the challenge's "why this may lead to research output" even
if the open square case stays unproven.
