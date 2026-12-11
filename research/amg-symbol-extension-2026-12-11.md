# AMG notation and evidence handoff (research-only, 2026-12-11)

This extension is separate from the ranked equation registry, existing flagship branch and pending PRs. Read the [Canonical AMG symbol extension](https://github.com/RDM3DC/canonical-core/blob/a48d648a5f6387ae9512f027520c84869c34535f/docs/amg-symbol-registry-v1.md) and [Round 16 corrected research record](https://github.com/RDM3DC/Groks-Matrix-PI_a/blob/29c20648f56035a9bb7132895998fc9c1534b029/README.md). Existing notation and original matrix-pi research are preserved.

| Qualified symbol | Interpretation |
|---|---|
| M_g, S_g, Pi_a^rel | SPD relative log memory, square root and pi-normalized relative operator (not optical Pi_a=pi J/r) |
| W_g, O_g | prescribed writing rate and typed observation |
| R_AMG, T_AMG | checkpoint restore and certified refinement |
| A_AMG, H_AMG, V_j | proposed admission/abstention, retained history, estimated work saving |
| e_k^obs, q_AMG | residual and accepted-step contraction |
| Z_AMG, B_AMG | discrete response basis and speculative budget |

For fixed observation and target, accepted residual contraction gives ||e_k|| <= q^k||e_0||; with disturbances bounded by delta add delta(1-q^k)/(1-q). No guarantee of successful candidates. The affine segment law M_out=a P M_in+B has rollback error amplification 1/a for an exact record and isometric transport. For SPD discrete A, residual-minimizing affine predictions have error bounded by ||b-Ax||/lambda_min(A). The work theorem is additive and assumes same-start fallback. These are conditional standard identities, not ranked novel physical laws.

AMG01 5/5 (matched ordinary iteration); AMG02 5/5 (cached Woodbury equivalence); AMG03 5 safety passes and 2 efficiency failures; AMG04 7/8; AMG05 10/10 on restricted smooth recurrence (66/96 successful nonidentical recoveries and 47.1% work-proxy reduction vs warm PCG at 4096 unknowns). AMG06 corrected 6/9 with zero successes in 192 probes, all three engineering targets failed; 29.2% higher proxy than warm on largest smooth case. Preserve defective run and correction. AMG07 proposed, not implemented. Original unconstrained tensor action rejected for ghosts, no new fundamental physics.

Do not run automated intake/scoring/promotion for this notation-only handoff. No changes to registry scores, gold, certificates, production, active research assignments or previously opened PRs. Full repository suite not rerun because no code changed. Separate draft review required.
