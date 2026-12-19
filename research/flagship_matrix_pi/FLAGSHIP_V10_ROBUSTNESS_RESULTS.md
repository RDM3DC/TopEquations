# Flagship v1.0 — robustness follow-up results

Run date: 2026-12-08. The fixed protocol is in
`FLAGSHIP_V10_ROBUSTNESS_PROTOCOL.md`; all raw cases, trajectories, state
traces and per-policy timings are in
`benchmarks/flagship_v10_mac/v10_robustness_results.json`. The Mac resource
receipt is `v10_robustness_receipt.json` in the same directory.

## Run and coverage

The predeclared sweep completed all 32 cases across lattice sizes `n=3` to
`n=7`, four masses (`-1.90`, `-1.70`, `-1.50`, `-1.10`), x-weak and y-weak
directional damage, scattered damage, and clustered damage. No cases were
dropped. Every case has static, integrated, and memory-disabled integrated
results. Geometry-only, conventional tensor geometry, and general
capacity-only optimizers cover the eight base cases with `n=3,4`.

Eligibility is deliberately strict: clean Chern `-1` and damaged Chern `0`
on both the 9x9 and 15x15 twist grids. Nineteen cases were eligible. The
scattered and clustered cases (10 total) retained Chern `-1` before any
adaptation, so they cannot count as attempted recoveries under this rule.
Three y-weak mass-sensitivity cases at `m=-1.10` also remained ineligible.
All classifications agreed between the two sampled twist grids.

## Recovery results

| Policy | Trials | Eligible | Recovered | Mean final fine gap among eligible |
|---|---:|---:|---:|---:|
| Static damaged lattice | 32 | 19 | 0 | 0.463219 |
| Geometry-only target-Chern search | 8 | 4 | 4 | 0.345826 |
| Conventional tensor geometry | 8 | 4 | 4 | 0.345826 |
| General all-edge capacity-only search | 8 | 4 | 2 | 0.114018 |
| Integrated dynamics | 32 | 19 | 2 | 0.464729 |
| Integrated, memory disabled | 32 | 19 | 2 | 0.464729 |

Both integrated recoveries were x-weak `n=4`, `m=-1.70` directional cases.
There were no recoveries at `n=3,5,6,7`, in y-weak eligible cases, or in the
three eligible `m=-1.90` cases. The n=3/n=4 optimizer controls recovered all
four eligible geometry cases and two of four with general capacity-only
search. Those optimizers explicitly use a target-Chern score; the integrated
law does not, so their success rates are not an objective-matched contest.
The conventional tensor and matrix-ruler geometry controls matched exactly
in state, classification and endpoint metrics.

Across all 32 initial fixtures, 19 were trivial (`C=0`) and 13 retained
`C=-1`. The static endpoints keep those classifications. The integrated
endpoints classify 17 as `C=0` and 15 as `C=-1`: two eligible directional
cases cross to `C=-1`, while all 13 initially topological, ineligible cases
remain `C=-1`. This is a small, selective outcome, not evidence of broad
recovery.

## Memory ablation and numerical invariants

Memory enabled and disabled produced identical Chern classifications for
all 32 pairs and the same 2/19 recovery count. The fine-gap difference
(`memory on - off`) averaged `-2.59e-8`, ranged from `-1.91e-7` to
`+9.84e-8`, and was negative in 25 pairs and positive in 7. This shows no
measurable benefit from this memory closure in this sweep.

All 64 integrated trajectories passed the implemented invariant gates:

- Maximum conductance-budget residual: `2.85e-14 S`.
- Minimum real conductance: `0.79185 S`, above the `0.15 S` floor.
- Maximum per-step conductance transfer: `0.05 S`.
- Maximum shape norm: `0.35`; maximum shape step: `0.05`.
- Maximum KCL residual: `2.83e-15 A`; maximum power residual:
  `1.34e-15 W`.
- Maximum Hamiltonian Hermiticity residual: `0`.
- Maximum retained surprise state: `2.06e-6`.

The full run took `114.63 s` and peaked at `489,570,304` bytes RSS (about
467 MiB) on the 8 GiB arm64 Mac mini. No swap was recorded. Mean integrated
runtime was `1.27 s` per trajectory; the slowest was `4.12 s`. The largest
tested lattice, `n=7`, fit comfortably within the measured memory budget.

## Reproduction and limits

The full focused research suite passes `145/145` tests in `9.66 s`, including
the new orientation and clustered-damage checks. Ruff and `git diff --check`
pass. The 32-case raw JSON is stored compactly; running the benchmark script
prints the same compact, key-sorted serialization.

The historical v0.9 12/12 joint recovery remains a separate result on its
original x-weak `n=3`, `m=-1.70` fixture with a target-Chern objective. It is
not a paired control for these new seeds.

The robustness outcome narrows the positive evidence: recovery occurred only
in two matched n=4 x-weak directional cases, while geometry-only search did
better on its smaller, target-Chern control subset. Scattered and clustered
damage were too mild to satisfy eligibility in these particular fixtures.
No continuum gap certification, physical boundary model, material transport,
physical self-healing, or mathematical novelty is established. The
constitutive closures and bounded projections remain modeling assumptions.
