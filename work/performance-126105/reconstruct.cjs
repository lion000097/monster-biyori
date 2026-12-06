const fs=require('node:fs'),vm=require('node:vm'),{webcrypto,createHash}=require('node:crypto'),assert=require('node:assert/strict');
const [oldPath,bankPath,resultPath]=process.argv.slice(2);
const old=fs.readFileSync(oldPath),bank=fs.readFileSync(bankPath,'utf8');
const sha=x=>createHash('sha256').update(x).digest('hex');
assert.equal(sha(bank),'2e93be5de40a4e1951f2b6ab119760230416d29b5fca9e6a8584197d354b14fa');
const bankData=JSON.parse(bank.trim().slice('globalThis.biyoriTownArt35='.length,-1));
let result;
const box={crypto:webcrypto,TextEncoder,TextDecoder,atob,Response,console,document:{body:{},open(){},write(html){result=html;},close(){}},
 fetch:async url=>{
  const p=new URL(url).pathname.replace('/monster-biyori/','');
  assert(/^releases\/1\.26\.10[23]\//.test(p));
  return new Response(p==='releases/1.26.102/launcher-game.html'?old:fs.readFileSync(p));
 },
 caches:{open:async()=>({match:async url=>url.endsWith('/town-unlocks-1.26.94.js')?new Response(bankData):null,put:async()=>{}})}};
box.window=box.self=box;vm.createContext(box);
(async()=>{
 const loader=fs.readFileSync('game.html','utf8');
 await vm.runInContext(loader.match(/<script>([\s\S]*?)<\/script>/)[1],box);
 assert(result,box.document.body.textContent);
 assert.equal(sha(result),'c028ad59489147170d72563b565326f6c6463523b8d9652afd6a550f6cf826c0');
 assert.equal(fs.readFileSync('releases/1.26.105/launcher-game.html','utf8'),loader);
 assert.equal(JSON.parse(fs.readFileSync('latest.json','utf8')).sha256,sha(loader));
 fs.writeFileSync(resultPath,result);
})();
