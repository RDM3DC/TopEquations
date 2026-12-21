"""Fixed-pair threshold checks independent of the earlier proof."""
import numpy as np, csv
from scipy.optimize import linprog, minimize_scalar
from itertools import product
from scipy.optimize import brentq
def constants(r,s):
    d=r-s
    T=1+1.5*(r+s)+3*r*s
    u=r*r*(3*s-r)/2
    v=s*s*(3*r-s)/2
    return d,T,u,v
def check(r,s):
    d,T,u,v=constants(r,s)
    scalar=T+max(0,u)
    hilbert=scalar if u>=0 else np.sqrt(T*T-u*v)
    j=np.arange(4)
    H=np.array([s**j,j*s**j,-r**j,-j*r**j]).T
    # Direct primal scalar LP, both relative signs, intercepts not fixed.
    A=np.c_[np.vstack([H,-H]),-np.ones(8)]
    best=np.inf
    for sign in [1,-1]:
        sol=linprog([0,0,0,0,1],A_ub=A,b_ub=np.zeros(8),bounds=[(1,None),(None,None),(1,None) if sign==1 else (None,-1),(None,None),(0,None)],options={'primal_feasibility_tolerance':1e-10,'dual_feasibility_tolerance':1e-10})
        assert sol.success
        best=min(best,sol.fun)
    D=d**3/(2*scalar)
    assert abs(D-best)<1e-8,(D,best)
    # Direct inversion: test unit-ball observations at extremal orientations
    E=np.array([1.,0.])
    cos=-1 if u>=0 else (u+v)/(2*T)
    w=np.array([cos,np.sqrt(1-cos*cos)])
    diff=np.array([w,E,-E,E])*d**3/(2*hilbert)
    X=np.linalg.solve(H,diff)
    assert abs(min(np.linalg.norm(X[[0,2]],axis=1))-1)<1e-7
    assert np.max(abs(H@X-diff))<1e-8
    return [r,s,D/2,best/2,d**3/(4*hilbert),abs(D-best)]
if __name__=='__main__':
    rows=[check(i/20,j/20) for i in range(2,20) for j in range(1,i)]
    print('LP and witness pairs',len(rows),'maximum absolute discrepancy in full distance',max(x[-1] for x in rows))
    with open('pairs.csv','w') as f:
        w=csv.writer(f);w.writerow(['r','s','scalar_eps','LP_eps','Hilbert_eps','abs_distance_residual']);w.writerows(rows)
    # Adversarial independent random sample differences, direct inverse only
    rng=np.random.default_rng(947)
    for dim in [1,2,6]:
        worst=0
        for r,s,*_ in rows:
            j=np.arange(4)
            H=np.array([s**j,j*s**j,-r**j,-j*r**j]).T
            diff=rng.normal(size=(1000,4,dim))
            diff/=np.linalg.norm(diff,axis=2,keepdims=True)
            diff[:,0]*=rng.uniform(0,1,(1000,1))
            X=np.linalg.inv(H)@diff
            v=np.linalg.norm(X[:,[0,2]],axis=2).min(axis=1)
            ratio=v.max()*_[0 if dim==1 else 2]*2
            assert ratio<1+1e-7
            worst=max(worst,ratio)
        print('dimension',dim,'largest observed / allowed',worst)
    print('example',check(.9,.1))
    for eps in [.0004,.00005]:
        d=brentq(lambda d:d**3-4*eps*(8-6*d),0,2/3)
        print(eps,'diameter',d,'minimax',d/2)
