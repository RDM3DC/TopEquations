"""Deterministic comparison arms for the bounded Flagship v1.0 Mac milestone."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
from integrated_v10 import (
    DEFAULT_PARAMETERS,
    TARGET_CHERN,
    assemble_complex_qwz,
    damaged_health,
    simulate_integrated,
)
from topological import blocks, diagnose, gradient, grid

CASES = (
    (3, -1.70, 10001, "directional"),
    (3, -1.70, 10002, "directional"),
    (3, -1.50, 10003, "scattered"),
    (3, -1.50, 10004, "scattered"),
    (4, -1.70, 10101, "directional"),
    (4, -1.70, 10102, "directional"),
    (4, -1.50, 10103, "scattered"),
    (4, -1.50, 10104, "scattered"),
    (5, -1.70, 10201, "directional"),
    (5, -1.50, 10202, "scattered"),
)
TRAIN_Q = 5
EVAL_Q = (9, 15)
MAX_MOVES = 8
CAPACITY_FLOOR = 0.15
CAPACITY_BUDGET = "one unit per directed positive-axis bond"
MOVE_LIMIT = 0.25
SHAPE_BOUND = 0.65
SHAPE_STEPS = (0.25, 0.125)
SHAPE_BASES = (
    np.diag([1.0, -1.0]) / np.sqrt(2.0),
    np.array([[0.0, 1.0], [1.0, 0.0]]) / np.sqrt(2.0),
)


def signed_target_score(diagnostic):
    gap = float(diagnostic["gap"])
    return gap if diagnostic["chern"] == TARGET_CHERN else -gap


def evaluate_state(n, mass, health, capacity, X, ordinary_metric=False):
    capacity = np.asarray(capacity, dtype=float)
    health = np.asarray(health, dtype=float)
    E = 2 * n * n
    initial_H = assemble_complex_qwz(
        n, mass, np.ones(E, dtype=complex), health, np.zeros((2, 2)), grid(9)
    )
    initial_fine_H = assemble_complex_qwz(
        n, mass, np.ones(E, dtype=complex), health, np.zeros((2, 2)), grid(15)
    )
    clean_H = assemble_complex_qwz(
        n, mass, np.ones(E, dtype=complex), np.ones(E), np.zeros((2, 2)), grid(9)
    )
    clean_fine_H = assemble_complex_qwz(
        n, mass, np.ones(E, dtype=complex), np.ones(E), np.zeros((2, 2)), grid(15)
    )
    H9 = assemble_complex_qwz(
        n,
        mass,
        capacity.astype(complex),
        health,
        X,
        grid(9),
        ordinary_metric=ordinary_metric,
    )
    H15 = assemble_complex_qwz(
        n,
        mass,
        capacity.astype(complex),
        health,
        X,
        grid(15),
        ordinary_metric=ordinary_metric,
    )
    initial = (diagnose(initial_H, 9), diagnose(initial_fine_H, 15))
    clean = (diagnose(clean_H, 9), diagnose(clean_fine_H, 15))
    final = (diagnose(H9, 9), diagnose(H15, 15))
    eligible = (
        clean[0]["chern"] == TARGET_CHERN
        and clean[1]["chern"] == TARGET_CHERN
        and initial[0]["chern"] == 0
        and initial[1]["chern"] == 0
    )
    recovered = (
        eligible
        and final[0]["chern"] == TARGET_CHERN
        and final[1]["chern"] == TARGET_CHERN
    )
    return {
        "clean": [
            {"chern": d["chern"], "gap": d["gap"], "grid": q}
            for d, q in zip(clean, EVAL_Q)
        ],
        "initial": [
            {"chern": d["chern"], "gap": d["gap"], "grid": q}
            for d, q in zip(initial, EVAL_Q)
        ],
        "final": [
            {"chern": d["chern"], "gap": d["gap"], "grid": q}
            for d, q in zip(final, EVAL_Q)
        ],
        "eligible": bool(eligible),
        "recovered": bool(recovered),
    }


def _diagnose_candidate(n, mass, c, health, X, q=TRAIN_Q, ordinary_metric=False):
    H = assemble_complex_qwz(
        n,
        mass,
        np.asarray(c, dtype=float).astype(complex),
        health,
        X,
        grid(q),
        ordinary_metric=ordinary_metric,
    )
    return diagnose(H, q)


def optimize_geometry(n, mass, health, ordinary_metric=False):
    """Finite target-Chern shape search with fixed conductances."""
    E = 2 * n * n
    capacity = np.ones(E, dtype=float)
    X = np.zeros((2, 2), dtype=float)
    moves = []
    for _ in range(MAX_MOVES):
        current = _diagnose_candidate(
            n, mass, capacity, health, X, ordinary_metric=ordinary_metric
        )
        best_score = signed_target_score(current)
        best_X = X.copy()
        for basis in SHAPE_BASES:
            for sign in (-1.0, 1.0):
                for step in SHAPE_STEPS:
                    Y = X + sign * step * basis
                    norm = np.linalg.norm(Y)
                    if norm > SHAPE_BOUND:
                        Y *= SHAPE_BOUND / norm
                    d = _diagnose_candidate(
                        n, mass, capacity, health, Y, ordinary_metric=ordinary_metric
                    )
                    score = signed_target_score(d) - 0.04 * np.linalg.norm(Y - X)
                    if score > best_score + 1e-10:
                        best_score, best_X = score, Y
        motion = float(np.linalg.norm(best_X - X))
        if motion <= 1e-14:
            break
        if motion > MOVE_LIMIT + 1e-12:
            best_X = X + (MOVE_LIMIT / motion) * (best_X - X)
            motion = MOVE_LIMIT
        X = best_X
        moves.append({"shape_motion": motion, "capacity_motion": 0.0})
    return capacity, X, moves


def optimize_capacity(n, mass, health):
    """All-edge bounded capacity transfer; no axis-uniform restriction."""
    E = 2 * n * n
    c = np.ones(E, dtype=float)
    X = np.zeros((2, 2), dtype=float)
    B = blocks(n, grid(TRAIN_Q))
    moves = []
    for _ in range(MAX_MOVES):
        current = _diagnose_candidate(n, mass, c, health, X)
        sign = 1.0 if current["chern"] == TARGET_CHERN else -1.0
        _, dgap_dc, _ = gradient(B, mass, c, X, health)
        direction = sign * dgap_dc
        receivers = np.flatnonzero(direction >= direction.max() - 1e-10)
        donors_ok = np.flatnonzero(c > CAPACITY_FLOOR + 1e-12)
        if not receivers.size or not donors_ok.size:
            break
        receiver = int(receivers[0])
        donor_values = direction[donors_ok]
        donor = int(donors_ok[np.flatnonzero(donor_values <= donor_values.min() + 1e-10)[0]])
        if receiver == donor or direction[receiver] <= direction[donor] + 1e-12:
            break
        best_score = signed_target_score(current)
        best_c = c.copy()
        for fraction in (1.0, 0.5):
            amount = min(MOVE_LIMIT * fraction, c[donor] - CAPACITY_FLOOR)
            if amount <= 0:
                continue
            candidate = c.copy()
            candidate[receiver] += amount
            candidate[donor] -= amount
            d = _diagnose_candidate(n, mass, candidate, health, X)
            score = signed_target_score(d) - 0.01 * amount
            if score > best_score + 1e-10:
                best_score, best_c = score, candidate
        motion = 0.5 * float(np.abs(best_c - c).sum())
        if motion <= 1e-14:
            break
        c = best_c
        moves.append({"shape_motion": 0.0, "capacity_motion": motion})
    return c, X, moves


def policy_result(name, n, mass, health, capacity, X, moves, ordinary_metric=False, elapsed=0.0):
    result = evaluate_state(n, mass, health, capacity, X, ordinary_metric)
    result.update(
        {
            "policy": name,
            "capacity": np.asarray(capacity, dtype=float).tolist(),
            "shape": np.asarray(X, dtype=float).tolist(),
            "capacity_motion": float(sum(m["capacity_motion"] for m in moves)),
            "shape_motion": float(sum(m["shape_motion"] for m in moves)),
            "move_count": len(moves),
            "max_shape_norm": float(np.linalg.norm(X)),
            "budget_error": float(abs(np.sum(capacity) - len(capacity))),
            "capacity_floor": float(np.min(capacity)),
            "runtime_seconds": float(elapsed),
        }
    )
    return result


def v09_reference_summary():
    root = Path(__file__).parent / "benchmarks" / "flagship_v10_mac"
    result_path = root / "v09_reproduction_results.json"
    data = json.loads(result_path.read_text())
    out = {}
    for name, rows in data.items():
        final = [row["final"][1] for row in rows]
        out[name] = {
            "recovered": sum(bool(row["recovered"]) for row in rows),
            "eligible": sum(bool(row["eligible"]) for row in rows),
            "trials": len(rows),
            "mean_final_fine_gap": float(np.mean([d["gap"] for d in final])),
            "min_final_fine_gap": float(np.min([d["gap"] for d in final])),
        }
    return out


def run():
    rows = []
    for n, mass, seed, pattern in CASES:
        health = damaged_health(n, seed, pattern)
        E = len(health)
        c0 = np.ones(E, dtype=float)
        X0 = np.zeros((2, 2), dtype=float)
        case = {
            "n": n,
            "mass": mass,
            "seed": seed,
            "pattern": pattern,
            "health": health.tolist(),
            "policies": {},
        }
        started = time.perf_counter()
        case["policies"]["static"] = policy_result(
            "static", n, mass, health, c0, X0, [], elapsed=time.perf_counter() - started
        )
        if n <= 4:
            for name, optimizer, conventional in (
                ("geometry_only", optimize_geometry, False),
                ("geometry_tensor", optimize_geometry, True),
                ("capacity_general", optimize_capacity, False),
            ):
                started = time.perf_counter()
                if name == "geometry_tensor":
                    capacity, X, moves = optimizer(n, mass, health, ordinary_metric=True)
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
                    ordinary_metric=conventional,
                    elapsed=time.perf_counter() - started,
                )
        for memory_enabled, name in ((True, "integrated"), (False, "integrated_memory_disabled")):
            started = time.perf_counter()
            result = simulate_integrated(
                n, mass, seed, pattern, memory_enabled=memory_enabled, steps=24, dt=0.1
            )
            result["runtime_seconds"] = float(time.perf_counter() - started)
            result["policy"] = name
            result["eligible"] = (
                result["clean"]["chern"] == TARGET_CHERN
                and result["clean"]["chern_fine_grid"] == TARGET_CHERN
                and result["initial"]["chern"] == 0
                and result["initial"]["chern_fine_grid"] == 0
            )
            result["recovered"] = bool(
                result["eligible"]
                and result["final"]["chern"] == TARGET_CHERN
                and result["final"]["chern_fine_grid"] == TARGET_CHERN
            )
            case["policies"][name] = result
        rows.append(case)
    return {
        "schema": "RDM3DC.flagship-v1.0.mac-benchmark.v1",
        "purpose": "bounded computational research; not a material or self-healing claim",
        "cases": [
            {
                "n": n,
                "mass": mass,
                "seed": seed,
                "pattern": pattern,
            }
            for n, mass, seed, pattern in CASES
        ],
        "protocol": {
            "training_twists": TRAIN_Q,
            "evaluation_twists": list(EVAL_Q),
            "moves": MAX_MOVES,
            "capacity_floor": CAPACITY_FLOOR,
            "capacity_budget": CAPACITY_BUDGET,
            "move_limit": MOVE_LIMIT,
            "geometry_bound": SHAPE_BOUND,
            "geometry_steps": list(SHAPE_STEPS),
            "integrated_steps": 24,
            "integrated_dt": 0.1,
            "parameters": DEFAULT_PARAMETERS,
            "all_seeds_retained": True,
        },
        "v09_reference": v09_reference_summary(),
        "trial_results": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
