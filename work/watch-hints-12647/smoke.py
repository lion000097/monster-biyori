"""Boot the actual ZIP entry point offline, once, with the saved bridge fixture."""
from pathlib import Path
import argparse
import json
import shutil
import tempfile
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from build_release import VERSION, BANK
from hashlib import sha256
def sha(data):return sha256(data).hexdigest()

HERE=Path(__file__).resolve().parent

def smoke(package, browser):
    fixture=(HERE.parent/'bridge-controls-12644'/'bridge-save.json').read_text()
    expected=json.loads(fixture)
    record=json.loads((package.parent/'checked.json').read_text())
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        site=Path(temp)
        with ZipFile(package) as source:
            for name in source.namelist():
                if ('/' not in name and (name.endswith('.js') or name in ('game.html','app.webmanifest'))) or name.startswith('app-icons/'):
                    dest=site/name
                    if name.endswith('/'):continue
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(source.read(name))
        assert sha((site/'game.html').read_bytes())==record['launcher_sha256']
        assert sha((site/BANK).read_bytes())==record['bank_sha256']
        engine=pw.chromium.launch(executable_path=browser,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=engine.new_context(offline=True,viewport={'width':1360,'height':900},locale='ja-JP')
        ctx.add_init_script("localStorage.setItem('monster_biyori_guarded_save_v1',"+json.dumps(fixture)+")")
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((site/'game.html').as_uri(),wait_until='load',timeout=90000)
        page.wait_for_function("document.getElementById('ranchName')?.textContent.trim().length>0 && document.querySelector('#tabBody .info-card,#tabBody .build-option') && document.getElementById('game').width>100",timeout=90000)
        assert VERSION in page.title()
        stop=page.locator('[data-guide-stop]:visible')
        if stop.count():stop.first.click()
        page.locator('.tab[data-tab="build"]:visible').first.click()
        top=page.locator('#tabBody canvas[data-facility-art]:visible').first
        top.scroll_into_view_if_needed()
        page.wait_for_function("""()=>{
          const el=[...document.querySelectorAll('#tabBody canvas[data-facility-art]')].find(v=>v.getBoundingClientRect().width>0);
          return el?.getContext('2d').getImageData(0,0,el.width,el.height).data.some((v,i)=>i%4===3&&v)
        }""")
        page.locator('[data-facility-role="terrain"]:visible').first.click()
        for key in ('archBridge','plankBridge'):
            assert page.locator(f'[data-id="{key}"]:visible').count()
        page.locator('[data-id="archBridge"]:visible').first.click()
        rotate=page.locator('#mapBridgeRotate')
        assert rotate.is_visible()
        old=rotate.text_content()
        canvas=page.locator('#game')
        canvas.hover(position={'x':300,'y':190})
        page.mouse.wheel(0,120)
        page.wait_for_function('(old)=>document.getElementById("mapBridgeRotate").textContent!==old',arg=old)
        changed=rotate.text_content();rotate.click();assert changed!=rotate.text_content()
        saved=page.evaluate("JSON.parse(localStorage.getItem('monster_biyori_guarded_save_v1'))")
        for key in ('ponds','paths','stoneTiles','zones','bridges'):assert saved[key]==expected[key],key
        assert page.locator('#mobileBuildBar12646').is_hidden()
        mobile=engine.new_context(**pw.devices['iPhone 12 Pro'],offline=True)
        mobile.add_init_script("localStorage.setItem('monster_biyori_guarded_save_v1',"+json.dumps(fixture)+")")
        p=mobile.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto((site/'game.html').as_uri(),wait_until='load',timeout=90000)
        p.wait_for_function("document.title.includes('1.26.47') && document.querySelector('#tabBody .build-option')",timeout=90000)
        if p.locator('dialog.facility-celebration91:visible').count():p.keyboard.press('Escape')
        p.locator('[data-mobile-dock12521="build"]').tap()
        drawer=p.locator('#mobileMenu12521')
        btn=p.locator('#tabBody [data-action="build"][data-id]:enabled').nth(1)
        btn.scroll_into_view_if_needed()
        before=drawer.evaluate('(el)=>el.scrollTop')
        btn.tap()
        drawer.wait_for(state='hidden')
        panel=p.locator('#mobileBuildBar12646')
        panel.wait_for(state='visible')
        assert p.locator('#facilityFacing').is_hidden()
        p.locator('[data-mobface12646="3"]').tap()
        assert p.locator('[data-mobface12646="3"]').get_attribute('aria-pressed')=='true'
        p.locator('[data-mobcancel12646]').tap()
        panel.wait_for(state='hidden')
        drawer.wait_for(state='visible')
        assert abs(before-drawer.evaluate('(el)=>el.scrollTop'))<3
        mobile.close()
        fresh=engine.new_context(**pw.devices['iPhone 12 Pro'],offline=True)
        p=fresh.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto((site/'game.html').as_uri(),wait_until='load',timeout=90000)
        skip=p.locator('[data-guide-stop]:visible').first
        skip.wait_for(state='visible',timeout=90000)
        skip.tap()
        p.locator('[data-mobile-dock12521="more"]').tap()
        p.locator('[data-mobile-open12521="monster"]').tap()
        assert p.locator('#monsterWatch12647').count()==0
        p.locator('[data-action="selectMonster"].monster-row').first.tap()
        p.locator('#monsterWatch12647').wait_for(state='visible')
        p.locator('#modalContent [data-action="walkCamera"]').tap()
        p.locator('#stopWatch12647').wait_for(state='visible')
        p.locator('#stopWatch12647').tap()
        p.locator('#stopWatch12647').wait_for(state='hidden')
        fresh.close()
        assert not errors,errors
        engine.close()
    print('PASS: final ZIP offline startup; previous terrain and bridges; both bridge tools and orientation control.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--browser',default=shutil.which('google-chrome'))
    args=p.parse_args();smoke(args.package,args.browser)


