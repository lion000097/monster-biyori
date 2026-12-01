"""Observe pixels on the same DOM mutations as the display refresh, at phone and PC widths."""
import json, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
FIXTURE=ROOT/'work/bridge-controls-12644/bridge-save.json'
SAVE='monster_biyori_guarded_save_v1'
def count_blanks(p):
    p.evaluate("""() => {
      const panel=document.querySelector('#tabBody');
      const arts=()=>Array.from(panel.querySelectorAll('.build-option canvas[data-facility-art]')).slice(0,1);
      function ready(el) {
        return el.getContext('2d').getImageData(0,0,el.width,el.height).data.some((v,i)=>i%4===3&&v);
      }
      window.__refreshSamples=[];
      new MutationObserver(()=>{
        const nodes=arts();
        if(nodes.length===1)__refreshSamples.push(nodes.map(ready));
      }).observe(panel,{childList:true,subtree:true});
    }""")
    p.wait_for_function("window.__refreshSamples.length>=2",timeout=12000)
    p.wait_for_timeout(1300)
    return p.evaluate("() => window.__refreshSamples")
def page(engine,pw,file,mobile):
    fix=json.loads(FIXTURE.read_text());fix.update(speed=4,starterGuide='done')
    ctx=engine.new_context(**(pw.devices['iPhone 12 Pro'] if mobile else {'viewport':{'width':1370,'height':920}}),offline=True)
    ctx.add_init_script(f"localStorage.setItem({json.dumps(SAVE)},{json.dumps(json.dumps(fix))});")
    p=ctx.new_page()
    p.goto(file.resolve().as_uri(),wait_until='load',timeout=90000)
    if p.locator('[data-guide-stop]:visible').count():p.locator('[data-guide-stop]:visible').first.click()
    if mobile:p.locator('[data-mobile-dock12521="build"]').tap()
    else:p.locator('.tab[data-tab="build"]:visible').first.click()
    p.locator('#tabBody .build-option canvas[data-facility-art]').first.scroll_into_view_if_needed()
    p.wait_for_function("""() => {
      const nodes=[...document.querySelectorAll('#tabBody .build-option canvas[data-facility-art]')].slice(0,1);
      return nodes.length===1&&nodes.every(el=>el.getContext('2d').getImageData(0,0,el.width,el.height).data.some((v,i)=>i%4===3&&v))
    }""",timeout=15000)
    return ctx,p
def sounds(engine,pw,path,expected):
    src=path.read_text()
    marker="claimSave12556();\nconst didLoad=load();"
    assert src.count(marker)==1
    script="""window.__testTownAudio = () => {
      const restore=weatherInfo;
      weatherInfo=()=>({name:'雨'});
      overlayAddition75({type:'rainHarp'},null,0);
      weatherInfo=restore;
      const k={};townVenues.set(k,{mode:'festival',running:true});
      overlayAddition75({type:'drumTower'},null,0);
      townVenues.delete(k);
      const actor=state.monsters[0];
      townStepMember({actor,kind:'monster',venue:{mode:'solo',site:{type:'monsterBellStand'}},phase:'use',stay:1.18,helpTime:0,age:1,bellIndex:1},.05);
      return window.__notes;
    };"""
    with tempfile.TemporaryDirectory() as d:
        qa=Path(d)/'audio.html';qa.write_text(src.replace(marker,script+'\n'+marker))
        ctx=engine.new_context(offline=True)
        ctx.add_init_script("""window.__notes=[];window.AudioContext=class {
            constructor(){this.state='running';this.currentTime=0;this.destination={}}
            resume(){return Promise.resolve()}
            createOscillator(){return {frequency:{value:0},connect(){},start(){__notes.push(this.frequency.value)},stop(){}}}
            createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}}
        };""")
        p=ctx.new_page();p.goto(qa.as_uri(),wait_until='load',timeout=90000)
        p.wait_for_function('window.__testTownAudio')
        p.evaluate("() => document.dispatchEvent(new PointerEvent('pointerdown'))")
        assert p.evaluate("() => window.__testTownAudio()")==expected
        p.evaluate("""() => {
          const b=document.createElement('button');b.setAttribute('data-organ75','');document.body.append(b);b.click();b.remove();
        }""")
        assert p.evaluate("() => window.__notes.slice(-6)")==[392,494,587,494,523,392]
        print(path.name,'ambient:',expected,'manual organ: 6 notes',flush=True);ctx.close()
if __name__=='__main__':
    with sync_playwright() as pw:
        engine=pw.chromium.launch(executable_path=sys.argv[1],args=['--no-sandbox','--disable-dev-shm-usage'])
        for name,mob,fixed in [('web49.html',True,False),('web50.html',True,True),('web50.html',False,True),('preview/game.html',True,True)]:
            context,p=page(engine,pw,ROOT/name,mob)
            vals=count_blanks(p)
            print(name,'mobile' if mob else 'desktop',vals,flush=True)
            assert (all(all(v) for v in vals) if fixed else any(not all(v) for v in vals)),vals
            context.close()
        sounds(engine,pw,ROOT/'web49.html',[784,110,82,880])
        sounds(engine,pw,ROOT/'web50.html',[])
        engine.close()
