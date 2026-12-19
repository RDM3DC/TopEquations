// Integer-cost benchmark problems. Browser global and CommonJS export.
const StrategyLab = (() => {
  function random(seed) {
    let state = seed >>> 0
    return () => {
      state = (state + 0x6d2b79f5) >>> 0
      let t = Math.imul(state ^ (state >>> 15), 1 | state)
      t ^= t + Math.imul(t ^ (t >>> 7), 61 | t)
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296
    }
  }
  function pointDistances(points) {
    return points.map(([x,y])=>points.map(([u,v])=>Math.ceil(Math.sqrt((x-u)**2+(y-v)**2))))
  }
  function cities(n, seed, layout = 'random') {
    if (!Number.isInteger(n) || n < 3 || n > 14) throw Error('Use 3 to 14 cities')
    const rnd = random(seed), points = [], seen = new Set()
    while (points.length < n) {
      const i = points.length
      let x, y
      if (layout === 'ring') {
        const a = 2 * Math.PI * i / n
        x = Math.round(500 + 400 * Math.cos(a) + 20 * rnd())
        y = Math.round(500 + 400 * Math.sin(a) + 20 * rnd())
      } else if (layout === 'clusters') {
        const center = i % 3
        x = [180, 800, 460][center] + Math.floor(170 * rnd())
        y = [200, 220, 760][center] + Math.floor(170 * rnd())
      } else if (layout === 'grid') {
        const side = Math.ceil(Math.sqrt(n))
        x = 100 + (i % side) * Math.floor(800 / side) + Math.floor(25 * rnd())
        y = 100 + Math.floor(i / side) * Math.floor(800 / side) + Math.floor(25 * rnd())
      } else {
        x = Math.floor(1000 * rnd())
        y = Math.floor(1000 * rnd())
      }
      const key = x + ',' + y
      if (!seen.has(key)) { seen.add(key); points.push([x, y]) }
    }
    const d = pointDistances(points)
    return {points, d}
  }
  function tourCost(route, d) {
    return route.reduce((s, v, i) => s + d[v][route[(i+1)%route.length]], 0)
  }
  function rotateZero(route) {
    const i = route.indexOf(0)
    return route.slice(i).concat(route.slice(0,i))
  }
  function nearest(d, start = 0) {
    const route = [start], left = new Set(d.map((_, i) => i))
    left.delete(start)
    while (left.size) {
      const at = route[route.length-1]
      let best = -1
      for (const v of left) if (best < 0 || d[at][v] < d[at][best]) best = v
      route.push(best); left.delete(best)
    }
    return rotateZero(route)
  }
  function twoOpt(route, d) {
    let r = route.slice(), changed = true
    while (changed) {
      changed = false
      for (let i=1; i<r.length-1 && !changed; i++) {
        for (let j=i+1; j<r.length; j++) {
          const a=r[i-1], b=r[i], c=r[j], e=r[(j+1)%r.length]
          if (d[a][c]+d[b][e] < d[a][b]+d[c][e]) {
            r = r.slice(0,i).concat(r.slice(i,j+1).reverse(),r.slice(j+1))
            changed = true
            break
          }
        }
      }
    }
    return r
  }
  function mst(d, vertices) {
    if (!vertices.length) return {edges:[], cost:0}
    const used = new Set([vertices[0]]), edges = []
    let cost = 0
    while (used.size < vertices.length) {
      let a=-1, b=-1, best=Infinity
      for (const u of used) for (const v of vertices) {
        if (!used.has(v) && d[u][v]<best) { a=u; b=v; best=d[u][v] }
      }
      if (b < 0) throw Error('Disconnected graph')
      edges.push([a,b]); cost += best; used.add(b)
    }
    return {edges,cost}
  }
  // A tour minus root is a spanning tree on the other vertices.
  function oneTreeBound(d) {
    const rest = d.slice(1).map((_,i)=>i+1)
    const rootEdges = rest.map(v=>d[0][v]).sort((a,b)=>a-b)
    return mst(d,rest).cost + rootEdges[0] + rootEdges[1]
  }
  function shortcutEuler(n, edges) {
    const adj = Array.from({length:n},()=>[])
    edges.forEach(([a,b],id)=>{ adj[a].push([b,id]); adj[b].push([a,id]) })
    const used = new Uint8Array(edges.length), stack=[0], walk=[]
    while (stack.length) {
      const v=stack[stack.length-1]
      while (adj[v].length && used[adj[v][adj[v].length-1][1]]) adj[v].pop()
      if (!adj[v].length) { walk.push(stack.pop()); continue }
      const [w,id]=adj[v].pop()
      used[id]=1; stack.push(w)
    }
    const seen = new Set(), route=[]
    for (const v of walk.reverse()) if (!seen.has(v)) { seen.add(v); route.push(v) }
    if (route.length!==n) throw Error('Invalid Euler walk')
    return route
  }
  function matching(d, odd) {
    const memo = new Map([[0,{cost:0,edges:[]}]])
    function solve(mask) {
      if (memo.has(mask)) return memo.get(mask)
      let i=0
      while (!(mask & (1<<i))) i++
      let best={cost:Infinity,edges:[]}
      for (let j=i+1;j<odd.length;j++) if (mask & (1<<j)) {
        const sub=solve(mask ^ (1<<i) ^ (1<<j)), cost=d[odd[i]][odd[j]]+sub.cost
        if (cost<best.cost) best={cost,edges:[[odd[i],odd[j]],...sub.edges]}
      }
      memo.set(mask,best); return best
    }
    return solve((1<<odd.length)-1).edges
  }
  function treeTour(d, christofides) {
    const n=d.length, tree=mst(d,d.map((_,i)=>i)).edges
    if (!christofides) {
      const adj=Array.from({length:n},()=>[])
      for (const [a,b] of tree) {adj[a].push(b); adj[b].push(a)}
      const route=[], seen=new Set()
      function visit(v) { seen.add(v); route.push(v); for(const w of adj[v]) if(!seen.has(w)) visit(w) }
      visit(0); return route
    }
    const degree=new Array(n).fill(0)
    for(const [a,b] of tree) {degree[a]++; degree[b]++}
    const odd=degree.map((v,i)=>v%2?i:-1).filter(i=>i>=0)
    return shortcutEuler(n, tree.concat(matching(d,odd)))
  }
  // Exhaustive subset dynamic programming. States end at j after visiting mask.
  function exactTsp(d) {
    const n=d.length, m=n-1
    if (n<3 || n>14) throw Error('Exact TSP supports 3 to 14 cities')
    const size=1<<m, dp=new Float64Array(size*m), prev=new Int16Array(size*m)
    dp.fill(Infinity); prev.fill(-1)
    for(let mask=1;mask<size;mask++) for(let j=0;j<m;j++) if(mask & (1<<j)) {
      const before=mask ^ (1<<j), pos=mask*m+j
      if(!before) {dp[pos]=d[0][j+1]; continue}
      for(let k=0;k<m;k++) if(before & (1<<k)) {
        const c=dp[before*m+k]+d[k+1][j+1]
        if(c<dp[pos]) {dp[pos]=c; prev[pos]=k}
      }
    }
    let best=Infinity, end=-1
    for(let j=0;j<m;j++) {
      const c=dp[(size-1)*m+j]+d[j+1][0]
      if(c<best) {best=c; end=j}
    }
    const reverse=[]
    let mask=size-1
    while(end>=0) {
      reverse.push(end+1)
      const next=prev[mask*m+end]
      mask ^= 1<<end; end=next
    }
    const route=[0,...reverse.reverse()]
    if(tourCost(route,d)!==best) throw Error('TSP reconstruction failed')
    return {route, score:best}
  }
  function tspBench(instance, withExact = true) {
    const {d}=instance
    const n=d.length
    const candidates=[
      ['Nearest neighbor',()=>nearest(d),'Visit the closest unvisited city from city 1.'],
      ['Nearest neighbor + 2-opt',()=>twoOpt(nearest(d),d),'Improve one nearest-neighbor tour by reversing segments.'],
      ['Multi-start + 2-opt',()=>{
        let best=null, cost=Infinity
        for(let s=0;s<n;s++) {
          const r=twoOpt(nearest(d,s),d), c=tourCost(r,d)
          if(c<cost) {best=r; cost=c}
        }
        return best
      },'Try every starting city and keep the best 2-opt result.'],
      ['Double tree',()=>treeTour(d,false),'Traverse a minimum spanning tree and shortcut repeats. At most 2× optimum for metric costs.'],
      ['Christofides',()=>treeTour(d,true),'Combine a minimum spanning tree with minimum-weight matching, then shortcut. At most 1.5× optimum for metric costs.']
    ]
    const rows=candidates.map(([name,run,note])=>{
      const route=run()
      return {name, note, route, score:tourCost(route,d)}
    })
    return {problem:'TSP', direction:'min', bound:oneTreeBound(d), exact:withExact?exactTsp(d):null, rows}
  }
  function knapsack(seed, n=18, capacity=45) {
    const rnd=random(seed)
    const items=Array.from({length:n},()=>({weight:2+Math.floor(rnd()*14), value:5+Math.floor(rnd()*46)}))
    return {items, capacity}
  }
  function packScore(pick, items) {
    return {weight:pick.reduce((a,i)=>a+items[i].weight,0), score:pick.reduce((a,i)=>a+items[i].value,0)}
  }
  function greedyPack(items, capacity, order) {
    let weight=0
    const pick=[]
    for(const i of order) if(weight+items[i].weight<=capacity) {pick.push(i); weight+=items[i].weight}
    return {pick,...packScore(pick,items)}
  }
  function ratioOrder(items) {
    return items.map((_,i)=>i).sort((a,b)=>items[b].value*items[a].weight-items[a].value*items[b].weight || a-b)
  }
  function fractionalBound(items, capacity) {
    let value=0, left=capacity
    for(const i of ratioOrder(items)) {
      const {weight,value:v}=items[i]
      if(weight<=left) {value+=v; left-=weight}
      else {
        // Integer arithmetic avoids rounding a true upper bound downward.
        return value + Math.floor(left*v/weight)
      }
    }
    return value
  }
  function exactPack(items, capacity) {
    const dp=Array.from({length:items.length+1},()=>new Float64Array(capacity+1))
    for(let i=1;i<=items.length;i++) {
      const {weight:w,value:v}=items[i-1]
      for(let c=0;c<=capacity;c++) dp[i][c]=w<=c?Math.max(dp[i-1][c],v+dp[i-1][c-w]):dp[i-1][c]
    }
    const pick=[]
    let c=capacity
    for(let i=items.length;i>0;i--) if(dp[i][c]!==dp[i-1][c]) {
      pick.push(i-1); c-=items[i-1].weight
    }
    pick.reverse()
    return {pick,...packScore(pick,items)}
  }
  function packBench(instance, withExact = true) {
    const {items,capacity}=instance, indices=items.map((_,i)=>i)
    const orders=[
      ['Value per weight',ratioOrder(items),'Take items in descending value per unit weight.'],
      ['Highest value',indices.slice().sort((a,b)=>items[b].value-items[a].value || a-b),'Take the highest-value items that fit.'],
      ['Lightest first',indices.slice().sort((a,b)=>items[a].weight-items[b].weight || a-b),'Take the lightest items that fit.']
    ]
    const rows=orders.map(([name,order,note])=>({name,note,...greedyPack(items,capacity,order)}))
    const single=items.map((v,i)=>({i,...v})).filter(v=>v.weight<=capacity).sort((a,b)=>b.value-a.value || a.i-b.i)[0]
    const ratio=rows[0], bestSingle=single?{pick:[single.i],score:single.value,weight:single.weight}:{pick:[],score:0,weight:0}
    rows.push({name:'Best of ratio or single',note:'Keep the better of ratio greedy and the highest-value feasible single item.',...(bestSingle.score>ratio.score?bestSingle:{pick:ratio.pick.slice(),score:ratio.score,weight:ratio.weight})})
    return {problem:'Knapsack',direction:'max',bound:fractionalBound(items,capacity),exact:withExact?exactPack(items,capacity):null,rows}
  }
  function ranked(bench) {
    const sign=bench.direction==='min'?1:-1
    const rows=bench.rows.slice().sort((a,b)=>sign*(a.score-b.score))
    return rows.map((r,i)=>({...r,rank:1+rows.findIndex(v=>v.score===r.score)}))
  }
  function status(bench, row) {
    if (bench.exact) return row.score===bench.exact.score?'Proven optimal':'Not optimal'
    if (bench.rows.some(r=>r.score===bench.bound)) return row.score===bench.bound?'Proven optimal':'Not optimal'
    const better=bench.rows.some(r=>bench.direction==='min'?r.score<row.score:r.score>row.score)
    return better?'Not optimal':'Best found · uncertified'
  }
  function gap(bench,row) {
    return bench.direction==='min'?row.score-bench.bound:bench.bound-row.score
  }
  function study(problem, settings, count=20) {
    if(!Number.isInteger(count) || count<1 || count>100) throw Error('Use 1–100 instances')
    const samples=[], stats=new Map()
    for(let i=0;i<count;i++) {
      const seed=(settings.seed+i)>>>0
      const instance=problem==='TSP'?cities(settings.size,seed,settings.layout):knapsack(seed,settings.size,settings.capacity)
      const bench=problem==='TSP'?tspBench(instance,true):packBench(instance,true)
      const optimum=bench.exact.score, best=ranked(bench)[0].score
      samples.push({seed,optimum,scores:bench.rows.map(({name,score})=>({name,score}))})
      for(const row of bench.rows) {
        const loss=bench.direction==='min'?row.score-optimum:optimum-row.score
        const regret=optimum===0?0:loss/optimum
        const s=stats.get(row.name)||{name:row.name,total:0,worst:0,wins:0,optimal:0}
        s.total+=regret; s.worst=Math.max(s.worst,regret)
        if(row.score===best) s.wins++
        if(row.score===optimum) s.optimal++
        stats.set(row.name,s)
      }
    }
    const rows=[...stats.values()].map(({total,...s})=>({...s,mean:total/count}))
      .sort((a,b)=>a.mean-b.mean || a.worst-b.worst || a.name.localeCompare(b.name))
    return {problem,settings:{...settings},count,rows,samples}
  }
  // Custom instances have bounded integer costs so comparisons and bounds are exact.
  function custom(problem, input) {
    const integer=(v,lo,hi)=>Number.isSafeInteger(v) && v>=lo && v<=hi
    if(!input || typeof input!=='object') throw Error('Expected a JSON object')
    if(problem==='TSP') {
      if(Array.isArray(input.points) && !input.d) {
        const points=input.points, n=points.length
        if(n<3 || n>14 || !points.every(p=>Array.isArray(p)&&p.length===2&&p.every(v=>integer(v,0,1000))))
          throw Error('Use 3–14 distinct [x,y] integer points from 0 to 1000')
        if(new Set(points.map(p=>p.join(','))).size!==n) throw Error('Points must be distinct')
        return {points,d:pointDistances(points)}
      }
      const d=input.d, n=Array.isArray(d)?d.length:0
      if(n<3 || n>14 || !d.every((r,i)=>Array.isArray(r)&&r.length===n&&r.every((v,j)=>integer(v,i===j?0:1,i===j?0:1000000))))
        throw Error('Use a 3–14 square integer matrix with zero diagonal and positive edges')
      for(let i=0;i<n;i++) for(let j=0;j<n;j++) {
        if(d[i][j]!==d[j][i]) throw Error('Distances must be symmetric')
        for(let k=0;k<n;k++) if(d[i][j]>d[i][k]+d[k][j]) throw Error('Distances must satisfy the triangle inequality')
      }
      // Matrix-only layouts are schematic and are identified as such in the UI.
      const supplied=input.points
      if(supplied && (!Array.isArray(supplied) || supplied.length!==n || !supplied.every(p=>Array.isArray(p)&&p.length===2&&p.every(v=>integer(v,0,1000)))))
        throw Error('Optional display points must match the matrix size and use integers from 0 to 1000')
      const points=supplied || Array.from({length:n},(_,i)=>[Math.round(500+400*Math.cos(2*Math.PI*i/n)),Math.round(500+400*Math.sin(2*Math.PI*i/n))])
      const geometric=supplied && pointDistances(points).every((r,i)=>r.every((v,j)=>v===d[i][j]))
      return {points,d,schematic:!geometric}
    }
    const {items,capacity}=input
    if(!integer(capacity,1,2000) || !Array.isArray(items) || items.length<1 || items.length>80 ||
      !items.every(v=>v && integer(v.weight,1,1000000) && integer(v.value,1,1000000)))
      throw Error('Use 1–80 items with positive integer weight and value, and capacity 1–2000')
    return {items:items.map(({weight,value})=>({weight,value})),capacity}
  }
  return {random,cities,tourCost,nearest,twoOpt,mst,oneTreeBound,exactTsp,tspBench,knapsack,packScore,greedyPack,fractionalBound,exactPack,packBench,ranked,status,gap,study,custom}
})()
if(typeof module!=='undefined' && module.exports) module.exports=StrategyLab
