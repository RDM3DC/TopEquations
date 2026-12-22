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
// Exercise the Atlas bridge with the actual method registry and goal names.
const part=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)))
const panel=new Node('article')
panel.querySelector=()=>null
Node.prototype.scrollIntoView=function(){}
const controls={strategies17:{},goals15:{},order15:{onchange(){}}}
const read=document.getElementById
document.getElementById=id=>controls[id]||read(id)
Object.assign(context,{window:{chooseGoal18:id=>context.goal=id},panel,field:{},query:{},kind:{},showAtlasSelection:t=>context.topic=t,render:t=>context.topic=t})
vm.runInContext(fs.readFileSync('docs/atlas-data.js','utf8')+'\n'+part('const goals15=','// Links are undirected')+part('function strategyLinks18()', 'function render(selected)')+';this.registry=strategyLinks18();this.names=atlasRows.map(r=>r[0]);this.goals=goals15',context)
vm.runInContext('launchStrategyLab()',context)
for(const r of context.registry){
 assert(context.names.includes(r[3]),r[3])
 assert(context.goals[r[5][0]])
 context.window.openStrategy18(r)
 assert(get('Detail').text().includes(r[1]==='__exact'?'Exact solver':r[1]))
 const buttons=get('Links').children.filter(n=>n.tag==='button')
 assert(buttons.length>=3)
 buttons[0].click(); assert.equal(context.topic,r[3])
 buttons[1].click(); assert.equal(context.goal,r[5][0])
 buttons[2].click()
}
console.log('All 11 strategy connections passed.')
