"""Bounded complex-conductance / adaptive-ruler QWZ research model.

This module is a numerical closure around the unchanged registry law.  It is
not a calibrated material model and does not claim physical self-healing.
"""
from dataclasses import dataclass

import numpy as np
from topological import SZ, T, diagnose, grid, lattice

G0 = 1.0
ENERGY_PER_SIEMENS = 1.0
TARGET_CHERN = -1
THETA_MAX = np.pi / 3
DEFAULT_PARAMETERS = {
    "alpha0": 4.0,
    "mu0": 0.6,
    "kappa_psi": 0.4,
    "xi": 8.0,
    "zeta": 0.5,
    "tau_memory": 0.5,
    "alpha_shape": 0.8,
    "mu_shape": 0.6,
    "shape_bound": 0.35,
    "shape_step_cap": 0.05,
    "conductance_floor": 0.15,
    "conductance_step_cap": 0.05,
}


def wrap_phase(theta):
    """Return the classical principal representative in [-pi, pi)."""
    theta = np.asarray(theta, dtype=float)
    if not np.isfinite(theta).all():
        raise ValueError("phase must be finite")
    return (theta + np.pi) % (2 * np.pi) - np.pi


def unwrap_phase(theta, reference):
    """Resolve phase against the nearest representative modulo classical 2*pi."""
    theta, reference = np.broadcast_arrays(
        np.asarray(theta, dtype=float), np.asarray(reference, dtype=float)
    )
    if not np.isfinite(theta).all() or not np.isfinite(reference).all():
        raise ValueError("phase and reference must be finite")
    return theta + 2 * np.pi * np.rint((reference - theta) / (2 * np.pi))


def validate_shape(X, bound=None):
    X = np.asarray(X, dtype=float)
    if (
        X.shape != (2, 2)
        or not np.isfinite(X).all()
        or not np.allclose(X, X.T, atol=1e-12)
        or not np.isclose(np.trace(X), 0.0, atol=1e-12)
    ):
        raise ValueError("X must be finite, symmetric, and trace-free")
    if bound is not None and np.linalg.norm(X) > bound + 1e-10:
        raise ValueError("shape norm exceeds its bound")
    return X


def ruler_tensors(X):
    """Discrete unit-determinant ruler proxy Pi_a=pi exp(X), Sigma_a=Pi'Pi/pi^2."""
    X = validate_shape(X)
    values, vectors = np.linalg.eigh(X)
    A = (vectors * np.exp(values)) @ vectors.T
    Pi_a = np.pi * A
    Sigma_a = A.T @ A
    if np.linalg.eigvalsh(Sigma_a)[0] <= 0:
        raise ValueError("adaptive ruler lost positive definiteness")
    return Pi_a, Sigma_a


def lattice_edges(n):
    if not isinstance(n, (int, np.integer)) or n < 3:
        raise ValueError("periodic QWZ lattice requires n >= 3")
    edges = lattice(int(n))
    axes = np.array([edge[2] for edge in edges], dtype=int)
    return edges, axes


def edge_lengths(n, X, ordinary_metric=False):
    """Unit-edge lengths in Sigma_a; ordinary metric form is algebraically equal."""
    validate_shape(X)
    _, axes = lattice_edges(n)
    _, Sigma = ruler_tensors(X)
    directions = np.eye(2)[axes]
    if ordinary_metric:
        lengths = np.sqrt(np.einsum("ei,ij,ej->e", directions, Sigma, directions))
    else:
        A = np.linalg.cholesky(Sigma).T
        lengths = np.linalg.norm(directions @ A.T, axis=1)
    if np.any(lengths <= 0) or not np.isfinite(lengths).all():
        raise ValueError("ruler lengths must be positive and finite")
    return lengths


def directional_pi(n, X):
    """Directional scalarization ||Pi_a d_e|| used only in registered phase gates."""
    Pi_a, _ = ruler_tensors(X)
    _, axes = lattice_edges(n)
    return np.linalg.norm(Pi_a[:, axes], axis=0)


def chi_edge_periodic(n):
    """No physical boundary exists on the periodic torus; its boundary gate is zero."""
    return np.zeros(2 * n * n, dtype=float)


def _edge_index(n, x, y, axis):
    if axis == 0:
        return y * n + x
    return n * n + y * n + x


def plaquette_fluxes(n, hopping_phase):
    """Principal U(1) Wilson flux for each spatial plaquette of hopping phases."""
    edges, _ = lattice_edges(n)
    phase = np.asarray(hopping_phase, dtype=float)
    if phase.shape != (len(edges),) or not np.isfinite(phase).all():
        raise ValueError("one finite phase per directed positive-axis edge is required")
    flux = np.empty(n * n, dtype=float)
    for y in range(n):
        for x in range(n):
            circulation = (
                phase[_edge_index(n, x, y, 0)]
                + phase[_edge_index(n, (x + 1) % n, y, 1)]
                - phase[_edge_index(n, x, (y + 1) % n, 0)]
                - phase[_edge_index(n, x, y, 1)]
            )
            flux[y * n + x] = float(wrap_phase(circulation))
    return flux


def psi_from_flux(flux, n, X):
    """Registered loop-coherence form on a square FHS twist grid."""
    flux = np.asarray(flux, dtype=float)
    q = int(round(np.sqrt(flux.size))) if flux.ndim == 1 else 0
    if q < 2 or flux.shape != (q * q,) or not np.isfinite(flux).all():
        raise ValueError("one finite FHS flux per square twist plaquette is required")
    pi_e = directional_pi(n, X)
    pi_x = float(np.mean(pi_e[: n * n]))
    pi_y = float(np.mean(pi_e[n * n :]))
    pi_area = np.sqrt(pi_x * pi_y)
    return float(np.mean(np.cos(flux / pi_area)))


def normalized_entropy(power):
    power = np.asarray(power, dtype=float)
    if power.ndim != 1 or not power.size or np.any(power < 0) or not np.isfinite(power).all():
        raise ValueError("power must be a finite nonnegative vector")
    total = float(power.sum())
    if total <= 0:
        return 0.0
    p = power / total
    nz = p > 0
    return float(-np.dot(p[nz], np.log(p[nz])) / np.log(len(p))) if len(p) > 1 else 0.0


def project_floor_budget(values, budget, floor):
    """Euclidean projection to {x >= floor, sum(x) = budget}."""
    x = np.asarray(values, dtype=float)
    if (
        x.ndim != 1
        or not x.size
        or not np.isfinite(x).all()
        or not np.isfinite([budget, floor]).all()
        or floor < 0
        or budget < x.size * floor - 1e-12
    ):
        raise ValueError("infeasible conductance budget or floor")
    residual_budget = budget - x.size * floor
    if residual_budget <= 0:
        return np.full_like(x, floor)
    shifted = x - floor
    ordered = np.sort(shifted)[::-1]
    cumulative = np.cumsum(ordered)
    rho = np.flatnonzero(
        ordered - (cumulative - residual_budget) / np.arange(1, x.size + 1) > 0
    )
    if not rho.size:
        theta = (cumulative[-1] - residual_budget) / x.size
    else:
        j = int(rho[-1])
        theta = (cumulative[j] - residual_budget) / (j + 1)
    projected = np.maximum(shifted - theta, 0.0) + floor
    error = budget - float(projected.sum())
    if abs(error) > 1e-10:
        free = np.flatnonzero(projected > floor + 1e-12)
        if free.size:
            projected[free] += error / free.size
        else:
            projected[int(np.argmax(projected))] += error
    return projected


def exact_complex_conductance_step(
    G,
    current,
    theta_R,
    memory,
    psi,
    chi,
    entropy,
    dt,
    parameters=None,
    theta_max=THETA_MAX,
):
    """Exact frozen-coefficient step of the unchanged registry ODE."""
    p = dict(DEFAULT_PARAMETERS)
    if parameters:
        p.update(parameters)
    G = np.asarray(G, dtype=complex)
    current_array, theta_R, memory, chi = np.broadcast_arrays(
        np.asarray(current, dtype=float),
        np.asarray(theta_R, dtype=float),
        np.asarray(memory, dtype=float),
        np.asarray(chi, dtype=float),
    )
    if (
        G.shape != current_array.shape
        or not np.isfinite(G).all()
        or not np.isfinite(
            np.r_[current_array, theta_R, memory, chi, psi, entropy, dt]
        ).all()
        or np.any(G.real <= 0)
        or np.any(current_array < 0)
        or np.any((memory < 0) | (memory > 1))
        or np.any((chi < 0) | (chi > 1))
        or not -1 <= psi <= 1
        or not 0 <= entropy <= 1
        or np.any(np.abs(theta_R) > theta_max + 1e-12)
        or not 0 <= p["kappa_psi"] <= 1
        or not 0 <= p["zeta"] < 1
        or p["xi"] < 0
        or p["alpha0"] < 0
        or p["mu0"] <= 0
        or dt <= 0
        or not np.isfinite(dt)
    ):
        raise ValueError("invalid state or constitutive parameter")
    alpha = p["alpha0"] / (1.0 + entropy)
    mu = p["mu0"]
    drive = (
        alpha
        * (1.0 + p["kappa_psi"] * psi)
        * current_array
        / (1.0 + p["xi"] * memory)
    )
    decay = mu * (1.0 - p["zeta"] * chi)
    factor = np.exp(-decay * dt)
    gain = -np.expm1(-decay * dt) / decay
    return factor * G + gain * drive * np.exp(1j * theta_R)


def enforce_complex_budget(candidate, previous, budget, floor, max_transfer):
    """Project to the resource set, then rate-limit from the previous feasible state."""
    candidate = np.asarray(candidate, dtype=complex)
    previous = np.asarray(previous, dtype=complex)
    if (
        candidate.ndim != 1
        or not candidate.size
        or previous.shape != candidate.shape
        or not np.isfinite(candidate).all()
        or not np.isfinite(previous).all()
        or np.any(candidate.real <= 0)
        or np.any(previous.real <= 0)
        or not np.isfinite([budget, floor, max_transfer]).all()
        or max_transfer < 0
        or abs(float(previous.real.sum()) - budget) > 1e-9
        or np.any(previous.real < floor - 1e-10)
    ):
        raise ValueError("invalid complex conductance state or projection bounds")
    target_real = project_floor_budget(candidate.real, budget, floor)
    target = candidate * (target_real / candidate.real)
    motion = 0.5 * float(np.abs(target_real - previous.real).sum())
    fraction = min(1.0, max_transfer / motion) if motion > 0 else 1.0
    bounded = previous + fraction * (target - previous)
    if (
        np.any(bounded.real < floor - 1e-10)
        or abs(float(bounded.real.sum()) - budget) > 1e-9
        or np.any(bounded.real <= 0)
        or not np.isfinite(bounded).all()
    ):
        raise RuntimeError("complex budget projection invariant failed")
    return bounded, 0.5 * float(np.abs(bounded.real - previous.real).sum())


def dc_currents(n, conductance, health, X, source=None, ordinary_metric=False):
    """Solve a grounded real DC network; this current supplies |I_e| to the ARP law."""
    edges, axes = lattice_edges(n)
    G = np.asarray(conductance, dtype=float)
    health = np.asarray(health, dtype=float)
    if (
        G.shape != (len(edges),)
        or health.shape != G.shape
        or not np.isfinite(np.r_[G, health]).all()
        or np.any(G <= 0)
        or np.any(health <= 0)
    ):
        raise ValueError("positive finite conductance and health required")
    lengths = edge_lengths(n, X, ordinary_metric)
    K = G * health / lengths
    D = np.zeros((n * n, len(edges)), dtype=float)
    for k, (u, v, _, _) in enumerate(edges):
        D[u, k] = 1.0
        D[v, k] = -1.0
    b = np.zeros(n * n, dtype=float) if source is None else np.asarray(source, dtype=float).copy()
    if b.shape != (n * n,) or not np.isfinite(b).all() or not np.isclose(b.sum(), 0.0):
        raise ValueError("balanced finite nodal source required")
    if not np.any(b):
        b[0], b[(n * n) // 2] = 1.0, -1.0
    laplacian = (D * K) @ D.T
    voltage = np.zeros(n * n, dtype=float)
    voltage[:-1] = np.linalg.solve(laplacian[:-1, :-1], b[:-1])
    current = K * (D.T @ voltage)
    power = current**2 / K
    residual = float(np.max(np.abs(D @ current - b)))
    balance = float(abs(power.sum() - b @ voltage))
    return current, power, residual, balance


def shape_stimulus(power, axes):
    power = np.asarray(power, dtype=float)
    axes = np.asarray(axes, dtype=int)
    if (
        power.shape != axes.shape
        or power.ndim != 1
        or not np.isfinite(power).all()
        or np.any(power < 0)
        or np.any((axes < 0) | (axes > 1))
    ):
        raise ValueError("edge powers and axes must be valid")
    total = float(power.sum())
    if total <= 0:
        return np.zeros((2, 2), dtype=float)
    u = np.eye(2)[axes]
    return np.eye(2) / 2 - np.einsum("e,ei,ej->ij", power / total, u, u)


def adaptive_shape_step(X, stimulus, dt, parameters=None):
    """Frozen-forcing log-ruler ODE step followed by norm and motion caps."""
    p = dict(DEFAULT_PARAMETERS)
    if parameters:
        p.update(parameters)
    X = validate_shape(X, p["shape_bound"])
    S = np.asarray(stimulus, dtype=float)
    if (
        S.shape != (2, 2)
        or not np.isfinite(S).all()
        or not np.allclose(S, S.T, atol=1e-12)
        or not np.isfinite(dt)
        or dt <= 0
    ):
        raise ValueError("invalid shape stimulus or step")
    S = S - np.trace(S) * np.eye(2) / 2
    mu = p["mu_shape"]
    raw = (
        np.exp(-mu * dt) * X
        + p["alpha_shape"] * (-np.expm1(-mu * dt)) / mu * S
    )
    raw = raw * min(1.0, p["shape_bound"] / max(np.linalg.norm(raw), 1e-300))
    motion = float(np.linalg.norm(raw - X))
    fraction = min(1.0, p["shape_step_cap"] / motion) if motion > 0 else 1.0
    result = X + fraction * (raw - X)
    return validate_shape(result, p["shape_bound"]), fraction * motion


@dataclass
class CurvePhaseMemory:
    """Bounded order-two phase jet plus the registry surprise-weighted EMA."""

    n: int
    tau: float = 0.5
    previous: np.ndarray | None = None
    previous_previous: np.ndarray | None = None
    M: np.ndarray | None = None

    def __post_init__(self):
        lattice_edges(self.n)
        if not np.isfinite(self.tau) or self.tau <= 0:
            raise ValueError("positive memory time constant required")
        if self.M is None:
            self.M = np.zeros(2 * self.n * self.n, dtype=float)

    def preview(self, phase):
        phase = np.asarray(phase, dtype=float)
        if phase.shape != self.M.shape or not np.isfinite(phase).all():
            raise ValueError("invalid edge phase-curve sample")
        current = wrap_phase(phase)
        if self.previous is not None:
            current = unwrap_phase(current, self.previous)
            prediction = (
                self.previous
                if self.previous_previous is None
                else self.previous + (self.previous - self.previous_previous)
            )
        else:
            prediction = current
        residual = wrap_phase(current - prediction)
        surprise_edge = np.clip(np.abs(residual) / np.pi, 0.0, 1.0)
        return surprise_edge, current

    def advance(self, surprise_edge, theta_R, pi_edge, dt):
        surprise_edge, theta_R, pi_edge = np.broadcast_arrays(
            np.asarray(surprise_edge, dtype=float),
            np.asarray(theta_R, dtype=float),
            np.asarray(pi_edge, dtype=float),
        )
        if (
            surprise_edge.shape != self.M.shape
            or not np.isfinite(np.r_[surprise_edge, theta_R, pi_edge, dt]).all()
            or np.any((surprise_edge < 0) | (surprise_edge > 1))
            or np.any(pi_edge <= 0)
            or dt <= 0
        ):
            raise ValueError("invalid bounded memory update")
        write = surprise_edge * np.sin(theta_R / (2 * pi_edge)) ** 2
        decay = np.exp(-dt / self.tau)
        self.M = np.clip(decay * self.M + (1 - decay) * write, 0.0, 1.0)
        return self.M.copy()

    def store(self, current):
        current = np.asarray(current, dtype=float)
        if current.shape != self.M.shape or not np.isfinite(current).all():
            raise ValueError("invalid phase-curve sample")
        self.previous_previous = (
            None if self.previous is None else self.previous.copy()
        )
        self.previous = current.copy()

    @property
    def retained_samples(self):
        return int(self.previous is not None) + int(self.previous_previous is not None)


def assemble_complex_qwz(
    n,
    mass,
    G,
    health,
    X,
    twists,
    ordinary_metric=False,
    energy_per_siemens=ENERGY_PER_SIEMENS,
):
    """Hermitian QWZ Hamiltonian with amplitude from Re(G) and phase from arg(G)."""
    edges, axes = lattice_edges(n)
    G = np.asarray(G, dtype=complex)
    health = np.asarray(health, dtype=float)
    twists = np.asarray(twists, dtype=float)
    if (
        G.shape != (len(edges),)
        or health.shape != G.shape
        or twists.ndim != 2
        or twists.shape[1] != 2
        or not np.isfinite(G).all()
        or not np.isfinite(np.r_[health, twists.ravel(), mass, energy_per_siemens]).all()
        or np.any(G.real <= 0)
        or np.any(health <= 0)
        or energy_per_siemens <= 0
    ):
        raise ValueError("invalid Hamiltonian input")
    lengths = edge_lengths(n, X, ordinary_metric)
    amplitude = energy_per_siemens * (G.real / G0) * health / lengths
    phase = np.angle(G)
    batch = np.zeros((len(twists), 2 * n * n, 2 * n * n), dtype=complex)
    for k, (u, v, direction, seam) in enumerate(edges):
        boundary = twists[:, direction] if seam else np.zeros(len(twists))
        z = np.exp(1j * (phase[k] + boundary))
        batch[:, 2 * u : 2 * u + 2, 2 * v : 2 * v + 2] = (
            z[:, None, None] * amplitude[k] * T[direction]
        )
    onsite = float(mass) * np.kron(np.eye(n * n), SZ)
    H = batch + batch.swapaxes(-1, -2).conj() + onsite[None, :, :]
    return H


def hermiticity_residual(H):
    H = np.asarray(H, dtype=complex)
    if H.ndim != 3 or H.shape[1] != H.shape[2] or not np.isfinite(H).all():
        raise ValueError("finite batch of square Hamiltonians required")
    return float(np.max(np.abs(H - H.swapaxes(-1, -2).conj())))


def fhs_plaquette_fluxes(H, q):
    """Fukui-Hatsugai-Suzuki occupied-subspace Berry flux on a twist grid."""
    H = np.asarray(H, dtype=complex)
    if H.ndim != 3 or H.shape[0] != q * q:
        raise ValueError("Hamiltonian batch must match a square q by q twist grid")
    _, vectors = np.linalg.eigh(H)
    occupied = vectors[:, :, : H.shape[-1] // 2].reshape(
        q, q, H.shape[-1], H.shape[-1] // 2
    )
    links = []
    for direction in (0, 1):
        overlap = (
            occupied.swapaxes(-1, -2).conj()
            @ np.roll(occupied, -1, axis=direction)
        )
        phase, _ = np.linalg.slogdet(overlap)
        links.append(phase)
    x, y = links
    flux = np.angle(
        x * np.roll(y, -1, axis=0) * np.conj(np.roll(x, -1, axis=1)) * np.conj(y)
    )
    return flux.ravel()


def phase_program(step, n, damaged, dt=0.1, drive_scale=1.0):
    """Bounded phase drive with a physical-time schedule and explicit scale."""
    if not np.isfinite([dt, drive_scale]).all() or dt <= 0 or drive_scale < 0:
        raise ValueError("phase-drive time step and scale must be finite and nonnegative")
    E = 2 * n * n
    idx = np.arange(E, dtype=float)
    normalized_step = step * (dt / 0.1)
    phase = drive_scale * 0.22 * np.sin(0.31 * normalized_step + 0.17 * idx)
    if normalized_step >= 4:
        phase = phase + drive_scale * 0.28 * np.asarray(damaged, dtype=float)
    if normalized_step >= 11:
        phase = phase - drive_scale * 0.12 * np.roll(np.asarray(damaged, dtype=float), 1)
    if np.max(np.abs(phase)) > 0.9:
        raise RuntimeError("phase program exceeded declared positive-real cone")
    return phase


def damaged_health(n, seed, pattern, orientation=None):
    """Fresh deterministic damage with optional axis orientation.

    Directional damage weakens every bond on one axis. Scattered and clustered
    damage are spatially isotropic and ignore orientation.
    """
    edges, axes = lattice_edges(n)
    rng = np.random.default_rng(seed)
    if pattern == "directional":
        orientation = "x" if orientation is None else orientation
        if orientation not in ("x", "y"):
            raise ValueError("directional orientation must be x or y")
        h = np.ones(len(edges), dtype=float)
        weak_axis = 0 if orientation == "x" else 1
        h[axes == weak_axis] = rng.uniform(
            0.45, 0.60, int(np.sum(axes == weak_axis))
        )
        h[axes != weak_axis] = rng.uniform(
            0.95, 1.00, int(np.sum(axes != weak_axis))
        )
    elif pattern == "scattered":
        if orientation not in (None, "isotropic"):
            raise ValueError("scattered damage is isotropic")
        h = np.ones(len(edges), dtype=float)
        damaged = rng.choice(len(edges), size=max(4, len(edges) // 5), replace=False)
        h[damaged] = rng.uniform(0.35, 0.62, len(damaged))
    elif pattern == "clustered":
        if orientation not in (None, "isotropic"):
            raise ValueError("clustered damage is isotropic")
        h = np.ones(len(edges), dtype=float)
        center = rng.integers(0, n, size=2)
        sources = np.asarray([edge[0] for edge in edges], dtype=int)
        xy = np.column_stack((sources % n, sources // n))
        distance = np.abs(xy - center)
        distance = np.minimum(distance, n - distance).sum(axis=1)
        tie_break = rng.uniform(0.0, 0.01, len(edges))
        count = max(4, len(edges) // 5)
        damaged = np.argsort(distance + tie_break, kind="stable")[:count]
        h[damaged] = rng.uniform(0.35, 0.62, len(damaged))
    else:
        raise ValueError("pattern must be directional, scattered, or clustered")
    return h


def _simulation_parameters(overrides=None):
    p = dict(DEFAULT_PARAMETERS)
    if overrides is not None:
        if not isinstance(overrides, dict):
            raise ValueError("parameter overrides must be a mapping")
        unknown = set(overrides) - set(p)
        if unknown:
            raise ValueError(f"unknown constitutive parameters: {sorted(unknown)}")
        p.update(overrides)
    values = np.asarray(list(p.values()), dtype=float)
    if (
        not np.isfinite(values).all()
        or p["alpha0"] < 0
        or p["mu0"] <= 0
        or not 0 <= p["kappa_psi"] <= 1
        or p["xi"] < 0
        or not 0 <= p["zeta"] < 1
        or p["tau_memory"] <= 0
        or p["alpha_shape"] < 0
        or p["mu_shape"] <= 0
        or p["shape_bound"] <= 0
        or p["shape_step_cap"] <= 0
        or not 0 < p["conductance_floor"] <= G0
        or p["conductance_step_cap"] <= 0
    ):
        raise ValueError("constitutive parameters leave their bounded admissible ranges")
    return p


def simulate_integrated(
    n,
    mass,
    seed,
    pattern,
    memory_enabled=True,
    steps=24,
    dt=0.1,
    orientation=None,
    parameters=None,
    drive_scale=1.0,
):
    """Run bounded ARP + adaptive ruler dynamics; Chern is a diagnostic, not a drive."""
    p = _simulation_parameters(parameters)
    if (
        not np.isfinite([mass, dt, drive_scale]).all()
        or mass >= 0
        or steps < 1
        or not np.isfinite(steps)
        or dt <= 0
        or drive_scale < 0
    ):
        raise ValueError("negative mass and positive finite integration settings required")
    edges, axes = lattice_edges(n)
    E = len(edges)
    health = damaged_health(n, seed, pattern, orientation)
    if pattern == "directional":
        orientation = "x" if orientation is None else orientation
    else:
        orientation = "isotropic"
    damaged = health < 0.9
    G = np.full(E, G0 + 0j, dtype=complex)
    X = np.zeros((2, 2), dtype=float)
    memory = (
        CurvePhaseMemory(n, p["tau_memory"])
        if memory_enabled
        else None
    )
    if memory is not None:
        memory.store(np.angle(G))
    theta_previous = np.zeros(E, dtype=float)
    budget = E * G0
    floor = p["conductance_floor"] * G0
    traces = []
    max_kcl = max_power_error = max_budget_error = max_shape_motion = 0.0
    max_g_motion = 0.0
    max_hermiticity = 0.0
    min_real = float(np.min(G.real))
    min_health = float(np.min(health))
    max_memory = 0.0
    max_phase = 0.0
    max_hopping_phase = 0.0
    q_feedback = 5
    H_initial = assemble_complex_qwz(n, mass, G, health, X, grid(9))
    H_initial_fine = assemble_complex_qwz(n, mass, G, health, X, grid(15))
    H_clean = assemble_complex_qwz(n, mass, G, np.ones(E), X, grid(9))
    H_clean_fine = assemble_complex_qwz(n, mass, G, np.ones(E), X, grid(15))
    initial = diagnose(H_initial, 9)
    initial_fine = diagnose(H_initial_fine, 15)
    clean = diagnose(H_clean, 9)
    clean_fine = diagnose(H_clean_fine, 15)
    for step in range(int(steps)):
        current, power, kcl, power_error = dc_currents(n, G.real, health, X)
        H_current = assemble_complex_qwz(n, mass, G, health, X, grid(q_feedback))
        flux = fhs_plaquette_fluxes(H_current, q_feedback)
        psi = psi_from_flux(flux, n, X)
        entropy = normalized_entropy(power)
        chi = chi_edge_periodic(n)
        raw_theta = phase_program(step, n, damaged, dt=dt, drive_scale=drive_scale)
        theta = unwrap_phase(raw_theta, theta_previous)
        if np.max(np.abs(theta)) > THETA_MAX:
            raise ValueError("drive phase left the declared positive-real sector")
        max_phase = max(max_phase, float(np.max(np.abs(theta))))
        pi_edge = directional_pi(n, X)
        if memory is None:
            M = np.zeros(E, dtype=float)
            surprise = np.zeros(E, dtype=float)
        else:
            M = memory.M.copy()
        raw_G = exact_complex_conductance_step(
            G,
            np.abs(current),
            theta,
            M,
            psi,
            chi,
            entropy,
            dt,
            parameters=p,
        )
        G_next, g_motion = enforce_complex_budget(
            raw_G,
            G,
            budget,
            floor,
            p["conductance_step_cap"],
        )
        X_next, x_motion = adaptive_shape_step(
            X, shape_stimulus(power, axes), dt, parameters=p
        )
        if memory is not None:
            surprise, next_phase = memory.preview(np.angle(G_next))
            M = memory.advance(surprise, theta, pi_edge, dt)
            memory.store(next_phase)
            max_memory = max(max_memory, float(np.max(M)))
        theta_previous = theta
        G, X = G_next, X_next
        max_hopping_phase = max(
            max_hopping_phase, float(np.max(np.abs(np.angle(G))))
        )
        if max_hopping_phase > THETA_MAX + 1e-12:
            raise RuntimeError("hopping phase left the positive-real constitutive sector")
        hcheck = assemble_complex_qwz(n, mass, G, health, X, grid(3))
        max_hermiticity = max(max_hermiticity, hermiticity_residual(hcheck))
        max_kcl = max(max_kcl, kcl)
        max_power_error = max(max_power_error, power_error)
        max_budget_error = max(max_budget_error, abs(float(G.real.sum()) - budget))
        max_g_motion = max(max_g_motion, g_motion)
        max_shape_motion = max(max_shape_motion, x_motion)
        min_real = min(min_real, float(G.real.min()))
        if (
            not np.isfinite(G).all()
            or not np.isfinite(X).all()
            or np.any(G.real <= 0)
            or np.linalg.norm(X) > p["shape_bound"] + 1e-10
        ):
            raise RuntimeError("nonfinite or out-of-bound adaptive state")
        traces.append(
            {
                "step": step,
                "psi": psi,
                "entropy": entropy,
                "mean_current": float(np.mean(np.abs(current))),
                "mean_power": float(power.mean()),
                "mean_surprise": float(surprise.mean()),
                "mean_memory": float(M.mean()),
                "budget": float(G.real.sum()),
                "shape_norm": float(np.linalg.norm(X)),
            }
        )
    H_eval = assemble_complex_qwz(n, mass, G, health, X, grid(9))
    H_fine = assemble_complex_qwz(n, mass, G, health, X, grid(15))
    fine = diagnose(H_eval, 9)
    finer = diagnose(H_fine, 15)
    return {
        "n": n,
        "mass": float(mass),
        "seed": int(seed),
        "pattern": pattern,
        "orientation": orientation,
        "memory_enabled": bool(memory_enabled),
        "steps": int(steps),
        "dt": float(dt),
        "drive_scale": float(drive_scale),
        "constitutive_parameters": p,
        "initial_health": health.tolist(),
        "clean": {
            "chern": clean["chern"],
            "chern_fine_grid": clean_fine["chern"],
            "gap": clean["gap"],
            "gap_fine_grid": clean_fine["gap"],
        },
        "initial": {
            "chern": initial["chern"],
            "chern_fine_grid": initial_fine["chern"],
            "gap": initial["gap"],
            "gap_fine_grid": initial_fine["gap"],
            "G": [1.0, 0.0],
            "X": np.zeros((2, 2)).tolist(),
            "chern_grid": 9,
        },
        "final": {
            "chern": fine["chern"],
            "chern_fine_grid": finer["chern"],
            "gap": fine["gap"],
            "gap_fine_grid": finer["gap"],
            "min_overlap": fine["min_overlap"],
            "max_flux": fine["max_flux"],
            "capacity": G.real.tolist(),
            "complex_admittance": [[float(z.real), float(z.imag)] for z in G],
            "hopping_phase": np.angle(G).tolist(),
            "X": X.tolist(),
            "chern_grid": 9,
            "fine_chern_grid": 15,
        },
        "recovered": (
            clean["chern"] == TARGET_CHERN
            and clean_fine["chern"] == TARGET_CHERN
            and initial["chern"] == 0
            and initial_fine["chern"] == 0
            and fine["chern"] == TARGET_CHERN
            and finer["chern"] == TARGET_CHERN
        ),
        "trace": traces,
        "invariants": {
            "capacity_budget": budget,
            "capacity_floor": floor,
            "max_budget_error": max_budget_error,
            "max_conductance_transfer": max_g_motion,
            "conductance_transfer_cap": p["conductance_step_cap"],
            "min_real_conductance": min_real,
            "max_shape_norm": float(max(t["shape_norm"] for t in traces)),
            "shape_bound": p["shape_bound"],
            "max_shape_step": max_shape_motion,
            "shape_step_cap": p["shape_step_cap"],
            "max_kirchhoff_residual": max_kcl,
            "max_power_balance_error": max_power_error,
            "max_hermiticity_residual": max_hermiticity,
            "max_memory": max_memory,
            "retained_curve_samples": 0 if memory is None else memory.retained_samples,
            "curve_state_bytes": 0 if memory is None else int(3 * E * 8),
            "drive_phase_max": max_phase,
            "drive_phase_bound": THETA_MAX,
            "hopping_phase_max": max_hopping_phase,
            "positive_real_sector_bound": float(np.pi / 2),
            "min_health": min_health,
            "stability_passed": bool(
                max_budget_error < 1e-9
                and max_g_motion
                <= p["conductance_step_cap"] + 1e-12
                and max_shape_motion
                <= p["shape_step_cap"] + 1e-12
                and min_real > 0
                and max_hermiticity == 0.0
                and max_kcl < 1e-10
                and max_hopping_phase <= THETA_MAX + 1e-12
            ),
        },
    }
