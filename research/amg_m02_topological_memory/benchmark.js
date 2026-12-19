function experiment(){
  "use strict";
  const q=255, seeds=[171,172,173,174], sizes=[32,256,1024], steps=8;
  const choose=(n,k)=>{if(k<0||k>n)return 0n;k=Math.min(k,n-k);let c=1n;for(let i=1;i<=k;i++)c=c*BigInt(n-k+i)/BigInt(i);return c;};
  const bytesFor=c=>c<=1n?0:Math.ceil((c-1n).toString(2).length/8);
  const bitsFor=c=>c<=1n?0:(c-1n).toString(2).length;
  const capacity=(m,k)=>choose(m,k)*254n**BigInt(k);
  function rank(m,idx){let r=0n,j=0,k=idx.length,c=choose(m,k);for(let i=0;i<m&&k;i++){const z=c*BigInt(m-i-k)/BigInt(m-i);if(idx[j]===i){r+=z;c-=z;j++;k--;}else c=z;}return r;}
  function unrank(m,k,r){let c=choose(m,k),idx=[];for(let i=0;i<m&&k;i++){const z=c*BigInt(m-i-k)/BigInt(m-i);if(r>=z){r-=z;c-=z;idx.push(i);k--;}else c=z;}if(k||r!==0n)throw Error("bad rank");return idx;}
  const reflect=a=>Uint8Array.from(a,(v,i)=>i%3===1?254-v:v);
  const equal=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
  const mod=x=>(x+255)%255;
  function encode(prev,next){
    const m=prev.length,idx=[],delta=[];
    for(let i=0;i<m;i++){const d=mod(next[i]-prev[i]);if(d){idx.push(i);delta.push(d);}}
    const k=idx.length,c=capacity(m,k),n=bytesFor(c);
    if(3+n>=m+1){let out=new Uint8Array(m+1);out.set(next,1);return {out,k,bound:bitsFor(c),sparse:false};}
    let v=0n;for(const d of delta)v=v*254n+BigInt(d-1);
    v+=rank(m,idx)*254n**BigInt(k);
    let out=new Uint8Array(3+n);out[0]=1;out[1]=k>>8;out[2]=k&255;
    for(let i=out.length-1;i>=3;i--){out[i]=Number(v&255n);v>>=8n;}
    if(v)throw Error("overflow");
    return {out,k,bound:bitsFor(c),sparse:true};
  }
  function decode(prev,out){
    if(out[0]===0)return out.slice(1);
    const m=prev.length,k=out[1]*256+out[2];let v=0n;
    for(let i=3;i<out.length;i++)v=(v<<8n)+BigInt(out[i]);
    if(v>=capacity(m,k))throw Error("invalid record");
    let d=Array(k);for(let i=k-1;i>=0;i--){d[i]=Number(v%254n)+1;v/=254n;}
    const ix=unrank(m,k,v),next=prev.slice();ix.forEach((i,j)=>next[i]=mod(next[i]+d[j]));return next;
  }
  function rng(seed){let x=seed>>>0;return n=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)%n;};}
  let exhaustive=0;
  for(let m=1;m<=10;m++)for(let mask=0;mask<(1<<m);mask++){const ix=Array.from({length:m},(_,i)=>i).filter(i=>mask&(1<<i));if(String(unrank(m,ix.length,rank(m,ix)))!==String(ix))throw Error("rank roundtrip");exhaustive++;}
  let records=[], exact=0, boundChecks=0, matched=0, rawFallback=0;
  for(const sites of sizes)for(const regime of ["transport_only","sparse_1pct","independent"])for(const seed of seeds){
    const m=sites*3,rand=rng(seed+sites),anchor=Uint8Array.from({length:m},()=>rand(q));
    let prev=anchor,identity=anchor,aware=anchor,canonical=anchor, row={sites,regime,seed,raw:m,ordinary:m,topology:m,canonical:m,conditional_payload_bits:0,conditional_lower_bits:0,topology_raw_fallbacks:0};
    for(let step=1;step<=steps;step++){
      let next=reflect(prev);
      if(regime==="independent")next=Uint8Array.from({length:m},()=>rand(q));
      if(regime==="sparse_1pct"){
        let k=Math.max(1,Math.round(m*.01)),ix=new Set();while(ix.size<k)ix.add(rand(m));
        for(const i of ix)next[i]=mod(next[i]+1+rand(254));
      }
      const e0=encode(identity,next);identity=decode(identity,e0.out);
      const e1=encode(reflect(aware),next);aware=decode(reflect(aware),e1.out);
      const norm=step%2?reflect(next):next;
      const e2=encode(canonical,norm);canonical=decode(canonical,e2.out);
      const restored=step%2?reflect(canonical):canonical;
      for(const x of [identity,aware,restored]){if(!equal(x,next))throw Error("exact reconstruction");exact++;}
      if(e1.out.length!==e2.out.length)throw Error("matched canonical control");matched++;
      if(e1.sparse){let bits=(e1.out.length-3)*8;if(bits<e1.bound||bits-e1.bound>7)throw Error("conditional bound");boundChecks++;row.conditional_payload_bits+=bits;row.conditional_lower_bits+=e1.bound;}
      else{row.topology_raw_fallbacks++;rawFallback++;}
      row.raw+=m;row.ordinary+=e0.out.length;row.topology+=e1.out.length;row.canonical+=e2.out.length;prev=next;
    }
    records.push(row);
  }
  let totals=[];
  for(const sites of sizes)for(const regime of ["transport_only","sparse_1pct","independent"]){
    const rows=records.filter(r=>r.sites===sites&&r.regime===regime),out={sites,regime};
    for(const key of ["raw","ordinary","topology","canonical","conditional_payload_bits","conditional_lower_bits","topology_raw_fallbacks"])out[key]=rows.reduce((a,r)=>a+r[key],0);
    totals.push(out);
  }
  return {schema:1,q,seeds,sizes,steps,streams:records.length,transitions:records.length*steps,exact_decodes:exact,exhaustive_subset_checks:exhaustive,conditional_bound_checks:boundChecks,canonical_equal_size_checks:matched,topology_raw_fallbacks:rawFallback,totals,records,novelty:"FAIL: conventional frame normalization and the same enumerative delta coder match every size."};
}
console.log(JSON.stringify(experiment(), null, 2));
