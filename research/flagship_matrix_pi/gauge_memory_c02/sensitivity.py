"""C04 slip-gate ablation and separately defined topology controller."""
import numpy as np
from topological import lattice, grid, T, SZ, diagnose, metric
from gauge_memory import unit_links, loops, compact_residual, gauge_transform

MODES = ('off','global','unit')

class Memory:
    def __init__(self,n,mode):
        if n<3 or mode not in MODES: raise ValueError('invalid memory')
        self.n=n;self.mode=mode;self.M=np.zeros(2*n*n);self.prev=self.old=None
    def observe(self,phase,theta,length,dt=.1):
        n=self.n
        if self.mode=='off':return self.M.copy()
        z=unit_links(n,phase).ravel() if self.mode=='edge' else loops(n,phase)
        u=compact_residual(z,self.prev,self.old);self.old,self.prev=self.prev,z
        if self.mode!='edge':
            p=u[:-2].reshape(n,n)
            edge=np.stack([np.maximum(p,np.roll(p,1,0)),np.maximum(p,np.roll(p,1,1))]).ravel()
            u=np.maximum(edge,u[-2:].max()) if self.mode in ('global','unit') else edge
        a=np.exp(-dt/.5);self.M=a*self.M+(1-a)*u*(1. if self.mode=='unit' else np.sin(theta/(2*np.pi*length))**2)
        return self.M.copy()

def projection(x,budget,floor=.15):
    s=np.sort(x-floor)[::-1];v=(np.cumsum(s)-(budget-len(x)*floor))/np.arange(1,len(x)+1)
    j=np.flatnonzero(s>v)[-1]
    return np.maximum(x-floor-v[j],0)+floor

def hamiltonian(n,m,G,h,X,q):
    es=lattice(n);ts=grid(q);N=2*n*n;H=np.zeros((len(ts),N,N),complex)
    L=np.repeat(metric(X),n*n)
    for i,(u,v,d,seam) in enumerate(es):
        phase=np.angle(G[i])+(ts[:,d] if seam else np.zeros(len(ts)))
        H[:,2*u:2*u+2,2*v:2*v+2]=(G[i].real*h[i]/L[i]*np.exp(1j*phase))[:,None,None]*T[d]
    return H+H.swapaxes(-1,-2).conj()+m*np.kron(np.eye(n*n),SZ)

def berry_flux(H,q):
    _,U=np.linalg.eigh(H);U=U[:,:,:H.shape[-1]//2].reshape(q,q,H.shape[-1],-1)
    x,y=[np.linalg.slogdet(U.swapaxes(-1,-2).conj()@np.roll(U,-1,axis=d))[0] for d in (0,1)]
    return np.angle(x*np.roll(y,-1,axis=0)*np.conj(np.roll(x,-1,axis=1))*np.conj(y))

def fixture(seed):
    rng=np.random.default_rng(seed);n=3+(seed//2)%2;N=n*n;h=np.empty(2*N);d=seed%2
    h[d*N:(d+1)*N]=rng.uniform(.45,.60,N);h[(1-d)*N:(2-d)*N]=rng.uniform(.95,1,N)
    return n,h

def shape_candidate(n,m,G,h,X,Y):
    H=np.diag([1.,-1.])/np.sqrt(2);best=None
    for Z in (X,Y,X+.05*H,X-.05*H):
        Z=Z*min(1,.35/max(np.linalg.norm(Z),1e-300))
        d=diagnose(hamiltonian(n,m,G,h,Z,5),5)
        value=(d['gap'] if d['chern']==-1 else -d['gap'])-.04*np.linalg.norm(Z-X)
        if best is None or value>best[0]+1e-10:best=(value,Z.copy())
    return best[1]

def simulate(seed,mode,gauged=False,steps=24,aware=False):
    n,h=fixture(seed);N=n*n;E=2*N;m=-1.7;dt=.1;G=np.ones(E,complex);X=np.zeros((2,2));mem=Memory(n,mode)
    rng=np.random.default_rng(seed+10000);gauges=rng.uniform(-np.pi,np.pi,(steps+1,n,n))
    def obs(g,k):return gauge_transform(n,np.angle(g),gauges[k]) if gauged else np.angle(g)
    mem.observe(obs(G,0),np.zeros(E),np.ones(E))
    D=np.zeros((N,E));axes=np.repeat([0,1],N)
    for i,(u,v,_,_) in enumerate(lattice(n)):D[u,i]=1;D[v,i]=-1
    s=np.zeros(N);s[0]=1;s[N//2]=-1
    def measure(g,x,health):return [diagnose(hamiltonian(n,m,g,health,x,q),q) for q in (9,15)]
    clean=measure(G,X,np.ones(E));initial=measure(G,X,h);maxmem=0.;budget=kcl=powererr=motion=shape_motion=herm=0.;floor=1.;maxshape=maxphase=0.;history=[]
    for k in range(steps):
        L=np.repeat(metric(X),N);K=G.real*h/L;V=np.r_[np.linalg.solve(((D*K)@D.T)[:-1,:-1],s[:-1]),0.];I=K*(D.T@V);P=I**2/K
        q=P/P.sum();nz=q>0;entropy=-q[nz]@np.log(q[nz])/np.log(E)
        H=hamiltonian(n,m,G,h,X,5);psi=np.mean(np.cos(berry_flux(H,5)/(np.pi*np.sqrt(L[0]*L[-1]))))
        theta=.22*np.sin(.31*k+.17*np.arange(E))+.28*(h<.9)*(k>=4)-.12*np.roll(h<.9,1)*(k>=11)
        drive=4/(1+entropy)*(1+.4*psi)*abs(I)/(1+8*mem.M)
        raw=np.exp(-.6*dt)*G+(-np.expm1(-.6*dt)/.6)*drive*np.exp(1j*theta)
        target=projection(raw.real,E);z=raw*target/raw.real;dist=abs(z.real-G.real).sum()/2
        gn=G+min(1,.05/max(dist,1e-300))*(z-G)
        S=np.eye(2)/2-np.diag(np.bincount(axes,weights=P,minlength=2)/P.sum())
        Y=np.exp(-.6*dt)*X+.8*(-np.expm1(-.6*dt)/.6)*S;Y*=min(1,.35/max(np.linalg.norm(Y),1e-300));Y=X+min(1,.05/max(np.linalg.norm(Y-X),1e-300))*(Y-X)
        if aware:Y=shape_candidate(n,m,gn,h,X,Y)
        M=mem.observe(obs(gn,k+1),theta,L,dt);maxmem=max(maxmem,M.max());budget=max(budget,abs(gn.real.sum()-E));kcl=max(kcl,np.max(abs(D@I-s)));powererr=max(powererr,abs(P.sum()-s@V));motion=max(motion,abs(gn.real-G.real).sum()/2);shape_motion=max(shape_motion,np.linalg.norm(Y-X));herm=max(herm,np.max(abs(H-H.swapaxes(-1,-2).conj())));floor=min(floor,gn.real.min());maxshape=max(maxshape,np.linalg.norm(Y));maxphase=max(maxphase,np.max(abs(np.angle(gn))))
        G,X=gn,Y;history.append(np.r_[G.real,G.imag,X.ravel()].tolist())
    final=measure(G,X,h);eligible=all(v['chern']==-1 for v in clean) and all(v['chern']==0 for v in initial)
    return dict(seed=seed,n=n,mode=mode,aware=aware,gauged=gauged,eligible=eligible,recovered=eligible and all(v['chern']==-1 for v in final),clean=clean,initial=initial,final=final,max_memory=float(maxmem),max_drive_attenuation=float(8*maxmem/(1+8*maxmem)),budget_error=float(budget),kcl=float(kcl),power_error=float(powererr),max_transfer=float(motion),max_shape_step=float(shape_motion),hermiticity=float(herm),min_real=float(floor),shape_norm=float(maxshape),max_phase=float(maxphase),trajectory=history)

def benchmark():return [simulate(s,m,aware=a) for s in range(1200,1212) for m in MODES for a in (False,True)]+[simulate(s,'unit',True,aware=a) for s in (1200,1201) for a in (False,True)]
if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
