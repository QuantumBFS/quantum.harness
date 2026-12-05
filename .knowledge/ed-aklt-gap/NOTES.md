# NOTES.md — certified spectral-gap machinery for AKLT-type models

Built by /survey on 2026-12-06 for challenge #126 (design-space search over
Knabe-type finite-size criteria). Every reference below was verified against
Semantic Scholar / CrossRef; see references.bib.

## Field landscape

- **The model family.** The spin-1 AKLT Hamiltonian
  $H=\sum_{\langle ij\rangle}\left[\mathbf{S}_i\!\cdot\!\mathbf{S}_j+
  \tfrac13(\mathbf{S}_i\!\cdot\!\mathbf{S}_j)^2\right]$ was introduced by
  [@affleck1987] as a valence-bond-solid (VBS) antiferromagnet with exact
  valence-bond ground states. Its 1D chain is the canonical Haldane-phase
  example; whether the 2D versions are gapped became a long-standing open
  problem.
- **The computer-assisted strategy.** [@knabe1988] proved a finite-size
  criterion: the infinite-lattice spectral gap is bounded below by a positive
  constant whenever a finite cut-out subsystem's gap exceeds a computable
  threshold. The reduction is a theorem; the verification is numerics.
- **Settled cases (the calibration targets).**
  [@lemmsandvikwang2020] settled the hexagonal (honeycomb) AKLT model: a
  36-spin cut-out subsystem verified by DMRG gives $\Delta > 0.006$ in the
  thermodynamic limit. [@pomatawei2019] settled decorated square lattices,
  and [@pomatawei2020] settled all 2D degree-3 lattices. All three share the
  Knabe/Lemm skeleton: pick subgraph → prove criterion with symbolic
  constants → verify the deciding inequality numerically.
- **The open case.** The plain square-lattice AKLT model (degree-4) remains
  unproven. The design space — subgraph geometry, bond weightings, boundary
  terms, model deformations — is largely unexplored; each design choice
  yields a concrete inequality with an instant numerical oracle.

## Key open problems

1. Does *any* Knabe-type inequality certify a positive gap for the
   square-lattice AKLT model? (Challenge #126's target.)
2. Sharper finite-size criteria: can the threshold inequality be met by
   smaller / cheaper subsystems than the 36-spin honeycomb cut-out?
3. Certified gap bounds for *deformed* AKLT models (boundary-weighted,
   coarse-grained variants) — publishable even without the open case closing.

## Key bottlenecks

- **Raw-gap separation is weak at laptop sizes.** A naive threshold
  $\gamma(N)=\gamma_\infty(1-c/N)$ cannot separate gapped AKLT from gapless
  spin-1/2 Heisenberg at $N\lesssim 100$: the chain's $\Delta\!\cdot\!N
  \approx 6.2$ stays above any threshold the honeycomb ground truth clears.
  Separation must come from the *criterion design* (weights, geometry,
  boundary terms), not from raw gaps.
- **Certified numerics are expensive.** Interval-arithmetic enclosures need
  either dense diagonalization (fine to dim ~10⁴) or DMRG with error
  bounds (larger clusters); the engine is calibrated at laptop scale.
- **Negative control is mandatory.** The gate must fail on a known-gapless
  model (spin-1/2 Heisenberg chain) or it can be passed vacuously — the
  challenge's own verification plan requires this.
