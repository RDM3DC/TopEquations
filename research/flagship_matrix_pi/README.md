# Directionally reinforced, positive-real flagship candidate v0.1

Parent: TopEquations #1, Surprise-Weighted Frustration-Healed BZ Conductance Law (score 105), pinned registry b335a3241f36d0ea3453a36039bdcdd4e5d2f410. The separate equation repository README uses somewhat different notation; the registry expression is the lineage reference. Candidate, not a promoted or scored equation.

Let A=Pi_a/pi, B=A^T A, rho=|det A|^(1/m), and h_e=clip(rho/sqrt(vhat_e^T B vhat_e),1/4,4). A is a declared common material metric representative for this fixture, not inferred spacetime. Define nonnegative drive D_e=alpha(1+kappa Psi)h_e|I_e|/(1+xi M_e) and positive decay d_e=mu(1-zeta chi_e). Require alpha>=0, mu>0, Psi in [-1,1], kappa in [0,1], xi,M>=0, chi in [0,1], zeta in [0,1). The bounded chi is separate from unbounded edge enrichment Xi. Use theta_hat=clip(arg(exp(i theta_R)), -theta_max,theta_max) with theta_max<pi/2; this projection changes the constitutive model and is not a phase lift.

$$
\dot{\tilde G}_e=D_e e^{i\hat\theta_e}-d_e\tilde G_e.
$$

With frozen coefficients, exact update is exp(-d dt) G + ((1-exp(-d dt))/d) D exp(i theta_hat). Starting Re G>0, the real part is strictly positive for finite dt because the first term is positive and the second nonnegative. Optional rescaling by positive B_total/sum |G| preserves this sign and enforces a fixed magnitude budget at each step. Hence Re(1/G)=Re(G)/|G|²>0 for these states; this is a pointwise dissipative sign property, not a proof of dynamic passivity of a frequency-dependent system, nor a conservation proof for adaptation work. The unconstrained old law is recovered when h=1, projection inactive, and budget scaling omitted. Unrestricted complex phase drive can cross Re G=0 even with positive decay, e.g. G(t)=-1+2exp(-t).

## Experiment

Hypothesis: directional reinforcement lowers time-mean dissipated power relative to a matched scalar policy in the fixed anisotropic two-channel fixture. Flat and symmetric rotated controls should agree; standard metric directional lengths should produce identical results. Four deterministic scenarios, four policies, dt=.05, T=12, injected current=1, budget=sum|G|=2; same true metric, initial state, observed current, memory input and gate parameters. Complex drive phase zero in network fixtures; separate complex-step checks. No BZ band calculation or Chern measurement. Memory stimulus is fixed and common, not a test of learned memory. Orientation is represented in the geometry, not an independently coupled shear rate. No geometry adaptation or computation cost charged.

| Scenario | Static | Scalar | Matrix | Ordinary length |
|---|---:|---:|---:|---:|
| Flat | 0.500000 | 0.500000 | 0.500000 | 0.500000 |
| Fixed | 0.400000 | 0.277134 | 0.261178 | 0.261178 |
| Rotated 45 deg | 0.728869 | 0.728869 | 0.728869 | 0.728869 |
| Direction switch at t=6 | 0.400000 | 0.385607 | 0.370016 | 0.370016 |

Mean power normalized units; fixed improvement 5.76%, switch 4.04% relative to scalar. Ordinary directional-length control is algebraically equivalent and numerically matches. This is an advantage over scalar information, not conventional tensor math. Fixed fixture nearly starves the expensive channel (final share about 1.07e-6); no minimum-capacity floor or robustness guarantee. Need held-out switching/damage patterns, capacity floor, matched adaptation costs, complex network solver, BZ/Chern evaluation, shear/history ablation, and independent verification before promotion.

Local run: python -m unittest -v (13/13 passed), python flagship.py (16 policy/scenario combinations). Max budget error 4.44e-16, max current residual 2.22e-16. Source blobs 68ab0856ab7cefb796108048753bafb58af3c0e8 and 067795b29602632cdd2c3bdec4a56d54ca4b10d6 match tested files. No change to original equation, rankings, certificates or gold labels.
