# Flagship v1.0 — one-factor sensitivity protocol

This protocol is fixed before the 105-run parameter sweep. It measures local
sensitivity around the declared bounded closure; it is not a parameter
calibration or a search for favorable settings.

## Fixed cases

`sensitivity_v10.py` selects five previously reported eligible fixtures:

- Two n=4, m=-1.70, x-weak recovery cases with distinct seeds.
- One n=4, m=-1.70, y-weak nonrecovery case.
- One n=3, m=-1.70, x-weak nonrecovery case.
- One n=7, m=-1.90, x-weak nonrecovery case.

The pair includes two prior successes and three prior failures. Every case is
rerun at baseline and at each one-factor setting. Eligibility and recovery
criteria stay unchanged: clean C=-1 and damaged C=0 on both 9x9/15x15 twist
grids, then final C=-1 on both grids. All variants are retained.

## One-factor levels

For each case, one parameter is changed while the other constitutive
parameters remain at their recorded defaults:

| Factor | Values |
|---|---|
| Conductance drive rate alpha0 | 2, 4, 6 |
| Conductance decay mu0 | 0.3, 0.6, 1.2 |
| Coherence coupling kappa_psi | 0, 0.4, 0.8 |
| Surprise attenuation xi | 0, 8, 16 |
| Memory relaxation tau_memory | 0.25, 0.5, 1.0 |
| Shape response alpha_shape | 0.4, 0.8, 1.2 |
| Conductance transfer cap per step | 0.025, 0.05, 0.10 S |
| Shape movement cap per step | 0.025, 0.05, 0.10 |
| Phase drive scale | 0.5, 1.0, 1.5 |
| Time step dt | 0.05, 0.10, 0.20 s |

The central level of each factor is the shared baseline, yielding 21 settings
per case and 105 trajectories total. The phase schedule is held fixed in
physical time when dt changes; the simulated horizon stays 2.4 s. For the dt
factor only, conductance and shape movement caps are scaled with dt to hold
their per-second bounds fixed. In the drive-scale sweep, the maximum imposed
phase remains below the declared positive-real sector bound.

## Resource projection and scope

The budget/floor projection and per-step movement-cap projection remain
active every integration step. Thus projection cadence in physical time is
20 Hz at dt=0.05, 10 Hz at dt=0.10, and 5 Hz at dt=0.20. A separate run that
skips projections would violate the declared per-step conductance budget and
floor; it is excluded as an invalid alternative under this model. The
projection's per-step rate caps are varied separately above.

Periodic boundaries remain in use and the registered edge gate remains zero.
A non-periodic boundary term needs a separate physical boundary model and is
not included here. This one-factor study does not measure interactions among
parameters, infer optimal constants, or establish physical self-healing.
