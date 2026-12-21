import sympy as sp
r,s,z=sp.symbols('r s z')
d=r-s
p=(z-r)**2*(z-(3*s-r)/2)
assert sp.cancel((1+2*(z-s)/d)*(z-r)**2/d**2-2*p/d**3)==0
for i,j in [(i,j) for i in range(2,21) for j in range(1,i)]:
    R,S=sp.Rational(i,21),sp.Rational(j,21)
    H=sp.Matrix([[S**k,k*S**k,-R**k,-k*R**k] for k in range(4)])
    inv=H.inv()*(R-S)**3
    T=1+3*(R+S)/2+3*R*S
    u=R**2*(3*S-R)/2
    v=S**2*(3*R-S)/2
    assert sum(map(abs,inv.row(0)))==2*(T+abs(u))
    assert sum(map(abs,inv.row(2)))==2*(T+v)
    assert sum(map(abs,inv.row(0)))<=(1+R)**2*(2+abs(3*S-R))
    assert sum(map(abs,inv.row(2)))<=(1+S)**2*(2+3*R-S)
    # Undo the node factors in derivative columns to compare Gautschi’s matrix.
    assert (sp.diag(1,S,1,R)*inv).norm(sp.oo)<=16
print('190 rational pairs and Hermite identity passed')
