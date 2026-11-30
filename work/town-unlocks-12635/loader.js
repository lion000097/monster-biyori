const bank='town-unlocks-1.26.35.js',url='https://lion000097.github.io/monster-biyori/releases/1.26.35/'+bank;
const key='monsterBiyori:'+bank;
const encoder=new TextEncoder();
async function hash35(bytes){
 const result=await crypto.subtle.digest('SHA-256',bytes);
 return Array.from(new Uint8Array(result),x=>x.toString(16).padStart(2,'0')).join('');
}
async function valid35(s){return typeof s==='string'&&s.length&&await hash35(encoder.encode(s))==='BANK_HASH'}
const decode35=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
let html;
try{
 let data,cache;
 try{cache=await caches.open('monster-biyori-launcher-data');data=await (await cache.match(url))?.text()}catch{}
 if(!await valid35(data)){try{data=localStorage.getItem(key)}catch{}}
 if(!await valid35(data)){
  data=await new Promise(resolve=>{
   const el=document.createElement('script');
   el.onload=el.onerror=()=>{el.remove();resolve(globalThis.biyoriTownArt35);delete globalThis.biyoriTownArt35};
   el.src=bank;document.head.append(el);
  });
  if(!await valid35(data)){
   const res=await fetch(url,{credentials:'omit'});if(!res.ok)throw Error();
   const raw=await res.text(),prefix='globalThis.biyoriTownArt35=';
   if(!raw.startsWith(prefix)||!raw.endsWith(';\n'))throw Error();
   data=JSON.parse(raw.slice(prefix.length,-2));if(!await valid35(data))throw Error();
  }
  try{if(!cache)throw Error();await cache.put(url,new Response(data))}catch{try{localStorage.setItem(key,data)}catch{}}
 }
 const base=encoder.encode(decoded),text=new TextDecoder();
 const ops=JSON.parse(text.decode(window.fzstd.decompress(decode35(data))));
 const chunks=ops.map(op=>Array.isArray(op)?base.subarray(op[0],op[1]):decode35(op));
 const joined=new Uint8Array(chunks.reduce((n,part)=>n+part.length,0));
 let pos=0;for(const chunk of chunks){joined.set(chunk,pos);pos+=chunk.length}
 if(await hash35(joined)!=='BODY_HASH')throw Error();
 html=text.decode(joined);
}catch{document.body.textContent='建物データを開けませんでした。通信できる状態で開き直すか、配布ZIPを展開して game.html を開いてね。';return}
