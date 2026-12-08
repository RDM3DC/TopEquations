# Flagship v1.0 Mac — bounded complex-conductance/QWZ milestone

Status: exploratory computational model; no gold promotion and no physical
self-healing claim. This milestone couples the TopEquations registry law to a
Hermitian QWZ lattice and records the additional closures needed to make the
otherwise under-specified law executable.

## Repository context

The work starts from TopEquations main at
d966eb7665d25724a23e84b37805fd89a8284935 (v0.9, merged as PR #57).
The checked-out v0.9 sources reproduce their recorded results; see
benchmarks/flagship_v10_mac/. The v1.0 branch does not edit those sources,
the historical registry, scores, certificates, or gold labels.

The cross-repository context checked for this milestone:

- canonical-core defines the Adaptive-π symbol registry, ARP/AIN,
  Adaptive-π geometry, Curve Memory and classical Phase-Lift conventions.
- Adaptive-Pi-Hypothesis supplies a separate scalar Adaptive-π hypothesis;
  this milestone does not import its claims or alter its code.
- Observer-Memory-Wall README describes an opt-in, lossless user-space page
  store and explicitly says it is not system RAM replacement or a recovered
  original v0.1 implementation. No code is imported from it.

## Registry law retained

The source equation in the TopEquations registry is copied here unchanged:

$$
\frac{d\tilde G_{ij}}{dt}
=\alpha_G(S)\,
\frac{1+\kappa_\Psi\Psi}{1+\xi M_{ij}^{(U)}}\,
\|I_{ij}\|\,e^{i\theta_{R,ij}}
-\mu_G(S)\bigl(1-\zeta\chi_{ij}^{\mathrm{edge}}\bigr)\tilde G_{ij}.
$$

The registry's stated surprise-memory companion is also retained:

$$
\tau_M\frac{dM_{ij}^{(U)}}{dt}
=U_{ij}\sin^2\!\left(\frac{\theta_{R,ij}}{2\pi_{a,ij}}\right)
-M_{ij}^{(U)}.
$$

Neither equation specifies all of its inputs or the map from complex
conductance to a lattice Hamiltonian. The assumptions below are closures for
this computational fixture, not silent edits to the registry equation.

## Constitutive closures used here

| Quantity | Executable definition | Status |
|---|---|---|
| Complex state | \(\tilde G_e\), in the fixture's Siemens scale | Registry state |
| Physical DC conductance | \(g_e=\operatorname{Re}\tilde G_e\), constrained positive | New interpretation |
| Admittance phase | \(\phi_e=\arg\tilde G_e\) | New interpretation |
| Drive phase | \(\theta_{R,e}\), externally prescribed and unwrapped modulo classical \(2\pi\) | New input |
| Current | Real circuit current from grounded KCL with \(K_e=g_e h_e/L_e\) and a unit source/sink | New closure |
| Entropy \(S\) | Normalized Shannon entropy of edge powers \(P_e=I_e^2/K_e\) | New closure |
| \(\alpha_G(S)\) | \(\alpha_0/(1+S)\), \(\alpha_0=4\ \mathrm{S}/(\mathrm{A\,s})\) | New closure |
| \(\mu_G(S)\) | Constant \(\mu_0=0.6\ \mathrm{s}^{-1}\) | New closure |
| \(\Psi\) | Mean \(\cos(\Theta_p/\pi_{a,p})\) of FHS occupied-subspace Berry fluxes on a \(5\times5\) twist grid | New measurement closure |
| \(\pi_{a,p}\) | Geometric mean of the directional ruler scales \(\pi_{a,x}\) and \(\pi_{a,y}\) | New tensor-to-scalar closure |
| Surprise \(U_e\) | Clipped second-order prediction residual of the unwrapped hopping-phase history, divided by \(\pi\) | New closure |
| \(M_e^{(U)}\) | Exact frozen-input step of the registry EMA equation above; one-step operator splitting | Registry state with discrete closure |
| \(\chi_e^{\mathrm{edge}}\) | Zero on the periodic torus; there is no physical sample boundary in this geometry | Boundary term inactive |
| Phase program | Smooth deterministic drive plus bounded damage-correlated phase changes; \(|\theta_R|\le\pi/3\) | New fixture input |
| Hamiltonian amplitude | \(J_e=E_0(g_e/G_0)h_e/L_e\), \(E_0=1\ \mathrm{eV}\) per \(G_0=1\ \mathrm{S}\) | New coupling |
| Hamiltonian phase | Peierls phase \(\phi_e=\arg\tilde G_e\); it is not \(\theta_{R,e}\) | New coupling |

The drive amplitude is the registry amplitude, including its denominator and
coherence factor. Coefficients are frozen over each time step and integrated
exactly for that frozen input:

$$
\tilde G_e^\star
=e^{-d_e\Delta t}\tilde G_e
+\frac{1-e^{-d_e\Delta t}}{d_e}
\frac{\alpha_G(S)(1+\kappa_\Psi\Psi)}{1+\xi M_e^{(U)}}
|I_e|e^{i\theta_{R,e}},
\qquad
d_e=\mu_G(S)(1-\zeta\chi_e^{\mathrm{edge}}).
$$

The code uses \(\kappa_\Psi=0.4\), \(\xi=8\), \(\zeta=0.5\),
\(\tau_M=0.5\ \mathrm{s}\), and \(\Delta t=0.1\ \mathrm{s}\).
The original equation is not modified; its simulated trajectory is followed
by two declared constraints: projection of \(\operatorname{Re}\tilde G\) onto
\(\sum_e g_e=2n^2G_0,\ g_e\ge0.15G_0\), and a maximum \(0.05G_0\) half-\(L^1\)
capacity transfer per step. Complex values are scaled with their projected
real values, preserving each phase before the rate projection.

## Adaptive ruler and Hamiltonian map

For a symmetric trace-free \(2\times2\) state \(X\), define the unit-scale
matrix-ruler proxy

$$
\Pi_a=\pi e^X,\qquad
\Sigma_a=\frac{\Pi_a^\mathsf T\Pi_a}{\pi^2}=e^{2X},\qquad
L_e=\sqrt{\hat d_e^\mathsf T\Sigma_a\hat d_e}.
$$

The directional phase ruler in the memory and \(\Psi\) closures is
\(\pi_{a,e}=\|\Pi_a\hat d_e\|\). Classical phase unwrapping and the
Hamiltonian exponential always use the fixed \(2\pi\) period. This discrete
\(\Pi_a\) is a determinant-one material/ruler proxy; it is not inferred from
Jacobi fields and is not asserted to equal the canonical geodesic-polar
\(\pi J/r\) tensor.

The geometric stimulus follows the earlier bounded power-anisotropy closure:

$$
S_X=\frac{I_2}{2}
-\frac{\sum_e P_e\hat d_e\hat d_e^\mathsf T}{\sum_e P_e},
\qquad
\dot X=\alpha_XS_X-\mu_XX,
\qquad
(\alpha_X,\mu_X)=(0.8,0.6)\ \mathrm{s}^{-1}.
$$

The exact frozen-stimulus step is projected to
\(\|X\|_F\le0.35\), with \(\|\Delta X\|_F\le0.05\) per step.
The state remains symmetric and trace-free, so \(\det\Sigma_a=1\).

Let \(T_x=(\sigma_z-i\sigma_x)/2\) and
\(T_y=(\sigma_z-i\sigma_y)/2\), matching the existing real-space QWZ
reference. For a directed positive-axis bond \(e=(u,v,d)\), its forward
Hamiltonian block is

$$
H_{uv}^{(e)}(\vartheta)
=J_e e^{i(\phi_e+\vartheta_d\mathbf 1_{\mathrm{seam}})}T_d,
\qquad
H_{vu}^{(e)}=H_{uv}^{(e)\dagger},
$$

with onsite term \(m\sigma_z\). The reverse block is always constructed as
the adjoint. The coupling therefore separates:

1. dissipative DC conductance \(g_e=\operatorname{Re}\tilde G_e\);
2. positive hopping magnitude \(J_e\);
3. hopping phase \(\phi_e=\arg\tilde G_e\); and
4. drive phase \(\theta_{R,e}\) in the conductance law.

The finite-twist Chern class and half-filling gap are diagnostics of this
Hermitian matrix. They do not feed a target-Chern signal back into the
conductance law.

## Positivity, constraints, and what they prove

Here \(S\in[0,1]\), \(\kappa_\Psi=0.4\), \(M_e^{(U)}\in[0,1]\),
\(\chi_e^{\mathrm{edge}}\in[0,1]\), \(\zeta=0.5\), and
\(|\theta_{R,e}|\le\pi/3\). Thus the source's real part is nonnegative and
\(d_e\ge\mu_0(1-\zeta)>0\). If \(\operatorname{Re}\tilde G_e(0)>0\), then
the frozen-input exact update has

$$
\operatorname{Re}\tilde G_e(t)
=e^{-d_et}\operatorname{Re}\tilde G_e(0)
+\int_0^t e^{-d_e(t-s)}D_e(s)\cos\theta_{R,e}(s)\,ds>0.
$$

The floor projection preserves this sign. Pointwise
\(\operatorname{Re}(1/\tilde G_e)>0\) follows; this is not a proof of
frequency-domain passivity for a causal material.

The conductance budget projection and movement cap are extra constraints on
the registry ODE. They conserve the declared scalar capacity budget, not
electrical energy or total physical work. The tensor norm and step caps bound
the ruler update. The history state stores only two prior edge-phase samples
plus one bounded EMA value per edge; its memory is \(O(n^2)\).

## Benchmark protocol

All benchmark arms share deterministic damage fixtures and keep every
specified seed. The clean and initially damaged Hamiltonians are measured
on \(9\times9\) and \(15\times15\) twist grids. Recovery eligibility requires
clean \(C=-1\) and damaged \(C=0\) on both grids; recovery requires final
\(C=-1\) on both. An ineligible case remains in the raw data.

Fresh v1.0 cases are defined in benchmark_v10.py: ten cases spanning
\(n=3,4,5\), masses \(-1.70,-1.50\), and directional/scattered damage.
Controls include static damaged lattices, geometry-only target-Chern search,
general all-edge capacity transfer, conventional metric geometry, integrated
complex dynamics, and paired memory-disabled dynamics. The general capacity
arm searches all bonds and is not restricted to uniform axis transfers. The
conventional tensor arm uses \(L_e=\sqrt{\hat d_e^\mathsf T\Sigma_a\hat d_e}\);
its equivalence with the matrix-ruler representation is tested explicitly.

The v0.9 reference is separately replayed on its published seeds 800–811 and
its original axis-aligned damage. It is reported as a historical reference,
not as a paired arm on the new damage cases. Preliminary smoke seeds 9101
(3x3 directional) and 9302 (5x5 scattered) were excluded from the v1.0
benchmark cases.

No rankings or gold status are changed by this research artifact.
