# Autoresearch State

- stage: run              # topics | db | validator | run | done (done after report ships)
- topic: knabe-design-space   # slug of the chosen topic once stage >= db
- batch_size: 10           # attempts per cycle
- time_limit_seconds: 1800  # hard wall-clock limit per scored run (N=12 sparse path)
- authorized_attempts: 0   # attempts the loop may run without user review
- next_attempt: 002        # next .worktrees/attempt-NNN number
- next_cycle: 2           # next reflection cycle number
- gates:
  - survey_gate: passed 2026-12-06
  - validator_gate: passed 2026-12-06
- validator_env: fallback  # no docker; certified-enclosure self-tests on CPU
- overrides:
  - 2026-12-06: unattended automation run; user pre-selected Track 5 and
    challenge #126 (already registered as PR #296 by team gap-hunters), so
    the interactive pickers were replaced by stated default decisions.

## Notes

- **Run stage terminated by the topic's kill criterion** (2026-12-06): the
  strict acceptance gate yields 0 separating candidates, and the negative
  result is provable family-wide (see attempt-001 LOG.md). stage: done with
  the documented negative result as the outcome; the challenge report is the
  deliverable.
- Survey gate artifacts: .knowledge/ed-aklt-gap/{references.bib,INDEX.md,NOTES.md}
  (5 refs verified via Semantic Scholar / CrossRef).
- Validator self-tests: bond-operator spectrum, single-bond Sz=0 block,
  kron-embedded independent construction (tracks/ed/solutions/gap-hunters-126/verify_engine.py).
- CRITICAL FINDING: the Track 2 pilot engine (aklt_gap_ed.py build_hamiltonian)
  has an assembly bug (ket-index summation); pilot run.json numbers are void.
  Track 5 engine (knabe_design_search.py build) is triple-verified correct.
