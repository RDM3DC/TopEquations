// Dependency-free control wiring test. This uses a DOM stub, not a browser.
const assert=require('node:assert/strict')
const fs=require('node:fs'), vm=require('node:vm')
const html=fs.readFileSync('docs/atlas.html','utf8')
class Node {
  constructor(tag) {this.tag=tag; this.children=[]; this.attrs={}; this.style={}; this.value=''; this.textContent=''; this.checked=false}
  append(...nodes) {this.children.push(...nodes)}
  replaceChildren(...nodes) {this.children=nodes; this.textContent=''}
  setAttribute(k,v) {this.attrs[k]=v}
  focus() {}
  click() {if(this.onclick) this.onclick()}
  remove() {}
  text() {return this.textContent+' '+this.children.map(n=>n.text()).join(' ')}
}
const nodes=new Map()
for(const match of html.matchAll(/\bid="(strategy\w+)"/g)) {
  assert(!nodes.has(match[1]),'Duplicate ID '+match[1]); nodes.set(match[1],new Node('control'))
}
const get=id=>{assert(nodes.has('strategy'+id),'Missing control '+id); return nodes.get('strategy'+id)}
get('Problem').value='TSP'; get('Layout').value='random'; get('Seed').value='42'
get('Capacity').value='45'; get('Exact').checked=true
const document={getElementById:id=>{assert(nodes.has(id),'Unknown '+id); return nodes.get(id)},
  createElement:tag=>new Node(tag),createElementNS:(_,tag)=>new Node(tag),body:new Node('body')}
let saved
const context=vm.createContext({document,Blob,URL:{createObjectURL:b=>{saved=b; return 'blob:test'},revokeObjectURL(){}},
  setTimeout:f=>f(),console})
vm.runInContext(fs.readFileSync('docs/strategy-engine.js','utf8'),context)
vm.runInContext(fs.readFileSync('docs/strategy-ui.js','utf8'),context)
assert.equal(get('Rows').children.length,5)
assert.match(get('Verdict').text(),/Optimal value/)
get('Rows').children[1].children[1].children[0].click()
assert(get('Detail').text().includes(get('Rows').children[1].children[1].children[0].textContent))
get('Exact').checked=false; get('Exact').onchange()
assert(!get('Verdict').children.some(n=>n.textContent==='Inspect exact solution'))
get('Exact').checked=true; get('Exact').onchange()
get('Verdict').children.at(-1).click()
assert.match(get('Detail').text(),/Exact solver/)
get('Study').click()
assert.equal(get('StudyTable').children[1].children.length,5)
get('StudyExport').click(); assert(saved instanceof Blob)
get('Problem').value='Knapsack'; get('Problem').onchange()
assert.equal(get('Rows').children.length,4)
get('Input').value='{"capacity":10,"items":[{"weight":4,"value":8},{"weight":7,"value":12}]}'
get('Load').click()
assert.match(get('Verdict').text(),/Optimal value 12/)
assert.equal(get('Study').disabled,true)
get('Next').click()
assert.equal(get('Study').disabled,false)
get('Problem').value='TSP'; get('Problem').onchange()
get('Input').value='{"points":[[0,0],[3,0],[0,4]]}'
get('Load').click()
assert.match(get('Verdict').text(),/Optimal value 12/)
get('Export').click(); assert(saved instanceof Blob)
get('Input').value='bad json'; get('Load').click()
assert.match(get('Message').textContent,/Could not load/)
console.log('Strategy control wiring passed with a DOM stub.')
