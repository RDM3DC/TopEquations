// Run from repository root with node tools/test_atlas.cjs
const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('docs/atlas.html','utf8')
function element(){
 return {value:'',children:[],append(e){this.children.push(e)},replaceChildren(){this.children=[]},setAttribute(){},scrollIntoView(){}}
}
const document={createElement:element,getElementById:element}
eval(html.split('<script>')[1].split('</script>')[0]+ `
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length)
for(const [name,,deps] of rows){
 assert(deps.every(d=>rows.some(r=>r[0]===d)))
 assert(!reach(name).includes(name))
}
assert.equal(reach('Derivative').length,8)
kind.value='Theorem'
render()
assert.equal(board.children.length,9)
assert.equal(board.children[1].children[0].textContent,'#1')
metric.selectedIndex=1
kind.value='Operator'
query.value='derivative'
render()
assert.equal(board.children.length,1)
assert.equal(board.children[0].children[2].textContent,3)
panel.children.find(e=>e.onclick).onclick()
assert.equal(kind.value,'Symbol')
assert.equal(board.children.length,4)
console.log(rows.length,rows.reduce((n,r)=>n+r[2].length,0))
`)
