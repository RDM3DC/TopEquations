# Flagship v1.0 Mac — results and limitations

Run date: 2026-12-07. Raw deterministic outcomes are in
benchmarks/flagship_v10_mac/v10_results.json. The exact dependency pins and
machine receipt are in the same directory.

## v0.9 reproduction

Baseline: TopEquations main at
d966eb7665d25724a23e84b37805fd89a8284935, with no source edits before replay.
Environment: native arm64 CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0,
OpenBLAS threads fixed to 1.

| v0.9 policy | Recovered / eligible | Mean final fine-grid gap | Minimum final fine-grid gap |
|---|---:|---:|---:|
| Static | 0/12 | 0.412590 | 0.341907 |
| Gap-only joint | 0/12 | 0.583526 | 0.458525 |
| Target-Chern capacity-only | 0/12 | 0.209426 | 0.155768 |
| Target-Chern joint | 12/12 | 0.564000 | 0.544002 |
| Ordinary-metric target-Chern joint | 12/12 | 0.564000 | 0.544002 |

All 12 seeds remained eligible. The numerical post-run sufficient-gap check
had positive margins for all 12 static and gap-only endpoints, 1/12
capacity-only endpoints, and 12/12 endpoints in both joint arms. This is
floating-point evidence, not interval-certified arithmetic.

The published 123-test focused suite passed 123/123 in 13.48 s. The dedicated
v0.9 recovery module passed 11/11 in 2.88 s. The v0.9 recovery benchmark took
24.26 s and peaked at 199,753,728 bytes RSS. The raw benchmark and
post-run certificate are committed alongside these results.

## Fresh v1.0 comparison

Ten new deterministic cases cover 3x3, 4x4, and 5x5 lattices; masses -1.70
and -1.50; and directional and scattered damage. No seed was removed.
Eligibility requires clean Chern -1 and initial damaged Chern 0 on both the
9x9 and 15x15 twist grids. Five directional cases met this criterion; the
five scattered cases already retained Chern -1 and remain in the raw data.

| Policy | Trials | Eligible | Recovered |
|---|---:|---:|---:|
| Static damaged lattices | 10 | 5 | 0 |
| Geometry-only search | 8 | 4 | 4 |
| Conventional tensor geometry | 8 | 4 | 4 |
| General all-edge capacity-only search | 8 | 4 | 2 |
| Integrated nonlinear dynamics | 10 | 5 | 2 |
| Integrated, memory disabled | 10 | 5 | 2 |

The geometry and capacity controls were run on the 3x3 and 4x4 cases. The
integrated and memory-disabled arms also include 5x5 cases. The v0.9 12/12
result is a separate historical reference on its published fixture, not a
paired result on these new damage patterns. The new integrated law has no
target-Chern term, so its two recoveries are observed outcomes rather than a
targeted optimization guarantee.

The ordinary tensor and matrix-ruler geometry policies matched exactly in
the selected state and outcome metrics. This is evidence of representation
equivalence in this fixture, not an advantage over conventional tensor
optimization.

Memory did not change any Chern classification or recovery outcome. Across
the ten paired cases, the mean fine-grid gap difference
(memory enabled minus disabled) was -1.08e-8, with five positive and five
negative differences. Maximum surprise memory was 2.12e-6. This run does not
show a measurable memory benefit.

All 20 integrated runs passed the implemented stability and invariant gates:

- Maximum conductance-budget residual: 1.42e-14 S.
- Minimum real conductance: 0.824 S, above the 0.15 S floor.
- Maximum conductance transfer: 0.05 S per step.
- Maximum shape norm: 0.35; maximum shape step: 0.0279, below the 0.05 cap.
- Maximum KCL residual: 7.92e-16 A.
- Maximum circuit power-balance residual: 4.45e-16 W.
- Maximum Hamiltonian Hermiticity residual: 0.
- Maximum retained Curve Memory state: 1,200 bytes for n=5.

The ten-case benchmark took 13.21 s and peaked at 210,010,112 bytes RSS.
Per-trial runtime and full state traces are in the JSON receipt.

## Separately requested repository test check

The repository's default pytest command ran four tests: three passed and one
failed at
tests/test_pipeline.py::test_site_build_smoke_and_leaderboard_consistency.
The failure is an exact JSON comparison after site publication
(published_equations != equations). The test, site builder, leaderboard
builder, and source data involved are unchanged from main on this branch.
This site-pipeline failure is retained here and is not counted as part of the
focused research suite.

On 2026-12-08, a separate draft [PR #59](https://github.com/RDM3DC/TopEquations/pull/59)
was opened to revise the stale site-export equality test without changing the
v1.0 model. It had not merged at the time of the robustness follow-up.

## Interpretation

The bounded model couples circuit currents, complex conductance, the matrix
ruler, a Hermitian QWZ Hamiltonian, FHS flux, and a short surprise-weighted
phase history. Its positive-real result depends on the declared bounded
phase drive and resource projection. The phase-history effect was negligible
under this closure. Geometry-only search exceeded integrated recovery on
the eligible n=3/n=4 controls. Conventional tensor geometry matched the
matrix-ruler representation.

These are synthetic finite-lattice computations. They establish neither a
new law, continuum gap certification, real-material transport, adiabatic
state recovery, nor physical self-healing. They do not validate a nonzero
physical-boundary \(\chi_e^{\mathrm{edge}}\) term on the periodic torus.
The sampled results do not justify changing registry scores or gold labels.
