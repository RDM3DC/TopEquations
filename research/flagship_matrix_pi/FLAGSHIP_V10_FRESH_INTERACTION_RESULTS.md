# Flagship v1.0 — fresh-seed shape/cap interaction results

Run date: 2026-12-08. The fixed cohort and criterion are recorded in
`FLAGSHIP_V10_FRESH_INTERACTION_PROTOCOL.md`. The raw 40-trajectory output and
resource receipt are under `benchmarks/flagship_v10_mac/`.

## Findings

Ten seeds not used by earlier v1.0 runs were evaluated in a fixed 2x2 grid.
Eight cases were eligible under the unchanged clean/damaged Chern rule; two
were ineligible and remain in the records. Eligibility was identical across
the four settings for each case. All 40 trajectories passed the configured
stability gates.

| `alpha_shape` | Transfer cap (S/step) | Recovered / eligible | Mean fine-grid gap among eligible |
|---:|---:|---:|---:|
| 0.8 (baseline) | 0.05 (baseline) | 5/8 | 0.21653 |
| 0.4 | 0.05 | 1/8 | 0.20320 |
| 0.8 | 0.10 | 1/8 | 0.23545 |
| 0.4 | 0.10 | 5/8 | 0.19199 |

All four fresh n=4, m=-1.70 x-weak cases recovered at baseline and at the
joint setting (`alpha_shape=0.4`, cap `0.10 S/step`), while neither one-factor
setting recovered them. This matches the selected-case interaction pattern
on new seeds. The n=4 y-weak controls and the eligible n=5, m=-1.50 x-weak
case did not recover at any setting. One eligible n=6, m=-1.50 x-weak case
recovered at all four settings, so it shows no interaction. One n=5 and one
n=6 case were ineligible. No case was dropped after evaluation.

The predeclared primary criterion was met in four eligible cases: the joint
cell recovered while both corresponding single-factor cells did not. The
baseline also recovered those four cases, so this is a repeat of the
conditional suppression/restoration pattern, not four new recoveries beyond
baseline. The mean-gap pattern does not itself explain the recovery labels.

## Invariants and resources

- Maximum conductance-budget residual: `1.43e-14 S`; minimum real conductance:
  `0.79191 S` above the `0.15 S` floor.
- Maximum per-step transfer: `0.10 S`; maximum shape step: `0.02731` and all
  movement caps passed.
- Maximum KCL residual: `9.58e-16 A`; power-balance residual:
  `4.45e-16 W`; Hermiticity residual: `0`.
- Run time: `26.75 s`; peak RSS: `331,235,328 bytes` (about 316 MiB); no swap.
- Focused research suite: `156/156`; Ruff and `git diff --check` pass.

## Limits

This is a new-seed repeat of a factor combination selected after the earlier
interaction signal. It is not a blinded study of the whole parameter space,
and it covers only ten seeds, four settings, periodic boundaries and the
current finite-lattice model. It does not establish a general recovery rule,
physical self-healing or mathematical novelty. No rankings or gold labels
changed.
