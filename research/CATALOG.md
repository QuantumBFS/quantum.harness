# CATALOG — survey output for challenge #126

KB: .knowledge/ed-aklt-gap/ (INDEX.md, references.bib, NOTES.md).

## References (all metadata verified 2026-12-06)

| key | paper | role |
|---|---|---|
| affleck1987 | Affleck, Kennedy, Lieb, Tasaki, PRL 59, 799 (1987) | the model family |
| knabe1988 | Knabe, J. Stat. Phys. 52, 627 (1988) | finite-size criterion skeleton |
| lemmsandvikwang2020 | Lemm, Sandvik, Wang, PRL 124, 177204 (2020) | honeycomb calibration target (36-spin cut-out, Delta > 0.006) |
| pomatawei2019 | Pomata, Wei, PRB 100, 094429 (2019) | decorated square lattices settled |
| pomatawei2020 | Pomata, Wei, PRL 124, 177203 (2020) | 2D degree-3 lattices settled |

## Design axes (from NOTES.md "Key bottlenecks")

1. cluster geometry (square rectangles, honeycomb flakes)
2. boundary-bond weight w (design probe: w in {0.8, 0.9, 1.0, 1.1, 1.2})
3. threshold family gamma(N) = g_inf (1 - c / N^alpha), grid over
   (g_inf, c, alpha) in {0.02..0.9} x {0.2..0.8} x {1, 1.5, 2}

## Negative control

spin-1/2 Heisenberg PBC chain, N in {8, 10, 12, 14} — must fail any separating
gate (challenge verification plan requirement).
