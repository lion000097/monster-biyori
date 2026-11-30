"""Check the native pictures through the released browser and launcher entry points."""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from build import APPROVED_RGBA,NORMAL_RGBA,VERSION,BANK

def probe(compact):
    species,state=('J','Se') if compact else ('SPECIES','state')
    return """
window.releaseArt={
 ready:()=>SPECS.every((sp,k)=>!!townMotionAsset({kind:k})),
 async digest(shiny){
  STATE.speed=1;
  const size=SPECS.reduce((n,s,k)=>n+townMotionAsset({kind:k}).side**2*4*13,0);
  const result=new Uint8Array(size);let offset=0;
  function add(canvas){const p=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;result.set(p,offset);offset+=p.length}
  SPECS.forEach((s,kind)=>{const m={kind,shiny},asset=townMotionAsset(m);
    add(spriteMonsterHD(kind,shiny));
    for(let facing=0;facing<4;facing++)for(let frame=0;frame<3;frame++)add(townMotionArt(m,asset,{facing,frame}));
  });
  return [GAME_APP_VERSION,SPECS.length,Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',result)),v=>v.toString(16).padStart(2,'0')).join('')];
 }
};""".replace('SPECS',species).replace('STATE',state)

def collect(page,shiny,expect):
    page.wait_for_function('window.releaseArt && releaseArt.ready()',timeout=75000)
    assert page.evaluate('s=>releaseArt.digest(s)',shiny)==[VERSION,127,expect]
    assert VERSION in page.title()

def check(out,zip_path,chrome):
    release=out/'releases'/VERSION
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
        b=pw.chromium.launch(executable_path=chrome,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True)
        page=ctx.new_page()
        html=(out/'game.html').read_text();end='\n})();\n</script>\n</body>'
        assert html.count(end)==1
        page.route('https://art-release.local/game.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html.replace(end,probe(False)+end)))
        page.goto('https://art-release.local/game.html',wait_until='load',timeout=90000)
        collect(page,False,NORMAL_RGBA);collect(page,True,APPROVED_RGBA);ctx.close()
        # Use real bootstrap files. Only the game that the loader has already
        # authenticated receives the read-only pixel probe in the test context.
        site=Path(td)
        with ZipFile(zip_path) as z:
            for filename in z.namelist():
                if '/' not in filename and filename.endswith('.js') and not filename.startswith('town-unlocks-'):
                    (site/filename).write_bytes(z.read(filename))
        for source,name in [(release/'launcher-game.html','game.html'),(release/BANK,BANK)]:
            shutil.copyfile(source,site/name)
        ctx=b.new_context(offline=True,viewport={'width':390,'height':844})
        hook="""
Object.defineProperty(window,'caches',{configurable:true,value:{open:async()=>{throw Error('Exercise local launcher fallback')}}});
const original=Document.prototype.write;
Document.prototype.write=function(...a){
 for(let i=0;i<a.length;i++)if(typeof a[i]==='string'&&a[i].includes('function townMotionArt(e,t,scenic=null)')){
  const marker='})();</script>\\n</body>';
  if(a[i].split(marker).length!==2)throw Error('Unknown compact script');
  a[i]=a[i].replace(marker,()=>INJECT+marker);
 }
 return original.apply(this,a);
};""".replace('INJECT',json.dumps(probe(True)))
        ctx.add_init_script(hook);page=ctx.new_page();errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((site/'game.html').as_uri(),wait_until='load',timeout=90000)
        collect(page,True,APPROVED_RGBA)
        (site/BANK).rename(site/'bank-withheld-for-offline-check')
        page.reload(wait_until='load',timeout=90000);collect(page,True,APPROVED_RGBA)
        assert not errors,errors
        ctx.close();b.close()
    print('PASS v'+VERSION+': normal and approved browser pixels, all 1,651 launcher cells on first offline launch and cached offline reload.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--zip',required=True,type=Path);p.add_argument('--browser',default=shutil.which('google-chrome'))
    a=p.parse_args();check(a.out.resolve(),a.zip.resolve(),str(Path(a.browser).resolve()))
