"""Bounded matrix-pi revalidation controls; not a full registry solver."""
import numpy as np


def metric(A):
    A=np.asarray(A,float)
    if A.ndim!=2 or A.shape[0]!=A.shape[1] or not A.size or not np.isfinite(A).all():
        raise ValueError('finite square map required')
    s=np.linalg.svd(A,compute_uv=False)
    if s[-1]<=1e-10*s[0]:
        raise ValueError('invertible well-conditioned map required')
    return A.T@A


def directional_scale(A,v):
    v=np.asarray(v,float); g=metric(A)
    if v.shape!=(len(g),) or not np.isfinite(v).all() or np.linalg.norm(v)==0:
        raise ValueError('nonzero matching direction required')
    return float(np.sqrt(v@g@v/(v@v)))


def dirichlet(A, directions, capacity, drops):
    """Lineage adapter: Omega_e=directional length ratio, not physical G=C/L."""
    w=np.array([directional_scale(A,v) for v in directions])
    C,d=np.asarray(capacity,float),np.asarray(drops,float)
    if C.shape!=w.shape or d.shape!=w.shape or np.any(C<0) or not np.isfinite(C).all() or not np.isfinite(d).all():
        raise ValueError('invalid edge data')
    return float(np.dot(w*C,d*d)/2)


def flux_metrics(area, integrated_flux, boundary):
    """Area-aware Eq 106, for integrated unsigned flux per cell."""
    a,p,b=np.asarray(area,float),np.abs(np.asarray(integrated_flux,float)),np.asarray(boundary,bool)
    if a.ndim!=1 or not a.size or p.shape!=a.shape or b.shape!=a.shape or not np.isfinite(a).all() or not np.isfinite(p).all() or np.any(a<=0) or p.sum()<=0 or not b.any():
        raise ValueError('positive cell areas, total flux and boundary area required')
    f_sup=p.sum()**2/(a.sum()*np.sum(p*p/a))
    f_edge=p[b].sum()/p.sum()
    return np.array([f_sup,f_edge,f_edge/(a[b].sum()/a.sum())])


def contraction_margin(alpha,mu,lipschitz):
    """Fixed geometry, fixed equilibrium, norm-Lipschitz absolute current map."""
    if not np.isfinite([alpha,mu,lipschitz]).all() or alpha<=0 or mu<=0 or lipschitz<0:
        raise ValueError('invalid parameters')
    return mu-alpha*lipschitz


def winding(z):
    """Closed sampled nonzero complex loop; increments must resolve true path."""
    z=np.asarray(z,complex)
    if z.ndim!=1 or len(z)<2 or not np.isfinite(z).all() or np.any(z==0) or not np.isclose(z[0],z[-1]):
        raise ValueError('closed nonzero loop required')
    d=np.angle(z[1:]/z[:-1]);
    if np.any(np.isclose(abs(d),np.pi,rtol=0,atol=1e-12)):
        raise ValueError('ambiguous step')
    return int(round(d.sum()/(2*np.pi)))
