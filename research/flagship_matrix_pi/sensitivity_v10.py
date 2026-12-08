"""One-factor-at-a-time sensitivity sweep for the bounded v1.0 dynamics."""
from __future__ import annotations

import json
import time
from pathlib import Path

from integrated_v10 import DEFAULT_PARAMETERS, TARGET_CHERN, simulate_integrated

HORIZON = 2.4
CASES = (
    (4, -1.70, 30104, "directional", "x", "baseline_recovery_a"),
    (4, -1.70, 31104, "directional", "x", "baseline_recovery_b"),
    (4, -1.70, 30204, "directional", "y", "orientation_control"),
    (3, -1.70, 30103, "directional", "x", "small_lattice_control"),
    (7, -1.90, 32107, "directional", "x", "large_mass_control"),
)
FACTOR_LEVELS = {
    "alpha0": (2.0, 4.0, 6.0),
    "mu0": (0.3, 0.6, 1.2),
    "kappa_psi": (0.0, 0.4, 0.8),
    "xi": (0.0, 8.0, 16.0),
    "tau_memory": (0.25, 0.5, 1.0),
    "alpha_shape": (0.4, 0.8, 1.2),
    "conductance_step_cap": (0.025, 0.05, 0.10),
    "shape_step_cap": (0.025, 0.05, 0.10),
    "drive_scale": (0.5, 1.0, 1.5),
    "dt": (0.05, 0.1, 0.2),
}


def _eligible(result):
    return bool(
        result["clean"]["chern"] == TARGET_CHERN
        and result["clean"]["chern_fine_grid"] == TARGET_CHERN
        and result["initial"]["chern"] == 0
        and result["initial"]["chern_fine_grid"] == 0
    )


def _case_id(case):
    n, mass, seed, pattern, orientation, _ = case
    return f"n{n}-m{mass:.2f}-{pattern}-{orientation}-s{seed}"


def _variants():
    rows = [{"factor": "baseline", "value": 1.0}]
    for factor, levels in FACTOR_LEVELS.items():
        base = DEFAULT_PARAMETERS.get(factor, 1.0)
        if factor == "drive_scale":
            base = 1.0
        elif factor == "dt":
            base = 0.1
        for value in levels:
            if value == base:
                continue
            rows.append({"factor": factor, "value": value})
    return tuple(rows)


VARIANTS = _variants()


def _run_variant(case, variant):
    n, mass, seed, pattern, orientation, cohort = case
    parameters = dict(DEFAULT_PARAMETERS)
    drive_scale = 1.0
    dt = 0.1
    steps = 24
    factor = variant["factor"]
    value = variant["value"]
    if factor in parameters:
        parameters[factor] = value
    elif factor == "baseline":
        pass
    elif factor == "drive_scale":
        drive_scale = value
    elif factor == "dt":
        dt = value
        steps = int(round(HORIZON / dt))
        # Hold the physical per-second transfer and shape rates fixed.
        parameters["conductance_step_cap"] = (
            DEFAULT_PARAMETERS["conductance_step_cap"] * dt / 0.1
        )
        parameters["shape_step_cap"] = (
            DEFAULT_PARAMETERS["shape_step_cap"] * dt / 0.1
        )
    else:
        raise ValueError(f"unsupported sensitivity factor: {factor}")

    started = time.perf_counter()
    result = simulate_integrated(
        n,
        mass,
        seed,
        pattern,
        memory_enabled=True,
        steps=steps,
        dt=dt,
        orientation=orientation,
        parameters=parameters,
        drive_scale=drive_scale,
    )
    result["runtime_seconds"] = float(time.perf_counter() - started)
    result["case_id"] = _case_id(case)
    result["cohort"] = cohort
    result["factor"] = factor
    result["factor_value"] = value
    result["eligible"] = _eligible(result)
    result["recovered"] = bool(result["eligible"] and result["recovered"])
    result["simulated_horizon_seconds"] = float(steps * dt)
    return result


def _compare_baseline_replay(rows):
    path = (
        Path(__file__).parent
        / "benchmarks"
        / "flagship_v10_mac"
        / "v10_robustness_results.json"
    )
    previous = json.loads(path.read_text())
    by_id = {
        case["case_id"]: case["policies"]["integrated"]
        for case in previous["trial_results"]
    }
    checks = []
    for row in rows:
        if row["factor"] != "baseline":
            continue
        old = by_id[row["case_id"]]
        checks.append(
            {
                "case_id": row["case_id"],
                "chern_matches": (
                    row["final"]["chern"], row["final"]["chern_fine_grid"]
                )
                == (old["final"]["chern"], old["final"]["chern_fine_grid"]),
                "gap_absolute_difference": abs(
                    row["final"]["gap_fine_grid"] - old["final"]["gap_fine_grid"]
                ),
                "capacity_max_absolute_difference": max(
                    abs(a - b)
                    for a, b in zip(
                        row["final"]["capacity"], old["final"]["capacity"]
                    )
                ),
            }
        )
    return checks


def run():
    rows = []
    for case in CASES:
        for variant in VARIANTS:
            rows.append(_run_variant(case, variant))
    baseline_checks = _compare_baseline_replay(rows)
    return {
        "schema": "RDM3DC.flagship-v1.0.sensitivity.mac.v1",
        "purpose": "one-factor-at-a-time sensitivity of the bounded synthetic model",
        "cases": [
            {
                "case_id": _case_id(case),
                "n": case[0],
                "mass": case[1],
                "seed": case[2],
                "pattern": case[3],
                "orientation": case[4],
                "cohort": case[5],
            }
            for case in CASES
        ],
        "factor_levels": {k: list(v) for k, v in FACTOR_LEVELS.items()},
        "protocol": {
            "design": (
                "one factor changed at a time around the default closure; "
                "no factorial interactions inferred"
            ),
            "case_selection": (
                "two prior recovery successes plus three prior eligible "
                "nonrecovery controls"
            ),
            "memory_enabled": True,
            "fixed_horizon_seconds": HORIZON,
            "time_steps": {"dt_0.05": 48, "dt_0.1": 24, "dt_0.2": 12},
            "phase_schedule": "physical-time schedule held fixed across dt levels",
            "dt_rate_caps": (
                "per-step conductance and shape caps scaled with dt to hold "
                "cap per simulated second fixed"
            ),
            "projection_cadence": (
                "budget/floor and rate-cap projection is applied every "
                "integration step; cadence therefore follows dt"
            ),
            "projection_cadence_exclusion": (
                "no multi-step skip ablation; skipping resource projection "
                "would violate the declared per-step capacity budget/floor"
            ),
            "boundary_gate": "periodic boundary term remains zero",
            "eligibility": "clean C=-1 and damaged C=0 on both 9x9 and 15x15 twist grids",
            "recovery": "eligible and final C=-1 on both grids",
            "baseline_replay_checks": baseline_checks,
            "all_variants_retained": True,
        },
        "trial_count": len(rows),
        "trial_results": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
