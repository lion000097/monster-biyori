"""Real Chromium timer checks with no saved wall-clock timestamp and with CDP freeze."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import argparse, json, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
SAVE='monster_biyori_guarded_save_v1'
fixture=json.loads((ROOT/'work/bridge-controls-12644/bridge-save.json').read_text())
fixture.update(starterGuide='done',expeditionAuto213=True,expeditionArea213=0)
fixture['buildings'].append(dict(id=440,type='expeditionOffice',x=8,y=8,w=2,h=2,level=1,facing=0))
fixture['nextId']=441

def context(engine,pw,file,speed,mobile=False):
    http=isinstance(file,str) and file.startswith('http:')
    fx=dict(fixture,speed=speed)
    ctx=engine.new_context(**(pw.devices['iPhone 12 Pro'] if mobile else {'viewport':{'width':1350,'height':900}}),offline=not http)
    if http:
        ctx.route('**/*',lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:') else route.abort())
    ctx.add_init_script(f"""
      if(!localStorage.getItem({json.dumps(SAVE)}))localStorage.setItem({json.dumps(SAVE)},{json.dumps(json.dumps(fx))});
      const getVisibility=Object.getOwnPropertyDescriptor(Document.prototype,'visibilityState').get;
      const getHidden=Object.getOwnPropertyDescriptor(Document.prototype,'hidden').get;
      window.qaHidden=null;
      Object.defineProperties(document,{{
        hidden:{{get(){{return qaHidden??getHidden.call(document)}}}},
        visibilityState:{{get(){{return qaHidden===null?getVisibility.call(document):qaHidden?'hidden':'visible'}}}}
      }});
      window.qaVisibility=(hidden)=>{{window.qaHidden=hidden;document.dispatchEvent(new Event('visibilitychange'))}};
    """)
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(file if http else file.resolve().as_uri(),wait_until='load',timeout=90000)
    page.wait_for_function("document.title.includes('1.26.53') && document.querySelector('#ranchName')?.textContent.trim().length",timeout=90000)
    if page.locator('[data-guide-stop]:visible').count():page.locator('[data-guide-stop]:visible').first.click()
    return ctx,page,errors

def save(page):
    return page.evaluate(f'() => JSON.parse(localStorage.getItem({json.dumps(SAVE)}))')

def visible(page,v):
    page.evaluate("(hidden) => qaVisibility(hidden)",not v)

def delta(before,after):
    return {key:after[key]-before[key] for key in ('ticks','exploreProgress','playMillis81')}

def assert_back(page,baseline,min_ticks):
    page.wait_for_function(f"()=>JSON.parse(localStorage.getItem('{SAVE}')).ticks>={baseline['ticks']+min_ticks}",timeout=15000)
    after=save(page)
    assert 15_000<=after['playMillis81']-baseline['playMillis81']<36_000,(baseline['playMillis81'],after['playMillis81'])
    return delta(baseline,after)

def test(engine,pw,web,launcher):
    pl=[]
    for file,speed,mobile,freeze in [(web,4,False,False),(web,1,True,True),(launcher,4,True,True),(web,0,True,False)]:
        c,p,e=context(engine,pw,file,speed,mobile)
        pl.append((c,p,e,file,speed,mobile,freeze,c.new_cdp_session(p)))
    for c,p,e,file,speed,mobile,freeze,cdp in pl:
        visible(p,False)
        snapshot=save(p)
        if freeze:cdp.send('Page.setWebLifecycleState',{'state':'frozen'})
        pl[pl.index((c,p,e,file,speed,mobile,freeze,cdp))]=(c,p,e,file,speed,mobile,freeze,cdp,snapshot)
    start=pl[0][1]
    start.wait_for_timeout(18_000)
    for c,p,e,file,speed,mobile,freeze,cdp,before in pl:
        if freeze:cdp.send('Page.setWebLifecycleState',{'state':'active'})
        mid=save(p)
        if speed==0:assert mid['ticks']==before['ticks'],delta(before,mid)
        elif freeze:assert mid['ticks']-before['ticks']<=(7 if speed==4 else 2),delta(before,mid)
        else:assert 2<=mid['ticks']-before['ticks']<=7,delta(before,mid)
        visible(p,True)
        if speed:
            d=assert_back(p,before,4 if speed==4 else 1)
            assert d['ticks']<=(7 if speed==4 else 2),d
            assert d['exploreProgress']>0,d
        else:
            p.wait_for_timeout(800)
            d=delta(before,save(p));assert d['ticks']==d['exploreProgress']==0 and 15_000<=d['playMillis81']<36_000,d
        assert not e,e
        print(file.name,speed,'mobile' if mobile else 'PC','frozen' if freeze else 'timers allowed',d,flush=True)
        c.close()
    # Testing real same-origin tab ownership over a local HTTP server: the
    # browser's file: origin does not reliably share storage between pages.
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(web.resolve().parent)))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_address[1]}/{web.name}'
    try:
        c,p,e=context(engine,pw,url,4)
        visible(p,False);before=save(p);p.close()
        p2=c.new_page();p2.wait_for_timeout(5200)
        p2.goto(url,wait_until='load')
        p2.wait_for_function("document.querySelector('#ranchName')?.textContent.trim().length")
        after=save(p2)
        assert after['ticks']==before['ticks'] and 0<=after['playMillis81']-before['playMillis81']<1000,delta(before,after)
        old=p2
        visible(old,False)
        new=c.new_page();new.goto(url,wait_until='load')
        new.wait_for_function("document.querySelector('#ranchName')?.textContent.trim().length")
        visible(old,True)
        old.locator('#ranchTabWarning12556').wait_for(state='visible',timeout=12000)
        assert not e,e
        print('PASS close does not progress; second game tab retains exclusive save ownership',flush=True)
        c.close()
    finally:
        server.shutdown();server.server_close()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--web',type=Path,default=ROOT/'web53.html')
    parser.add_argument('--launcher',type=Path,default=ROOT/'preview/game.html')
    parser.add_argument('--chrome',default=shutil.which('google-chrome') or shutil.which('chromium'))
    a=parser.parse_args()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=a.chrome,args=['--no-sandbox','--disable-dev-shm-usage'])
        test(b,pw,a.web,a.launcher)
        b.close()


