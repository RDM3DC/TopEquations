"""Exact local sensitivities and bounded joint allocation for the v0.4 graph."""
import numpy as np
from scipy.linalg import expm_frechet
from coupled import graph, solve, shape_matrix, simulate as old_simulate

BASIS=np.array([[[1.,0.],[0.,-1.]],[[0.,1.],[1.,0.]]])/np.sqrt(2)

def evaluate(D,v,c,X,health,source,metric=False):
    G=shape_matrix(X,True)
    L=np.sqrt(np.einsum('ij,jk,ik->i',v,G,v)) if metric else np.linalg.norm(v@shape_matrix(X).T,axis=1)
    I,P,res,err=solve(D,L,c,health,source)
    return float(P.sum()),P,L,res,err

def sensitivities(D,v,c,X,health,source,metric=False):
    power,P,L,_,_=evaluate(D,v,c,X,health,source,metric)
    coeff=[]
    for H in BASIS:
        dG=expm_frechet(2*X,2*H,compute_expm=False)
        coeff.append(np.dot(P,np.einsum('ij,jk,ik->i',v,dG,v)/(2*L**2)))
    return power,-P/c,np.einsum('i,ijk->jk',coeff,BASIS)

def choose(D,v,c,X,health,source,limit,mode='joint',metric=False):
    """Best of bounded candidate set, not global optimal control."""
    if mode not in ('capacity','shape','joint') or not np.isfinite(limit) or limit<0:raise ValueError('invalid mode or limit')
    P,gc,gX=sensitivities(D,v,c,X,health,source,metric)
    donor=np.where(c>.15+1e-12)[0]
    # Deterministic first-index tie resolution for near-equal marginal benefits.
    i=int(np.flatnonzero(gc<=gc.min()+1e-11)[0])
    j=int(donor[np.flatnonzero(gc[donor]>=gc[donor].max()-1e-11)[0]]) if len(donor) else i
    best=(0.,c.copy(),X.copy()); mixes={'capacity':[1.],'shape':[0.],'joint':[0.,.5,1.]}[mode]
    for f in mixes:
        for fraction in (1.,.5,.25):
            cap=limit*f*fraction; shape=limit*(1-f)*fraction
            z=c.copy(); Y=X.copy()
            if i!=j and gc[i]<gc[j]:
                a=min(cap,max(0.,c[j]-.15));z[i]+=a;z[j]-=a
            norm=np.linalg.norm(gX)
            if norm>1e-14:
                Y=X-shape*gX/norm
                Y*=min(1.,.65/max(np.linalg.norm(Y),1e-300))
            cm=abs(z-c).sum()/2; xm=np.linalg.norm(Y-X)
            val=evaluate(D,v,z,Y,health,source,metric)[0]+.05*cm+.20*xm-P
            if val<best[0]-1e-12:best=(val,z,Y)
    return best[1],best[2]

def simulate(mode,seed,dt=.1):
    if mode in ('static','coupled','frozen_gradient'):return old_simulate(mode,seed,dt)
    if mode not in ('capacity','shape','joint','metric_joint'):raise ValueError('invalid mode')
    rng=np.random.default_rng(seed);D,v=graph();n=len(v)
    pairs=rng.choice([0,2,6,8],4,replace=False);damaged=rng.choice(n,3,replace=False);severity=rng.uniform(.05,.2,3)
    c=np.ones(n);X=np.zeros((2,2));moved=xmotion=0.;rows=[]
    for k in range(round(16/dt)):
        t=k*dt; health=np.ones(n)
        for j,(a,b) in enumerate(((3,5),(7,10),(12,14))):
            if a<=t<b:health[damaged[j]]=severity[j]
        source=np.zeros(9);i,j=pairs[:2] if t<8 else pairs[2:];source[i]=1;source[j]=-1
        p,_,_,res,err=evaluate(D,v,c,X,health,source,mode=='metric_joint')
        rows.append((p,res,err,abs(c.sum()-n),c.min(),np.linalg.norm(X),health.min()<1))
        z,Y=choose(D,v,c,X,health,source,.5*dt,'joint' if mode=='metric_joint' else mode,mode=='metric_joint')
        moved+=abs(z-c).sum()/2;xmotion+=np.linalg.norm(Y-X);c,X=z,Y
    R=np.array(rows);d=R[:,6].astype(bool);energy=float(R[:,0].sum()*dt)
    return dict(mean=float(R[:,0].mean()),damage=float(R[d,0].mean()),peak=float(R[d,0].max()),energy=energy,moved=float(moved),shape_motion=float(xmotion),total=energy+.05*moved+.20*xmotion,budget_error=float(max(R[:,3].max(),abs(c.sum()-n))),current_error=float(R[:,1].max()),power_error=float(R[:,2].max()),floor=float(min(R[:,4].min(),c.min())),shape_norm=float(max(R[:,5].max(),np.linalg.norm(X))))

def benchmark():
    return {p:[simulate(p,s) for s in range(400,424)] for p in ('static','coupled','frozen_gradient','capacity','shape','joint','metric_joint')}

if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
