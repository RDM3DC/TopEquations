"""Post-run sufficient perturbation check against an anisotropic uniform QWZ model."""
import numpy as np
from topological import metric
from recovery import fixture

def certificate(c,X,h,m=-1.7):
    c,h=np.asarray(c,float),np.asarray(h,float)
    if c.shape!=(18,) or h.shape!=(18,) or not np.isfinite(np.r_[c,h,m]).all() or np.any(c<=0) or np.any(h<=0) or m>=0:raise ValueError('positive hoppings and negative mass required')
    w=(c*h/np.repeat(metric(X),9)).reshape(2,9)
    t=(w.max(axis=1)+w.min(axis=1))/2
    delta=2*np.max(abs(w-t[:,None]),axis=1).sum()
    tx,ty=t; a=abs(m)
    ref_gap=min(abs(m+i*tx+j*ty) for i in (-1,1) for j in (-1,1))
    margin=float(ref_gap-delta)
    ref=-1 if abs(tx-ty)<a<tx+ty else 0
    return dict(reference_chern=ref,chern=ref if margin>1e-10 else None,margin=margin,uniform_half_gap=float(ref_gap),perturbation=float(delta),gap_lower_bound=float(max(0,2*margin)))

def check_results(results):
    out={}
    for policy,rows in results.items():
        out[policy]=[]
        for r in rows:
            h=fixture(r['seed']);out[policy].append(dict(seed=r['seed'],clean=certificate(np.ones(18),np.zeros((2,2)),np.ones(18)),initial=certificate(np.ones(18),np.zeros((2,2)),h),final=certificate(r['capacity'],r['shape'],h)))
    return out
if __name__=='__main__':
    import json
    with open('v09_results.json') as f:results=json.load(f)
    print(json.dumps(check_results(results),indent=2))
