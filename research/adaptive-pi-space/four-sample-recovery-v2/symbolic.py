import sympy as s
import csv
z,r,d=s.symbols('z r d',positive=True)
u=r-d
p=(z-r)**2*(z-(3*u-r)/2)
assert s.simplify(p.subs(z,u)-d**3/2)==0
assert all(s.simplify(s.diff(p,z).subs(z,w))==0 for w in [r,u])
# Exact worst pairs with smaller root u and unit intercept
c=(3*u-r)/2
L=(1+r)**2*(1+c)
D=d**3/(2*L)
B,C=s.symbols('B C')
diff=lambda j:u**j*(1+j*B)-r**j*(1+D+j*C)
ans=s.solve([diff(j)-(-1)**(j+1)*D for j in [1,2]],(B,C))
for j in range(4):
    assert s.factor(diff(j).subs(ans)-(-1)**(j+1)*D)==0
print('symbolic identities verified')
with open('asymptotic.csv','w') as f:
    w=csv.writer(f);w.writerow(['s','r','epsilon','gap','upper_bound','fraction_attained'])
    for n in [10,20,50,100,1000,10000]:
        h=s.Rational(1,n)
        eps=float(D.subs({r:1-h,d:h}))/2
        bound=(32*eps)**(1/3)
        print(n,float(h)/bound)
        w.writerow([float(1-2*h),float(1-h),eps,float(h),bound,float(h)/bound])
print('B_s, B_r',*[s.factor(v) for v in ans.values()])
