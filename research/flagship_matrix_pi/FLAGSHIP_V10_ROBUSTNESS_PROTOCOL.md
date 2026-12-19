# Flagship v1.0 — robustness follow-up protocol

The protocol was fixed before the 32-case outcome sweep. Results are reported
in `FLAGSHIP_V10_ROBUSTNESS_RESULTS.md`. This is an extension of the bounded
synthetic model in `FLAGSHIP_V10_MAC.md`; it does not change the registered
conductance ODE or overwrite the previously reported v0.9 and v1.0 results.

## Questions

1. Does integrated recovery persist across damage orientation, spatial pattern,
   mass and lattice size?
2. Does the paired surprise-memory state change recovery classification or
   endpoint gap across those cases?
3. How do integrated trajectories compare with static damage, the existing
   geometry-only target-Chern search, its conventional-tensor representation,
   and general capacity-only search?
4. Do the numerical stability, Hermiticity, KCL and capacity invariants remain
   satisfied on larger lattices?

## Fixed case matrix

`benchmark_v10_robustness.py` contains all cases and seeds. The 32 cases are:

- 20 base cases: each `n=3,4,5,6,7` at mass `-1.70` with x-weak and y-weak
  directional damage, and at mass `-1.50` with scattered and clustered
  damage.
- Six new-seed directional replicas at mass `-1.70`, both orientations for
  `n=3,4,5`.
- Six mass-sensitivity cases: x-weak at `-1.90` and y-weak at `-1.10`, each
  for `n=3,5,7`.

Directional damage weakens every bond on the selected axis to a seeded value
in `[0.45,0.60]`; the other axis remains in `[0.95,1.00]`. Scattered damage
weakens a seeded 20% sample, with a minimum of four edges, to `[0.35,0.62]`.
Clustered damage selects a seeded center cell, ranks directed-edge source
cells by toroidal Manhattan distance with a seeded tie-break, and weakens the
nearest same-sized sample to `[0.35,0.62]`. Every fixture is deterministic.

## Comparisons and outcomes

All 32 cases retain a static damaged-lattice result and paired 24-step
integrated runs with memory enabled and disabled. Geometry-only recovery,
conventional tensor geometry, and general all-edge capacity-only recovery are
run on all eight base cases at `n=3,4`; they are not extrapolated to larger
lattices in this sweep. The previous v0.9 12/12 fixture is reported as a
separate historical reference, not as a paired arm on these damage cases.

Eligibility requires clean Chern `-1` and damaged Chern `0` on both 9x9 and
15x15 twist grids. Recovery requires an eligible case and final Chern `-1` on
both grids. Ineligible cases remain in the raw output. Record both grids'
Chern classifications and half-filling gaps, stability gates, conductance
budget and transfer, positive-real conductance, memory, KCL/power residuals,
Hermiticity residuals, per-policy runtime and whole-run peak RSS.

The machine has 8 GiB RAM. `n=7` is the largest planned lattice. The benchmark
is run with one OpenBLAS thread under `/usr/bin/time -l`; if resource use or a
stability gate fails, retain the failure and do not silently shrink the
matrix. No target-Chern term is introduced into the integrated dynamics.
These computations do not establish physical self-healing, mathematical
novelty, or continuum gap certification.
