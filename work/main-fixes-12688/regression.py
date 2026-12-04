"""Run locally against game.html using an isolated browser profile. No user saves required."""
from pathlib import Path
import tempfile, os
from playwright.sync_api import sync_playwright
source=(Path(__file__).resolve().parents[2]/'game.html').read_bytes()
marker=b"claimSave12556();"+bytes([10])+b"const didLoad=load();"
assert source.count(marker)==1
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
    f=Path(d)/'test.html'
    f.write_bytes(source.replace(marker,b'window.runQA=src=>eval(src);'+marker))
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page=browser.new_page(viewport={'width':1366,'height':720},offline=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f.as_uri(),timeout=60000)
    page.wait_for_function("document.querySelector('#tabBody')?.childElementCount>0")
    if page.locator('#ranchGuideDialog').is_visible():page.locator('#ranchGuideDialog [data-guide-stop]').click()
    def q(s):return page.evaluate('s=>runQA(s)',s)
    assert q('''state.speed=0;(()=>{const s=structuredClone(state);if(!validBackup213(s))return false;
    s.monsters[1].id=s.monsters[0].id;return !validBackup213(s)&&!installSave138(JSON.stringify(s),'検査')&&state.monsters[1].id!==state.monsters[0].id})()''')
    page.evaluate("document.querySelector('#battlePanel').scrollIntoView({block:'center'})")
    page.locator('#battlePanel [data-action=showAdventure]').click()
    page.wait_for_function("document.querySelector('#tabBody').getBoundingClientRect().top>=0")
    assert q('''(()=>{startAdventure({manual:false});const b=state.battle,j=journey12554.get(b),id=crewParty()[0].id;
    stepJourney12554(b,.6);const progress=j.progress;b.ourHp=b.ourMax*.6;
    const original=save;try{save=()=>false;if(transferBarn(id,null).ok||state.battle!==b)return false}finally{save=original}
    return transferBarn(id,null).ok&&state.battle===b&&journey12554.get(b)===j&&j.progress===progress&&Math.abs(b.ourHp/b.ourMax-.6)<1e-6})()''')
    assert not errors,errors
    print('PASS')
    browser.close()
