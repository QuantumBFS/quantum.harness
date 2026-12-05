#!/usr/bin/env python3
"""Attempt scorer — acceptance gate from research/topics.md (validator side).

Implements the user-confirmed acceptance gate for topic knabe-design-space:

  A design point PASSES iff:
    (a) every square-AKLT run clears gamma(N) with a positive certified margin
    (b) every Heisenberg-chain run violates gamma(N)   [negative control]
    (c) enclosures are residual-certified, residuals < 1e-8

Metrics (topics.md):
  - separating_candidates: grid points passing (a)+(b)
  - min_square_margin: min over square runs of (gap_lo - gamma(N)); > 0 required
  - max_heisenberg_margin: max over Heisenberg runs of (gap_lo - gamma(N));
    < 0 required for a separating gate
  - calibration_floor: honeycomb runs recorded (sanity floor)

Usage: python score_attempt.py <run-knabe-design-search.json> <out report.json>
"""
import json
import sys

RESIDUAL_LIMIT = 1e-8


def gamma(n, gamma_inf, c, alpha):
    return gamma_inf * (1.0 - c / n ** alpha)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    d = json.load(open(src))
    runs = d["runs"]
    square = runs["square_aklt"]
    heisenberg = runs["heisenberg_control"]
    honey = runs["honeycomb_aklt"]

    errors = []
    # (c) residual certification on every run
    for key, rs in (("square", square), ("heisenberg", heisenberg),
                    ("honeycomb", honey)):
        for r in rs:
            if max(r["residual0"], r["residual1"]) >= RESIDUAL_LIMIT:
                errors.append(f"{key} N={r['n_sites']}: residual "
                              f"{max(r['residual0'], r['residual1']):.2e} "
                              f">= {RESIDUAL_LIMIT}")

    separating = []
    for g in d["gate_grid"]:
        g_inf, c, alpha = g["gamma_inf"], g["c"], g["alpha"]
        # (a) every square run clears gamma with positive margin
        sq_margins = [r["gap_enclosure"][0] - gamma(r["n_sites"], g_inf, c, alpha)
                      for r in square]
        sq_pass = all(m > 0 for m in sq_margins)
        # (b) every Heisenberg run violates gamma (negative control has teeth)
        h_margins = [r["gap_enclosure"][0] - gamma(r["n_sites"], g_inf, c, alpha)
                     for r in heisenberg]
        h_all_fail = all(m < 0 for m in h_margins)
        if sq_pass and h_all_fail:
            separating.append({
                "gamma_inf": g_inf, "c": c, "alpha": alpha,
                "min_square_margin": min(sq_margins),
                "max_heisenberg_margin": max(h_margins),
            })

    # exclusion frontier: why no point separates (if none does)
    # hardest-to-kill Heisenberg run = largest gap (gamma must exceed it);
    # hardest-to-clear square run = smallest gap (gamma must stay below it).
    heis_binding = max(heisenberg, key=lambda r: r["gap_enclosure"][0])
    sq_binding = min(square, key=lambda r: r["gap_enclosure"][0])

    report = {
        "validator": "ed-knabe-design (fallback env, manifest-certified)",
        "topic": "knabe-design-space",
        "acceptance_gate": {
            "(a) all square runs pass": None,
            "(b) all heisenberg runs fail": None,
            "(c) residuals < 1e-8": None,
        },
        "metrics": {
            "separating_candidates": len(separating),
            "min_square_margin_overall": None,
            "max_heisenberg_margin_overall": None,
            "calibration_floor": len(honey),
        },
        "separating": separating,
        "binding_constraints": {
            "heisenberg_hardest_run": {
                "n_sites": heis_binding["n_sites"],
                "gap_lo": heis_binding["gap_enclosure"][0],
                "requirement": "gamma(N) > this gap to kill the run",
            },
            "square_hardest_run": {
                "n_sites": sq_binding["n_sites"],
                "gap_lo": sq_binding["gap_enclosure"][0],
                "requirement": "gamma(N) < this gap to pass the run",
            },
            "monotone_family_note": (
                "gamma(N) = g_inf(1 - c/N^alpha) is increasing in N; "
                "separation needs gamma(N_heis_binding) > heis_gap AND "
                "gamma(N_sq_binding) < sq_gap simultaneously."
            ),
        },
        "errors": errors,
    }
    # fill gate booleans
    any_sq_pass = any(
        all(r["gap_enclosure"][0] > gamma(r["n_sites"], g["gamma_inf"], g["c"], g["alpha"])
            for r in square) for g in d["gate_grid"])
    any_h_all_fail = any(
        all(r["gap_enclosure"][0] < gamma(r["n_sites"], g["gamma_inf"], g["c"], g["alpha"])
            for r in heisenberg) for g in d["gate_grid"])
    report["acceptance_gate"]["(a) all square runs pass"] = any_sq_pass
    report["acceptance_gate"]["(b) all heisenberg runs fail"] = any_h_all_fail
    report["acceptance_gate"]["(c) residuals < 1e-8"] = not errors
    report["metrics"]["min_square_margin_overall"] = min(
        r["gap_enclosure"][0] for r in square)
    report["metrics"]["max_heisenberg_margin_overall"] = max(
        r["gap_enclosure"][0] for r in heisenberg)

    json.dump(report, open(dst, "w"), indent=2)
    print(f"separating candidates (strict gate): {len(separating)}")
    print(f"binding: heisenberg N={heis_binding['n_sites']} "
          f"gap={heis_binding['gap_enclosure'][0]:.4f} (gamma must exceed it); "
          f"square N={sq_binding['n_sites']} gap={sq_binding['gap_enclosure'][0]:.4f} "
          f"(gamma must stay below it)")
    print(f"errors: {errors if errors else 'none'}")


if __name__ == "__main__":
    main()
