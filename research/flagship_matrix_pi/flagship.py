"""Bounded research sibling of TopEquations #1; nondimensional fixtures."""
import numpy as np


def geometry(A, directions):
    A, v = np.asarray(A,float), np.asarray(directions,float)
    if A.shape != (2,2) or v.ndim!=2 or v.shape[1]!=2 or not np.isfinite(A).all() or not np.isfinite(v).all():
        raise ValueError('finite transverse map and directions required')
    U,s,Vt=np.linalg.svd(A)
    if s[-1]<=1e-10*s[0] or np.any(np.linalg.norm(v,axis=1)==0):
        raise ValueError('singular map or zero direction')
    rho=float(np.exp(np.mean(np.log(s))))
    length=np.linalg.norm(v@A.T,axis=1)/np.linalg.norm(v,axis=1)
    return rho,length,U@Vt,(Vt.T*(s/rho)**2)@Vt


def step(g, drive, decay, phase, dt, budget=None, phase_max=np.pi/3):
    """Exact frozen-coefficient relaxation, then optional common budget scaling.
    Phase projection is a constitutive change, not a phase-lift operation.
    """
    g=np.asarray(g,complex); drive,decay,phase=np.broadcast_arrays(np.asarray(drive,float),np.asarray(decay,float),np.asarray(phase,float))
    if g.shape!=drive.shape or not all(np.isfinite(x).all() for x in (g,drive,decay,phase)) or np.any(g.real<=0) or np.any(drive<0) or np.any(decay<=0) or not np.isfinite(dt) or dt<=0 or not 0<=phase_max<np.pi/2:
        raise ValueError('positive real initial state, nonnegative drive and positive decay required')
    theta=np.clip(np.angle(np.exp(1j*phase)),-phase_max,phase_max)
    e=np.exp(-decay*dt)
    out=e*g+(-np.expm1(-decay*dt)/decay)*drive*np.exp(1j*theta)
    if budget is not None:
        if not np.isfinite(budget) or budget<=0: raise ValueError('positive budget required')
        out=out*(budget/np.abs(out).sum())
    if not np.isfinite(out).all() or np.any(out.real<=0): raise ValueError('numerical range exceeded')
    return out


def simulate(mode, scenario, dt=.05, duration=12.):
    """Two abstract parallel channels, fixed total |g|=2, unit current.
    All policies face the same true metric; only reinforcement gate differs.
    Zero drive phase: isolates the real-conductance submodel, not a BZ solver.
    """
    if mode not in ('scalar','matrix','length','static') or scenario not in ('flat','fixed','rotated','switch') or not 0<dt<=.2 or not np.isclose(round(duration/dt)*dt,duration): raise ValueError('invalid fixture')
    directions=np.eye(2); g=np.ones(2,dtype=complex); M=np.zeros(2); cost=[]; shares=[]; budgets=[]; residual=[]
    for k in range(round(duration/dt)+1):
        t=k*dt
        a=0 if scenario=='flat' else np.log(2)
        angle=np.pi/4 if scenario=='rotated' else (np.pi/2 if scenario=='switch' and t>=duration/2 else 0.)
        Q=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        A=Q@np.diag(np.exp([a,-a]))@Q.T
        rho,L,_,_=geometry(A,directions)
        K=g.real/L; V=1/K.sum(); I=K*V
        cost.append(float(V));shares.append(float(I[0]));budgets.append(float(np.abs(g).sum()));residual.append(float(abs(I.sum()-1)))
        if k==round(duration/dt) or mode=='static': continue
        # Same observed current, surprise history, bounded edge gate and decay for all adaptive policies.
        U=np.array([.2,.2]); stress=np.array([.3,.3]); M=np.exp(-dt)*M+(-np.expm1(-dt))*U*stress
        # With a common scalar baseline rho, the direct length control is algebraically identical.
        h=np.ones(2) if mode=='scalar' else np.clip(rho/L,.25,4.) if mode=='matrix' else np.clip(np.sqrt(np.prod(np.linalg.svd(A,compute_uv=False)))/L,.25,4.)
        drive=(1+.2*.5)*np.abs(I)*h/(1+.5*M)
        g=step(g,drive,np.full(2,.5*(1-.2*.5)),np.zeros(2),dt,budget=2.)
    return {'mean_cost':float(np.mean(cost[:-1])),'final_cost':cost[-1],'final_share':shares[-1],'max_budget_error':max(abs(np.array(budgets)-2)), 'max_current_error':max(residual),'cost':cost,'share':shares}

if __name__=='__main__':
    import json
    out={s:{m:{k:v for k,v in simulate(m,s).items() if k not in ('cost','share')} for m in ('static','scalar','matrix','length')} for s in ('flat','fixed','rotated','switch')}
    print(json.dumps(out,indent=2))
