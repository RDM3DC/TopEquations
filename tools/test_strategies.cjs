// Run from the repository root with node tools/test_strategies.cjs
const assert=require('node:assert/strict')
const lab=require('../docs/strategy-engine.js')
function bruteTsp(d) {
  let best=Infinity
  function visit(at,mask,cost) {
    if(mask===(1<<d.length)-1) {best=Math.min(best,cost+d[at][0]); return}
    for(let v=1;v<d.length;v++) if(!(mask&(1<<v))) visit(v,mask|(1<<v),cost+d[at][v])
  }
  visit(0,1,0); return best
}
function brutePack(items,capacity) {
  let best=0
  for(let mask=0;mask<(1<<items.length);mask++) {
    let w=0,v=0
    for(let i=0;i<items.length;i++) if(mask&(1<<i)) {w+=items[i].weight; v+=items[i].value}
    if(w<=capacity) best=Math.max(best,v)
  }
  return best
}
let tspCases=0,packCases=0
for(const layout of ['random','clusters','ring','grid']) for(let seed=0;seed<12;seed++) {
  const n=3+seed%7, inst=lab.cities(n,seed,layout)
  const validated=lab.custom('TSP',inst)
  assert.equal(validated.schematic,false)
  const bench=lab.tspBench(inst,true), optimum=bruteTsp(inst.d)
  assert.equal(bench.exact.score,optimum)
  assert(bench.bound<=optimum)
  for(const r of [...bench.rows,bench.exact]) {
    assert.equal(new Set(r.route).size,n)
    assert.equal(r.route.length,n)
    assert.equal(lab.tourCost(r.route,inst.d),r.score)
    assert(r.score>=optimum)
    assert.equal(lab.status(bench,r),r.score===optimum?'Proven optimal':'Not optimal')
  }
  assert(bench.rows.find(r=>r.name==='Double tree').score<=2*optimum)
  assert(2*bench.rows.find(r=>r.name==='Christofides').score<=3*optimum)
  const uncertified=lab.tspBench(inst,false)
  for(const r of uncertified.rows) {
    if(lab.status(uncertified,r)==='Proven optimal') assert.equal(r.score,optimum)
  }
  tspCases++
}
for(let seed=0;seed<36;seed++) {
  const inst=lab.knapsack(seed,8+seed%7,1+seed*2)
  const bench=lab.packBench(inst,true), optimum=brutePack(inst.items,inst.capacity)
  assert.equal(bench.exact.score,optimum)
  assert(bench.bound>=optimum)
  for(const r of [...bench.rows,bench.exact]) {
    const actual=lab.packScore(r.pick,inst.items)
    assert.equal(new Set(r.pick).size,r.pick.length)
    assert.equal(actual.score,r.score); assert.equal(actual.weight,r.weight)
    assert(actual.weight<=inst.capacity); assert(r.score<=optimum)
  }
  packCases++
}
// Perfect-square distances must not be inflated by floating-point hypot rounding.
assert.equal(lab.custom('TSP',{points:[[0,0],[35,120],[0,120]]}).d[0][1],125)
assert.throws(()=>lab.custom('TSP',{d:[[0,1,9],[1,0,1],[9,1,0]]}),/triangle/)
assert.throws(()=>lab.custom('TSP',{d:[[0,1,2],[2,0,1],[2,1,0]]}),/symmetric/)
assert.throws(()=>lab.custom('TSP',{points:[[1,1],[1,1],[0,0]]}),/distinct/)
assert.throws(()=>lab.custom('Knapsack',{capacity:2,items:[{weight:0,value:1}]}))
const matrix=lab.custom('TSP',{d:[[0,2,3],[2,0,2],[3,2,0]]})
assert.equal(matrix.schematic,true)
assert.equal(lab.custom('TSP',matrix).schematic,true)
const settings={seed:42,size:8,layout:'clusters'}
const study=lab.study('TSP',settings,4)
assert.deepEqual(study,lab.study('TSP',settings,4))
assert.equal(study.samples.length,4)
assert(study.rows.every(r=>r.optimal<=4&&r.wins<=4&&r.mean>=0&&r.worst>=r.mean-1e-12))
assert(lab.study('Knapsack',{seed:0,size:12,capacity:1},2).rows.every(r=>r.mean===0))
console.log('Passed '+tspCases+' TSP and '+packCases+' knapsack brute-force comparisons, plus validation and study checks.')
