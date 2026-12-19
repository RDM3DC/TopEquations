import numpy as np

def run(seed,kind,regime):
    rng=np.random.default_rng(seed); dt=.02; n=2000; L=np.pi/2-.1
    d=np.zeros(n)
    for i in range(1,n):
        d[i]=(0.98 if regime=='persistent' else 0.0)*d[i-1]+rng.normal(0,.10 if regime=='persistent' else .5)
    d=np.clip(d,-1,1); p=m=0.; err=work=0.; margin=1.
    for x in d:
        m += dt*(x-m)/.3
        target=0 if kind=='fixed' else -0.6*(x if kind=='instant' else m)
        v=np.clip(-2*np.sin(p-target),-1,1)
        p=np.clip(p+dt*(v+x),-L,L)
        err+=p*p*dt; work+=v*v*dt; margin=min(margin,np.cos(p))
    return err,work,margin
if __name__=='__main__':
    for regime in ['persistent','white']:
        a=np.array([[run(s,k,regime) for k in ['fixed','instant','memory']] for s in range(100,200)])
        print(regime,a.mean(axis=0), 'memory wins',sum(a[:,2,0]<a[:,1,0]),'min margin',a[:,:,2].min())
