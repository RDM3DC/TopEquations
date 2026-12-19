# Research work register

Updated 2026-12-08. This file is the persistent coordination entry point for the Mac, laptop and cloud research agents. Read before starting work; do not assume a new conversation contains project history. Claim distinct paths/branches, pin the starting SHA, keep negative results and raw receipts, and update this register through a separate small change when assignments change. No automatic score, gold, certificate or production changes.

## Verified state

- Published research baseline: main d966eb7665d25724a23e84b37805fd89a8284935 (v0.9, PR #57). The published 12/12 recovery benchmark was independently reproduced by the Mac; the result is restricted to the directional near-critical fixture.
- Mac v1.0: [draft PR #58](https://github.com/RDM3DC/TopEquations/pull/58), branch research/flagship-v10-mac, head 8c9155114cf831decf3100733271c6a340a5904e. Read [Mac handoff](https://github.com/RDM3DC/TopEquations/blob/research/flagship-v10-mac/MAC_RESEARCH_HANDOFF.md) and [results](https://github.com/RDM3DC/TopEquations/blob/research/flagship-v10-mac/research/flagship_matrix_pi/FLAGSHIP_V10_MAC_RESULTS.md). Mac receipt: 144 focused research tests passed, v0.9 replayed, integrated recovery 2/5 eligible, geometry-only 4/4 on smaller n=3/4 set, general capacity-only 2/4, integrated memory-disabled 2/5. Do not compare differing denominators as a matched effect. Memory signal very small; no measured memory advantage. All 20 integrated runs satisfy implemented stability checks. No physical self-healing or novel mathematics claim.
- Cloud publication contract repair: [draft PR #59](https://github.com/RDM3DC/TopEquations/pull/59), branch fix/public-export-contract-20261208, head a2efb03a19d87e49040558f9efe9c79284c26981. Test-only change: old equality assertion omitted intentional highlightTier/isGold enrichment; check linkedEquationId and registry/leaderboard aliases. All 117 current public equation exports and 78 submission exports matched independently recomputed contract. Two isolated Python checks of the pinned publisher functions passed. Full repo pytest not run by cloud because direct git clone/network unavailable. Keep draft until full suite confirmed. Do not modify source registry to satisfy the stale test.

- Mac follow-up: PR #58 at efa85890b130f57a00faed85fb586282f2dfaf89 reports 145 focused tests passed, 32 robustness cases, 19 eligible and 2/19 integrated recoveries. All 64 integrated runs passed implemented numerical invariant gates. Memory on/off still identical classifications. Geometry-only and general capacity controls have different eligible sets; not a fully paired superiority test. See the updated Mac handoff and robustness results on its branch.
- C02: [draft PR #60](https://github.com/RDM3DC/TopEquations/pull/60), branch research/c02-gauge-invariant-memory, head 1239511b178564e7b2db624a9c27c90074721449. 11/11 new local tests passed, 96 paired gauge/plain cases, maximum gauge discrepancy 7.24e-16. Wilson-loop residual rejects pure gauge changes and detects specified local and flat-holonomy kicks; cannot recover compact 2pi aliases. Read its README and protocol. No integrated dynamics or gold changes; full repository suite not rerun.

- C03: [draft PR #61](https://github.com/RDM3DC/TopEquations/pull/61), branch research/c03-integrated-loop-memory, head c798c3a17b40159394cb76da79d9e0206863992d, stacked on C02 PR #60. Independent reduced Mac-law reimplementation, not a replay of PR #58; 8 new tests passed, 96 matched trajectories on 12 eligible lattices. All memory arms and off recover 3/12. Local/global Wilson memory state discrepancy under observation rephasing <=3.33e-16, edge memory .001761. Recovery superiority failed; retain diagnostic only. Source hashes verified. Full repository suite and actual Mac integration pending.

- C04: [draft PR #62](https://github.com/RDM3DC/TopEquations/pull/62), branch research/c04-slip-sensitivity, head 242e8c6b62697c85e62944937a2ec4efb05af6d6, stacked on PR #61. 76 trajectories, 15/15 focused tests including 7 new. Unit-gate memory increases nominal peak signal ~232.5x but all six policies recover the same 3/12; both recovery hypotheses failed. Target-aware controller narrows trivial gaps without extra recoveries. Four observation-rephasing controls agree to 8.88e-16. No Mac source or gold changes. Full repository suite pending.

## Assigned work (Mac is proposed next owner; assignment is not proof of a running task)

| Work ID | Owner | Scope | Status |
|---|---|---|---|
| M10 | Mac | Review and retain v1.0 integration, results, environment receipt | Draft PR #58 |
| M11 | Mac | Robustness and mechanism study of the integrated nonlinear law on fresh cases, in separate research files/branch | Proposed |
| C01 | Cloud | Site publication regression contract and gold metadata protection | Draft PR #59; awaiting full test |
| C02 | Cloud | Compact Wilson-loop phase surprise, local EMA and separate torus holonomies | Draft PR #60; local tests passed |
| C03 | Cloud | Reduced four-policy loop-memory experiment under observation rephasing | Draft PR #61; 8 tests passed, recovery superiority failed |
| C04 | Cloud | Slip-gate ablation and topology-aware shape search | Draft PR #62; 15 tests passed, both recovery criteria failed |
| C05 | Cloud/Mac coordinate | Matched feasible endpoint reachability, phase margin and geometry-only control; claim before implementing | Proposed |
| L01 | Laptop | Engineering work outside this repo, optional cross-platform replay only after branch assignment | Unassigned |

## Mac next assignment

First verify PR #59 on a separate checkout (do not reset or overwrite PR #58):

    git fetch origin
    git worktree add --detach ../TopEquations-export-check origin/fix/public-export-contract-20261208
    cd ../TopEquations-export-check
    OPENBLAS_NUM_THREADS=1 /absolute/path/to/existing/TopEquations/.venv/bin/python -m pytest -q

Use the actual existing environment path. Record exact commit and complete test result in PR #59; if another failure appears, investigate without relaxing invariants. Do not merge without review. Return to the Mac branch and preserve its work.

For M11, pin PR #58 head or the reviewed successor. Use identical fresh cases and equal motion limits for geometry-only, unrestricted capacity-only, integrated, memory-off, target-Chern-aware integrated candidate and conventional tensor controls, including the larger lattices in every affordable arm. Predeclare eligible cases, parameters, seeds, stopping rule and acceptance criteria. Distinguish the original ODE from any new target-Chern feedback; compare with old law and retain adverse outcomes. Evaluate time-step sensitivity, phase drive, memory excitation and topology diagnostics. A gauge-dependent individual bond phase is not automatically an observable; coordinate with C02 before claiming phase-history improvements. Periodic boundary tests do not validate the edge gate. No new gold promotion. Create a draft PR with receipts and update MAC_RESEARCH_HANDOFF.md.

## Reproducible entry point

Clone https://github.com/RDM3DC/TopEquations and read README.md, AGENTS.md, this register, and relevant protocols. SOUL.md was absent from checked repository, so do not invent its content. For past research use research/flagship_matrix_pi/ and research/matrix-pi-registry-audit-2026-12-06.md. Use python environment pins from the Mac benchmark receipt. Read previous results and inspect active PRs before changing code. A clean working tree is not required to inspect status, but never discard another agent's changes.

Registry scores, gold labels and certificates remain unchanged. Published site deployment and complete repository CI are not verified by the focused research tests.
