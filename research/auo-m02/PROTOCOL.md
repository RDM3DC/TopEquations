# AUO-M02 — Noncommuting tidal memory (proposal, 2026-12-15)

In a common transported orthonormal spatial frame take A=diag(1,-1,0), B=Q A Q^T, with Q a rotation by theta in the xy plane. Both are symmetric trace-free normalized matrices. I=-tr([A,B]^2)/2=||[A,B]||_F^2/2=4 sin^2(2 theta). This is a standard matrix identity, invariant under simultaneous orthogonal conjugation, not new physics. It is symmetric under exchange A,B and therefore cannot itself encode event order. An order-sensitive matrix diagnostic is exp(sB)exp(sA)-exp(sA)exp(sB), whose leading term is s^2[B,A]. Conventional matrix dynamics exactly reproduce it.

Hypothetical readout delta O=gamma I exp(-T/tau), tau>0, T>=0. A,B here are dimensionless; gamma carries readout units. For physical curvature specify a normalization scale and common transport prescription. This is a phenomenological ansatz, not derived from an action. No physical coupling or detection established. Prior AUO-M01 flat control also showed order dependence; prior scalar and tensor models had conventional equivalents.

## Reproduction (not executed in this commit)
With Python and NumPy, evaluate the following:
```python
import numpy as np
A=np.diag([1.,-1.,0.])
for deg in range(0,91,15):
    t=np.deg2rad(deg)
    c,s=np.cos(t),np.sin(t)
    Q=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    B=Q@A@Q.T
    C=A@B-B@A
    I=np.sum(C*C)/2
    assert np.isclose(I,4*np.sin(2*t)**2,atol=1e-12)
    print(deg,I)
```
Expected values 0,1,3,4,3,1,0. Earlier conversational numerical claims have no retained execution receipt; do not count them as verified tests.

## Next gates
Derive a covariant action or conserved stress tensor, specify degrees of freedom, dimensions, causal characteristics, energy and stable parameter range, GR limit and initial conditions. Compare matched GR, conventional tensor EFT, viscoelastic and memory-off controls; check field redefinitions. Test commuting, flat, reversed-order and rotated-frame cases; use signed order-sensitive readout if claiming sequence sensitivity. Predeclare held-out observables, uncertainties and rejection criteria before fitting astronomical data. No score, gold, certificate or production changes. No claim of OpenAI theorem transfer.
