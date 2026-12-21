// Run from repository root with node tools/test_atlas.cjs
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('docs/atlas.html','utf8')
function element(){
 return {selectedIndex:0,querySelector(){},value:'',children:[],append(e){this.children.push(e)},replaceChildren(){this.children=[]},setAttribute(){},focus(){document.activeElement=this},scrollIntoView(){}}
}
const document={createElement:element,getElementById:element}
Function('assert','document','element',require('node:fs').readFileSync('docs/atlas-data.js','utf8')+'\n'+html.split('<script>')[1].split('</script>')[0]+ `
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length)
for(const [name,,deps] of rows){
 assert(deps.every(d=>rows.some(r=>r[0]===d)))
 assert(!walk(name).includes(name))
}
assert.equal(rows.length,501)
assert.equal(new Set(rows.map(r=>r[1])).size,7)
assert.equal(walk('Derivative').filter(n=>n==='Integration by parts').length,1)
assert(reach('Derivative').includes('Laplacian trace identity'))
assert.equal(new Set(primary.values()).size,11)
assert.equal(users('Circle').length,7)
for(const [name,s] of scores){
  assert.equal(s.length,6)
  assert(s[5]>=0&&s[5]<=100)
  assert.equal(s[4],new Set(walk(name).map(n=>primary.get(n)).filter(f=>f!==primary.get(name))).size)
  assert.equal(s[0],reach(name).length)
  assert.equal(s[5],Math.round(250*components.reduce((a,i,j)=>a+s[i]/maxima[j],0))/10)
}
kind.value='All'
render('Circle')
const rankingButton=board.children.find(btn=>btn.children[1].textContent==='Circle')
rankingButton.focus()
rankingButton.onclick()
assert.equal(document.activeElement,panel)
const relationshipButton=panel.children.find(c=>c.className==='map').children[1].children[0]
relationshipButton.focus()
relationshipButton.onclick()
assert.equal(document.activeElement,panel)
query.focus()
query.value='circle'
query.oninput()
assert.equal(document.activeElement,query)
query.value=''
kind.value='All'
metric.selectedIndex=5
field.value='Surveying'
render()
assert.equal(board.children.length,20)
field.value=''
query.value='Four-Sample Recovery v2'
render()
assert.equal(board.children.length,1)
assert.equal(board.children[0].children[1].textContent,query.value)
assert.equal(board.children[0].children[2].textContent,0)
assert(panel.children.some(e=>e.textContent?.includes('Not peer reviewed')))
assert(panel.children.some(e=>e.href?.includes('/four-sample-recovery-v2')))
console.log('Preprint rank:',board.children[0].children[0].textContent,'of',rows.length,'· score',scores.get(query.value)[5])
query.value=''
console.log([...scores].sort((a,b)=>b[1][5]-a[1][5]).slice(0,6))

for(const [name,type] of rows){
  kind.value=type
  for(const m of [0,1,2,3,4,5]){
    metric.selectedIndex=m
    render(name)
    assert.equal(board.children.length,rows.filter(r=>r[1]===type).length)
    const scores=board.children.map(btn=>btn.children[2].textContent)
    assert(scores.every((s,i)=>!i||scores[i-1]>=s))
    board.children.forEach((btn,i)=>assert.equal(btn.children[0].textContent,'#'+(scores.indexOf(scores[i])+1)))
  }
}
kind.value='Geometry'
query.value='circle'
render()
assert.equal(board.children.length,1)
panel.children.find(c=>c.className==="map").children[1].children[0].onclick()
assert.equal(panel.children[1].textContent,'Plane')
query.value='no match'
render()
assert.equal(board.children.length,0)
const diamond=new Map([['a',['b','c']],['b',['d']],['c',['e']],['e',['d']],['d',['f']],['f',[]]])
const baseline=new Map([...diamond.keys()].map(n=>[n,paths(n,null,diamond)]))
assert.deepEqual(lostPairs('b',baseline,diamond),[])
assert.equal(lostPairs('d',baseline,diamond).length,4)
for(const [start,targets] of routes){
  assert.equal(targets.size,walk(start).length)
  for(const [end,path] of targets){
    assert.equal(path[0],start)
    assert.equal(path.at(-1),end)
    path.slice(1).forEach((n,i)=>assert(edges.get(path[i]).includes(n)))
  }
}
const demo=element()
study(demo,['Derivative','Partial derivative','Gradient'])
demo.children[4].onclick()
assert.equal(demo.children[1].textContent,'Partial derivative')
demo.children[3].onclick()
assert.equal(demo.children[1].textContent,'Derivative')
assert.deepEqual(grades(3,4,0),[5,4])
assert(Math.abs(grades(3,4,90)[1]-3)<1e-10)
assert(Math.abs(grades(3,4,Math.atan2(3,4)*180/Math.PI)[1]-5)<1e-10)
follow.onclick()
assert.equal(panel.children[1].textContent,'Gradient')
assert.equal(document.activeElement,panel)
console.log([...impact].map(([n,a])=>[n,a.length]).sort((a,b)=>b[1]-a[1]).slice(0,5))
assert.equal(stars.length,501)
assert.equal(new Set(stars.map(s=>s.name)).size,501)
for(const s of stars)assert(project(s.xyz,1,2).every(Number.isFinite))
assert(proposals.length>0)
for(const {target,n,v} of proposals){
  assert(!routes.get(n).has(target)&&!routes.get(target).has(n)&&n!==target)
  assert(v.length>=2&&v.every(p=>inputsOf.get(p).includes(n)))
}
for(const [name,d] of experiments){
  assert(!scores.has(name)&&d.every(n=>scores.has(n)))
  assert(matches(name,d).length)
}
assert.equal(compareInputs([],[]).ratio,null)
assert.equal(compareInputs(['x','y'],['y','z']).ratio,1/3)
let trials=0,hits=0,eligible=0,strictHits=0,baselineHits=0
for(const [name,d] of inputsOf){
  if(d.length<2)continue
  for(const held of d){
    const guesses=suggest(name,d.filter(x=>x!==held))
    const baseline=guesses.slice().sort(([a,x],[b,y])=>y.length-x.length||a.localeCompare(b,'en'))
    if(baseline.slice(0,3).some(([n])=>n===held))baselineHits++
    const filtered=guesses.filter(([n,v])=>{
      const {exact,local}=evidence(name,n,v)
      if(!exact||exact!==words.get(n).size||!local)return false
      return !d.some(parent=>parent!==held&&routes.get(n).has(parent))
    })
    if(filtered.slice(0,3).some(([n])=>n===held))strictHits++
    trials++
    if(guesses.length)eligible++
    if(guesses.slice(0,3).some(([n])=>n===held))hits++
  }
}
assert.deepEqual(graphStats(7,2097151).values,[7,7,1,6,3,1,6,6,1])
const proved=generateBounds(6).claims.filter(c=>derive(c))
assert.equal(proved.length,11)
assert.equal(proved.filter(c=>derive(c).length===2).length,3)
for(const c of proved){
  assert(!c.witness)
  const chain=derive(c)
  assert.equal(chain[0].a,c.a)
  assert.equal(chain.at(-1).b,c.b)
  assert.equal(chain.reduce((total,r)=>total+r.offset,0),c.offset)
  assert.equal(derive({...c,offset:c.offset-1}),null)
}
assert.equal(trials,908)
assert(hits>baselineHits)
assert(strictHits>0&&strictHits<=hits)
console.log({strictHits,baselineHits,trials,hits,eligible,pairs:proposals.length,bridges:bridges.slice(0,4),first:proposals.slice(0,3).map(p=>[p.n,p.target,p.v.length])})
const controls=new Map()
const canvasContext=new Proxy({measureText:()=>({width:80})},{get:(obj,k)=>obj[k]||(()=>{})})
document.getElementById=id=>{
  if(!controls.has(id))controls.set(id,element())
  return controls.get(id)
}
document.createElement=()=>({...element(),style:{}})
const sky=document.getElementById('space')
sky.getContext=()=>canvasContext
sky.getBoundingClientRect=()=>({left:0,top:0,width:900,height:720})
sky.setPointerCapture=()=>{}
globalThis.window={matchMedia:()=>({matches:true})}
const requestAnimationFrame=()=>{}
launchLab()
assert.equal(controls.get('focus').children.length,501)
for(const k of ['spin','plus','minus','home'])controls.get(k).onclick()
sky.onpointerdown({clientX:32,clientY:40})
sky.onpointermove({clientX:80,clientY:20})
sky.onpointerup({clientX:80,clientY:20})
for(const i of [0,1,2,3]){
  controls.get('mode').selectedIndex=i
  controls.get('mode').onchange()
  assert(controls.get('findings').children.length>1)
}
for(const i of [0,1,2]){
  const menu=controls.get('findings').children[0]
  menu.selectedIndex=i
  menu.onchange()
  assert.equal(controls.get('findings').children[2].textContent,experiments[i][2])
}
controls.get('focus').value='Gradient'
controls.get('focus').onchange()
controls.get('caption').children[1].onclick()
assert.equal(panel.children[1].textContent,'Gradient')

assert(traits.every(n=>categories.get(n)==='Invariant'))
assert.throws(()=>graphStats(8,0),RangeError)
assert.throws(()=>graphStats(3,8),RangeError)
assert.deepEqual(graphStats(6,32767).values,[6,6,1,5,3,1,5,5,1])
assert.deepEqual(graphStats(6,0).values,[1,1,6,0,0,6,0,0,6])
for(const [limit,count,failures] of [[5,1024,50],[6,33792,61]]){
  const {claims,training,testing}=generateBounds(limit)
  assert.equal(training,75)
  assert.equal(testing,count)
  assert.equal(claims.length,72)
  assert.equal(claims.filter(c=>c.witness).length,failures)
  assert.equal(claims[0].witness.mask,220)
  assert.equal(claims[0].failures,limit===5?12:696)
  for(const c of claims){
    assert.equal(c.tight.values[c.a]-c.tight.values[c.b],c.offset)
    assert.equal(Boolean(c.witness),c.failures>0)
    if(c.witness){
      const g=graphStats(c.witness.n,c.witness.mask)
      assert(g.values[c.a]>g.values[c.b]+c.offset)
    }
  }
}
document.getElementById('boundLimit').value='6'
document.getElementById('exampleGraph').getContext=()=>canvasContext
launchBounds()
for(const i of [0,1,2]){
  controls.get('statusFilter').selectedIndex=i
  controls.get('statusFilter').onchange()
  const choose=controls.get('claimPicker')
  assert.equal(choose.children.length,[72,61,11][i])
  for(let j=0;j<choose.children.length;j++){choose.selectedIndex=j;choose.onchange()}
}
for(const row of controls.get('proofRank').children)row.children[0].onclick()
assert.equal(controls.get('claimPicker').children.length,11)
controls.get('statusFilter').selectedIndex=2
controls.get('boundLimit').value='5'
controls.get('runBounds').onclick()
assert.equal(controls.get('claimPicker').children.length,22)

const allProducts=productSearch(profiles(6).concat(seven.map(([mask,count])=>({n:7,mask,count,values:graphStats(7,mask).values}))))
assert.equal(allProducts.length,1008)
assert.equal(allProducts.filter(q=>q.d<0).length,252)
assert.deepEqual([5,6,7].map(n=>allProducts.filter(q=>q.first?.n===n).length),[911,57,4])
for(const q of allProducts){
  const gap=v=>v[q.a]*v[q.b]-v[q.c]*(q.d<0?1:v[q.d])
  assert.equal(gap(q.tight.values),q.k)
  if(q.first)assert(gap(graphStats(q.first.n,q.first.mask).values)>q.k)
}
function checkExample(graph){
  const {n,links}=graph,adj=Array(n).fill(0)
  for(const [u,v] of links){adj[u]|=1<<v;adj[v]|=1<<u}
  const size=m=>m.toString(2).split('1').length-1
  let cliqueSize=0,domination=n
  for(let m=1;m<1<<n;m++){
    let covered=m,ok=true
    for(let i=0;i<n;i++)if(m&(1<<i)){
      covered|=adj[i]
      if((adj[i]&m)!==(m^(1<<i)))ok=false
    }
    if(ok)cliqueSize=Math.max(cliqueSize,size(m))
    if(covered===(1<<n)-1)domination=Math.min(domination,size(m))
  }
  return [Math.min(...adj.map(size)),cliqueSize,domination]
}
assert.deepEqual(checkExample(examples.edges),[1,2,4])
assert.deepEqual(checkExample(examples.joined).slice(0,2),[12,6])
assert.deepEqual(checkExample(examples.cyclic),[4,2,4])
let peak=0
for(let a=15;a<=165;a+=5)for(let m=0;m<=19;m++)for(let h=0;h<=20;h++){
  const t=loopTrial(a,m/20,h/20)
  for(const walk of [t.ab,t.ba]){
    assert(Math.hypot(walk.x,walk.y)<1e-12)
    assert(Math.abs(walk.heading-4*Math.PI)<1e-12)
  }
  peak=Math.max(peak,t.residual)
  assert(Math.abs(t.gap-t.predicted)<1e-12)
  if(a===90||!m||!h)assert(Math.abs(t.gap)<1e-12)
}
assert(peak<1e-12)
console.log('Maximum residual',peak)
for(const id of ['productGraph','trace8'])document.getElementById(id).getContext=()=>canvasContext
for(const [key,value] of Object.entries({turn8:60,mu8:.25,gain8:.5,productStatus:'Larger counterexample'}))document.getElementById(key).value=value
launchResearch()
for(const [state,num] of [['Larger counterexample',6],['General proof',30],['Finite counterexample',972]]){
  const status=controls.get('productStatus')
  status.value=state
  status.onchange()
  const menu=controls.get('productChoice')
  assert.equal(menu.children.length,num)
  for(let i=0;i<num;i++){menu.selectedIndex=i;menu.onchange()}
}

const counts={}
for(const q of allProducts){
  const result=certify(q)
  const review=reviewProduct({...q,...result})
  if(result.status!=='General proof'){assert.equal(review,null);continue}
  counts[review[0]]=(counts[review[0]]||0)+1
  assert.equal(result.note.includes('maximum matching yields'),review[0]==='Conditional product')
}
console.log(counts)
assert.deepEqual(counts,{'Product of bounds':14,'Component bound':9,'Conditional product':4,'Exact prior result':1,'Immediate corollary':1,'Counting argument':1})
let runs=0
for(let i=1;i<=19;i++)for(let j=1;j<=19;j++)for(let angle=0;angle<360;angle++){
  const r=i/20,s=j/20,t=memoryTrial(r,s,angle)
  const [[a,b],[c,d]]=t.M
  assert(Math.abs(Math.abs(a*d-b*c)-t.determinant)<1e-14)
  assert.equal(t.lower>0,r!==s)
  for(const w of [t.plus,t.minus]){
    assert(w.turns.every(x=>x>0&&x<1))
    assert(Math.hypot(...w.path.at(-1))<1e-12)
    assert(Math.abs(w.path.slice(1).reduce((total,[x,y],k)=>total+Math.hypot(x-w.path[k][0],y-w.path[k][1]),0)-1)<1e-12)
  }
  const gap=t.plus.read.map((x,k)=>x-t.minus.read[k])
  assert(Math.hypot(...gap)+1e-12>=2*t.lower)
  const [u,v]=t.plus.turns.map(x=>x-2/3)
  t.M.forEach(([x,y],k)=>assert(Math.abs(gap[k]-2*(x*u+y*v))<1e-12))
  runs++
}
console.log('Triangle trials',runs)
document.getElementById('plot9').getContext=()=>canvasContext
for(const [id,value] of Object.entries({rateR:.25,rateS:.75,angle9:0}))document.getElementById(id).value=value
launchDimension()
controls.get('collapse9').onclick()
assert(controls.get('rank9').textContent.startsWith('One'))
controls.get('reset9').onclick()
assert(controls.get('rank9').textContent.startsWith('Exactly'))

let maxErr10=0, checked10=0
for(let a=0;a<=30;a++)for(let b=0;b<=30;b++)for(let angle=0;angle<=360;angle++){
  const p=a/20,q=b/20,t=((a+3*b+angle)%31)/20
  const z=trial10(p,q,angle,t)
  maxErr10=Math.max(maxErr10,z.error)
  assert(Math.abs(z.ab.height-z.ba.height)<1e-12)
  assert(Math.abs(Math.hypot(...z.gaps)-Math.sinh(t)*z.chord)<1e-12)
  for(const w of [z.ab,z.ba]){
    const [i,j,k]=w.h
    assert(i>0&&Math.abs(i*k-j*j-1)<1e-11)
  }
  if(!a||!b||angle%180===0)assert(z.chord<1e-12)
  else assert(z.chord>1e-12)
  checked10++
}
assert(maxErr10<1e-12)
for(let a=0;a<=30;a++)for(let t=0;t<=30;t++)for(const angle of [0,30,60,90,120,150,180,270]){
  const z=linear10(a/20,angle,t/20)
  assert(Math.abs(z.actual-z.fitted*(1+Math.cos(angle*Math.PI/180)))<1e-12)
}
assert(linear10(1,180,.5).fitted>.6)
assert(Math.abs(trial10(1,1,90,.5).gaps[0]+.3325781410866768)<1e-12)
console.log('Matrix trials',checked10,'max discrepancy',maxErr10)
document.getElementById('map10').getContext=()=>canvasContext
for(const [id,value] of Object.entries({strengthA10:1,strengthB10:1,direction10:90,probe10:.5}))document.getElementById(id).value=value
launchMatrix10()
for(const id of ['parallel10','reverse10','cross10']){
  controls.get(id).onclick()
  assert.equal(controls.get('verdict10').textContent.includes('same state'),id!=='cross10')
}
controls.get('probe10').value=0
controls.get('probe10').oninput()
assert(controls.get('verdict10').textContent.includes('Turn up'))

let max11=0,det11=0,n11=0,err11=0,worst11
for(const r of [.4,.6,.75,.8,.9])for(const g of [0,.15,.25,.4,.5])for(const beta of [0,.5,1,1.5,2])for(const degrees of [0,5,10,15,25,30,45,60,75,90])for(const seed of [-.2,-.05,0,.05,.2]){
  const run=feedback11(r,g,beta,2*degrees,seed)
  const diff=Math.max(...run.history.map(v=>Math.abs(v.signal-v.control)))
  for(const v of run.history){
    assert(Math.abs(v.signal)<=1)
    if(g===0)assert(Math.abs(v.signal-v.unforced)<1e-10)
    if(degrees===0)assert(Math.abs(v.signal-v.simple)<1e-10)
    if(seed===0||beta===0)assert(Math.abs(v.signal)<1e-12)
  }
  if(diff>err11){err11=diff;worst11=[r,g,beta,degrees,seed]}
  max11=Math.max(max11,run.discrepancy)
  det11=Math.max(det11,run.detError)
  n11++
}
console.log({n11,err11,max11,det11,worst11})

assert(n11===6250&&err11<1e-10&&max11<1e-9&&det11<1e-9)
assert.equal(radius11(.75,.25,1,0),1)
assert(Math.abs(radius11(.75,.4,1,45)-Math.sqrt(.75*1.15))<1e-12)
assert(radius11(.75,.4,1,0)>1)
assert(radius11(.75,.4,1,45)<1)
const strong11=feedback11(.75,.4,1,0,.05)
assert(Math.abs(strong11.history.at(-1).signal-.8906433248875094)<1e-12)
const rotated11=feedback11(.8,.4,1.5,20,.05)
assert(Math.max(...rotated11.history.map(v=>Math.abs(v.signal-v.simple)/2))>.84)
for(const [id,v] of Object.entries({retain11:.75,gain11:.4,sensitivity11:1,rotate11:0,seed11:.05}))document.getElementById(id).value=v
document.getElementById('signal11').getContext=()=>canvasContext
launchFeedback11()
for(const id of ['fade11','critical11','turn11','grow11','flip11'])controls.get(id).onclick()
assert(controls.get('split11').textContent.includes('5.468%'))
controls.get('stabilize11').onclick()
assert(controls.get('local11').textContent.includes('locally stable'))
assert(controls.get('split11').textContent.includes('50.000%'))
controls.get('grow11').onclick()
assert(controls.get('local11').textContent.includes('unstable'))

assert.equal(mesh12.edges.length,84)
assert.equal(new Set(mesh12.routes.map(p=>p.join(','))).size,924)
assert(mesh12.routes.every(p=>p.length===12))
const close12=(a,b)=>assert(Math.abs(a-b)<1e-10,[a,b].join(' vs '))
for(const b of [0,.25,2,4,8])for(const r of [.5,.85,1])for(const seed of [0,1,42]){
  const a=network12(b,r,seed,40,10)
  close12(a.probe.arrival,1)
  assert(a.rest.every(x=>x>=0&&x<=1+1e-12))
  for(const curve of [a.curved,a.alternate,a.oneWayCurve])close12(curve.total,2*Math.PI)
  const brute=Array(84).fill(0)
  let sum=0
  for(const path of mesh12.routes){
    const weight=Math.exp(b*path.reduce((v,k)=>v+a.rest[k],0))
    sum+=weight
    for(const k of path)brute[k]+=weight
  }
  brute.forEach((v,k)=>close12(v/sum,a.probe.flow[k]))
  if(!b||r===1)close12(a.probe.share,a.frozen.share)
  if(!b)assert.equal(a.probe.ties,924)
  if(b>0){
    const potential=(m,f)=>Math.log(f.partition)/b-m.reduce((s,x)=>s+x*x,0)/2
    let m=seed12(seed)
    for(let i=0;i<40;i++){
      const f=route12(m,b)
      const next=m.map((x,k)=>r*x+(1-r)*f.flow[k])
      const increase=potential(next,route12(next,b))-potential(m,f)
      const lower=(1-r*r)/2*m.reduce((s,x,k)=>s+(x-f.flow[k])**2,0)
      assert(increase>=lower-1e-10)
      m=next
    }
  }
}
for(const x of [0,.5,1])for(const flip of [false,true])close12(curvature12(Array(84).fill(x),flip).rms,0)
const symmetric12=network12(4,.85,0,80,0)
assert.equal(symmetric12.probe.ties,64)
const wins12=new Set()
for(let seed=1;seed<=100;seed++){
  const a=network12(4,.85,seed,80,20),b=network12(4,.85,seed,80,0,true)
  assert(a.driven.share>.996&&a.driven.ties===1)
  assert(a.probe.share<.004)
  assert.deepEqual(a.driven.path,a.probe.path)
  wins12.add(a.driven.path.join('-'))
  mesh12.reflection.forEach((j,i)=>close12(a.m[i],b.m[j]))
}
assert.equal(wins12.size,34)
console.log('Distinct winners',wins12.size,'Symmetry ties',symmetric12.probe.ties)
for(const [id,v] of Object.entries({bias12:4,retain12:.85,steps12:80,idle12:0,noise12:42}))document.getElementById(id).value=v
document.getElementById('net12').getContext=()=>canvasContext
launchNetwork12()
for(const id of ['sym12','flip12','next12','drive12','pause12'])controls.get(id).onclick()
for(let mode=0;mode<4;mode++){controls.get('layer12').selectedIndex=mode;controls.get('layer12').onchange()}
assert.equal(controls.get('idle12').value,20)

const bench13=evaluate13(.1)
assert(Math.abs(bench13.ambient-3.48230224906459)<1e-9)
assert(Math.abs(bench13.compressed-43.10525810536962)<1e-9)
assert(Math.abs(bench13.alternative-217.37402434128)<1e-8)
assert.throws(()=>tc13(.05,500,.1),RangeError)
for(let n=8;n<=16;n++)for(const s of evaluate13(n/100).samples){
  assert(Math.abs(tc13(s.l,s.required,n/100)-300)<1e-9)
  assert(tc13(s.l,s.w,(n+1)/100)<s.prediction)
}
for(const [b,expected] of [[-3,-122],[0,0],[3,9587]]){
  const stats=batch13(b,.9,5000)
  console.log(b,stats)
  assert.equal(Math.round(stats.delta*600000),expected)
  assert.deepEqual(stats.wind,[0,0])
}
for(const [id,v] of Object.entries({mu13:.1,step13:120}))document.getElementById(id).value=v
document.getElementById('paths13').getContext=()=>canvasContext
launch13()
assert(controls.get('motion13').textContent.includes('42.5%'))
for(let i=0;i<8;i++){
  controls.get('material13').selectedIndex=i
  controls.get('material13').onchange()
  assert.equal(controls.get('table13').children.length,9)
}
for(let i=0;i<3;i++){
  controls.get('policy13').selectedIndex=i
  controls.get('policy13').onchange()
  controls.get('next13').onclick()
}

assert.equal(rank14(0,false)[0].id,5)
assert.equal(rank14(1,false)[0].id,4)
assert.equal(rank14(2,true)[0].id,3)
assert.equal(rank14(0,true)[4].f,null)
assert.equal(rank14(0,false)[0].f,.72)
console.log('Retention MAE',validate14())
launch14()
for(const i of [0,1,2])for(const j of [0,1]){
  controls.get('order14').selectedIndex=i
  controls.get('direction14').selectedIndex=j
  controls.get('order14').onchange()
  assert.equal(controls.get('runs14').children.length,6)
}

assert.equal(goals15.length,12)
assert.equal(links15.length,22)
assert.equal(new Set(links15.map(([a,b])=>[Math.min(a,b),Math.max(a,b)].join())).size,22)
for(const [id,goal] of goals15.entries()){
 assert(goal[3].every(n=>primary.has(n)))
 assert(neighbors15(id).length>0)
 assert.equal(neighbors15(id).length,[1,2,3].reduce((s,f)=>s+neighbors15(id,f).length,0))
 for(const [j] of neighbors15(id))assert(j!==id&&neighbors15(j).some(([k])=>k===id))
}
launchGoals15()
for(const i of [0,1,2,3]){
 controls.get('type15').selectedIndex=i
 controls.get('order15').selectedIndex=1
 controls.get('type15').onchange()
 const buttons=controls.get('goalList15').children
 assert.equal(buttons.length,12)
 buttons.forEach(btn=>btn.onclick())
}
console.log(goals15.map(([name],i)=>[name,neighbors15(i).length]))

assert.equal(ten16.length,10)
assert.equal(releases16.length,18)
assert.equal(new Set(releases16.map(r=>r.name)).size,18)
assert.equal(filter16('Ten advances','','').length,10)
assert.equal(filter16('','','Navier').length,1)
assert.equal(filter16('Ten advances','','Navier').length,0)
assert(releases16.every(r=>r.source.startsWith('https://')&&r.goals.every(i=>i>=0&&i<goals15.length)))
launch16()
assert.equal(controls.get('list16').children.length,18)
controls.get('group16').selectedIndex=1
controls.get('group16').onchange()
assert.equal(controls.get('list16').children.length,10)

console.log(rows.length,rows.reduce((n,r)=>n+r[2].length,0))
console.log(rows.map(([n])=>[n,walk(n).length,reach(n).length]).sort((a,b)=>b[1]-a[1]).slice(0,5))
`)(assert,document,element)

// Strategy leaderboard regression checks.
require('./test_strategies.cjs')
require('./test_strategy_ui.cjs')
