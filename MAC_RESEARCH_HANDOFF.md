# Mac Research Handoff — Adaptive Mathematics Flagship v1.0

Updated: 2026-12-07 (America/Los_Angeles)

## Project context restored

Primary project: `RDM3DC/TopEquations`, with supporting context checked in `RDM3DC/canonical-core`, `RDM3DC/Adaptive-Pi-Hypothesis`, and `RDM3DC/Observer-Memory-Wall`. The current work starts from TopEquations main commit `d966eb7665d25724a23e84b37805fd89a8284935`, which includes v0.9 merged by PR #57. The other repositories were read for context only; no source was imported or changed. Observer-Memory-Wall was not cloned because Git CLI authentication was unavailable; its README was reviewed through the connected GitHub source.

The dedicated local branch is `research/flagship-v10-mac`, based on `origin/main` at the commit above. Existing v0.5–v0.9 branches were checked; there was no v1.0 Mac branch or overlapping v1.0 work. The historical v0.9 sources, certificates, rankings and gold labels are not modified.

## Completed

- Detected the host: Macmini9,1, macOS 15.7.9 build 24G830, arm64, 8 logical CPUs, 8 GiB RAM, about 192 GiB free disk. Apple clang 16, Git 2.56.1, uv 0.13.13 and GitHub CLI 2.106.1 are present; `cmake` is absent. GitHub CLI is not authenticated.
- Created a native arm64 `.venv` with CPython 3.12.16. Pins are in `research/flagship_matrix_pi/benchmarks/flagship_v10_mac/requirements-v10-mac.txt` (NumPy 2.3.5, SciPy 1.17.0, pytest 9.2.0, Ruff 0.17.6).
- Reproduced v0.9 from unchanged main sources. The focused suite passed 123/123; the v0.9 unittest module passed 11/11. The historical target-Chern joint and ordinary-metric joint arms each recovered 12/12; static, gap-only and capacity-only arms recovered 0/12. Raw output and a post-run certificate are in `research/flagship_matrix_pi/benchmarks/flagship_v10_mac/`.
- Added `research/flagship_matrix_pi/integrated_v10.py`, `test_integrated_v10.py`, and `benchmark_v10.py`. The unchanged registered complex-conductance ODE and surprise-memory companion are quoted in `FLAGSHIP_V10_MAC.md`; all new mappings and constraints are declared there. Conductance is `Re(Gtilde)`, hopping magnitude uses that real part and the ruler length, hopping phase is `arg(Gtilde)`, and the externally driven `theta_R` remains distinct. The QWZ Hamiltonian builds reverse bonds as adjoints. Circuit current uses grounded KCL. Capacity, shape movement, phase-drive and memory bounds are explicit.
- Added a deterministic comparison with static damage, geometry-only and conventional tensor geometry, general capacity-only, integrated dynamics, and integrated dynamics with memory disabled. All cases, including ineligible cases, are retained in `v10_results.json`.
- Updated the research links in the root README; no score or gold ranking changes were made. Added the dated note at `submissions/2026-12-07.md`.

## Results and checks

The v0.9 reproduction and v1.0 results, including limitations, appear in `research/flagship_matrix_pi/FLAGSHIP_V10_MAC_RESULTS.md`.

Fresh v1.0 protocol: ten deterministic cases on 3x3, 4x4 and 5x5 lattices, masses -1.70 and -1.50, directional and scattered damage, with 9x9/15x15 twist classifications. Five cases were recovery-eligible. The integrated law recovered 2/5; geometry-only recovered 4/4 of its eligible n=3/n=4 controls; general capacity-only recovered 2/4; static recovered 0/5. Matrix-ruler and conventional tensor geometry agreed. Memory on/off had identical classifications and no measurable gap benefit. The prior v0.9 12/12 result is a separate historical fixture, not a paired comparison.

All 20 integrated runs passed the implemented numerical stability/invariant gates. Maximum conductance budget residual was 1.42e-14 S; minimum real conductance was 0.824 S against a 0.15 S floor; KCL residual was at most 7.92e-16 A; power residual at most 4.45e-16 W; Hamiltonian Hermiticity residual was zero. The v1.0 run took 13.21 s and peaked at 210,010,112 bytes RSS. Full state and per-case timing data are in the benchmark JSON.

Validation completed:

- `OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q research/flagship_matrix_pi research/test_matrix_pi_revalidation.py`: 144 passed.
- `.venv/bin/python -m unittest -v test_recovery` from `research/flagship_matrix_pi`: 11 passed.
- `.venv/bin/ruff check research/flagship_matrix_pi/integrated_v10.py research/flagship_matrix_pi/benchmark_v10.py research/flagship_matrix_pi/test_integrated_v10.py`: passed.
- `git diff --check`: passed.
- Default root `OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q`: 3 passed, 1 failed at `tests/test_pipeline.py::test_site_build_smoke_and_leaderboard_consistency`, on exact published-vs-generated JSON equality. The failing test and site/leaderboard builder files are unchanged from main. Preserve this as a repository pipeline issue; it is not counted as a research test pass.

The model is a bounded synthetic finite-lattice computation. It does not establish mathematical novelty, continuum gap certification, real-material transport, physical self-healing, or a measurable benefit from phase memory. Periodic boundaries set the registered edge term to zero, so nonzero physical boundary behavior is untested. Do not promote rankings or gold labels from these results.

## Branch and publication state

Local and remote branch: `research/flagship-v10-mac`. Base: `origin/main` at `d966eb7665d25724a23e84b37805fd89a8284935`. Draft PR #58 is open at https://github.com/RDM3DC/TopEquations/pull/58. The GitHub CLI push was unavailable because `gh auth status` reports no CLI login, so the connected GitHub app published the branch. Its tree is byte-identical to the local branch tree; the local commit ID and GitHub-created commit ID differ because the GitHub app created the remote commit. For a fresh checkout, resume from the remote branch shown in the exact commands below.

## Unfinished work

1. Review draft PR #58 and continue the expanded robustness study; no merge or ranking change has been requested.
2. Investigate the existing site publication equality failure in a separate, clearly scoped change if needed.
3. Expand the benchmark to more independently chosen damage seeds/orientations, masses nearer and farther from transitions, and larger lattices within RAM limits. Predefine eligibility and retain every trial.
4. Evaluate sensitivity to constitutive constants, phase drive, time step, projection frequency, and a justified non-periodic boundary model. The present bounded projections and drive are assumptions, not consequences of the registry equation.
5. Consider stronger independent gap/Chern certification and disclose any failures. Do not claim physical self-healing or novelty without sufficient evidence.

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
```

The last command uses fresh fixed seeds in `benchmark_v10.py`; it does not overwrite the committed `v10_results.json`. To reproduce the checked-in timing format, run with `OPENBLAS_NUM_THREADS=1` set before `/usr/bin/time`.
