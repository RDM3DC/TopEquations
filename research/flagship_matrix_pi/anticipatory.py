"""Causal bounded-history scenario planning, not a full BZ solver."""
from collections import deque
import numpy as np
from scipy.linalg import expm_frechet
from coupled import shape_matrix
from guarded import topology
from marginal import BASIS, choose

class History:
    def __init__(self,n=6,window=12):
        if n<2 or window<1: raise ValueError('invalid history size')
        self.n=n;self.events=deque(maxlen=window);self.last=None
    def observe(self,s):
        if not isinstance(s,(int,np.integer)) or not 0<=s<self.n:raise ValueError('invalid state')
        if self.last is not None:self.events.append((self.last,int(s)))
        self.last=int(s)
    def predict(self,conditional=True):
        counts=np.ones(self.n)
        for a,b in self.events:
            if not conditional or a==self.last:counts[b]+=1
        return counts/counts.sum()

def fixture(seed):
    D,v,rng=topology(seed);n,m=D.shape
    nodes=rng.choice(n,6,replace=False);edges=rng.choice(m,3,replace=False)
    h=np.ones((6,m));s=np.zeros((6,n))
    for k in range(6):
        i,j=nodes[2*(k%3):2*(k%3)+2];s[k,i]=1;s[k,j]=-1
        if k>=3:h[k,edges[k-3]]=rng.uniform(.08,.25)
    seq=rng.integers(0,6,size=24)
    if seed%2==0:seq=rng.permutation(6)[np.arange(24)%6]
    return D,v,h,s,seq

def powers(D,v,c,X,h,s,metric=False):
    L=np.sqrt(np.einsum('ij,jk,ik->i',v,shape_matrix(X,True),v)) if metric else np.linalg.norm(v@shape_matrix(X).T,axis=1)
    K=c[None,:]*h/L[None,:];B=D[:-1];lap=np.einsum('ie,se,je->sij',B,K,B)
    V=np.linalg.solve(lap,s[:,:-1,None])[...,0];I=K*(V@B);P=I**2/K
    return P.sum(axis=1),P,L,float(np.max(abs(I@D.T-s))),float(np.max(abs(P.sum(axis=1)-np.sum(V*s[:,:-1],axis=1))))

def objective(p,w):return .75*float(w@p)+.25*float(p.max())

def robust_choose(D,v,c,X,h,s,w,limit,metric=False):
    if not np.isfinite(limit) or limit<0 or np.any(w<0) or not np.isclose(w.sum(),1):raise ValueError('invalid weights or limit')
    p,P,L,_,_=powers(D,v,c,X,h,s,metric)
    weight=.75*w.copy();worst=np.flatnonzero(p>=p.max()-1e-11);weight[worst]+=.25/len(worst)
    edge=weight@P;gc=-edge/c;gX=np.zeros((2,2))
    for H in BASIS:
        dG=expm_frechet(2*X,2*H,compute_expm=False)
        gX+=H*np.dot(edge,np.einsum('ij,jk,ik->i',v,dG,v)/(2*L**2))
    i=int(np.flatnonzero(gc<=gc.min()+1e-11)[0]);donors=np.flatnonzero(c>.15+1e-12)
    j=int(donors[np.flatnonzero(gc[donors]>=gc[donors].max()-1e-11)[0]]) if len(donors) else i
    base=objective(p,w);best=(base,c.copy(),X.copy())
    for f in (0.,.5,1.):
        for t in (1.,.5,.25):
            z=c.copy();Y=X.copy();a=min(f*t*limit,max(0.,c[j]-.15))
            if i!=j and gc[i]<gc[j]:z[i]+=a;z[j]-=a
            norm=np.linalg.norm(gX)
            if norm>1e-14:
                Y=X-(1-f)*t*limit*gX/norm;Y*=min(1.,.65/max(np.linalg.norm(Y),1e-300))
            new=objective(powers(D,v,z,Y,h,s,metric)[0],w)+.05*abs(z-c).sum()/2+.20*np.linalg.norm(Y-X)
            if new<best[0]-1e-12:best=(new,z,Y)
    return best[1:]

def simulate(mode,seed):
    if mode not in ('static','nominal','uniform','frequency','memory','metric_memory'):raise ValueError('invalid mode')
    D,v,h,s,seq=fixture(seed);m=len(v);c=np.ones(m);X=np.zeros((2,2));history=History();energy=moved=xmove=0.;peak=0.;damage=[];brier=[];forecast=None;residual=powererr=budgeterr=0.;floor=1.;bound=0.
    for epoch,k in enumerate(seq):
        if forecast is not None and epoch>=6:brier.append(float(np.sum((forecast-np.eye(6)[k])**2)))
        history.observe(k)
        forecast=history.predict(mode in ('memory','metric_memory')) if mode in ('frequency','memory','metric_memory') else np.ones(6)/6
        w=.5*np.eye(6)[k]+.5*forecast
        for _ in range(2):
            p,_,_,r,e=powers(D,v,c,X,h,s,mode=='metric_memory');energy+=.5*p[k];peak=max(peak,p[k]);residual=max(residual,r);powererr=max(powererr,e)
            if k>=3:damage.append(p[k])
            if mode=='static':continue
            if mode=='nominal':z,Y=choose(D,v,c,X,h[k],s[k],.25)
            else:z,Y=robust_choose(D,v,c,X,h,s,w,.25,mode=='metric_memory')
            moved+=abs(z-c).sum()/2;xmove+=np.linalg.norm(Y-X);c,X=z,Y
            budgeterr=max(budgeterr,abs(c.sum()-m));floor=min(floor,c.min());bound=max(bound,np.linalg.norm(X))
    return dict(total=float(energy+.05*moved+.20*xmove),mean=float(energy/24),peak=float(peak),damage=float(np.mean(damage)) if damage else None,brier=float(np.mean(brier)),moved=float(moved),shape_motion=float(xmove),floor=float(floor),shape_norm=float(bound),budget_error=float(budgeterr),current_error=float(residual),power_error=float(powererr),history_records=len(history.events))

def benchmark():return {p:[simulate(p,s) for s in range(600,624)] for p in ('static','nominal','uniform','frequency','memory','metric_memory')}

if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
