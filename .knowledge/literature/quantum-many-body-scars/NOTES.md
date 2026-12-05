# quantum many-body scars — survey notes

Built by /survey on 2026-12-06 (strategies: landscape mapping, cross-method,
historical lineage, negative results). Scope: foundations + computational
methods (directions A+B selected).

## Field landscape

**Founding era (2017–2018).** The phenomenon entered the literature through a
51-atom Rydberg quantum simulator experiment [@bernien_2017_probing — see
related refs below], where a quench from a charge-density-wave (Néel / Z₂) state
produced unexpected coherent revivals in a system with no conserved quantities
besides energy. Turner et al. coined "quantum many-body scars" by analogy with
single-particle scars of unstable classical periodic orbits, identifying a
tower of non-thermal eigenstates embedded in an otherwise thermal spectrum
[@turner_2017_quantum]. Choi et al. soon constructed a deformed Hamiltonian
hosting *exact* scars with emergent SU(2) dynamics, anchoring the "special
subspace" picture [@choi_2018_emergent — arXiv:1806.10933, not yet in this KB].

**Framework era (2020–2023).** Reviews consolidated three mechanisms:
spectrum-generating algebras (AKLT, PXP, spin-1 XY magnets, extended Hubbard),
projector embeddings (topological lattice models, frustrated magnets, lattice
SUSY), and Krylov-restricted thermalization [@serbyn_2021_quantum,
@moudgalya_2022_quantum]. A quasiparticle perspective organized the field
around stable quasiparticle types across the spectrum [@chandran_2023_quantum].

**Methodological frontier.** Exact diagonalization saturates at L≈20–30 for
constrained chains; the DMRG-S algorithm (targeted DMRG exploiting sub-volume-law
entanglement of scars) pushed scarred-eigenstate extraction to L=80 Rydberg
chains and found *exact* MPS scars in higher-spin kinetically constrained
models and tilted Fermi-Hubbard chains [@zhang_2023_extracting,
@yuan_2023_exact]. This is the main methodological direction in the field.

**Platform expansion.** Scars moved from Rydberg arrays to superconducting
circuits (Heisenberg XY models), microwave cavities, semiconductor quantum
wells, and graphene quantum dots; open-system scars survive Markovian
dephasing at γ_d ≈ 0.5γ. Experimental revival coherence now reaches ≳100 μs.

Active groups: Harvard/MIT/Caltech (theory originators), Zhejiang University
(superconducting-platform scars), Tsinghua (DMRG-S), IST Vienna / Leeds /
UCL (weak ergodicity breaking theory).

## Key open problems

1. **Thermodynamic-limit stability** — do Z₂ revivals survive as L→∞? DMRG-S
   finite-size scaling suggests yes, but a controlled proof is missing.
2. **Generic (unconstrained) scarring** — most known scars rely on kinetic
   constraints or embedded symmetries; 2025 work on disorder-stabilized scar
   towers in spin-1 chains (no kinetic constraints) is a first step
   [@disorder_2025 — ScienceDirect S0960077925013414, not yet in this KB].
3. **Thermal (ETH-satisfying) scars** — 2024–2025 work identified scars *on*
   unstable periodic orbits whose eigenstates satisfy ETH ("thermal scars"),
   blurring the ETH/non-ETH boundary; the transition between thermal and
   non-thermal scars is unquantified.
4. **Rainbow scars / EPR-pair scars** — volume-law-entangled scars built from
   long-range EPR pairs; their dynamical signatures and stability are open.
5. **Quantum-technology use** — scars as a resource for long-lived coherence
   in quantum simulators and metrology; engineering protocols are ad hoc.

## Key bottlenecks

1. **ED wall** — Hilbert-space dimension D² × 8 bytes caps dense ED around
   L≈30 for spin-1/2 chains; scar towers are high-energy states, precisely
   where ED is weakest. DMRG-S needs good initial guesses / entanglement
   structure knowledge.
2. **Identification ambiguity** — "scarred" eigenstates are defined by atypical
   observables + low entanglement; finite-size systems make the classification
   fuzzy, and perturbation can destroy scars *or* thermalization together
   (indistinguishable outcomes from dynamics alone).
3. **Experimental state preparation** — scar revivals require specific product
   states (Z₂, Z₂′); preparing them in new platforms is nontrivial, and
   distinguishing scars from prethermalization or MBL remnants experimentally
   needs careful controls.
4. **BibTeX/metadata plumbing** — Semantic Scholar batch API rate-limits
   (429) hard; arXiv API + CrossRef are the reliable fallback pair.

## Related refs not yet pulled into this KB

- Bernien et al., *Probing many-body dynamics on a 51-atom quantum simulator*,
  Nature 551, 579 (2017). DOI:10.1038/nature24622, arXiv:1707.04344.
- Choi et al., *Emergent SU(2) dynamics and perfect quantum many-body scars*,
  arXiv:1806.10933 (2018).
- Michailidis et al., *Slow quantum thermalization and many-body revivals from
  mixed phase space* (2018).
- Rainbow scars in fracton models, Acta Physica Sinica 74 (2025),
  DOI:10.7498/aps.74.20250061.
- Disorder-stabilized nonthermal towers in spin-1 chains (2025),
  DOI:10.1016/j.physleta... (ScienceDirect S0960077925013414).
