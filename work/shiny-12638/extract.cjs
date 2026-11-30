// Export the original, fully rendered native cells directly from this release's
// browser game. The exporter is injected into an in-memory build-only copy.
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const os = require('node:os');
const {spawn} = require('node:child_process');
const [gameFile, output, browserProgram] = process.argv.slice(2);
const rows = JSON.parse(fs.readFileSync(path.join(__dirname,'roster.json'),'utf8'));
const page = fs.readFileSync(gameFile,'utf8');
const end = '\n})();\n</script>\n</body>';
if(!page.includes(end) || page.indexOf(end)!==page.lastIndexOf(end))throw Error('Unknown game script');
const capture = `
(async () => {
  try {
    for(let n=0; !(colorIndices && lionReady && SPECIES.length===127) && n<600; n++)
      await new Promise(resolve=>setTimeout(resolve,50));
    if(!colorIndices || !lionReady || SPECIES.length!==127)throw Error('Catalogue unavailable');
    state.speed=1;
    for(let kind=0;kind<SPECIES.length;kind++){
      const monster={kind,shiny:false},asset=townMotionAsset(monster),side=asset.side;
      const data=new Uint8Array(13*side*side*4);
      const copy=(sprite,i)=>{
        if(sprite.width!==side||sprite.height!==side)throw Error('Mismatch '+kind);
        data.set(sprite.getContext('2d').getImageData(0,0,side,side).data,i*side*side*4);
      };
      copy(spriteMonsterHD(kind,false),0);
      for(let facing=0;facing<4;facing++)for(let frame=0;frame<3;frame++)
        copy(townMotionArt(monster,asset,{facing,frame}),1+facing*3+frame);
      const res=await fetch('/cell/'+kind,{method:'POST',body:data});
      if(!res.ok)throw Error('Could not save cell '+kind);
    }
    await fetch('/complete',{method:'POST'});
  }catch(e){await fetch('/error',{method:'POST',body:String(e)});}
})();`;
const html=Buffer.from(page.replace(end,()=>capture+end));
async function run(){
 fs.mkdirSync(output,{recursive:true});
 let settle,reject;const complete=new Promise((yes,no)=>{settle=yes;reject=no});
 const saved=new Set();
 const server=http.createServer(async(req,res)=>{
  try{
   if(req.url==='/game.html'&&req.method==='GET'){
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});res.end(html);return;
   }
   if(req.method!=='POST'){res.writeHead(404);res.end();return;}
   if(req.url==='/complete' && saved.size===rows.length){res.end('ok');settle();return;}
   if(req.url==='/error'){let msg='';for await(const b of req)msg+=b;throw Error(msg);}
   const match=/^\/cell\/(\d+)$/.exec(req.url);
   if(!match||!rows[Number(match[1])])throw Error('Unexpected cell');
   const k=Number(match[1]),length=rows[k].side**2*4*13;
   const chunks=[];let count=0;
   for await(const block of req){count+=block.length;if(count>length)throw Error('Cell too large');chunks.push(block);}
   if(count!==length||saved.has(k))throw Error('Duplicate or incomplete cell '+k);
   fs.writeFileSync(path.join(output,String(k).padStart(3,'0')+'.rgba'),Buffer.concat(chunks));saved.add(k);res.end('ok');
  }catch(e){res.writeHead(500);res.end('error');reject(e);}
 });
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 const profile=fs.mkdtempSync(path.join(os.tmpdir(),'biyori-capture-'));
 const chrome=spawn(browserProgram,['--headless','--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disable-background-networking','--no-first-run','--user-data-dir='+profile,'http://127.0.0.1:'+server.address().port+'/game.html'],{stdio:'ignore'});
 chrome.on('error',reject);chrome.on('close',code=>{if(saved.size!==rows.length)reject(Error('Browser closed: '+code))});
 const timeout=setTimeout(()=>reject(Error('Timed out after '+saved.size+' species')),120000);
 try{await complete;}finally{clearTimeout(timeout);chrome.kill();server.closeAllConnections();server.close();await new Promise(r=>setTimeout(r,250));fs.rmSync(profile,{recursive:true,force:true,maxRetries:4,retryDelay:100});}
}
run().catch(e=>{console.error(e.message);process.exitCode=1});
