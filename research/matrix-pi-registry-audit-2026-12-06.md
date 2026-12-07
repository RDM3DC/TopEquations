# Matrix Adaptive Pi registry revalidation — first pass

Pinned TopEquations source: b335a3241f36d0ea3453a36039bdcdd4e5d2f410.
Canonical Core source: 0c58591195e0688cc6e4036ecde38a9543fffb83.

The accompanying JSON contains an explicit classification for every one of the 117 derived and 14 core records, plus 78 submission records (many overlap). This is a triage audit, not a claim of individual execution or proof of all equations.

## Directional energy

For a declared invertible normalized transverse map A=Pi_a/pi, B=A^T A, define the direction ratio
\[
\Omega_e=\sqrt{v_e^T Bv_e/(v_e^Tv_e)},\qquad E=\tfrac12\sum_e G_e\Omega_e(\phi_i-\phi_j)^2.
\]
This is a lineage-preserving adapter for the historical scalar-weighted graph energy, not a physical conductance law. A capacity-over-length constitutive law is a different choice. Equal capacities and drops on orthogonal axes with A=diag(2,1/2) give a 4:1 energy ratio even though det A=1. For A=Omega I, the original weighted energy is recovered.

## Area-aware edge enrichment

For positive cell areas a_p and integrated unsigned flux magnitudes p_p,
\[
f_{\rm sup}=\frac{(\sum p_p)^2}{(\sum a_p)\sum(p_p^2/a_p)},\quad
f_{\rm edge}=\frac{\sum_{\partial\Omega}p_p}{\sum p_p},\quad
\Xi_{\rm edge}=\frac{f_{\rm edge}}{\sum_{\partial\Omega}a_p/\sum a_p}.
\]
Recovers the historical cell-count version for equal areas. Splitting a cell into smaller cells of identical flux density preserves the result when boundary membership is unchanged. Uniform flux density gives Xi_edge=1 for arbitrary positive areas. Xi_edge is not a bounded gate; do not insert it directly as chi_edge in the top-ranked conductance equation. Area alone cannot detect determinant-one anisotropy.

## Corrections and holds

- For the fixed-equilibrium ODE G'=alpha |I(G)|-mu G and a Lipschitz bound L_I for |I|, the sufficient contraction margin is mu-alpha L_I, not mu-L_I. If the target equilibrium moves, an additional drift term is present. This is a conditional sufficient bound, not a full nonlinear stability proof.
- A globally defined positive smooth scalar pi_a has zero closed-loop integral of d(log pi_a). Nonzero holonomy needs additional structure.
- Sum of absolute winding sheet indices depends on sampling; net changes, or resolved phase increments, are the relevant ordinary winding.
- A globally smooth rescaled one-form has zero integral of its exact exterior derivative on a closed torus. A nonzero Chern class requires bundle data.
- cos(Theta/pi_a) equals +1 at even integer multiples of pi_a, not all integer multiples.
- For m_eff=m0/(1-epsilon^2), |m_eff|=2 gives epsilon_c=sqrt(1-|m0|/2) for 0<|m0|<2. The square-root-denominator model is a different model.
- A positive scalar decay coefficient is not a guarantee of complex conductance passivity; a drive with opposite phase can make the real conductance negative.
- A finite-time residual is not an asymptotic nonconvergence proof. A fixed point of the stated ARP ODE satisfies the fixed-point identity.
- A loop coherence Psi in [-1,1] requires 0<=kappa_Psi<=1 to guarantee a nonnegative numerator 1+kappa_Psi Psi.

The canonical scalar, phase, topology and flat weighted-measure branches remain distinct. Do not use geometric parity as winding parity.

## Verification

The accompanying focused Python controls were run locally with NumPy 2.3.5: 16/16 passed. These checks cover directional/isotropic/flat recovery, frame invariance, area normalization and subdivision, and selected counterexamples and conditional criteria. They do not run each historical solver or establish a physical or computational advantage. Full historical solver replay, independent derivations, resource-matched benchmarking, and review of new candidate equations remain outstanding.

No rankings, certificates, promoted equations, or existing submissions are changed by this research audit.
