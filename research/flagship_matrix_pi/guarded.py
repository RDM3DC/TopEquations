"""Finite-candidate joint descent with a single-derating risk guard."""
import numpy as np
from coupled import shape_matrix
from marginal import evaluate, sensitivities, choose


def topology(seed):
    rng = np.random.default_rng(seed)
    n = int(rng.integers(8, 13)); p = rng.uniform(0, 2, (n, 2))
    pairs = [(i,j) for i in range(n) for j in range(i+1,n)]
    order = sorted(pairs, key=lambda e: (np.linalg.norm(p[e[0]]-p[e[1]]), e))
    if seed % 2 == 0:
        edges = {tuple(sorted((i,(i+1)%n))) for i in range(n)}
        extras = [e for e in pairs if e not in edges]
        edges.update(extras[i] for i in rng.choice(len(extras), n//2, replace=False))
    else:
        edges = set(); parent = list(range(n))
        def root(i):
            while parent[i] != i: i=parent[i]
            return i
        for i,j in order:
            a,b=root(i),root(j)
            if a!=b: parent[a]=b; edges.add((i,j))
        for e in order:
            if len(edges)>=2*n: break
            edges.add(e)
    e = np.array(sorted(edges)); D=np.zeros((n,len(e)))
    D[e[:,0],np.arange(len(e))]=1;D[e[:,1],np.arange(len(e))]=-1
    return D,p[e[:,1]]-p[e[:,0]],rng


def outage_risk(D,v,c,X,health,source,metric=False,remaining=.1):
    """Worst power after any one extra positive derating, via rank-one inverse update."""
    if not 0<remaining<=1: raise ValueError('positive remaining fraction required')
    L=np.sqrt(np.einsum('ij,jk,ik->i',v,shape_matrix(X,True),v)) if metric else np.linalg.norm(v@shape_matrix(X).T,axis=1)
    K=c*health/L; B=D[:-1]; lap=(B*K)@B.T
    Z=np.linalg.solve(lap,np.column_stack((source[:-1],B)))
    V=Z[:,0]; R=np.sum(B*Z[:,1:],axis=0); drop=B.T@V
    delta=(1-remaining)*K; denom=1-delta*R
    if np.any(denom<=0): raise ValueError('invalid grounded Laplacian')
    return float(source[:-1]@V+np.max(delta*drop**2/denom))


def guarded_choose(D,v,c,X,health,source,limit,metric=False):
    if not np.isfinite(limit) or limit<0: raise ValueError('invalid motion limit')
    P,gc,gX=sensitivities(D,v,c,X,health,source,metric)
    risk=outage_risk(D,v,c,X,health,source,metric)
    donor=np.where(c>.15+1e-12)[0]
    i=int(np.flatnonzero(gc<=gc.min()+1e-11)[0])
    j=int(donor[np.flatnonzero(gc[donor]>=gc[donor].max()-1e-11)[0]]) if len(donor) else i
    best=(0.,c.copy(),X.copy(),risk); rejected=0
    for f in (0.,.5,1.):
        for fraction in (1.,.5,.25):
            z=c.copy();Y=X.copy();cap=limit*f*fraction;shape=limit*(1-f)*fraction
            if i!=j and gc[i]<gc[j]:
                a=min(cap,max(0.,c[j]-.15));z[i]+=a;z[j]-=a
            norm=np.linalg.norm(gX)
            if norm>1e-14:
                Y=X-shape*gX/norm;Y*=min(1.,.65/max(np.linalg.norm(Y),1e-300))
            val=evaluate(D,v,z,Y,health,source,metric)[0]+.05*abs(z-c).sum()/2+.20*np.linalg.norm(Y-X)-P
            if val>=best[0]-1e-12: continue
            R=outage_risk(D,v,z,Y,health,source,metric)
            if R>risk+1e-12: rejected+=1;continue
            best=(val,z,Y,R)
    return best[1],best[2],max(0.,best[3]-risk),rejected


def simulate(mode,seed,dt=.2):
    if mode not in ('static','capacity','joint','guard','metric_guard') or not 0<dt<=.2 or not np.isclose(round(12/dt)*dt,12):raise ValueError('invalid fixture')
    D,v,rng=topology(seed);n,m=D.shape
    sources=rng.choice(n,6,replace=False);damaged=rng.choice(m,3,replace=False);severity=rng.uniform(.04,.25,3)
    c=np.ones(m);X=np.zeros((2,2));moved=xmotion=violation=0.;rejected=0;rows=[]
    for k in range(round(12/dt)):
        t=k*dt;health=np.ones(m)
        for j,(a,b) in enumerate(((2,4),(5,7),(9,11))):
            if a<=t<b:health[damaged[j]]=severity[j]
        s=np.zeros(n);q=2*min(int(t//4),2);i,j=sources[q:q+2];s[i]=1;s[j]=-1
        metric=mode=='metric_guard'
        p,_,_,res,err=evaluate(D,v,c,X,health,s,metric)
        R=outage_risk(D,v,c,X,health,s,metric)
        rows.append((p,res,err,abs(c.sum()-m),c.min(),np.linalg.norm(X),health.min()<1,R))
        if mode=='static':continue
        if mode in ('guard','metric_guard'):
            z,Y,dR,r=guarded_choose(D,v,c,X,health,s,.5*dt,metric);violation=max(violation,dR);rejected+=r
        else:z,Y=choose(D,v,c,X,health,s,.5*dt,mode)
        moved+=abs(z-c).sum()/2;xmotion+=np.linalg.norm(Y-X);c,X=z,Y
    A=np.array(rows);d=A[:,6].astype(bool);energy=float(A[:,0].sum()*dt)
    return dict(nodes=n,edges=m,mean=float(A[:,0].mean()),damage=float(A[d,0].mean()),peak=float(A[d,0].max()),risk_mean=float(A[:,7].mean()),risk_peak=float(A[:,7].max()),total=energy+.05*moved+.20*xmotion,moved=float(moved),shape_motion=float(xmotion),budget_error=float(max(A[:,3].max(),abs(c.sum()-m))),current_error=float(A[:,1].max()),power_error=float(A[:,2].max()),floor=float(min(A[:,4].min(),c.min())),shape_norm=float(max(A[:,5].max(),np.linalg.norm(X))),guard_violation=violation,rejected=rejected)


def benchmark():
    return {p:[simulate(p,s) for s in range(500,524)] for p in ('static','capacity','joint','guard','metric_guard')}

if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
