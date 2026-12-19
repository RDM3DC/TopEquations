// Run from repository root. Enumerate every labeled simple graph of order seven.
const fs=require('node:fs')
const source=fs.readFileSync('docs/atlas.html','utf8')
const engine=source.slice(source.indexOf('const traits='),source.indexOf('function drawWitness'))
Function(engine+'\n'+String.raw`
const survivors=generateBounds(6).claims.filter(c=>!c.witness)
const failures=survivors.map(()=>0)
for(let mask=0;mask<2**21;mask++){
  const {values}=graphStats(7,mask)
  survivors.forEach(({a,b,offset},i)=>{
    if(values[a]>values[b]+offset)failures[i]++
  })
}
console.log({graphs:2**21,failures})
if(survivors.length!==11||failures.some(Boolean))throw Error('Unexpected result')
`)()
