import numpy as np
import json
from pathlib import Path
from scipy.linalg import expm
from scipy.integrate import quad

# Standard circular Mobius embedding. R>width. Orthonormal frame on core.
def geometry(t,u,R):
    c,s=np.cos(t/2),np.sin(t/2)
    er=np.array([np.cos(t),np.sin(t),0.]); et=np.array([-np.sin(t),np.cos(t),0.]); ez=np.array([0.,0.,1.])
    r=R+u*c
    x=r*er+u*s*ez
    a=r*et-u*s/2*er+u*c/2*ez
    b=c*er+s*ez
    aa=-(r+u*c/4)*er-u*s*et-u*s/4*ez
    ab=c*et-s/2*er+c/2*ez
    n=np.cross(a,b); n/=np.linalg.norm(n)
    I=np.array([[a@a,a@b],[a@b,b@b]])
    II=np.array([[n@aa,n@ab],[n@ab,0.]])
    S=np.linalg.solve(I,II)
    return x,n,S,np.linalg.det(S),np.trace(S)/2

def run():
    rng=np.random.default_rng(20261212); J=np.diag([1.,-1.]); eye=np.eye(2)
    # Pre-set tolerances and counts; no post-run tuning.
    errors={k:0. for k in ['position_seam','normal_flip','shape_seam','gaussian_seam','mean_flip','core_gaussian','core_normal_curvature','core_radius','one_loop_holonomy','two_loop_holonomy','matrix_equivariance','matrix_two_loop','rollback','composition','trace_det_invariance','flat_control_holonomy']}
    def record(k,x): errors[k]=max(errors[k],float(np.max(np.abs(x))))
    for _ in range(1000):
        R=rng.uniform(1,10); u=rng.uniform(-.4,.4)*R; t=rng.uniform(0,2*np.pi)
        x,n,S,K,H=geometry(t,u,R); X,N,T,L,G=geometry(t+2*np.pi,-u,R)
        record('position_seam',X-x); record('normal_flip',N+n); record('shape_seam',T+J@S@J); record('gaussian_seam',L-K); record('mean_flip',G+H)
        x,n,S,K,H=geometry(t,0,R)
        record('core_gaussian',K+1/(4*R**2)); record('core_normal_curvature',S[0,0]+np.sin(t/2)/R)
        # Radius of the ambient osculating circle of the core, via derivatives.
        v=R*np.array([-np.sin(t),np.cos(t),0]); acc=-x
        rho=np.linalg.norm(v)**3/np.linalg.norm(np.cross(v,acc)); record('core_radius',rho-R)
    # Tangent connection on core in the moving (e_theta, X_u) frame.
    def rot(a): return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    angle=quad(lambda t:np.cos(t/2),0,2*np.pi,epsabs=1e-13)[0]
    P=J@rot(angle)
    record('one_loop_holonomy',P-J); record('two_loop_holonomy',P@P-eye)
    # Flat abstract Mobius strip: quotient by (x,u)->(x+L,-u), same reflection.
    Pflat=J@eye; record('flat_control_holonomy',Pflat-P)
    for _ in range(1000):
        x=rng.normal(size=(2,2)); M=(x+x.T)/4
        Q=np.pi*expm(M); Q1=np.pi*expm(P@M@P.T)
        record('matrix_equivariance',Q1-P@Q@P.T)
        record('matrix_two_loop',np.pi*expm(P@P@M@P.T@P.T)-Q)
        record('trace_det_invariance',np.array([np.trace(Q1)-np.trace(Q),np.linalg.det(Q1)-np.linalg.det(Q)]))
        # Affine write/retention in transported tangent fibers; exact record.
        a,b=np.exp(-rng.uniform(0,2,2)); p=rot(rng.uniform(-np.pi,np.pi)); q=J@rot(rng.uniform(-np.pi,np.pi)); w=rng.normal(size=(2,2)); B=(w+w.T)/2; w=rng.normal(size=(2,2)); C=(w+w.T)/2
        F=lambda m:a*p@m@p.T+B; G=lambda m:b*q@m@q.T+C
        y=G(F(M)); z=a*b*(q@p)@M@(q@p).T+b*q@B@q.T+C
        record('composition',y-z)
        back=p.T@(q.T@(y-C)@q/b-B)@p/a; record('rollback',back-M)
    results={'seed':20261212,'geometry_cases':1000,'matrix_cases':1000,'absolute_tolerance':1e-10,'errors':errors,'passed':sum(e<1e-10 for e in errors.values()),'checks':len(errors),'novelty_gate':'FAIL: flat Mobius control has identical orientation holonomy; tensor transport and rollback are conventional.'}
    return results
if __name__=='__main__':
    r=run(); print(json.dumps(r,indent=2)); Path(__file__).with_name('mobius_amg_results.json').write_text(json.dumps(r,indent=2)+'\n'); assert r['passed']==r['checks']
