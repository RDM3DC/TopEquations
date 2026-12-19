# Flagship v0.3 — risk-aware allocation and gold equation review

Pinned parent: TopEquations PR #53, 6c060afbe38e05b3c9c33274493a1fdd199eb8d7; source gold registry blob 470fa4914e472b3ceb7414008a4ca7d0ecbd2f11. This is research, not promotion, a BZ solver or a new physical law.

## Risk policy
For q_e = health_e / L_e, optimize a target c within sum(c)=4, c>=.15 by maximizing (1-lambda) sum(q_e c_e) + lambda z, subject to z <= sum_{e != j} q_e c_e for every single hypothetical route outage j. lambda=.5. Blend the LP target equally with the v0.2 directional memory target, then use the existing transfer cap .5 per unit time. This is a static hypothetical-outage proxy, not a guarantee about dynamic peaks. No future damage is supplied. Same 24 new seeds 200–223 for all six arms; three damage periods, two geometry rotations, dt=.05, T=20. Parameters fixed before evaluating these seeds; no independent physical dataset. All costs nondimensional. Movement tariff .05 is illustrative, not physical work.

Hypothesis: risk-aware policy reduces damage peaks without raising average operating cost relative to matrix policy. Results (mean over 24):

| Policy | Mean power | Damage mean | Mean damage peak | Worst peak | Total cost including movement |
|---|---:|---:|---:|---:|---:|
| Static | .308085 | .353557 | .386465 | .483369 | 6.161701 |
| Scalar | .268248 | .310465 | .537555 | 1.036582 | 5.762793 |
| Matrix | .270130 | .317064 | .595578 | 1.353706 | 5.810260 |
| Risk matrix | .273742 | .317248 | .541243 | 1.474947 | 5.874315 |
| Risk conventional metric | .273742 | .317248 | .541243 | 1.474947 | 5.874315 |
| Risk no memory | .273701 | .317209 | .540494 | 1.474590 | 5.873438 |

Reject joint hypothesis: average peak falls 9.1% vs matrix, mean power rises 1.34%, worst peak rises. Scalar beats risk in 20/24 mean-power comparisons, matrix in 19/24. Memory ablation does not show advantage. Ordinary metric matches risk matrix. Static has lowest peaks. Preserve negative result; do not promote. Next use a Pareto objective with static control, explicit peak risk and bounded temporal response; test full complex network later.

## Gold review (five existing gold labels)

1. Surprise-Weighted Frustration-Healed BZ Conductance Law (105): retain original; v0.1 positive-real restricted drive, v0.2 reserve and v0.3 risk policy remain experimental. Need full BZ/Chern and dynamic stability evidence, not just parallel routes. Positive real sign is not general dynamic passivity.
2. EGATL-HLATN Adaptive Ruler (87): preserve scalar angular bound pi_a. Add independent geometric log-shape X, symmetric trace-free stimulus S_tf, X'=alpha S_tf-mu X. Exact frozen-forcing step. A=rho exp(X), rho>0, gives SPD metric representative with det A=rho^m; isotropic X=0 recovers scalar spatial scale. No automatic identification of rho with phase ruler, nor proof that X locks Chern sectors. A is not necessarily the normalized Jacobi tensor. Frame covariance for fixed orthonormal changes.
3. Effective Dimension of the Power-Law Flat Branch (82): preserve d_eff=beta+2, correct prose typo u''+((beta+1)/r)u'' to u''+((beta+1)/r)u'. For radial shell weight w>0, d_eff(r)=1+r w'/w. This is a shell slope, not topological dimension. Weighted radial operator is (w u')'/w. For general anisotropic metrics this describes the radial-restricted energy, not necessarily the full Laplacian on radial functions. If geodesic polar shell weight is specified from Jacobi data, angular determinant must be integrated over directions; one ray is insufficient.
4. Flat-Adaptive Annular Capacity Law (91): radial-restricted capacity C_rad=[integral_a^b dr/w(r)]^-1 follows from the constant flux Euler equation with fixed radial Dirichlet boundaries. Recover power-law including beta=0; general full capacity <= radial-restricted capacity by variational minimization, equality requires radial minimizer. Not an unconditional anisotropic capacity formula.
5. Local Plaquette-Flux Proxy Chern (92): oriented U(1) product yields principal flux f=arg(product)/(2pi), density f/area, sum area*density recovers sum flux. Gauge invariant under vertex rephasing of consistently oriented nonzero links; reversal changes sign away from branch cut. Use proper area; no claim of exact Chern quantization or geometric parity = phase winding. The weighted flux density is not automatically Berry curvature.

## Verification
Python with NumPy 2.3.5, SciPy 1.17.0. Run `python -m unittest -v` for the new test modules (18/18 new tests passed); `python risk.py > results.json` (144 trials). Tests cover reserve/current conservation, LP endpoints, standard metric equivalence, one dt refinement, frame and gauge covariance, volume preservation, annular limits and flux orientation. Full historical solver replay, CI, independent validation and dynamic BZ calculation remain pending. Gold labels/scores unchanged; proposals separate. Results and test log included in local archive.
