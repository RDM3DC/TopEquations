"""Fresh-seed 2x2 check of the selected v1.0 shape/cap interaction."""
from __future__ import annotations

import json
import time
from collections import defaultdict

from integrated_v10 import DEFAULT_PARAMETERS, TARGET_CHERN, simulate_integrated

HORIZON = 2.4
CELLS = ((0.8, 0.05), (0.4, 0.05), (0.8, 0.10), (0.4, 0.10))
FRESH_CASES = (
    (4, -1.70, 41004, "directional", "x", "fresh_x_a"),
    (4, -1.70, 42004, "directional", "x", "fresh_x_b"),
    (4, -1.70, 43004, "directional", "x", "fresh_x_c"),
    (4, -1.70, 44004, "directional", "x", "fresh_x_d"),
    (4, -1.70, 41014, "directional", "y", "fresh_y_a"),
    (4, -1.70, 42014, "directional", "y", "fresh_y_b"),
    (5, -1.50, 45005, "directional", "x", "larger_n5_a"),
    (5, -1.50, 46005, "directional", "x", "larger_n5_b"),
    (6, -1.50, 45006, "directional", "x", "larger_n6_a"),
    (6, -1.50, 46006, "directional", "x", "larger_n6_b"),
)
BASE_SHAPE = DEFAULT_PARAMETERS["alpha_shape"]
BASE_CAP = DEFAULT_PARAMETERS["conductance_step_cap"]
JOINT_CELL = (0.4, 0.10)


def _case_id(case):
    n, mass, seed, pattern, orientation, _ = case
    return f"n{n}-m{mass:.2f}-{pattern}-{orientation}-s{seed}"


def _eligible(result):
    return bool(
        result["clean"]["chern"] == TARGET_CHERN
        and result["clean"]["chern_fine_grid"] == TARGET_CHERN
        and result["initial"]["chern"] == 0
        and result["initial"]["chern_fine_grid"] == 0
    )


def _interaction_contrast(y_joint, y_low_only, y_cap_only, y_baseline):
    return y_joint - y_low_only - y_cap_only + y_baseline


def _run_cell(case, shape, cap):
    n, mass, seed, pattern, orientation, cohort = case
    started = time.perf_counter()
    result = simulate_integrated(
        n,
        mass,
        seed,
        pattern,
        memory_enabled=True,
        steps=24,
        dt=0.1,
        orientation=orientation,
        parameters={"alpha_shape": shape, "conductance_step_cap": cap},
    )
    result["runtime_seconds"] = float(time.perf_counter() - started)
    result["case_id"] = _case_id(case)
    result["cohort"] = cohort
    result["alpha_shape"] = shape
    result["conductance_step_cap"] = cap
    result["eligible"] = _eligible(result)
    result["recovered"] = bool(result["eligible"] and result["recovered"])
    result["simulated_horizon_seconds"] = HORIZON
    return result


def _summarize(rows):
    by_case = defaultdict(dict)
    by_cell = defaultdict(list)
    for row in rows:
        cell = (row["alpha_shape"], row["conductance_step_cap"])
        by_case[row["case_id"]][cell] = row
        by_cell[cell].append(row)

    cells = []
    for shape, cap in CELLS:
        cell_rows = by_cell[(shape, cap)]
        eligible = [row for row in cell_rows if row["eligible"]]
        cells.append(
            {
                "alpha_shape": shape,
                "conductance_step_cap": cap,
                "case_count": len(cell_rows),
                "eligible_count": len(eligible),
                "recovery_count": sum(row["recovered"] for row in eligible),
                "mean_fine_grid_gap_over_eligible": (
                    sum(row["final"]["gap_fine_grid"] for row in eligible)
                    / len(eligible)
                    if eligible
                    else None
                ),
                "stable_count": sum(
                    row["invariants"]["stability_passed"] for row in cell_rows
                ),
            }
        )

    case_interactions = []
    joint_not_single = []
    eligibility_consistent = True
    for case_id, case_cells in sorted(by_case.items()):
        eligible_values = {row["eligible"] for row in case_cells.values()}
        eligibility_consistent &= len(eligible_values) == 1
        baseline = case_cells[(BASE_SHAPE, BASE_CAP)]
        low_only = case_cells[(0.4, BASE_CAP)]
        cap_only = case_cells[(BASE_SHAPE, 0.10)]
        joint = case_cells[JOINT_CELL]
        if baseline["eligible"]:
            contrast = _interaction_contrast(
                int(joint["recovered"]),
                int(low_only["recovered"]),
                int(cap_only["recovered"]),
                int(baseline["recovered"]),
            )
            is_joint_not_single = bool(
                joint["recovered"]
                and not low_only["recovered"]
                and not cap_only["recovered"]
            )
            case_interactions.append(
                {
                    "case_id": case_id,
                    "eligible": True,
                    "baseline_recovered": baseline["recovered"],
                    "low_shape_only_recovered": low_only["recovered"],
                    "high_cap_only_recovered": cap_only["recovered"],
                    "joint_recovered": joint["recovered"],
                    "recovery_interaction_contrast": contrast,
                    "joint_not_single_recovery": is_joint_not_single,
                }
            )
            if is_joint_not_single:
                joint_not_single.append(case_id)
        else:
            case_interactions.append(
                {
                    "case_id": case_id,
                    "eligible": False,
                    "baseline_recovered": False,
                    "low_shape_only_recovered": False,
                    "high_cap_only_recovered": False,
                    "joint_recovered": False,
                    "recovery_interaction_contrast": None,
                    "joint_not_single_recovery": False,
                }
            )

    invariants = [row["invariants"] for row in rows]
    return {
        "cell_summary": cells,
        "case_interactions": case_interactions,
        "joint_not_single_recovery_cases": joint_not_single,
        "joint_not_single_recovery_count": len(joint_not_single),
        "eligibility_consistent_across_cells": eligibility_consistent,
        "all_stability_passed": all(
            inv["stability_passed"] for inv in invariants
        ),
        "max_budget_error": max(inv["max_budget_error"] for inv in invariants),
        "minimum_real_conductance": min(
            inv["min_real_conductance"] for inv in invariants
        ),
        "max_conductance_transfer": max(
            inv["max_conductance_transfer"] for inv in invariants
        ),
        "max_shape_step": max(inv["max_shape_step"] for inv in invariants),
        "max_kirchhoff_residual": max(
            inv["max_kirchhoff_residual"] for inv in invariants
        ),
        "max_power_balance_error": max(
            inv["max_power_balance_error"] for inv in invariants
        ),
        "max_hermiticity_residual": max(
            inv["max_hermiticity_residual"] for inv in invariants
        ),
    }


def run():
    rows = [
        _run_cell(case, shape, cap)
        for case in FRESH_CASES
        for shape, cap in CELLS
    ]
    return {
        "schema": "RDM3DC.flagship-v1.0.fresh-interaction.mac.v1",
        "purpose": "fresh-seed check of a selected shape/cap interaction",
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
            for case in FRESH_CASES
        ],
        "factor_cells": [
            {"alpha_shape": shape, "conductance_step_cap": cap}
            for shape, cap in CELLS
        ],
        "protocol": {
            "design": "fixed 2x2 replication grid with four cells per case",
            "memory_enabled": True,
            "fixed_horizon_seconds": HORIZON,
            "steps": 24,
            "dt": 0.1,
            "boundary_gate": "periodic boundary term remains zero",
            "baseline": {"alpha_shape": BASE_SHAPE, "conductance_step_cap": BASE_CAP},
            "joint_cell": {
                "alpha_shape": JOINT_CELL[0],
                "conductance_step_cap": JOINT_CELL[1],
            },
            "eligibility": (
                "clean C=-1 and damaged C=0 on both 9x9 and 15x15 twist grids"
            ),
            "recovery": "eligible and final C=-1 on both grids",
            "primary_replication_criterion": (
                "at least one eligible fresh case recovers in the joint cell "
                "while neither one-factor cell recovers"
            ),
            "ineligible_cases_retained": True,
            "summary": _summarize(rows),
        },
        "trial_count": len(rows),
        "trial_results": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
