# Flagship v1.0 — shape/conductance interaction protocol

This fixed follow-up tests the two factors whose one-factor endpoints removed
both prior recoveries: the shape response coefficient and the per-step
conductance transfer cap. It estimates their interaction only over the five
cases and levels below. It is not a search for favorable settings or a global
parameter calibration.

## Cases and factor grid

Reuse the five cases and seeds in `sensitivity_v10.py`: two prior n=4,
m=-1.70 x-weak recoveries; an n=4 y-weak control; an n=3 x-weak control; and
an n=7, m=-1.90 x-weak control. For every case, run the full Cartesian grid:

| Shape response `alpha_shape` | Conductance transfer cap (S/step) |
|---:|---:|
| 0.4, 0.8, 1.2 | 0.025, 0.05, 0.10 |

This is 9 cells per case and 45 trajectories total. The center is the original
baseline. The four noncentral row/column cells overlap prior one-factor runs;
replay their Chern labels, endpoint fine-grid gaps and final capacities before
interpreting the four corner cells as interaction evidence.

## Fixed controls and decision measures

All other parameters remain at defaults. Memory remains enabled, `dt=0.1 s`,
and the 2.4 s horizon remains 24 steps. The periodic boundary gate remains
zero. Eligibility and recovery rules match the earlier studies: clean C=-1
and damaged C=0 on both 9x9 and 15x15 twist grids, then final C=-1 on both.
Retain all trajectories and report each case/cell, including any failed
stability gate.

Report recovery count and mean fine-grid spectral gap for each grid cell.
For each noncentral pair, compute the descriptive additive interaction
contrast in fine-grid gap relative to the center and the corresponding
binary-recovery contrast:

`I(a,c) = y(a,c) - y(a,c0) - y(a0,c) + y(a0,c0)`.

These are finite-fixture contrasts, not estimates with statistical
uncertainty. Preserve the per-case table so an average cannot hide opposite
responses. Also report budget/floor residuals, transfer and shape movement
caps, KCL, power balance, Hermiticity, runtime, peak RSS and swap count.

## Execution and limits

Run with `OPENBLAS_NUM_THREADS=1` and the existing arm64 `.venv`. The expected
cost is bounded by 45 trajectories on 3x3, 4x4 and 7x7 lattices, each using
the existing 9x9/15x15 twist classifications. Do not alter criteria after
seeing results. A recovered corner does not establish a robust parameter
region, physical self-healing, mathematical novelty, or an actual transport
law. No rankings or gold labels are modified.
