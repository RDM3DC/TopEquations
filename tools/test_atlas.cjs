// Run from repository root with node tools/test_atlas.cjs
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('docs/atlas.html','utf8')
function element(){
 return {selectedIndex:0,querySelector(){},value:'',children:[],append(e){this.children.push(e)},replaceChildren(){this.children=[]},setAttribute(){},scrollIntoView(){}}
}
const document={createElement:element,getElementById:element}
eval(require('node:fs').readFileSync('docs/atlas-data.js','utf8')+'\n'+html.split('<script>')[1].split('</script>')[0]+ `
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length)
for(const [name,,deps] of rows){
 assert(deps.every(d=>rows.some(r=>r[0]===d)))
 assert(!walk(name).includes(name))
}
assert.equal(rows.length,500)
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
metric.selectedIndex=5
field.value='Surveying'
render()
assert.equal(board.children.length,20)
field.value=''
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
console.log([...impact].map(([n,a])=>[n,a.length]).sort((a,b)=>b[1]-a[1]).slice(0,5))
console.log(rows.length,rows.reduce((n,r)=>n+r[2].length,0))
console.log(rows.map(([n])=>[n,walk(n).length,reach(n).length]).sort((a,b)=>b[1]-a[1]).slice(0,5))
`)
