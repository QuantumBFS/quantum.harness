# Topics — challenge #126 design-space search (chosen topic)

## Chosen topic: knabe-design-space

Does a separating Knabe-type finite-size criterion exist for the
square-lattice AKLT model at laptop-accessible sizes? Search the threshold
family gamma(N; g_inf, c, alpha) = g_inf * (1 - c / N**alpha) over the
design axes (cluster geometry, boundary-bond weight w), calibrated on the
settled honeycomb case and gated by the gapless Heisenberg negative control.

### Metrics

- separating_candidates: count of (g_inf, c, alpha) grid points passing all
  square-AKLT runs and failing all Heisenberg runs
- min_square_margin: min over square runs of (gap_lo - gamma(N)); must be > 0
- max_heisenberg_margin: max over Heisenberg runs of (gap_lo - gamma(N));
  must be < 0 for a separating gate
- calibration_floor: honeycomb runs recorded (sanity floor, not required)

### Acceptance gate

A design point PASSES iff: (a) every square-AKLT run clears gamma(N) with a
positive certified margin, (b) every Heisenberg-chain run violates gamma(N)
(negative control — the gate has teeth), (c) enclosures are residual-certified
with residuals < 1e-8 and float-rounding bounds explicit. The kill criterion:
no separating candidate after the full grid -> report the excluded region
boundary as the honest negative result.
