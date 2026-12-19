# Gold companions: positive-real conductance and radial capacity

2026-12-15. Proposed companions, not replacements or new physical laws.

G=G_* exp(u+i phi), G_*>0; u'=alpha F-mu(u-u0), phi'=-k sin(phi-phi_*). For delta in (0,pi/2), initial and target phases in [-pi/2+delta,pi/2-delta], k>=0, regular bounded inputs, the vector field points inward at both endpoints because phase differences have magnitude < pi. Thus Re(1/G)>=exp(-u) sin(delta)/G_*>0 for finite u. This is positive real instantaneous impedance, not a proof of dynamical passivity or topology recovery. Original forcing law counterexample G'= -1-G, G(0)=1.

For continuous positive w on [a,b], minimize integral w |v'|² with v(a)=1,v(b)=0. Cauchy-Schwarz gives E >= 1/integral(1/w), attained by v(r)=1-integral_a^r(1/w)/integral_a^b(1/w). Conventional weighted Dirichlet identity.

## Executed synthetic receipt
Python/SciPy, seed 42, 100 constant-target phase trials, 9 power-law quadrature comparisons. All phase bounds passed; minimum sampled Re(1/G)=0.009266454355895883; max relative capacity error=3.05681556797823e-15. G_*=1, u fixed. No coupled memory or time-varying target tested. No independent replay, full regression or physical validation.

```python
import numpy as np
from scipy.integrate import quad, solve_ivp
rng=np.random.default_rng(42)
worst=0; mn=1e9
for i in range(100):
    d=.1; L=np.pi/2-d; p,t=rng.uniform(-L,L,2); k=rng.uniform(0,5); u=rng.uniform(-3,3)
    s=solve_ivp(lambda x,y:[-k*np.sin(y[0]-t)],(0,10),[p],rtol=1e-10,atol=1e-12,max_step=.1)
    assert s.success and np.max(abs(s.y[0]))<=L+1e-10
    mn=min(mn,np.min(np.exp(-u)*np.cos(s.y[0])))
for beta in [-3,-2,-1,-.01,0,.01,1,2,3]:
    a,b=1,10; c=1/quad(lambda r:1/(2*np.pi*r**(beta+1)),a,b)[0]
    exact=2*np.pi/np.log(b/a) if beta==0 else 2*np.pi*beta/(-np.expm1(-beta*np.log(b/a)))
    worst=max(worst,abs(c-exact)/exact)
print(mn,worst)
```
Replay snippet adds solver success assertion to original run. Next: bounded discrete integrator, matched memory-off and conventional phase controller, non-power-law weights and independent replay. No score or gold changes.
