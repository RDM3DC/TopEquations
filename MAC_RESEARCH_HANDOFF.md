# Mac Research Handoff — Adaptive Mathematics Flagship v1.0

Updated: 2026-12-08 (America/Los_Angeles)

## Project context restored

Primary project: `RDM3DC/TopEquations`, with supporting context checked in `RDM3DC/canonical-core`, `RDM3DC/Adaptive-Pi-Hypothesis`, and `RDM3DC/Observer-Memory-Wall`. The current work starts from TopEquations main commit `d966eb7665d25724a23e84b37805fd89a8284935`, which includes v0.9 merged by PR #57. The other repositories were read for context only; no source was imported or changed. Observer-Memory-Wall was not cloned because Git CLI authentication was unavailable; its README was reviewed through the connected GitHub source.

The dedicated local branch is `research/flagship-v10-mac`, based on `origin/main` at the commit above. Existing v0.5–v0.9 branches were checked; there was no v1.0 Mac branch or overlapping v1.0 work. The historical v0.9 sources, certificates, rankings and gold labels are not modified.

## Completed

- Detected the host: Macmini9,1, macOS 15.7.9 build 24G830, arm64, 8 logical CPUs, 8 GiB RAM, about 192 GiB free disk. Apple clang 16, Git 2.56.1, uv 0.13.13 and GitHub CLI 2.106.1 are present; `cmake` is absent. GitHub CLI is not authenticated.
- Created a native arm64 `.venv` with CPython 3.12.16. Pins are in `research/flagship_matrix_pi/benchmarks/flagship_v10_mac/requirements-v10-mac.txt` (NumPy 2.3.5, SciPy 1.17.0, pytest 9.2.0, Ruff 0.17.6).
- Reproduced v0.9 from unchanged main sources. The focused suite passed 123/123; the v0.9 unittest module passed 11/11. The historical target-Chern joint and ordinary-metric joint arms each recovered 12/12; static, gap-only and capacity-only arms recovered 0/12. Raw output and a post-run certificate are in `research/flagship_matrix_pi/benchmarks/flagship_v10_mac/`.
- Added `research/flagship_matrix_pi/integrated_v10.py`, `test_integrated_v10.py`, and `benchmark_v10.py`. The unchanged registered complex-conductance ODE and surprise-memory companion are quoted in `FLAGSHIP_V10_MAC.md`; all new mappings and constraints are declared there. Conductance is `Re(Gtilde)`, hopping magnitude uses that real part and the ruler length, hopping phase is `arg(Gtilde)`, and the externally driven `theta_R` remains distinct. The QWZ Hamiltonian builds reverse bonds as adjoints. Circuit current uses grounded KCL. Capacity, shape movement, phase-drive and memory bounds are explicit.
- Added a deterministic comparison with static damage, geometry-only and conventional tensor geometry, general capacity-only, integrated dynamics, and integrated dynamics with memory disabled. All cases, including ineligible cases, are retained in `v10_results.json`.
- Added y-weak and clustered fixtures plus a predeclared 32-case robustness study spanning `n=3..7` and masses `-1.90..-1.10`. It retains all cases, including 10 scattered/clustered cases and 3 mass-edge cases that were ineligible for recovery.
- Robustness output and resource receipts are in `research/flagship_matrix_pi/benchmarks/flagship_v10_mac/`; protocol and analysis are in `FLAGSHIP_V10_ROBUSTNESS_PROTOCOL.md` and `FLAGSHIP_V10_ROBUSTNESS_RESULTS.md`.
- Added a fixed one-factor sensitivity protocol and runner. The 105-trajectory sweep replayed all five selected baselines exactly. At the tested endpoints, recovery remained 2/5 for `alpha0`, `mu0`, `kappa_psi`, `xi`, `tau_memory`, phase-drive scale, shape-step cap, and `dt`; `alpha_shape=0.4` and both tested conductance-transfer cap endpoints reduced recovery to 0/5. All variants passed configured stability gates. Protocol, results, raw traces and resource receipt are checked in; projection still runs each integration step.
- Added a predeclared 3x3 interaction sweep of `alpha_shape` and conductance transfer cap on the same five cases. All 45 trajectories were eligible and stable. The combination `alpha_shape=0.4`, cap=0.10 S/step restored both prior n=4 recoveries although each setting alone had yielded 0/5; all 25 baseline/one-factor overlap checks matched exactly across clean, damaged and final Chern labels, fine-grid endpoint gap and capacity. Results remain limited to these selected cases.
- Repeated that factor pattern on ten fresh deterministic seeds using a 2x2 grid. Eight of ten cases were eligible (two remained ineligible in every cell); all 40 trajectories passed stability gates. The four fresh eligible n=4 x-weak seeds recovered at baseline and joint settings, but neither single-factor setting recovered them. This meets the predeclared joint-vs-single replication criterion on new seeds. One eligible n=6 control recovered in all four cells; other eligible controls did not recover. The cohort and every trial are recorded.
- Updated the research links in the root README; no score or gold ranking changes were made. Added dated notes at `submissions/2026-12-07.md` and `submissions/2026-12-08.md`.
- The default-suite site JSON assertion failure is now being handled separately in draft PR #59; that change was not merged during this study.

## Results and checks

The v0.9 reproduction and original ten-case v1.0 results, including limitations, appear in `research/flagship_matrix_pi/FLAGSHIP_V10_MAC_RESULTS.md`.

Fresh v1.0 protocol: ten deterministic cases on 3x3, 4x4 and 5x5 lattices, masses -1.70 and -1.50, directional and scattered damage, with 9x9/15x15 twist classifications. Five cases were recovery-eligible. The integrated law recovered 2/5; geometry-only recovered 4/4 of its eligible n=3/n=4 controls; general capacity-only recovered 2/4; static recovered 0/5. Matrix-ruler and conventional tensor geometry agreed. Memory on/off had identical classifications and no measurable gap benefit. The prior v0.9 12/12 result is a separate historical fixture, not a paired comparison.

The 32-case follow-up had 19 eligible cases. Integrated dynamics recovered 2/19, both x-weak n=4, m=-1.70 cases. It recovered none at n=3,5,6,7, none of the eligible y-weak cases, and none at m=-1.90. Scattered and clustered damage retained C=-1 in all ten fixtures, so they were ineligible. The geometry-only and conventional tensor target-Chern controls recovered 4/4 of their eligible n=3/n=4 cases; general capacity-only recovered 2/4. The two geometry forms matched exactly. Memory on/off had identical Chern classifications and no measurable gap benefit.

The 105-trajectory constitutive sensitivity follow-up selected five prior eligible cases and varied ten factors one at a time. Every baseline replay matched its earlier Chern labels, fine-grid gaps and capacity exactly. Neither endpoint variants of `alpha_shape` nor the low/high conductance-transfer caps retained the two prior recoveries; each other tested endpoint preserved 2/5. No variant added a recovery. All 105 passed the configured stability gates. This local sweep does not estimate interactions or establish a robust parameter region. The full analysis and raw data are in `FLAGSHIP_V10_SENSITIVITY_RESULTS.md` and `benchmarks/flagship_v10_mac/v10_sensitivity_results.json`.

The paired 3x3 interaction sweep was then run on the same five cases. It found 2/5 recoveries at the low shape response and high transfer cap together, compared with 0/5 for either one-factor setting by itself. Both recovered cases are the prior n=4, m=-1.70 x-weak fixtures; the three control fixtures remained nonrecoveries. All 45 trajectories were eligible and passed the configured stability gates. The shared center and one-factor cells replayed exactly on all three Chern labels, fine-grid endpoint gap and capacity. The result does not establish generality beyond this fixed grid and fixture set. See `FLAGSHIP_V10_INTERACTION_RESULTS.md` and `benchmarks/flagship_v10_mac/v10_interaction_results.json`.

A new-seed 2x2 follow-up then tested the same joint and single-factor cells on ten seeds not present in earlier v1.0 outputs. Eight cases were eligible and all were kept; all 40 trajectories were stable. Four eligible fresh n=4 x-weak cases recovered at baseline and the joint cell, but not at either one-factor cell, meeting the stated repeat criterion. A fresh n=6 eligible control recovered in all four settings. These data support a repeated fixture-level interaction pattern, not a general or physical recovery law. See `FLAGSHIP_V10_FRESH_INTERACTION_RESULTS.md` and `benchmarks/flagship_v10_mac/v10_fresh_interaction_results.json`.

All 64 integrated trajectories passed the implemented invariants. Maximum conductance-budget residual was 2.85e-14 S; minimum real conductance was 0.79185 S against a 0.15 S floor; KCL residual was at most 2.83e-15 A; power residual at most 1.34e-15 W; Hamiltonian Hermiticity residual was zero. The 32-case run took 114.63 s and peaked at 489,570,304 bytes RSS. Full state and per-case timing data are in the benchmark JSON.

Validation completed:

- `OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q research/flagship_matrix_pi research/test_matrix_pi_revalidation.py`: 156 passed in 9.54 s after the fresh-seed follow-up was added.
- `.venv/bin/python -m unittest -v test_integrated_v10` from `research/flagship_matrix_pi`: 22 passed.
- `.venv/bin/python -m unittest -v test_recovery` from `research/flagship_matrix_pi`: 11 passed.
- `.venv/bin/ruff check research/flagship_matrix_pi/integrated_v10.py research/flagship_matrix_pi/sensitivity_v10.py research/flagship_matrix_pi/interaction_v10.py research/flagship_matrix_pi/test_interaction_v10.py research/flagship_matrix_pi/interaction_v10_fresh.py research/flagship_matrix_pi/test_interaction_v10_fresh.py research/flagship_matrix_pi/test_integrated_v10.py`: passed.
- `git diff --check`: passed.
- Default root `OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q` on the baseline revision: 3 passed, 1 failed at `tests/test_pipeline.py::test_site_build_smoke_and_leaderboard_consistency`, on exact published-vs-generated JSON equality. PR #59 is a separate draft test-contract fix; it was not part of this research branch and had not merged at this update.

The model is a bounded synthetic finite-lattice computation. It does not establish mathematical novelty, continuum gap certification, real-material transport, physical self-healing, or a measurable benefit from phase memory. Periodic boundaries set the registered edge term to zero, so nonzero physical boundary behavior is untested. Do not promote rankings or gold labels from these results.

## Branch and publication state

Local and remote branch: `research/flagship-v10-mac`. Base: `origin/main` at `d966eb7665d25724a23e84b37805fd89a8284935`. Draft PR #58 is open at https://github.com/RDM3DC/TopEquations/pull/58; it had no review comments or threads when checked on 2026-12-08. PR #59 is an independent draft for the site-export test failure. The GitHub CLI push was unavailable because `gh auth status` reports no CLI login, so the connected GitHub app published branch updates. The latest remote and local trees match; commit IDs differ because the GitHub app created the remote commit. For a fresh checkout, resume from the remote branch shown in the exact commands below.

## Unfinished work

1. Review draft PR #58 when feedback arrives; do not merge or change rankings without the user's direction.
2. Track PR #59 separately; avoid duplicating its site-test work.
3. Expand the fresh-seed interaction check to more damage patterns and mass parameters; define and validate a justified non-periodic boundary model. The present bounded projections and drive are assumptions, not consequences of the registry equation.
4. Consider stronger independent gap/Chern certification and disclose any failures. Do not claim physical self-healing or novelty without sufficient evidence.

## Exact commands to resume

From a fresh checkout:

```sh
git clone https://github.com/RDM3DC/TopEquations.git
cd TopEquations
git fetch origin --prune
git switch --track origin/research/flagship-v10-mac
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r research/flagship_matrix_pi/benchmarks/flagship_v10_mac/requirements-v10-mac.txt -e .
```

Reproduce the original v0.9 benchmark and certificate without overwriting the checked-in receipts:

```sh
mkdir -p work
cd research/flagship_matrix_pi
OPENBLAS_NUM_THREADS=1 ../../.venv/bin/python recovery.py > ../../work/v09-rerun.json
../../.venv/bin/python recovery_certificate.py > ../../work/v09-certificate-rerun.json
../../.venv/bin/python -m unittest -v test_recovery
cd ../..
```

Run the focused research suite, Ruff, root suite, and fresh v1.0 benchmark:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q research/flagship_matrix_pi research/test_matrix_pi_revalidation.py
.venv/bin/ruff check research/flagship_matrix_pi/integrated_v10.py research/flagship_matrix_pi/benchmark_v10.py research/flagship_matrix_pi/test_integrated_v10.py
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q
mkdir -p work
OPENBLAS_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python research/flagship_matrix_pi/benchmark_v10.py > work/flagship-v10-rerun.json 2> work/flagship-v10-time.txt
OPENBLAS_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python research/flagship_matrix_pi/benchmark_v10_robustness.py > work/v10-robustness-rerun.json 2> work/v10-robustness-time.txt
OPENBLAS_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python research/flagship_matrix_pi/sensitivity_v10.py > work/v10-sensitivity-rerun.json 2> work/v10-sensitivity-time.txt
OPENBLAS_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python research/flagship_matrix_pi/interaction_v10.py > work/v10-interaction-rerun.json 2> work/v10-interaction-time.txt
OPENBLAS_NUM_THREADS=1 /usr/bin/time -l .venv/bin/python research/flagship_matrix_pi/interaction_v10_fresh.py > work/v10-fresh-interaction-rerun.json 2> work/v10-fresh-interaction-time.txt
```

The last command uses fresh fixed seeds in `benchmark_v10.py`; it does not overwrite the committed `v10_results.json`. To reproduce the checked-in timing format, run with `OPENBLAS_NUM_THREADS=1` set before `/usr/bin/time`.
