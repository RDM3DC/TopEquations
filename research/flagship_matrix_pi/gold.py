"""Separate gold-equation extensions; no change to historical scalar definitions."""
import numpy as np
from scipy.integrate import quad


def shape_step(X, stimulus, alpha, mu, dt):
    """Exact frozen forcing for a symmetric trace-free log-shape state."""
    X,S=np.asarray(X,float),np.asarray(stimulus,float)
    if X.ndim!=2 or X.shape[0]!=X.shape[1] or not X.size or S.shape!=X.shape or not np.isfinite(np.r_[X.ravel(),S.ravel(),alpha,mu,dt]).all() or alpha<0 or mu<=0 or dt<0 or not np.allclose(X,X.T) or not np.isclose(np.trace(X),0,atol=1e-12) or not np.allclose(S,S.T):
        raise ValueError('symmetric log-shape and stimulus required')
    return np.exp(-mu*dt)*X+alpha*(-np.expm1(-mu*dt))/mu*(S-np.trace(S)/len(S)*np.eye(len(S)))


def metric_representative(rho,X):
    """A=rho exp(X), a positive metric square root, not a Jacobi map."""
    X=np.asarray(X,float)
    if X.ndim!=2 or X.shape[0]!=X.shape[1] or not X.size or not np.isfinite(X).all() or not np.isfinite(rho) or rho<=0 or not np.allclose(X,X.T) or not np.isclose(np.trace(X),0,atol=1e-12):
        raise ValueError('positive scale and symmetric traceless X required')
    w,V=np.linalg.eigh(X); A=(V*(rho*np.exp(w)))@V.T
    if not np.isfinite(A).all() or np.linalg.eigvalsh(A)[0]<=0: raise ValueError('numerical range exceeded')
    return A


def effective_dimension(r,w,dw):
    """Log slope of a declared positive radial shell weight, not topological dimension."""
    if not np.isfinite([r,w,dw]).all() or r<=0 or w<=0: raise ValueError('positive radius and shell weight required')
    return 1+r*dw/w


def radial_capacity(a,b,shell):
    """Radial-restricted Dirichlet capacity for a positive shell weight."""
    if not np.isfinite([a,b]).all() or not 0<a<b: raise ValueError('positive annulus required')
    def integrand(r):
        w=float(shell(r))
        if not np.isfinite(w) or w<=0: raise ValueError('positive shell weight required')
        return 1/w
    resistance,_=quad(integrand,a,b,epsabs=1e-11,epsrel=1e-11)
    return 1/resistance


def plaquette_density(oriented_links,area):
    """Principal U(1) loop flux / proper area; links follow the oriented cycle."""
    z=np.asarray(oriented_links,complex)
    if z.shape!=(4,) or not np.isfinite(z).all() or np.any(abs(z)==0) or not np.isfinite(area) or area<=0: raise ValueError('nonzero links and positive area required')
    flux=np.angle(np.prod(z/abs(z)))/(2*np.pi)
    return flux,flux/area
