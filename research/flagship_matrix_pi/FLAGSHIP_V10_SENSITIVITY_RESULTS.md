# Flagship v1.0 — constitutive sensitivity results

Run date: 2026-12-08. The fixed one-factor protocol is in
`FLAGSHIP_V10_SENSITIVITY_PROTOCOL.md`. The 105 raw trajectories and resource
receipt are in `benchmarks/flagship_v10_mac/v10_sensitivity_results.json` and
`v10_sensitivity_receipt.json`.

## Sensitivity design and baseline replay

Five previously eligible cases were selected before the sweep: two n=4,
m=-1.70 x-weak recoveries, one n=4 y-weak nonrecovery, one n=3 x-weak
nonrecovery, and one n=7, m=-1.90 x-weak nonrecovery. Each case ran at the
default settings and two values on each of ten factors. The sweep therefore
contains 105 trajectories, all eligible, with no factorial interactions
estimated.

The five baseline trajectories reproduced the earlier robustness receipt
exactly for sampled Chern labels, fine-grid gaps, and final conductance
capacity. Baseline recovery remained 2/5.

## Recovery sensitivity

| Factor values | Recovery count across the five cases | Classification result |
|---|---:|---|
| Baseline settings | 2/5 | Both prior n=4 x-weak cases recover |
| alpha0 = 2, 6 | 2/5 at both settings | No Chern changes |
| mu0 = 0.3, 1.2 | 2/5 at both settings | No Chern changes |
| kappa_psi = 0, 0.8 | 2/5 at both settings | No Chern changes |
| xi = 0, 16 | 2/5 at both settings | No Chern changes |
| tau_memory = 0.25, 1.0 | 2/5 at both settings | No Chern changes |
| alpha_shape = 0.4, 1.2 | 0/5, 2/5 | At 0.4, both prior recoveries return to C=0 |
| Conductance transfer cap = 0.025, 0.10 S/step | 0/5 at both settings | Both prior recoveries return to C=0 |
| Shape step cap = 0.025, 0.10 | 2/5 at both settings | No Chern changes |
| Phase drive scale = 0.5, 1.5 | 2/5 at both settings | No Chern changes |
| dt = 0.05, 0.20 s | 2/5 at both settings | No Chern changes |

No tested variant added a recovery. The two successes are sensitive to the
shape response at the low endpoint and to both lower and higher conductance
movement caps. The transfer-cap response is nonmonotonic in sampled gap:
mean eligible fine-gap change versus baseline was -0.020576 at 0.025 S/step
and +0.010787 at 0.10 S/step, while neither setting retained either
recovery. These observations describe this five-case local sweep only.

The remaining one-factor changes preserved Chern classifications. Changes
in mean fine gap were small for the coherence, attenuation, memory, drive and
timestep factors. `xi` and `tau_memory` altered mean gaps by about `2e-8` or
less in this fixture, consistent with the earlier finding that the memory
closure has no measurable benefit here.

## Timestep, projection cadence, and invariants

All timestep variants use the same 2.4 s simulated horizon and physical-time
phase schedule: 48 steps at `dt=0.05`, 24 at `dt=0.10`, and 12 at `dt=0.20`.
For this factor only, per-step conductance and shape caps scale with `dt`,
holding their per-second rates fixed. The required budget/floor projection
still runs at every step, so the tested physical projection cadences are 20,
10, and 5 Hz. No projection-skip variant was run because skipping it would
break the model's declared per-step capacity budget/floor invariant.

All 105 trajectories passed their configured stability gates:

- Maximum conductance-budget residual: `2.85e-14 S`.
- Minimum real conductance: `0.69533 S`, above the `0.15 S` floor.
- Maximum per-step conductance transfer: `0.10 S`, within each variant's cap.
- Maximum shape norm: `0.35`; maximum shape step: `0.05231`, within each
  variant's cap.
- Maximum KCL residual: `1.96e-15 A`; maximum power-balance residual:
  `8.89e-16 W`.
- Maximum Hermiticity residual: `0`; maximum hopping phase: `0.163 rad`, below
  the `pi/3` positive-real-sector limit.

The sweep took `104.42 s` and peaked at `444,710,912` bytes RSS (about 424
MiB) on the 8 GiB arm64 Mac. No swap was recorded. The focused suite passed
`149/149` tests; Ruff and `git diff --check` pass.

## Interpretation and limits

For these selected cases, recovery is insensitive to the tested `alpha0`,
`mu0`, `kappa_psi`, `xi`, `tau_memory`, phase-scale, shape-step-cap, and
timestep endpoints. It is sensitive to the low shape response and to the
conductance transfer cap endpoints. The sweep neither establishes a robust
parameter region nor measures cross-parameter interactions. It leaves the
periodic edge gate at zero and adds no evidence for a physical boundary,
continuum gap certification, material transport, physical self-healing, or
mathematical novelty.
