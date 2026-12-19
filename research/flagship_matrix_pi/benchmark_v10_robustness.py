"""Predeclared robustness sweep for the bounded v1.0 QWZ/conductance model."""
from __future__ import annotations

import json
import time

import numpy as np
from benchmark_v10 import (
    CAPACITY_FLOOR,
    EVAL_Q,
    MOVE_LIMIT,
    SHAPE_BOUND,
    SHAPE_STEPS,
    TARGET_CHERN,
    TRAIN_Q,
    evaluate_state,
    optimize_capacity,
    optimize_geometry,
    policy_result,
    v09_reference_summary,
)
from integrated_v10 import DEFAULT_PARAMETERS, damaged_health, simulate_integrated


def cases():
    """Return all 32 fixed cases before any outcomes are observed."""
    rows = []
    for n in (3, 4, 5, 6, 7):
        rows.extend(
            [
                (n, -1.70, 30100 + n, "directional", "x", n <= 4, "base"),
                (n, -1.70, 30200 + n, "directional", "y", n <= 4, "base"),
                (n, -1.50, 30300 + n, "scattered", None, n <= 4, "base"),
                (n, -1.50, 30400 + n, "clustered", None, n <= 4, "base"),
            ]
        )
    for n in (3, 4, 5):
        rows.extend(
            [
                (n, -1.70, 31100 + n, "directional", "x", False, "seed_replica"),
                (n, -1.70, 31200 + n, "directional", "y", False, "seed_replica"),
            ]
        )
    for n in (3, 5, 7):
        rows.extend(
            [
                (n, -1.90, 32100 + n, "directional", "x", False, "mass_sensitivity"),
                (n, -1.10, 33100 + n, "directional", "y", False, "mass_sensitivity"),
            ]
        )
    return rows


CASES = tuple(cases())


def _eligible(result):
    return bool(
        result["clean"]["chern"] == TARGET_CHERN
        and result["clean"]["chern_fine_grid"] == TARGET_CHERN
        and result["initial"]["chern"] == 0
        and result["initial"]["chern_fine_grid"] == 0
    )


def _case_id(n, mass, seed, pattern, orientation):
    direction = orientation or "isotropic"
    return f"n{n}-m{mass:.2f}-{pattern}-{direction}-s{seed}"


def run():
    trials = []
    for n, mass, seed, pattern, orientation, optimize, cohort in CASES:
        health = damaged_health(n, seed, pattern, orientation)
        E = len(health)
        case = {
            "case_id": _case_id(n, mass, seed, pattern, orientation),
            "n": n,
            "mass": mass,
            "seed": seed,
            "pattern": pattern,
            "orientation": orientation or "isotropic",
            "cohort": cohort,
            "optimizer_controls_included": bool(optimize),
            "health": health.tolist(),
            "policies": {},
        }

        started = time.perf_counter()
        static = evaluate_state(
            n,
            mass,
            health,
            np.ones(E, dtype=float),
            np.zeros((2, 2), dtype=float),
        )
        case["policies"]["static"] = {
            **static,
            "policy": "static",
            "runtime_seconds": float(time.perf_counter() - started),
        }

        if optimize:
            for name, optimizer, tensor in (
                ("geometry_only", optimize_geometry, False),
                ("geometry_tensor", optimize_geometry, True),
                ("capacity_general", optimize_capacity, False),
            ):
                started = time.perf_counter()
                if tensor:
                    capacity, X, moves = optimizer(
                        n, mass, health, ordinary_metric=True
                    )
                else:
                    capacity, X, moves = optimizer(n, mass, health)
                case["policies"][name] = policy_result(
                    name,
                    n,
                    mass,
                    health,
                    capacity,
                    X,
                    moves,
                    ordinary_metric=tensor,
                    elapsed=time.perf_counter() - started,
                )

        for memory_enabled, name in (
            (True, "integrated"),
            (False, "integrated_memory_disabled"),
        ):
            started = time.perf_counter()
            result = simulate_integrated(
                n,
                mass,
                seed,
                pattern,
                memory_enabled=memory_enabled,
                steps=24,
                dt=0.1,
                orientation=orientation,
            )
            result["runtime_seconds"] = float(time.perf_counter() - started)
            result["eligible"] = _eligible(result)
            result["recovered"] = bool(result["eligible"] and result["recovered"])
            result["policy"] = name
            case["policies"][name] = result
        trials.append(case)

    return {
        "schema": "RDM3DC.flagship-v1.0.robustness.mac.v1",
        "purpose": "predeclared bounded robustness study; synthetic finite lattices only",
        "all_cases_retained": True,
        "case_count": len(CASES),
        "cases": [
            {
                "case_id": _case_id(n, mass, seed, pattern, orientation),
                "n": n,
                "mass": mass,
                "seed": seed,
                "pattern": pattern,
                "orientation": orientation or "isotropic",
                "cohort": cohort,
                "optimizer_controls_included": optimize,
            }
            for n, mass, seed, pattern, orientation, optimize, cohort in CASES
        ],
        "protocol": {
            "eligibility": "clean C=-1 and damaged C=0 on both 9x9 and 15x15 twist grids",
            "recovery": "eligible and final C=-1 on both 9x9 and 15x15 twist grids",
            "training_twists": TRAIN_Q,
            "evaluation_twists": list(EVAL_Q),
            "integrated_steps": 24,
            "integrated_dt": 0.1,
            "memory_controls": "paired memory enabled and disabled for every case",
            "static_control": "unchanged damaged health, unit conductance, zero ruler shape",
            "target_optimizer_controls": (
                "geometry-only, conventional tensor geometry, and general capacity-only "
                "on the 8 base n=3/n=4 cases"
            ),
            "capacity_floor": CAPACITY_FLOOR,
            "movement_limit": MOVE_LIMIT,
            "shape_bound": SHAPE_BOUND,
            "shape_steps": list(SHAPE_STEPS),
            "constitutive_parameters": DEFAULT_PARAMETERS,
            "historical_v09_reference_is_unpaired": True,
            "v09_reference": v09_reference_summary(),
            "eligibility_is_not_used_to_drop_cases": True,
        },
        "trial_results": trials,
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
