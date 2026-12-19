"""Fixed-budget real-conductance damage experiment; not a BZ simulation."""
import numpy as np


def reserve_update(c, target, floor, budget, max_move):
    """Mix toward normalized nonnegative excess capacity with bounded transfer."""
    c, target = np.asarray(c, float), np.asarray(target, float)
    if (c.ndim != 1 or not c.size or target.shape != c.shape or
            not np.isfinite(np.r_[c, target, floor, budget, max_move]).all() or
            floor < 0 or budget <= len(c)*floor or max_move < 0 or
            np.any(c < floor-1e-12) or not np.isclose(c.sum(), budget, atol=1e-12, rtol=0) or
            np.any(target < 0) or target.sum() <= 0):
        raise ValueError('invalid allocation or bounds')
    desired = floor+(budget-len(c)*floor)*target/target.sum()
    delta = desired-c
    moved = np.abs(delta).sum()/2
    return c+delta*min(1., max_move/moved) if moved else c.copy()


def simulate(policy, seed, floor=.15, dt=.05, duration=16., transfer_rate=.5):
    """Four parallel abstract routes; identical exogenous geometry and damage.
    Damage reduces usable capacity, not the conserved allocation ledger.
    No future damage information is given to any policy.
    """
    if policy not in ('static','scalar','matrix','metric','greedy') or not 0<dt<=.1 or not np.isclose(round(duration/dt)*dt,duration) or duration!=16 or not 0<=floor<1 or transfer_rate<0:
        raise ValueError('invalid fixture')
    rng=np.random.default_rng(seed)
    angle=rng.uniform(0,np.pi); a=rng.uniform(.2,.9)
    directions=np.array([[1.,0.],[0.,1.],[1.,1.],[1.,-1.]])
    directions/=np.linalg.norm(directions,axis=1)[:,None]
    damaged=int(rng.integers(4)); other=(damaged+int(rng.integers(1,4)))%4
    c=np.ones(4); M=np.zeros(4); previous=np.ones(4); records=[]; moved=0.
    for k in range(round(duration/dt)):
        t=k*dt; theta=angle+(np.pi/2 if t>=8 else 0.)
        Q=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
        A=Q@np.diag(np.exp([a,-a]))@Q.T
        L=np.linalg.norm(directions@A.T,axis=1)
        health=np.ones(4)
        if 4<=t<7: health[damaged]=.05
        if 10<=t<13: health[other]=.05
        K=c*health/L; V=1/K.sum(); I=V*K
        records.append((t,V,c.min(),abs(c.sum()-4),abs(I.sum()-1)))
        # Observed damage change drives a common decaying surprise memory.
        M=np.exp(-dt)*M+np.abs(health-previous); previous=health
        if policy=='static': continue
        if policy=='scalar': h=np.ones(4)
        elif policy=='matrix': h=np.clip(np.sqrt(abs(np.linalg.det(A)))/L,.25,4.)
        else: h=np.clip(np.sqrt(np.prod(np.linalg.svd(A,compute_uv=False)))/L,.25,4.)
        target=I*h/(1+.5*M)
        if policy=='greedy':
            target=np.zeros(4);target[np.argmax(health/L)]=1
        nxt=reserve_update(c,target,floor,4.,transfer_rate*dt)
        moved+=np.abs(nxt-c).sum()/2;c=nxt
    R=np.array(records); mask=((R[:,0]>=4)&(R[:,0]<7))|((R[:,0]>=10)&(R[:,0]<13))
    return dict(mean=float(R[:,1].mean()),damage_mean=float(R[mask,1].mean()),peak=float(R[mask,1].max()),minimum=float(min(R[:,2].min(),c.min())),budget_error=float(max(R[:,3].max(),abs(c.sum()-4))),current_error=float(R[:,4].max()),moved=float(moved),total_cost=float(R[:,1].sum()*dt+.05*moved))


def benchmark(seeds=range(100,124)):
    return {p:[simulate(p,s,floor=f) for s in seeds] for p,f in [('static',.15),('scalar',.15),('matrix',.15),('metric',.15),('greedy',.15)]}|{'matrix_no_reserve':[simulate('matrix',s,floor=0) for s in seeds]}


if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
