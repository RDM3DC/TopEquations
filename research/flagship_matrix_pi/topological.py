"""Hermitian QWZ lattice, twist-Chern diagnostic, bounded gap recovery research."""
import numpy as np
from scipy.linalg import expm_frechet
SX=np.array([[0,1],[1,0]],complex); SY=np.array([[0,-1j],[1j,0]],complex); SZ=np.diag([1.,-1.]).astype(complex)
T=np.array([(SZ-1j*SX)/2,(SZ-1j*SY)/2])
BASIS=np.array([[[1.,0],[0,-1.]],[[0,1.],[1.,0]]])/np.sqrt(2)

def bloch(kx,ky,m):
    return np.sin(kx)*SX+np.sin(ky)*SY+(m+np.cos(kx)+np.cos(ky))*SZ

def lattice(n=4):
    return [(y*n+x,y*n+(x+1)%n,0,x==n-1) for y in range(n) for x in range(n)]+[(y*n+x,((y+1)%n)*n+x,1,y==n-1) for y in range(n) for x in range(n)]

def blocks(n,twists):
    if n<3: raise ValueError('n>=3')
    es=lattice(n); a=np.zeros((len(twists),len(es),2*n*n,2*n*n),complex)
    for k,(u,v,d,seam) in enumerate(es):
        z=np.exp(1j*np.asarray(twists)[:,d]) if seam else np.ones(len(twists))
        a[:,k,2*u:2*u+2,2*v:2*v+2]=z[:,None,None]*T[d]
    return a+a.swapaxes(-1,-2).conj()

def grid(q):return np.array([(x*2*np.pi/q,y*2*np.pi/q) for x in range(q) for y in range(q)])

def metric(X,ordinary=False):
    X=np.asarray(X,float)
    if X.shape!=(2,2) or not np.isfinite(X).all() or not np.allclose(X,X.T) or abs(np.trace(X))>1e-10:raise ValueError('trace-free symmetric log shape required')
    w,V=np.linalg.eigh(X); A=(V*np.exp((2 if ordinary else 1)*w))@V.T
    return np.sqrt(np.diag(A)) if ordinary else np.linalg.norm(A,axis=0)

def assemble(B,m,c,X,h,ordinary=False):
    c,h=np.asarray(c,float),np.asarray(h,float)
    if c.shape!=(B.shape[1],) or h.shape!=c.shape or not np.isfinite(np.r_[c,h,m]).all() or np.any(c<=0) or np.any(h<=0):raise ValueError('positive finite bonds required')
    axis=np.repeat([0,1],len(c)//2); w=c*h/metric(X,ordinary)[axis]
    return m*np.kron(np.eye(B.shape[-1]//2),SZ)+np.einsum('e,teij->tij',w,B)

def fhs(occupied,q):
    U=occupied.reshape(q,q,*occupied.shape[-2:]); links=[]; minimum=1.
    for d in (0,1):
        overlap=U.swapaxes(-1,-2).conj()@np.roll(U,-1,axis=d)
        sv=np.linalg.svd(overlap,compute_uv=False); minimum=min(minimum,float(sv.min()))
        sign,_=np.linalg.slogdet(overlap);links.append(sign)
    x,y=links; phase=np.angle(x*np.roll(y,-1,axis=0)*np.conj(np.roll(x,-1,axis=1))*np.conj(y))
    raw=float(phase.sum()/(2*np.pi)); return raw,minimum,float(np.abs(phase).max())

def diagnose(H,q):
    e,U=np.linalg.eigh(H);k=e.shape[-1]//2;gap=float(np.min(e[:,k]-e[:,k-1]));raw,overlap,flux=fhs(U[:,:,:k],q)
    valid=gap>1e-7 and overlap>1e-7 and flux<np.pi-1e-6 and abs(raw-round(raw))<1e-7
    return dict(gap=gap,chern=int(round(raw)) if valid else None,min_overlap=overlap,max_flux=flux)

def bloch_diagnostic(m,q=21):return diagnose(np.array([bloch(x,y,m) for x,y in grid(q)]),q)

def gradient(B,m,c,X,h,ordinary=False):
    H=assemble(B,m,c,X,h,ordinary); e,U=np.linalg.eigh(H);k=e.shape[-1]//2;g=e[:,k]-e[:,k-1]; i=int(np.flatnonzero(g<=g.min()+1e-10)[0]); p=U[i,:,k]; n=U[i,:,k-1]
    # At degeneracy this selected eigenvector derivative is heuristic, not unique.
    dw=(np.einsum('i,eij,j->e',p.conj(),B[i],p)-np.einsum('i,eij,j->e',n.conj(),B[i],n)).real
    axis=np.repeat([0,1],len(c)//2); L=metric(X,ordinary);gc=dw*h/L[axis];gx=np.zeros((2,2))
    for S in BASIS:
        dL=np.diag(expm_frechet(2*X,2*S,compute_expm=False))/(2*L)
        gx+=S*np.dot(dw,-c*h*dL[axis]/L[axis]**2)
    return float(g.min()),gc,gx

def gap(B,m,c,X,h,ordinary=False):
    e=np.linalg.eigvalsh(assemble(B,m,c,X,h,ordinary)); k=e.shape[-1]//2;return float((e[:,k]-e[:,k-1]).min())

def update(B,m,c,X,h,history,mode,limit=.25):
    ordinary=mode=='metric'; base,gc,gx=gradient(B,m,c,X,h,ordinary); best=(base,c.copy(),X.copy()); mixes=[1.] if mode=='capacity' else [0.,.5,1.]
    # Tie resolution uses smallest index; include damage-memory direction as extra candidate.
    scores=[gc] if mode!='memory' else [gc,history]
    for score in scores:
        i=int(np.flatnonzero(score>=score.max()-1e-10)[0]); donors=np.flatnonzero(c>.15+1e-12);j=int(donors[np.flatnonzero(score[donors]<=score[donors].min()+1e-10)[0]])
        for f in mixes:
            for fraction in (1.,.5):
                z=c.copy();Y=X.copy();a=min(limit*f*fraction,max(0.,c[j]-.15))
                if i!=j and score[i]>score[j]:z[i]+=a;z[j]-=a
                norm=np.linalg.norm(gx)
                if norm>1e-12:
                    Y=X+limit*(1-f)*fraction*gx/norm;Y*=min(1.,.35/max(np.linalg.norm(Y),1e-300))
                cm=abs(z-c).sum()/2; xm=np.linalg.norm(Y-X); val=gap(B,m,z,Y,h,ordinary)-.01*cm-.04*xm
                if val>best[0]+1e-10:best=(val,z,Y)
    return best[1:]

def simulate(seed,mode):
    if mode not in ('static','capacity','joint','metric','memory'):raise ValueError('invalid mode')
    rng=np.random.default_rng(seed); n=4; m=-1.; c=np.ones(32); X=np.zeros((2,2)); history=np.zeros(32); d=rng.choice(32,4,replace=False); strengths=rng.uniform(.03,.15,4); rows=[]
    train=blocks(n,grid(2)); coarse=blocks(n,grid(7)); fine=blocks(n,grid(11)); moved=xmove=0.; residual=0.; floor=1.;bound=0.
    for ep,indices in enumerate((np.arange(2),np.arange(2,4),np.arange(2))):
        h=np.ones(32);h[d[indices]]=strengths[indices];history=.6*history+(1-h)
        initial=gap(fine,m,c,X,h,mode=='metric')
        for _ in range(3):
            if mode=='static':continue
            z,Y=update(train,m,c,X,h,history,mode);cm=abs(z-c).sum()/2;xm=np.linalg.norm(Y-X);moved+=cm;xmove+=xm;c,X=z,Y
            residual=max(residual,abs(c.sum()-32));floor=min(floor,c.min());bound=max(bound,np.linalg.norm(X))
            if cm+xm>.25+1e-12:raise RuntimeError('motion violation')
        a=diagnose(assemble(coarse,m,c,X,h,mode=='metric'),7); b=diagnose(assemble(fine,m,c,X,h,mode=='metric'),11)
        rows.append(dict(initial_gap=initial,coarse=a,fine=b,consistent=a['chern']==b['chern'] and b['chern'] is not None))
    return dict(seed=seed,episodes=rows,moved=float(moved),shape_motion=float(xmove),budget_error=float(residual),floor=float(floor),shape_norm=float(bound))

def benchmark():return {p:[simulate(s,p) for s in range(700,712)] for p in ('static','capacity','joint','metric','memory')}
if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2))
