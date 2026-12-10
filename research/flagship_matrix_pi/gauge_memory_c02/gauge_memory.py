"""Compact U(1) loop-history diagnostic on a periodic square lattice."""
import numpy as np


def unit_links(n, phase):
    phase = np.asarray(phase, float)
    if not isinstance(n, int) or n < 3 or phase.shape != (2*n*n,) or not np.isfinite(phase).all():
        raise ValueError('finite directed x/y phases on n>=3 torus required')
    return np.exp(1j*phase).reshape(2,n,n)


def gauge_transform(n, phase, vertex):
    unit_links(n, phase)
    vertex = np.asarray(vertex,float)
    if vertex.shape != (n,n) or not np.isfinite(vertex).all():
        raise ValueError('finite vertex phases required')
    a = np.asarray(phase,float).reshape(2,n,n)
    return (a + np.stack([vertex-np.roll(vertex,-1,axis=1), vertex-np.roll(vertex,-1,axis=0)])).ravel()


def loops(n, phase):
    """All oriented elementary loops plus x(y=0), y(x=0) holonomies."""
    x,y = unit_links(n,phase)
    p=x*np.roll(y,-1,axis=1)*np.conj(np.roll(x,-1,axis=0))*np.conj(y)
    return np.r_[p.ravel(),np.prod(x[0,:]),np.prod(y[:,0])]


def compact_residual(current, previous=None, older=None):
    """Classical U(1) predictor: phase difference, then second difference."""
    current=np.asarray(current,complex)
    if previous is None:
        return np.zeros(current.shape,float)
    z=current*np.conj(previous)
    if older is not None:
        z=z*older*np.conj(previous)
    return np.abs(np.angle(z))/np.pi


class LoopMemory:
    def __init__(self,n,tau=.5):
        if not isinstance(n,int) or n<3 or not np.isfinite(tau) or tau<=0:
            raise ValueError('invalid torus size or tau')
        self.n=n;self.tau=tau;self.previous=None;self.older=None
        self.M=np.zeros(n*n+2)

    def advance(self,phase,dt):
        if not np.isfinite(dt) or dt<=0:raise ValueError('positive time step required')
        z=loops(self.n,phase)
        u=compact_residual(z,self.previous,self.older)
        decay=np.exp(-dt/self.tau)
        self.M=decay*self.M+(1-decay)*u
        self.older,self.previous=self.previous,z
        return u,self.M.copy()

    def local_edge_memory(self):
        """Incident plaquette max; global holonomies reported separately."""
        p=self.M[:-2].reshape(self.n,self.n)
        return np.stack([np.maximum(p,np.roll(p,1,axis=0)),np.maximum(p,np.roll(p,1,axis=1))]).ravel()


def run_stream(n,frames):
    mem=LoopMemory(n);old=prev=None;out=[]
    for phase in frames:
        z=unit_links(n,phase).ravel();edge=compact_residual(z,prev,old);old,prev=prev,z
        u,m=mem.advance(phase,.1)
        out.append(dict(edge=float(edge.max()),plaquette=float(u[:-2].max()),holonomy=float(u[-2:].max()),memory=float(m.max()),u=u.tolist(),M=m.tolist()))
    return out


def benchmark():
    rows=[]
    for seed in range(1000,1024):
        rng=np.random.default_rng(seed);n=3+seed%4;zero=np.zeros(2*n*n)
        gauges=rng.uniform(-np.pi,np.pi,(4,n,n))
        for name in ('pure_gauge','local_kick','flat_holonomy','alias'):
            a=zero.copy()
            if name=='local_kick':a[int(rng.integers(2*n*n))]=.8
            if name=='flat_holonomy':a[:n*n].reshape(n,n)[:,-1]=.8
            if name=='alias':a[0]=2*np.pi
            frames=[zero,zero,a,a]
            plain=run_stream(n,frames);gauged=run_stream(n,[gauge_transform(n,p,g) for p,g in zip(frames,gauges)])
            err=max(max(np.max(abs(np.array(x[k])-y[k])) for k in ('u','M')) for x,y in zip(plain,gauged))
            rows.append(dict(seed=seed,n=n,scenario=name,plain=plain[2],gauged=gauged[2],gauge_error=float(err)))
    return rows


if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
