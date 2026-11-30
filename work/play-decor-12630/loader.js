const bank='play-decor-1.26.30.js',cacheKey='monsterBiyori:'+bank;
const net='https://lion000097.github.io/monster-biyori/releases/1.26.30/'+bank;
async function valid(s){
 if(!s)return false;
 const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s));
 return [...new Uint8Array(hash)].map(x=>x.toString(16).padStart(2,'0')).join('')==='PATCH_HASH';
}
let html=decoded;
try{
 let data;try{data=localStorage.getItem(cacheKey)}catch{}
 if(!await valid(data)){
  const local=await new Promise(resolve=>{const el=document.createElement('script');el.onload=el.onerror=()=>{el.remove();resolve(globalThis.playDecorRelease)};el.src=bank;document.head.append(el)});
  data=local&&JSON.stringify(local);delete globalThis.playDecorRelease;
  if(!await valid(data)){
   const response=await fetch(net,{credentials:'omit'});if(!response.ok)throw Error();
   const raw=await response.text(),prefix='globalThis.playDecorRelease=';
   if(!raw.startsWith(prefix)||!raw.endsWith(';\n'))throw Error();
   data=raw.slice(prefix.length,-2);if(!await valid(data))throw Error();
  }
  try{localStorage.setItem(cacheKey,data)}catch{}
 }
 for(const [from,to] of JSON.parse(data)){if(!html.includes(from))throw Error();html=html.split(from).join(to)}
}catch{document.body.textContent='装飾データを読み込めませんでした。通信できる状態で開き直すか、配布ZIPを展開して game.html を開いてください。';return}
