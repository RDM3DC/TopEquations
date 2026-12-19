// Browser controls for the Strategy Lab.
function launchStrategyLab() {
  const $=id=>document.getElementById('strategy'+id), lab=StrategyLab
  const el=(tag,txt)=>{const node=document.createElement(tag); if(txt!==undefined) node.textContent=txt; return node}
  const ns='http://www.w3.org/2000/svg'
  let instance=null, bench=null, custom=null, selected='', source=null, studyResult=null, version=0
  let connections=()=>{}
  function setSizes() {
    const tsp=$('Problem').value==='TSP', size=$('Size')
    size.replaceChildren()
    for(const n of (tsp?[5,8,10,12,14]:[12,18,24,36])) {
      const opt=el('option',String(n)); opt.value=String(n); size.append(opt)
    }
    size.value=tsp?'12':'18'
    $('LayoutLabel').hidden=!tsp
    $('CapacityLabel').hidden=tsp
  }
  function readNumber(id,lo,hi) {
    const value=Number($(id).value)
    if($(id).value.trim()==='' || !Number.isSafeInteger(value) || value<lo || value>hi)
      throw Error('Enter a whole number from '+lo+' to '+hi+'.')
    return value
  }
  function run() {
    version++
    studyResult=null
    $('StudyExport').hidden=true
    $('StudyTable').replaceChildren()
    $('StudyMessage').textContent=''
    $('Study').disabled=true
    try {
      const problem=$('Problem').value
      if(custom) {instance=custom; source={type:'custom'}}
      else {
        const size=Number($('Size').value), seed=readNumber('Seed',0,4294967295)
        const layout=$('Layout').value
        const capacity=problem==='Knapsack'?readNumber('Capacity',1,2000):null
        instance=problem==='TSP'?lab.cities(size,seed,layout):lab.knapsack(seed,size,capacity)
        source={type:'generated',seed,size,layout:problem==='TSP'?layout:undefined,capacity}
      }
      bench=problem==='TSP'?lab.tspBench(instance,$('Exact').checked):lab.packBench(instance,$('Exact').checked)
      selected=lab.ranked(bench)[0].name
      $('Message').textContent=custom?'Custom instance loaded.':'Benchmark ready · '+(problem==='TSP'?instance.points.length+' cities':instance.items.length+' items')+' · seed '+source.seed
      $('Study').disabled=!!custom
      if(custom) $('StudyMessage').textContent='Studies use generated instances. Choose Next seed to return to generated data.'
      draw()
    } catch(err) {
      $('Message').textContent=err.message
    }
  }
  function active() {
    if(selected==='__exact') return {...bench.exact,name:'Exact solver',note:bench.problem==='TSP'?'Exhaustive subset dynamic programming.':'Exact capacity-based dynamic programming.'}
    return bench.rows.find(r=>r.name===selected)
  }
  function draw() {
    const ranked=lab.ranked(bench), verdict=$('Verdict'), body=$('Rows')
    const best=ranked[0], known=bench.exact?bench.exact.score:ranked.some(r=>r.score===bench.bound)?bench.bound:null
    const objective=bench.direction==='min'?'Minimize tour length':'Maximize value'
    verdict.replaceChildren()
    verdict.append(el('strong',objective+' · '+(bench.direction==='min'?'Lower':'Upper')+' bound '+bench.bound))
    verdict.append(el('p','Best found '+best.score+' · '+(known===null?'Optimality remains unproven.':'Optimal value '+known+'.')))
    if(bench.exact) {
      const inspect=el('button','Inspect exact solution')
      inspect.type='button'; inspect.onclick=()=>{selected='__exact'; draw()}
      verdict.append(inspect)
    } else if(known!==null) verdict.append(el('p','A feasible result meets the bound and certifies the optimum.'))
    body.replaceChildren()
    for(const row of ranked) {
      const tr=el('tr'), rank=el('td','#'+row.rank), name=el('td'), button=el('button',row.name)
      button.type='button'; button.setAttribute('aria-pressed',String(row.name===selected))
      button.onclick=()=>{selected=row.name; draw()}
      name.append(button)
      tr.append(rank,name,el('td',String(row.score)),el('td',String(lab.gap(bench,row))),el('td',lab.status(bench,row)))
      body.append(tr)
    }
    drawSelected(known)
    connections()
  }
  function svgElement(tag, attrs, txt) {
    const node=document.createElementNS(ns,tag)
    for(const [k,v] of Object.entries(attrs)) node.setAttribute(k,String(v))
    if(txt!==undefined) node.textContent=txt
    return node
  }
  function drawSelected(known) {
    const row=active(), picture=$('Picture'), detail=$('Detail')
    picture.replaceChildren(); detail.replaceChildren()
    detail.append(el('h3',row.name),el('p',row.note))
    detail.append(el('p','Score '+row.score+' · bound gap '+lab.gap(bench,row)))
    if(known!==null) {
      const difference=bench.direction==='min'?row.score-known:known-row.score
      detail.append(el('p',difference===0?'Proven optimal for this instance.':'Distance from optimum '+difference+' score units.'))
    } else detail.append(el('p',lab.status(bench,row)==='Not optimal'?
      'A better feasible result proves this one is not optimal.':'This result has no optimality certificate yet.'))
    if(bench.problem==='TSP') {
      const {points,schematic}=instance
      const svg=svgElement('svg',{viewBox:'0 0 440 440',role:'img','aria-label':'Selected traveling salesman tour'})
      const pos=points.map(([x,y])=>[25+x*.39,415-y*.39])
      const route=row.route.concat(row.route[0])
      svg.append(svgElement('polyline',{points:route.map(i=>pos[i].join(',')).join(' '),fill:'none',stroke:'#7ce3ca','stroke-width':2.5,'stroke-linejoin':'round'}))
      pos.forEach(([x,y],i)=>{
        svg.append(svgElement('circle',{cx:x,cy:y,r:5,fill:i===0?'#ffcf76':'#edf5fa',stroke:'#101925','stroke-width':1.5}))
        svg.append(svgElement('text',{x:x+8,y:y-7,fill:'#edf5fa','font-size':13},String(i+1)))
      })
      picture.append(svg)
      picture.append(el('p',schematic?'Schematic layout · edge costs come from the matrix.':'City coordinates · distances round up to whole units.'))
      detail.append(el('p','Tour '+route.map(i=>i+1).join(' → ')))
    } else {
      const chosen=new Set(row.pick)
      const table=el('table'), header=el('tr')
      for(const v of ['Item','Weight','Value','Chosen']) header.append(el('th',v))
      const head=el('thead'), body=el('tbody'); head.append(header); table.append(head,body)
      instance.items.forEach((item,i)=>{
        const tr=el('tr')
        for(const v of [i+1,item.weight,item.value,chosen.has(i)?'Yes':'—']) tr.append(el('td',String(v)))
        body.append(tr)
      })
      const progress=el('progress'); progress.max=instance.capacity; progress.value=row.weight
      progress.style.width='100%'
      picture.append(el('p','Capacity '+row.weight+' / '+instance.capacity),progress,table)
      detail.append(el('p','Selected items '+(row.pick.length?row.pick.map(i=>i+1).join(', '):'none')))
    }
  }
  function reset() {custom=null; run()}
  $('Problem').onchange=()=>{custom=null; setSizes(); run()}
  for(const id of ['Size','Layout','Capacity','Seed']) $(id).onchange=reset
  $('Exact').onchange=run
  $('Run').onclick=run
  $('Next').onclick=()=>{
    try {$('Seed').value=String((readNumber('Seed',0,4294967295)+1)>>>0); reset()}
    catch(err) {$('Message').textContent=err.message}
  }
  $('Edit').onclick=()=>{
    if(!instance) return
    $('Input').value=JSON.stringify(instance,null,2)
    $('Input').focus()
  }
  $('Load').onclick=()=>{
    try {
      let value=JSON.parse($('Input').value)
      if(value && value.instance) value=value.instance
      const parsed=lab.custom($('Problem').value,value)
      custom=parsed
      run()
    } catch(err) {$('Message').textContent='Could not load instance · '+err.message}
  }
  function save(result,filename) {
    const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}))
    const a=el('a'); a.href=url; a.download=filename
    document.body.append(a); a.click(); a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
  $('Export').onclick=()=>{
    if(!bench) return
    const result={format:'math-atlas-strategies-v1',problem:bench.problem,source,instance,benchmark:bench,
      ranking:lab.ranked(bench).map(r=>({...r,status:lab.status(bench,r),boundGap:lab.gap(bench,r)}))}
    save(result,'math-atlas-'+bench.problem.toLowerCase()+'-benchmark.json')
  }
  $('Study').onclick=()=>{
    if(!bench || custom) return
    const token=version, problem=bench.problem, settings={...source}
    $('Study').disabled=true
    $('StudyMessage').textContent='Running 20 exact comparisons…'
    setTimeout(()=>{
      if(token!==version) return
      try {
        studyResult=lab.study(problem,settings,20)
        const table=$('StudyTable'), head=el('thead'), hr=el('tr'), body=el('tbody')
        for(const title of ['Strategy','Mean gap','Worst gap','Wins¹','Optimal']) hr.append(el('th',title))
        head.append(hr)
        for(const r of studyResult.rows) {
          const tr=el('tr')
          for(const v of [r.name,(100*r.mean).toFixed(2)+'%',(100*r.worst).toFixed(2)+'%',r.wins+'/20',r.optimal+'/20']) tr.append(el('td',String(v)))
          body.append(tr)
        }
        table.replaceChildren(head,body)
        $('StudyMessage').textContent='Sorted by mean gap to optimum, then worst gap. ¹ Tied wins count for each strategy.'
        $('StudyExport').hidden=false
      } catch(err) {$('StudyMessage').textContent=err.message}
      $('Study').disabled=false
    },10)
  }
  $('StudyExport').onclick=()=>{
    if(studyResult) save({format:'math-atlas-strategy-study-v1',...studyResult},'math-atlas-'+studyResult.problem.toLowerCase()+'-study.json')
  }
  if(typeof window!=='undefined' && typeof strategyLinks18==='function'){
    const links=strategyLinks18(), cache={}
    const label=r=>r[0]+' · '+(r[1]==='__exact'?'Exact solver':r[1])
    function go(r){
      if(r[0]!==bench.problem){
        cache[bench.problem]={instance,source,custom,size:$('Size').value,seed:$('Seed').value}
        const old=cache[r[0]]
        $('Problem').value=r[0]
        setSizes()
        custom=old?.custom||null
        if(old){
          $('Size').value=old.size
          $('Seed').value=old.seed
          if(old.source.layout)$('Layout').value=old.source.layout
          if(old.source.capacity)$('Capacity').value=String(old.source.capacity)
        }
        run()
      }
      if(bench.problem!==r[0])return
      if(r[1]==='__exact'&&!bench.exact){$('Exact').checked=true; run()}
      selected=r[1]
      draw()
      document.getElementById('strategies17').open=true
      $('Detail').scrollIntoView({block:'center'})
    }
    window.openStrategy18=go
    connections=()=>{
      const box=$('Links'), current=links.find(r=>r[0]===bench.problem&&r[1]===selected)
      const [problem,name,family,topic,why,[id,proposal]]=current
      box.replaceChildren(el('small','Connections · '+family),el('h3',label(current)))
      function button(title,action){
        const b=el('button',title); b.type='button'; b.onclick=action; box.append(b)
      }
      button('Math · '+topic,()=>{
        field.value=query.value=''; kind.value='All'; showAtlasSelection(topic)
      })
      box.append(el('p',why))
      button('Proposed use · '+goals15[id][0],()=>{
        document.getElementById('goals15').open=true
        window.chooseGoal18(id)
      })
      box.append(el('p',proposal),el('strong','Related methods'))
      const group=el('div'); box.append(group)
      const related=links.filter(r=>r!==current&&(r[2]===family||
        (r[0]===problem&&(name==='__exact'||r[1]==='__exact'||r[5][0]===id||
        [name,r[1]].every(n=>['Value per weight','Best of ratio or single'].includes(n))))))
      for(const r of related){
        const why=r[2]===family?family:r[1]==='__exact'||name==='__exact'?'Exact comparison':
          r[5][0]===id?'Shared goal':'Uses ratio greedy'
        button(label(r)+' · '+why,()=>go(r))
      }
    }
    render(panel.querySelector('h2')?.textContent)
    document.getElementById('order15').onchange()
  }
  setSizes(); run()
}
if(typeof document!=='undefined') launchStrategyLab()
