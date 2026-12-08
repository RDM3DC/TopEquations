# Flagship v1.0 — shape/conductance interaction results

Run date: 2026-12-08. The fixed design is in
`FLAGSHIP_V10_INTERACTION_PROTOCOL.md`. All 45 trajectories, the resource
receipt and timing output are in `benchmarks/flagship_v10_mac/`.

## Result

The five selected cases were eligible in all nine cells (45/45), and every
trajectory passed its configured stability gates. Twenty-five shared cells
(baseline plus the one-factor row/column cells) reproduced the prior sweep
exactly: clean, damaged and final Chern labels matched, and final fine-grid
gap and capacity differences were zero.

Recovery counts across the five cases and mean endpoint fine-grid gap were:

| `alpha_shape` | Cap 0.025 S/step | Cap 0.05 S/step | Cap 0.10 S/step |
|---:|---:|---:|---:|
| 0.4 | 0/5; gap 0.42242 | 0/5; gap 0.38880 | **2/5; gap 0.37515** |
| 0.8 | 0/5; gap 0.37014 | **2/5; gap 0.39071** | 0/5; gap 0.40150 |
| 1.2 | 0/5; gap 0.37859 | **2/5; gap 0.40020** | 0/5; gap 0.41210 |

The low shape response (`alpha_shape=0.4`) paired with the high conductance
cap (0.10 S/step) restored both prior n=4, m=-1.70 x-weak recoveries. In the
one-factor sweep, each setting separately had yielded 0/5: low shape at the
baseline cap, and the high cap at baseline shape. Neither setting added a
recovery in the orientation, lattice-size, or mass controls. This is a
descriptive interaction in these fixed trajectories, not a general rescue
rule.

The four corner contrasts per case produce 20 difference-in-differences for
fine-grid gap and binary recovery. The recovery interaction contrast is 2
only for the two recovered n=4 fixtures at `(0.4, 0.10)`; it is zero for the
other 18 case/corner pairs. Fine-gap interaction contrasts span
`-0.06449` to `+0.15196`. Their range and the gap table show that gap size
alone does not label recovery: several nonrecoveries have larger mean gaps
than the recovered cells.

## Stability and resources

- Maximum conductance-budget residual: `2.85e-14 S`.
- Minimum real conductance: `0.69202 S`, above the `0.15 S` floor.
- Maximum per-step transfer: `0.10 S`; maximum shape step: `0.04041`, within
  each variant's cap.
- Maximum KCL residual: `1.97e-15 A`; maximum power-balance residual:
  `8.89e-16 W`.
- Maximum Hamiltonian Hermiticity residual: `0`; all 45 variants passed the
  configured positive-real conductance, phase and bounded-step gates.
- Run time: `43.71 s`; peak RSS: `448,102,400 bytes` (about 427 MiB); no swap.
- Focused research suite: `153/153`; Ruff and `git diff --check` pass.

## Limits

This result uses five selected cases, one time step, periodic boundaries and
one 3x3 parameter grid. It does not estimate uncertainty, interaction
behavior outside this grid, a robust parameter region, or a general physical
effect. The interaction should be checked on fresh damage seeds and more
eligible cases. No new boundary law, ranking, score or gold label was added.
