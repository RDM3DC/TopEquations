"""Target-Chern recovery under directional hopping damage; bounded research model."""
import numpy as np
from topological import blocks, grid, assemble, diagnose

TARGET=-1

def fixture(seed):
    rng=np.random.default_rng(seed)
    return np.r_[rng.uniform(.45,.60,9),rng.uniform(.95,1.,9)]


def score(d,aware):
    return d['gap'] if not aware or d['chern']==TARGET else -d['gap']


def candidates(c,X,limit=.25,capacity_only=False):
    if not np.isfinite(limit) or limit<0:raise ValueError('invalid motion limit')
    H=np.diag([1.,-1.])/np.sqrt(2)
    for f in ((1.,) if capacity_only else (0.,.5,1.)):
        for t in (1.,.5):
            for direction in (-1.,1.):
                for sign in (-1.,1.):
                    z=c.copy();Y=X.copy();d=np.r_[np.ones(9),-np.ones(9)]*direction
                    amount=min(limit*t*f/9,float(np.min(c[d<0]-.15)))
                    z+=max(0.,amount)*d
                    Y+=limit*t*(1-f)*sign*H
                    Y*=min(1.,.65/max(np.linalg.norm(Y),1e-300))
                    yield z,Y


def choose(B,c,X,h,mode,limit=.25):
    if mode not in ('gap','capacity','joint','metric'):raise ValueError('invalid policy')
    ordinary=mode=='metric';aware=mode!='gap'
    current=diagnose(assemble(B,-1.7,c,X,h,ordinary),5)
    best=(score(current,aware),c.copy(),X.copy())
    for z,Y in candidates(c,X,limit,mode=='capacity'):
        d=diagnose(assemble(B,-1.7,z,Y,h,ordinary),5)
        val=score(d,aware)-.01*abs(z-c).sum()/2-.04*np.linalg.norm(Y-X)
        if val>best[0]+1e-10:best=(val,z,Y)
    return best[1:]


def simulate(seed,mode):
    if mode not in ('static','gap','capacity','joint','metric'):raise ValueError('invalid policy')
    h=fixture(seed);c=np.ones(18);X=np.zeros((2,2));B=blocks(3,grid(5));evals=[(q,blocks(3,grid(q))) for q in (9,15)];ordinary=mode=='metric'
    def measure(c,X,h):return [diagnose(assemble(A,-1.7,c,X,h,ordinary),q) for q,A in evals]
    clean=measure(c,X,np.ones(18));initial=measure(c,X,h);moved=xmove=0.;err=0.;floor=1.;bound=0.;trace=[]
    for _ in range(8):
        if mode=='static':break
        z,Y=choose(B,c,X,h,mode);cm=abs(z-c).sum()/2;xm=np.linalg.norm(Y-X)
        if cm+xm>.25+1e-12:raise RuntimeError('motion exceeded')
        moved+=cm;xmove+=xm;c,X=z,Y;err=max(err,abs(c.sum()-18));floor=min(floor,c.min());bound=max(bound,np.linalg.norm(X))
        trace.append(diagnose(assemble(B,-1.7,c,X,h,ordinary),5))
    final=measure(c,X,h)
    eligible=all(d['chern']==TARGET for d in clean) and all(d['chern']==0 for d in initial)
    recovered=eligible and all(d['chern']==TARGET for d in final)
    return dict(seed=seed,eligible=eligible,recovered=recovered,clean=clean,initial=initial,final=final,trace=trace,moved=float(moved),shape_motion=float(xmove),budget_error=float(err),floor=float(floor),shape_norm=float(bound),capacity=c.tolist(),shape=X.tolist())


def benchmark():return {p:[simulate(s,p) for s in range(800,812)] for p in ('static','gap','capacity','joint','metric')}
if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
