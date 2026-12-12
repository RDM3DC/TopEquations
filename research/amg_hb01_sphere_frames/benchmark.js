function experiment(){
 const A=[[1,0,0],[0,1,0],[0,0,1]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],scale=(a,s)=>a.map(x=>x*s),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>add(a,scale(b,-1)),norm=a=>Math.hypot(...a),unit=a=>scale(a,1/norm(a)),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),T=a=>a[0].map((_,i)=>a.map(r=>r[i])),mul=(a,b)=>a.map(r=>T(b).map(c=>dot(r,c))),mv=(a,b)=>a.map(r=>dot(r,b)),err=(a,b)=>Math.max(...a.flat(Infinity).map((x,i)=>Math.abs(x-b.flat(Infinity)[i]))),I=[[1,0],[0,1]],tol=1e-10;
 const frame=(p,i)=>{const u=unit(cross(A[i],p));return T([u,cross(p,u)]);};
 const mags=p=>A.map(a=>norm(cross(a,p))),best=m=>m.indexOf(Math.max(...m));
 const select=(m,prev)=>prev!==null&&m[prev]>=.75?prev:best(m);
 const conventional=(m,prev)=>{if(prev===null||m[prev]<.75)return best(m);return prev;};
 let E={projector:0,tangent:0,orthonormal:0,vector_transition:0,matrix_transition:0,rollback:0,transition_cocycle:0,defect_index:0,holonomy_polygon:0,holonomy_refinement:0},minBest=1,minTwo=1,transitions=0,points=0,matched=0;
 const record=(k,e)=>E[k]=Math.max(E[k],e);
 function check(p){
  let m=mags(p);minBest=Math.min(minBest,Math.max(...m));minTwo=Math.min(minTwo,Math.max(m[0],m[2]));points++;
  let v=A.map(a=>cross(a,p)),P=A.map((_,i)=>A.map((_,j)=>Number(i===j)-p[i]*p[j]));record("projector",err(mul(T(v),v),P));
  const good=m.map((x,i)=>x>=.5?i:-1).filter(i=>i>=0),F=frame(p,best(m)),x=[.3,-.7],M=[[.2,.15],[.15,-.1]];
  record("tangent",err(mv(T(F),p),[0,0]));record("orthonormal",err(mul(T(F),F),I));
  for(const j of good){const G=frame(p,j),Q=mul(T(G),F),y=mv(Q,x),N=mul(mul(Q,M),T(Q));
   record("vector_transition",err(mv(F,x),mv(G,y)));record("matrix_transition",err(mul(mul(F,M),T(F)),mul(mul(G,N),T(G))));
   record("rollback",Math.max(err(mv(T(Q),y),x),err(mul(mul(T(Q),N),Q),M)));transitions++;
   for(const k of good){const H=frame(p,k);record("transition_cocycle",err(mul(mul(T(H),G),Q),mul(T(H),F)));}
  }
 }
 for(let i=0;i<10000;i++){const z=1-2*(i+.5)/10000,a=i*Math.PI*(3-Math.sqrt(5)),r=Math.sqrt(1-z*z);check([r*Math.cos(a),r*Math.sin(a),z]);}
 for(const p of [...A,...A.map(a=>scale(a,-1)),unit([1,1,1]),unit([1,0,1])])check(p);
 let paths=[];
 for(const type of ["seam_jitter","great_circle","latitude","mixed"]){
  let g=null,h=null,c=null,gs=0,hs=0,cs=0,minimum=1,fixedMin=1;
  for(let i=0;i<2048;i++){
   const t=2*Math.PI*i/2047;
   const p=type==="seam_jitter"?unit([1+.015*Math.sin(121*t),1-.015*Math.sin(121*t),1.4]):type==="great_circle"?[Math.sin(t),0,Math.cos(t)]:type==="latitude"?[.8*Math.cos(t),.8*Math.sin(t),.6]:unit([Math.sin(3*t),Math.cos(5*t),.8*Math.sin(7*t+.4)]);
   const m=mags(p),ng=best(m),nh=select(m,h),nc=conventional(m,c);if(g!==null&&ng!==g)gs++;if(h!==null&&nh!==h)hs++;if(c!==null&&nc!==c)cs++;
   g=ng;h=nh;c=nc;minimum=Math.min(minimum,m[h]);fixedMin=Math.min(fixedMin,m[2]);if(h!==c)throw Error("control mismatch");matched++;
  }
  paths.push({type,greedy_switches:gs,memory_switches:hs,conventional_hysteresis_switches:cs,min_memory_magnitude:minimum,min_fixed_z_magnitude:fixedMin});
 }
 // Local index of e_z cross p on positively oriented small circles around each pole.
 let indices=[];
 for(const pole of [[0,0,1],[0,0,-1]]){
  const u=A[0],v=cross(pole,u),r=.02,angles=[];
  for(let i=0;i<=512;i++){const a=2*Math.PI*i/512,p=add(scale(pole,Math.cos(r)),scale(add(scale(u,Math.cos(a)),scale(v,Math.sin(a))),Math.sin(r))),w=cross(A[2],p);angles.push(Math.atan2(dot(w,v),dot(w,u)));}
  let w=0;for(let i=1;i<angles.length;i++)w+=wrap(angles[i]-angles[i-1]);indices.push(w/(2*Math.PI));record("defect_index",Math.abs(w/(2*Math.PI)-1));
 }
 // Exact shortest-arc parallel transport via Rodrigues; polygon area by oriented triangle solid angles.
 const transport=(p,q,v)=>{let a=cross(p,q),s=norm(a),c=dot(p,q);if(s<1e-14)return v;let k=scale(a,1/s);return add(add(scale(v,c),scale(cross(k,v),s)),scale(k,dot(k,v)*(1-c)));};
 let loops=[];
 for(const z of [.2,.5,.8]){
  let previous=null;
  for(const n of [64,256,1024]){
   const r=Math.sqrt(1-z*z),p0=[r,0,z];let p=p0,v0=[0,1,0],v=v0,area=0;
   for(let i=1;i<=n;i++){let a=2*Math.PI*i/n,q=[r*Math.cos(a),r*Math.sin(a),z];v=transport(p,q,v);area+=2*Math.atan2(dot(A[2],cross(p,q)),1+dot(A[2],p)+dot(p,q)+dot(q,A[2]));p=q;}
   const angle=Math.atan2(dot(p0,cross(v0,v)),dot(v0,v)),discrepancy=Math.abs(wrap(angle-area)),smoothError=Math.abs(wrap(angle-2*Math.PI*(1-z)));record("holonomy_polygon",discrepancy);
   if(previous!==null&&smoothError>=previous)record("holonomy_refinement",1);previous=smoothError;
   loops.push({z,segments:n,polygon_error:discrepancy,smooth_latitude_error:smoothError});
  }
 }
 if(minBest<Math.sqrt(2/3)-tol||minTwo<Math.sqrt(.5)-tol||paths.some(p=>p.min_memory_magnitude<.75-tol)||Object.values(E).some(e=>e>tol))throw Error(JSON.stringify(E));
 return {schema:1,tolerance:tol,sphere_samples:points,chart_transition_checks:transitions,path_samples:matched,matched_hysteresis_checks:matched,min_best_three:minBest,min_best_two:minTwo,defect_indices:indices,index_sum:indices.reduce((a,b)=>a+b,0),errors:E,paths,loops,novelty_gate:"FAIL: conventional chart hysteresis matches every selection; projector, gauge and holonomy are standard geometry"};
}
console.log(JSON.stringify(experiment(), null, 2));
