"""Bounded two-factor interaction sweep for the v1.0 synthetic dynamics."""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

from integrated_v10 import DEFAULT_PARAMETERS, TARGET_CHERN, simulate_integrated
from sensitivity_v10 import CASES, HORIZON, _case_id

SHAPE_LEVELS = (0.4, 0.8, 1.2)
CONDUCTANCE_CAP_LEVELS = (0.025, 0.05, 0.10)
BASE_SHAPE = DEFAULT_PARAMETERS["alpha_shape"]
BASE_CONDUCTANCE_CAP = DEFAULT_PARAMETERS["conductance_step_cap"]


def _eligible(result):
    return bool(
        result["clean"]["chern"] == TARGET_CHERN
        and result["clean"]["chern_fine_grid"] == TARGET_CHERN
        and result["initial"]["chern"] == 0
        and result["initial"]["chern_fine_grid"] == 0
    )


def _grid():
    return tuple(
        (shape, conductance_cap)
        for shape in SHAPE_LEVELS
        for conductance_cap in CONDUCTANCE_CAP_LEVELS
    )


def _interaction_contrast(y_ac, y_a0c, y_ac0, y_a0c0):
    """Return the descriptive difference-in-differences at the baseline."""
    return y_ac - y_a0c - y_ac0 + y_a0c0


def _chern_labels(row):
    return tuple(
        (row[state]["chern"], row[state]["chern_fine_grid"])
        for state in ("clean", "initial", "final")
    )


def _run_cell(case, shape, conductance_cap):
    n, mass, seed, pattern, orientation, cohort = case
    parameters = {
        "alpha_shape": shape,
        "conductance_step_cap": conductance_cap,
    }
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
        parameters=parameters,
    )
    result["runtime_seconds"] = float(time.perf_counter() - started)
    result["case_id"] = _case_id(case)
    result["cohort"] = cohort
    result["alpha_shape"] = shape
    result["conductance_step_cap"] = conductance_cap
    result["eligible"] = _eligible(result)
    result["recovered"] = bool(result["eligible"] and result["recovered"])
    result["simulated_horizon_seconds"] = 24 * 0.1
    return result


def _one_factor_replay_checks(rows):
    path = (
        Path(__file__).parent
        / "benchmarks"
        / "flagship_v10_mac"
        / "v10_sensitivity_results.json"
    )
    previous = json.loads(path.read_text())
    by_key = {
        (row["case_id"], row["factor"], float(row["factor_value"])): row
        for row in previous["trial_results"]
    }
    checks = []
    for row in rows:
        shape = row["alpha_shape"]
        cap = row["conductance_step_cap"]
        if shape == BASE_SHAPE and cap == BASE_CONDUCTANCE_CAP:
            factor, value = "baseline", 1.0
        elif cap == BASE_CONDUCTANCE_CAP:
            factor, value = "alpha_shape", shape
        elif shape == BASE_SHAPE:
            factor, value = "conductance_step_cap", cap
        else:
            continue
        old = by_key[(row["case_id"], factor, float(value))]
        checks.append(
            {
                "case_id": row["case_id"],
                "factor": factor,
                "factor_value": value,
                "chern_labels_match": _chern_labels(row) == _chern_labels(old),
                "gap_absolute_difference": abs(
                    row["final"]["gap_fine_grid"]
                    - old["final"]["gap_fine_grid"]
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


def _summarize(rows):
    by_cell = defaultdict(list)
    by_case = defaultdict(dict)
    for row in rows:
        cell = (row["alpha_shape"], row["conductance_step_cap"])
        by_cell[cell].append(row)
        by_case[row["case_id"]][cell] = row

    cell_summary = []
    for shape, cap in _grid():
        cell_rows = by_cell[(shape, cap)]
        cell_summary.append(
            {
                "alpha_shape": shape,
                "conductance_step_cap": cap,
                "eligible_count": sum(row["eligible"] for row in cell_rows),
                "recovery_count": sum(row["recovered"] for row in cell_rows),
                "stable_count": sum(
                    row["invariants"]["stability_passed"] for row in cell_rows
                ),
                "mean_gap_fine_grid": sum(
                    row["final"]["gap_fine_grid"] for row in cell_rows
                )
                / len(cell_rows),
            }
        )

    interactions = []
    for case_id, cells in sorted(by_case.items()):
        center = cells[(BASE_SHAPE, BASE_CONDUCTANCE_CAP)]
        for shape, cap in _grid():
            if shape == BASE_SHAPE or cap == BASE_CONDUCTANCE_CAP:
                continue
            row_ac = cells[(shape, cap)]
            row_a0c = cells[(BASE_SHAPE, cap)]
            row_ac0 = cells[(shape, BASE_CONDUCTANCE_CAP)]
            interactions.append(
                {
                    "case_id": case_id,
                    "alpha_shape": shape,
                    "conductance_step_cap": cap,
                    "gap_interaction_contrast": _interaction_contrast(
                        row_ac["final"]["gap_fine_grid"],
                        row_a0c["final"]["gap_fine_grid"],
                        row_ac0["final"]["gap_fine_grid"],
                        center["final"]["gap_fine_grid"],
                    ),
                    "recovery_interaction_contrast": _interaction_contrast(
                        int(row_ac["recovered"]),
                        int(row_a0c["recovered"]),
                        int(row_ac0["recovered"]),
                        int(center["recovered"]),
                    ),
                    "recovered": row_ac["recovered"],
                }
            )

    replay = _one_factor_replay_checks(rows)
    invariants = [row["invariants"] for row in rows]
    return {
        "cell_summary": cell_summary,
        "case_level_interaction_contrasts": interactions,
        "overlap_replay_checks": replay,
        "overlap_replay_exact": all(
            check["chern_labels_match"]
            and check["gap_absolute_difference"] == 0.0
            and check["capacity_max_absolute_difference"] == 0.0
            for check in replay
        ),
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
        "max_memory": max(inv["max_memory"] for inv in invariants),
    }


def run():
    rows = [
        _run_cell(case, shape, cap)
        for case in CASES
        for shape, cap in _grid()
    ]
    return {
        "schema": "RDM3DC.flagship-v1.0.interaction.mac.v1",
        "purpose": (
            "descriptive two-factor interaction sweep for bounded synthetic "
            "dynamics"
        ),
        "factor_levels": {
            "alpha_shape": list(SHAPE_LEVELS),
            "conductance_step_cap": list(CONDUCTANCE_CAP_LEVELS),
        },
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
        "protocol": {
            "design": "complete 3x3 grid for two preselected factors",
            "memory_enabled": True,
            "fixed_horizon_seconds": HORIZON,
            "steps": 24,
            "dt": 0.1,
            "boundary_gate": "periodic boundary term remains zero",
            "center": {
                "alpha_shape": BASE_SHAPE,
                "conductance_step_cap": BASE_CONDUCTANCE_CAP,
            },
            "classification": (
                "eligible when clean C=-1 and damaged C=0 on both 9x9 and "
                "15x15 twist grids; recovered when final C=-1 on both"
            ),
            "interaction_contrast": (
                "y(a,c)-y(a,c0)-y(a0,c)+y(a0,c0); descriptive over fixed cases"
            ),
            "all_trajectories_retained": True,
            "summary": _summarize(rows),
        },
        "trial_count": len(rows),
        "trial_results": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
