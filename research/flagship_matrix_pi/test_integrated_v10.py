import unittest

import numpy as np
from benchmark_v10 import optimize_capacity, optimize_geometry
from integrated_v10 import (
    DEFAULT_PARAMETERS,
    THETA_MAX,
    CurvePhaseMemory,
    adaptive_shape_step,
    assemble_complex_qwz,
    chi_edge_periodic,
    damaged_health,
    dc_currents,
    directional_pi,
    edge_lengths,
    enforce_complex_budget,
    exact_complex_conductance_step,
    fhs_plaquette_fluxes,
    hermiticity_residual,
    lattice_edges,
    normalized_entropy,
    phase_program,
    plaquette_fluxes,
    project_floor_budget,
    psi_from_flux,
    ruler_tensors,
    shape_stimulus,
    simulate_integrated,
    unwrap_phase,
    wrap_phase,
)
from topological import assemble, blocks, diagnose, grid


class IntegratedV10Tests(unittest.TestCase):
    def test_matrix_ruler_is_spd_and_unit_determinant(self):
        X = np.array([[0.21, -0.08], [-0.08, -0.21]])
        Pi, Sigma = ruler_tensors(X)
        self.assertTrue(np.all(np.linalg.eigvalsh(Pi) > 0))
        self.assertTrue(np.all(np.linalg.eigvalsh(Sigma) > 0))
        self.assertAlmostEqual(np.linalg.det(Sigma), 1.0, places=12)
        self.assertAlmostEqual(np.linalg.det(Pi), np.pi**2, places=11)

    def test_matrix_lengths_match_conventional_tensor(self):
        X = np.array([[0.17, 0.06], [0.06, -0.17]])
        np.testing.assert_allclose(
            edge_lengths(4, X), edge_lengths(4, X, ordinary_metric=True), atol=1e-14
        )
        self.assertEqual(len(directional_pi(4, X)), 32)

    def test_classical_phase_unwrap(self):
        self.assertAlmostEqual(float(wrap_phase(3 * np.pi)), -np.pi)
        self.assertAlmostEqual(float(unwrap_phase(-3.0, 3.1)), 2 * np.pi - 3.0)
        values = unwrap_phase(np.array([3.0, -3.0]), np.array([3.0, 3.1]))
        self.assertGreater(values[1], values[0])

    def test_wilson_flux_is_gauge_invariant(self):
        n = 4
        edges, _ = lattice_edges(n)
        rng = np.random.default_rng(1001)
        phase = rng.uniform(-0.5, 0.5, len(edges))
        gauge = rng.uniform(-np.pi, np.pi, n * n)
        changed = phase.copy()
        for k, (u, v, _, _) in enumerate(edges):
            changed[k] += gauge[u] - gauge[v]
        np.testing.assert_allclose(
            plaquette_fluxes(n, phase), plaquette_fluxes(n, changed), atol=1e-12
        )

    def test_curve_memory_detects_unpredicted_flux_and_stays_bounded(self):
        memory = CurvePhaseMemory(3, tau=0.5)
        zero = np.zeros(18)
        surprise, current = memory.preview(zero)
        self.assertEqual(float(surprise.max()), 0.0)
        memory.store(current)
        memory.advance(surprise, np.full(18, 0.7), directional_pi(3, np.zeros((2, 2))), 0.1)
        jump = zero.copy()
        jump[4] = 0.9
        surprise, current = memory.preview(jump)
        self.assertGreater(float(surprise.max()), 0.0)
        state = memory.advance(
            surprise, np.full(18, 0.7), directional_pi(3, np.zeros((2, 2))), 0.1
        )
        self.assertGreater(float(state.max()), 0.0)
        self.assertLessEqual(float(state.max()), 1.0)
        memory.store(current)
        self.assertEqual(memory.retained_samples, 2)

    def test_floor_budget_projection(self):
        values = np.array([-1.0, 0.2, 2.5, 1.0])
        result = project_floor_budget(values, budget=4.0, floor=0.2)
        self.assertAlmostEqual(float(result.sum()), 4.0)
        self.assertGreaterEqual(float(result.min()), 0.2 - 1e-12)
        with self.assertRaises(ValueError):
            project_floor_budget(values, budget=0.5, floor=0.2)

    def test_conductance_budget_projection_preserves_phase_and_rate(self):
        previous = np.array([1.0 + 0j, 1.0 + 0j, 1.0 + 0j])
        candidate = np.array([0.3 + 0.1j, 1.3 - 0.2j, 1.0 + 0.0j])
        updated, movement = enforce_complex_budget(
            candidate, previous, 3.0, 0.2, 0.1
        )
        self.assertAlmostEqual(float(updated.real.sum()), 3.0)
        self.assertGreaterEqual(float(updated.real.min()), 0.2)
        self.assertLessEqual(movement, 0.1 + 1e-12)
        self.assertTrue(np.all(updated.real > 0))
        projected, full_move = enforce_complex_budget(
            candidate, previous, 3.0, 0.2, 10.0
        )
        self.assertGreater(full_move, movement)
        np.testing.assert_allclose(
            np.angle(projected), np.angle(candidate), atol=1e-12
        )

    def test_exact_conductance_step_matches_original_frozen_ode(self):
        G = np.array([0.8 + 0.2j])
        current = np.array([0.3])
        theta = np.array([0.2])
        memory = np.array([0.1])
        chi = np.array([0.5])
        psi = 0.4
        entropy = 0.2
        dt = 0.1
        result = exact_complex_conductance_step(
            G, current, theta, memory, psi, chi, entropy, dt
        )
        p = DEFAULT_PARAMETERS
        drive = (
            p["alpha0"]
            / (1 + entropy)
            * (1 + p["kappa_psi"] * psi)
            * current[0]
            / (1 + p["xi"] * memory[0])
        )
        decay = p["mu0"] * (1 - p["zeta"] * chi[0])
        expected = (
            np.exp(-decay * dt) * G[0]
            + (1 - np.exp(-decay * dt))
            / decay
            * drive
            * np.exp(1j * theta[0])
        )
        np.testing.assert_allclose(result[0], expected, atol=1e-14)

    def test_positive_real_sector_under_bounded_phase_drive(self):
        G = np.full(5, 1.0 + 0.0j)
        theta = np.linspace(-THETA_MAX, THETA_MAX, len(G))
        for _ in range(50):
            G = exact_complex_conductance_step(
                G,
                np.full(len(G), 0.2),
                theta,
                np.zeros(len(G)),
                0.4,
                np.zeros(len(G)),
                0.5,
                0.1,
            )
            self.assertTrue(np.all(G.real > 0))
            self.assertLessEqual(float(np.max(np.abs(np.angle(G)))), THETA_MAX + 1e-12)
        with self.assertRaises(ValueError):
            exact_complex_conductance_step(
                G, np.ones(5), np.full(5, np.pi / 2), np.zeros(5), 0, np.zeros(5), 0, 0.1
            )

    def test_dc_current_conservation_power_and_entropy(self):
        n = 3
        current, power, residual, balance = dc_currents(
            n, np.ones(2 * n * n), np.ones(2 * n * n), np.zeros((2, 2))
        )
        self.assertLess(residual, 1e-12)
        self.assertLess(balance, 1e-12)
        self.assertTrue(np.all(power >= 0))
        self.assertGreaterEqual(normalized_entropy(power), 0)
        self.assertLessEqual(normalized_entropy(power), 1)

    def test_periodic_boundary_gate_is_zero(self):
        self.assertTrue(np.all(chi_edge_periodic(5) == 0))

    def test_adaptive_shape_step_is_trace_free_and_bounded(self):
        X = np.zeros((2, 2))
        S = np.array([[-0.4, 0.1], [0.1, 0.4]])
        result, motion = adaptive_shape_step(X, S, 0.1)
        self.assertAlmostEqual(float(np.trace(result)), 0.0)
        self.assertLessEqual(float(np.linalg.norm(result)), 0.35 + 1e-12)
        self.assertLessEqual(motion, 0.05 + 1e-12)
        np.testing.assert_allclose(shape_stimulus(np.ones(8), np.array([0, 1] * 4)), 0)

    def test_complex_hamiltonian_is_hermitian_and_reduces_to_v09(self):
        n = 3
        G = np.ones(2 * n * n, dtype=complex)
        h = np.ones(2 * n * n)
        X = np.zeros((2, 2))
        twists = grid(5)
        H = assemble_complex_qwz(n, -1.7, G, h, X, twists)
        self.assertEqual(hermiticity_residual(H), 0.0)
        reference = assemble(
            blocks(n, twists),
            -1.7,
            np.ones(len(G)),
            X,
            h,
        )
        np.testing.assert_allclose(H, reference, atol=1e-14)
        self.assertEqual(diagnose(H, 5)["chern"], -1)

    def test_complex_hopping_phase_remains_hermitian(self):
        n = 3
        G = np.exp(1j * np.linspace(-0.3, 0.3, 2 * n * n))
        H = assemble_complex_qwz(
            n, -1.7, G, np.ones(2 * n * n), np.zeros((2, 2)), grid(3)
        )
        self.assertEqual(hermiticity_residual(H), 0.0)

    def test_fhs_fluxes_recover_qwz_chern_number(self):
        n = 3
        H = assemble_complex_qwz(
            n,
            -1.7,
            np.ones(2 * n * n, dtype=complex),
            np.ones(2 * n * n),
            np.zeros((2, 2)),
            grid(9),
        )
        flux = fhs_plaquette_fluxes(H, 9)
        self.assertAlmostEqual(float(flux.sum() / (2 * np.pi)), -1.0, places=10)

    def test_psi_is_bounded_and_classically_normalized(self):
        flux = np.linspace(-np.pi, np.pi, 9)
        psi = psi_from_flux(flux, 3, np.zeros((2, 2)))
        self.assertGreaterEqual(psi, -1.0)
        self.assertLessEqual(psi, 1.0)

    def test_damage_fixture_is_fresh_and_deterministic(self):
        a = damaged_health(4, 2031, "scattered")
        b = damaged_health(4, 2031, "scattered")
        c = damaged_health(4, 2032, "scattered")
        np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(a, c))
        self.assertGreater(float(a.min()), 0)

    def test_damage_orientation_and_cluster_fixtures(self):
        n = 4
        edges, axes = lattice_edges(n)
        weak_x = damaged_health(n, 3041, "directional", "x")
        weak_y = damaged_health(n, 3041, "directional", "y")
        self.assertEqual(int(np.sum((weak_x < 0.9) & (axes == 0))), n * n)
        self.assertEqual(int(np.sum((weak_x < 0.9) & (axes == 1))), 0)
        self.assertEqual(int(np.sum((weak_y < 0.9) & (axes == 1))), n * n)
        self.assertEqual(int(np.sum((weak_y < 0.9) & (axes == 0))), 0)
        clustered = damaged_health(n, 3042, "clustered")
        clustered_again = damaged_health(n, 3042, "clustered")
        scattered = damaged_health(n, 3042, "scattered")
        np.testing.assert_array_equal(clustered, clustered_again)
        self.assertEqual(int(np.sum(clustered < 0.9)), max(4, len(edges) // 5))
        self.assertFalse(np.array_equal(clustered, scattered))
        result = simulate_integrated(
            n, -1.7, 3043, "directional", steps=2, orientation="y"
        )
        self.assertEqual(result["orientation"], "y")

    def test_phase_program_tracks_physical_time_across_time_steps(self):
        damaged = np.tile([True, False, True], 6)
        baseline = phase_program(4, 3, damaged, dt=0.1)
        half_step = phase_program(8, 3, damaged, dt=0.05)
        double_step = phase_program(2, 3, damaged, dt=0.2)
        np.testing.assert_array_equal(baseline, half_step)
        np.testing.assert_array_equal(baseline, double_step)
        np.testing.assert_allclose(
            phase_program(4, 3, damaged, dt=0.1, drive_scale=0.5),
            0.5 * baseline,
            atol=1e-15,
        )

    def test_constitutive_sensitivity_overrides_are_bounded_and_deterministic(self):
        kwargs = {
            "n": 3,
            "mass": -1.7,
            "seed": 3051,
            "pattern": "directional",
            "steps": 4,
            "dt": 0.2,
            "parameters": {"alpha0": 2.0, "conductance_step_cap": 0.1},
            "drive_scale": 1.2,
        }
        a = simulate_integrated(**kwargs)
        b = simulate_integrated(**kwargs)
        self.assertEqual(a["final"], b["final"])
        self.assertEqual(a["constitutive_parameters"]["alpha0"], 2.0)
        self.assertEqual(a["drive_scale"], 1.2)
        self.assertTrue(a["invariants"]["stability_passed"])
        self.assertLessEqual(a["invariants"]["max_conductance_transfer"], 0.1 + 1e-12)

    def test_default_parameter_override_matches_implicit_defaults(self):
        args = (3, -1.7, 3052, "directional")
        implicit = simulate_integrated(*args, steps=4)
        explicit = simulate_integrated(
            *args, steps=4, parameters=dict(DEFAULT_PARAMETERS)
        )
        self.assertEqual(implicit["final"], explicit["final"])
        self.assertEqual(implicit["invariants"], explicit["invariants"])

    def test_invalid_constitutive_sensitivity_values_are_rejected(self):
        with self.assertRaises(ValueError):
            simulate_integrated(
                3, -1.7, 3053, "directional", steps=1,
                parameters={"kappa_psi": 1.1}
            )
        with self.assertRaises(ValueError):
            simulate_integrated(
                3, -1.7, 3053, "directional", steps=1,
                parameters={"unknown_rate": 1.0}
            )

    def test_integrated_memory_and_disabled_controls_preserve_invariants(self):
        on = simulate_integrated(3, -1.7, 2041, "directional", True, steps=16)
        off = simulate_integrated(3, -1.7, 2041, "directional", False, steps=16)
        for result in (on, off):
            inv = result["invariants"]
            self.assertLess(inv["max_budget_error"], 1e-9)
            self.assertGreater(inv["min_real_conductance"], 0)
            self.assertLessEqual(inv["max_conductance_transfer"], 0.05 + 1e-12)
            self.assertLessEqual(inv["max_shape_step"], 0.05 + 1e-12)
            self.assertLessEqual(inv["max_shape_norm"], 0.35 + 1e-12)
            self.assertEqual(inv["max_hermiticity_residual"], 0.0)
            self.assertLess(inv["max_kirchhoff_residual"], 1e-10)
        self.assertGreater(on["invariants"]["max_memory"], 0)
        self.assertEqual(off["invariants"]["max_memory"], 0)
        self.assertEqual(on["invariants"]["retained_curve_samples"], 2)
        self.assertEqual(off["invariants"]["retained_curve_samples"], 0)
        self.assertFalse(
            np.allclose(
                on["final"]["complex_admittance"],
                off["final"]["complex_admittance"],
                atol=1e-9,
                rtol=0,
            )
        )

    def test_integrated_run_is_deterministic(self):
        a = simulate_integrated(3, -1.5, 2077, "scattered", True, steps=8)
        b = simulate_integrated(3, -1.5, 2077, "scattered", True, steps=8)
        self.assertEqual(a["final"], b["final"])
        self.assertEqual(a["invariants"], b["invariants"])

    def test_general_capacity_control_preserves_reserve_and_budget(self):
        health = damaged_health(3, 2088, "directional")
        capacity, X, moves = optimize_capacity(3, -1.7, health)
        self.assertAlmostEqual(float(capacity.sum()), 18.0)
        self.assertGreaterEqual(float(capacity.min()), 0.15 - 1e-12)
        np.testing.assert_array_equal(X, np.zeros((2, 2)))
        self.assertTrue(
            all(move["capacity_motion"] <= 0.25 + 1e-12 for move in moves)
        )

    def test_conventional_geometry_control_matches_matrix_ruler(self):
        health = damaged_health(3, 2089, "directional")
        c1, X1, moves1 = optimize_geometry(3, -1.7, health, False)
        c2, X2, moves2 = optimize_geometry(3, -1.7, health, True)
        np.testing.assert_array_equal(c1, c2)
        np.testing.assert_allclose(X1, X2, atol=1e-14)
        self.assertEqual(moves1, moves2)


if __name__ == "__main__":
    unittest.main()
