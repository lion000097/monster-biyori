"""Exercise actual order buttons continuously in the browser and in the offline launcher."""
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
import sys, tempfile, json, shutil
HERE=Path(__file__).resolve().parent
fixture=json.loads((HERE.parent/'bridge-controls-12644'/'bridge-save.json').read_text())
fixture.update(speed=0,villageLv=30,worldTreeLevel=30,fame=700,food=10000,stock=10000,starterGuide='done',nextId=401)
fixture['materialStock211'][0]=10000
fixture['buildings'][2]['level']=30
fixture['buildings'].append(dict(id=400,type='guild212',x=7,y=8,w=3,h=3,level=1,facing=0))
ids=[0,10,3,12,6,20,1,15,4,22,8,18]
fixture['treasures']=ids
fixture['treasureStock']={str(i):40 for i in ids}
fixture['bestiary']['treasures']=ids

def exercise(engine, pw, site, online, mobile, width):
    ctx=engine.new_context(**({**pw.devices['iPhone 12 Pro'],'viewport':{'width':width,'height':760}} if mobile else {'viewport':{'width':1360,'height':900}}),offline=True)
    ctx.add_init_script("localStorage.setItem('monster_biyori_guarded_save_v1',"+json.dumps(json.dumps(fixture))+")")
    p=ctx.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(site.resolve().as_uri(),wait_until='load',timeout=90000)
    p.wait_for_function("document.title.includes('1.26.49') && typeof selectMapBuilding==='function' && document.getElementById('ranchName')?.textContent.trim().length>0",timeout=90000)
    if p.locator('[data-guide-stop]:visible').count():p.locator('[data-guide-stop]:visible').first.click()
    p.evaluate("""() => {
      const s=typeof state==='undefined'?Se:state;
      s.speed=0;
      const b=s.buildings.find(x=>x.id===400);if(!b)throw Error('fixture building missing');
      selectMapBuilding(b);
    }""")
    panel=p.locator('#buildingMenu')
    panel.wait_for(state='visible')
    p.locator('#buildingSpecial > summary').click()
    market=p.locator('#guildOrders button[data-action="completeOrder"]')
    order=p.locator('#guildTreasureOrder button[data-action="treasureOrder"]')
    market.wait_for()
    fame=lambda: p.evaluate("()=>(typeof state==='undefined'?Se:state).fame")
    market_reward=p.evaluate("() => smallValue1256(fameAward1256(currentMarketOrder().fame))")
    assert '評判＋'+market_reward in market.inner_text(),market.inner_text()
    f=fame(); market.click(); assert abs(fame()-f-float(market_reward))<.0051,(f,fame(),market_reward)
    order.scroll_into_view_if_needed()
    def pos():
        return p.evaluate("""() => {
          const b=document.querySelector('#guildTreasureOrder button'), d=b.getBoundingClientRect(), w=document.querySelector('.map-menu-body');
          return [d.x,d.y,d.width,d.height,w.scrollTop,window.scrollY]
        }""")
    before=pos()
    x=before[0]+before[2]/2;y=before[1]+before[3]/2
    lines=[]
    for i in range(13):
        current=p.evaluate("() => currentTreasureOrder().sequence")
        expected=p.evaluate("() => smallValue1256(fameAward1256(currentTreasureOrder().fame))")
        assert '評判＋'+expected in order.inner_text()
        title=p.locator('.guild-treasure-title12649')
        assert title.get_attribute('title')==title.inner_text()
        sizes=title.evaluate("""el=>{const range=document.createRange();range.selectNodeContents(el);return [...range.getClientRects()].map(x=>x.top)}""")
        lines.append(len(set(sizes)))
        f=fame()
        if mobile: p.touchscreen.tap(x,y)
        else: p.mouse.click(x,y)
        assert p.evaluate("() => currentTreasureOrder().sequence")==current+1,(i,pos(),before,title.inner_text())
        if i!=0: assert abs(fame()-f-float(expected))<.0051,(i,f,fame(),expected)
        after=pos()
        assert all(abs(a-b)<=1.0 for a,b in zip(before,after)),(i,before,after)
    assert max(lines)<=2,lines
    assert not errors,errors
    print('PASS', 'web' if online else 'offline launcher',width,'same button position across full 12-item rotation + repeat; text lines:',lines,flush=True)
    ctx.close()

if __name__=='__main__':
    web=Path(sys.argv[1]); package=Path(sys.argv[2])
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        root=Path(d)
        if package.is_dir():
            launch=package/'game.html'
        else:
            with ZipFile(package) as z:
                for n in z.namelist():
                    if not n.endswith('/') and ('/' not in n and n.endswith(('.html','.js','.webmanifest')) or n.startswith('app-icons/')):
                        dest=root/n; dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(n))
            launch=root/'game.html'
        engine=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
        for path,online,mobile,width in [(web,True,False,1360),(web,True,True,320),(launch,False,False,1360),(launch,False,True,390)]:
            exercise(engine,pw,path,online,mobile,width)
        engine.close()
