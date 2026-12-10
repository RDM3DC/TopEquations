# Flagship v1.0 — fresh-seed interaction follow-up

This is a deterministic follow-up to the observed `(alpha_shape=0.4,
conductance_step_cap=0.10 S/step)` interaction. It uses ten new directional-
damage seeds, all above 40,000 and not used in the earlier v1.0 benchmark,
robustness, one-factor, or selected-case interaction matrices. The case list
and decision measure are fixed before running.

## Fixed cohort

Run all cases, whether or not they meet recovery eligibility:

| Lattice | Mass | Orientation | Seeds |
|---:|---:|---|---|
| 4x4 | -1.70 | x | 41004, 42004, 43004, 44004 |
| 4x4 | -1.70 | y | 41014, 42014 |
| 5x5 | -1.50 | x | 45005, 46005 |
| 6x6 | -1.50 | x | 45006, 46006 |

The cohort includes four new x-weak cases to repeat the original condition,
two y-weak orientation controls, and four larger-lattice/mass controls.

## Fixed 2x2 grid and decision measure

For each case, run all four combinations:

| `alpha_shape` | Conductance cap (S/step) |
|---:|---:|
| 0.8 (baseline) | 0.05 (baseline) |
| 0.4 (low) | 0.05 (baseline) |
| 0.8 (baseline) | 0.10 (high) |
| 0.4 (low) | 0.10 (high) |

This yields 40 trajectories. All other parameters remain at defaults; memory
is enabled; `dt=0.1 s`; horizon is 2.4 s (24 steps); periodic boundary terms
remain zero. Eligibility is unchanged: clean C=-1 and damaged C=0 on both
9x9/15x15 twist grids. Recovery requires final C=-1 on both grids. Keep and
report every ineligible trajectory.

The primary descriptive contrast is the joint corner's binary-recovery
difference-in-differences relative to the other three cells. Also report
eligible and recovered counts per cell, endpoint Chern labels and fine-grid
gaps, per-case outcomes, stability/resource invariants, runtime, RSS and swap.
The predeclared replication criterion is at least one eligible new case that
recovers at the joint low-shape/high-cap setting while neither corresponding
one-factor setting recovers. This does not use a significance test or support
generalization beyond the fixed cohort.

## Limits

This checks whether the selected two-factor pattern appears on new seeds and
controls. It does not test all levels, all parameter interactions, a broad
parameter region, a non-periodic boundary, real material transport, physical
self-healing, or mathematical novelty. No ranking or gold label changes.
