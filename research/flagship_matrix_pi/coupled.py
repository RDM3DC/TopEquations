"""Fixed-budget adaptive log-shape feedback on a connected real graph."""
import numpy as np


def shape_matrix(X, metric=False):
    """Material representative exp(X), or metric exp(2X); not Jacobi propagation."""
    X=np.asarray(X,float)
    if X.shape!=(2,2) or not np.isfinite(X).all() or not np.allclose(X,X.T) or abs(np.trace(X))>1e-10:
        raise ValueError('symmetric trace-free 2x2 log shape required')
    w,V=np.linalg.eigh(X)
    return (V*np.exp((2 if metric else 1)*w))@V.T


def shape_target(X,S,dt,alpha=.8,mu=.6,bound=.65):
    X,S=np.asarray(X,float),np.asarray(S,float)
    shape_matrix(X)
    if S.shape!=(2,2) or not np.isfinite(S).all() or not np.allclose(S,S.T) or not np.isfinite([dt,alpha,mu,bound]).all() or dt<0 or alpha<0 or mu<=0 or bound<=0 or np.linalg.norm(X)>bound+1e-10:
        raise ValueError('invalid shape update')
    S=S-np.trace(S)*np.eye(2)/2
    Y=np.exp(-mu*dt)*X+alpha*(-np.expm1(-mu*dt))/mu*S
    return Y*min(1.,bound/max(np.linalg.norm(Y),1e-300))


def joint_update(c,X,desired,Y,limit,floor=.15,bound=.65):
    """Convex interpolation under shared reallocation/deformation motion cap."""
    c,desired,X,Y=map(lambda v:np.asarray(v,float),(c,desired,X,Y))
    if c.ndim!=1 or not c.size or desired.shape!=c.shape or not np.isfinite(np.r_[c,desired,limit,floor,bound]).all() or limit<0 or floor<0 or bound<=0 or min(c.min(),desired.min())<floor-1e-10 or abs(c.sum()-desired.sum())>1e-10:
        raise ValueError('invalid allocation update')
    shape_matrix(X);shape_matrix(Y)
    if max(np.linalg.norm(X),np.linalg.norm(Y))>bound+1e-10:raise ValueError('shape bound exceeded')
    dc=desired-c; dX=Y-X
    motion=np.abs(dc).sum()/2+np.linalg.norm(dX)
    f=min(1.,limit/motion) if motion else 1.
    return c+f*dc,X+f*dX


def graph():
    p=np.array([(x,y) for y in range(3) for x in range(3)],float)
    edges=np.array([(i,j) for i in range(9) for j in range(i+1,9) if np.sum(abs(p[j]-p[i]))==1]+[(0,4),(2,4),(4,6),(4,8)])
    D=np.zeros((9,len(edges)));D[edges[:,0],np.arange(len(edges))]=1;D[edges[:,1],np.arange(len(edges))]=-1
    return D,p[edges[:,1]]-p[edges[:,0]]


def solve(D,length,c,health,source):
    """K=c*health/length; unit source-sink drive, grounded final node."""
    K=c*health/length
    lap=(D*K)@D.T
    v=np.r_[np.linalg.solve(lap[:-1,:-1],source[:-1]),0.]
    I=K*(D.T@v); P=I**2/K
    return I,P,float(np.max(abs(D@I-source))),float(abs(P.sum()-source@v))


def simulate(mode,seed,dt=.1):
    if mode not in ('static','frozen','coupled','metric','shape_only','no_memory','frozen_gradient') or not 0<dt<=.1 or not np.isclose(round(16/dt)*dt,16):raise ValueError('invalid fixture')
    rng=np.random.default_rng(seed); D,v=graph(); n=len(v); u=v/np.linalg.norm(v,axis=1)[:,None]
    pairs=rng.choice([0,2,6,8],4,replace=False); damaged=rng.choice(n,3,replace=False); severity=rng.uniform(.05,.2,3)
    c=np.ones(n); X=np.zeros((2,2)); M=np.zeros(n); prev=np.ones(n)
    moved=shape_moved=0.; rows=[]
    for k in range(round(16/dt)):
        t=k*dt; health=np.ones(n)
        for j,(a,b) in enumerate(((3,5),(7,10),(12,14))):
            if a<=t<b:health[damaged[j]]=severity[j]
        source=np.zeros(9); i,j=pairs[:2] if t<8 else pairs[2:]; source[i]=1;source[j]=-1
        A=shape_matrix(X,mode=='metric')
        length=np.sqrt(np.einsum('ij,jk,ik->i',v,A,v)) if mode=='metric' else np.linalg.norm(v@A.T,axis=1)
        I,P,res,err=solve(D,length,c,health,source)
        rows.append((t,P.sum(),res,err,abs(c.sum()-n),c.min(),np.linalg.norm(X),health.min()<1))
        M=np.exp(-dt)*M+abs(health-prev);prev=health
        if mode=='static':continue
        Y=X.copy();desired=c.copy()
        if mode in ('coupled','metric','shape_only','no_memory'):
            # Negative power-weighted direction stimulus; heuristic, not exact log-metric gradient.
            S=-np.einsum('i,ij,ik->jk',P/P.sum(),u,u)+np.eye(2)/2
            Y=shape_target(X,S,dt)
        if mode!='shape_only':
            h=np.clip(np.linalg.norm(v,axis=1)/length,.25,4)
            w=abs(I)*h/(1+.5*M) if mode!='no_memory' else abs(I)*h
            if mode=='frozen_gradient':
                w=np.zeros(n);w[np.argmax(P/c)]=1
            desired=.15+(n-.15*n)*w/w.sum()
        c1,X1=joint_update(c,X,desired,Y,.5*dt)
        moved+=abs(c1-c).sum()/2;shape_moved+=np.linalg.norm(X1-X);c,X=c1,X1
    R=np.array(rows); d=R[:,7].astype(bool); energy=float(R[:,1].sum()*dt)
    return dict(mean=float(R[:,1].mean()),damage=float(R[d,1].mean()),peak=float(R[d,1].max()),energy=energy,moved=float(moved),shape_motion=float(shape_moved),total=energy+.05*moved+.20*shape_moved,budget_error=float(max(R[:,4].max(),abs(c.sum()-n))),current_error=float(R[:,2].max()),power_error=float(R[:,3].max()),floor=float(min(R[:,5].min(),c.min())),shape_norm=float(max(R[:,6].max(),np.linalg.norm(X))))


def benchmark():
    return {p:[simulate(p,s) for s in range(300,324)] for p in ('static','frozen','coupled','metric','shape_only','no_memory','frozen_gradient')}

if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
