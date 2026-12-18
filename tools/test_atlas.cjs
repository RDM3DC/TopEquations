// Run from repository root with node tools/test_atlas.cjs
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('docs/atlas.html','utf8')
function element(){
 return {selectedIndex:0,querySelector(){},value:'',children:[],append(e){this.children.push(e)},replaceChildren(){this.children=[]},setAttribute(){},scrollIntoView(){}}
}
const document={createElement:element,getElementById:element}
eval(html.split('<script>')[1].split('</script>')[0]+ `
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length)
for(const [name,,deps] of rows){
 assert(deps.every(d=>rows.some(r=>r[0]===d)))
 assert(!walk(name).includes(name))
}
assert.equal(rows.length,100)
assert.equal(new Set(rows.map(r=>r[1])).size,7)
assert.equal(walk('Derivative').filter(n=>n==='Integration by parts').length,1)
assert(reach('Derivative').includes('Laplacian trace identity'))
assert.equal(users('Circle').length,4)
for(const [name,type] of rows){
  kind.value=type
  for(const m of [0,1,2]){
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
panel.children[4].children[1].children[0].onclick()
assert.equal(panel.children[1].textContent,'Plane')
query.value='no match'
render()
assert.equal(board.children.length,0)
console.log(rows.length,rows.reduce((n,r)=>n+r[2].length,0))
console.log(rows.map(([n])=>[n,walk(n).length,reach(n).length]).sort((a,b)=>b[1]-a[1]).slice(0,5))
`)
