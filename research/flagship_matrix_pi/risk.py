"""Risk-aware capacity allocation, in a reduced real parallel network."""
import numpy as np
from scipy.optimize import linprog
from reserve import reserve_update


def robust_target(q, floor=.15, budget=4., risk=.5):
    """Maximize weighted nominal and worst single-route-outage conductance."""
    q=np.asarray(q,float); n=len(q)
    if q.ndim!=1 or n<2 or not np.isfinite(np.r_[q,floor,budget,risk]).all() or np.any(q<=0) or floor<0 or budget<=n*floor or not 0<=risk<=1:
        raise ValueError('invalid robust allocation')
    outage=np.broadcast_to(q,(n,n)).copy(); np.fill_diagonal(outage,0)
    fit=linprog(np.r_[-(1-risk)*q,-risk], A_ub=np.c_[-outage,np.ones(n)], b_ub=np.zeros(n), A_eq=[np.r_[np.ones(n),0]], b_eq=[budget], bounds=[(floor,budget)]*n+[(0,None)], method='highs')
    if not fit.success: raise RuntimeError(fit.message)
    return fit.x[:-1]


def simulate(mode,seed,dt=.05):
    """Held-out seeded fixtures: three damages, changing anisotropy, same observations."""
    if mode not in ('static','scalar','matrix','risk','risk_metric','risk_no_memory') or not 0<dt<=.1 or not np.isclose(round(20/dt)*dt,20): raise ValueError('invalid simulation')
    rng=np.random.default_rng(seed); angle=rng.uniform(0,np.pi); a=rng.uniform(.2,.9)
    damaged=rng.choice(4,3,replace=False); severity=rng.uniform(.01,.2,3)
    dirs=np.array([[1.,0.],[0.,1.],[1.,1.],[1.,-1.]]);dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    c=np.ones(4); memory=np.zeros(4); old=np.ones(4); moved=0.; rows=[]; cache={}
    for k in range(round(20/dt)):
        t=k*dt; theta=angle+(np.pi/2 if t>=9 else 0)+(np.pi/4 if t>=16 else 0)
        Q=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
        A=Q@np.diag(np.exp([a,-a]))@Q.T
        L=np.sqrt(np.einsum('ij,jk,ik->i',dirs,A.T@A,dirs)) if mode=='risk_metric' else np.linalg.norm(dirs@A.T,axis=1)
        health=np.ones(4)
        for j,(start,end) in enumerate(((3,6),(10,13),(16,19))):
            if start<=t<end: health[damaged[j]]=severity[j]
        q=health/L; K=c*q; power=1/K.sum(); I=K*power
        rows.append((t,power,c.min(),abs(c.sum()-4),abs(I.sum()-1),health.min()<1))
        memory=np.exp(-dt)*memory+abs(health-old); old=health
        if mode=='static': continue
        h=np.ones(4) if mode=='scalar' else np.clip(1/L,.25,4)
        w=I*h/(1+.5*memory); desired=.15+3.4*w/w.sum()
        if mode.startswith('risk'):
            key=tuple(np.round(q,12))
            if key not in cache: cache[key]=robust_target(q)
            # Fixed 50:50 blend with ordinary allocation, no tuning on evaluation seeds.
            if mode=='risk_no_memory':
                w=I*h;desired=.15+3.4*w/w.sum()
            desired=.5*desired+.5*cache[key]
        nxt=reserve_update(c,np.maximum(desired-.15,0),.15,4,.5*dt)
        moved+=abs(nxt-c).sum()/2;c=nxt
    R=np.array(rows); damage=R[:,5].astype(bool)
    return dict(mean=float(R[:,1].mean()),damage=float(R[damage,1].mean()),peak=float(R[damage,1].max()),minimum=float(min(R[:,2].min(),c.min())),budget_error=float(max(R[:,3].max(),abs(c.sum()-4))),current_error=float(R[:,4].max()),moved=float(moved),total=float(R[:,1].sum()*dt+.05*moved))


def benchmark():
    return {p:[simulate(p,s) for s in range(200,224)] for p in ('static','scalar','matrix','risk','risk_metric','risk_no_memory')}

if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
