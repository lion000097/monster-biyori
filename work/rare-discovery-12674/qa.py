"""Exercise initial rewards, saved queues, cinematics and the live simulation in a browser."""
import argparse
import functools
import json
import re
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

from build import COMPACT, HERE

parser=argparse.ArgumentParser()
parser.add_argument('baseline_web',type=Path)
parser.add_argument('candidate',type=Path)
parser.add_argument('edition',choices=['web','lite'])
parser.add_argument('device',choices=['pc','phone','webkit-phone'])
parser.add_argument('--browser',help='optional Playwright-compatible browser executable')
parser.add_argument('--results',type=Path)
args=parser.parse_args()
edition,device=args.edition,args.device
touch=device!='pc'
working=tempfile.TemporaryDirectory()
directory=Path(working.name)
original_hook=(HERE/'qa-hook.js').read_text()
hook=original_hook
previous,current=args.baseline_web,args.candidate/'web.html'
if edition=='lite':
    previous,current=args.candidate/'compact-baseline.html',args.candidate/'compact-test-only.html'
    aliases=dict(COMPACT,SAVE_KEY='F',journey12554='Ud',worldAnimationMs='hc',tickAccum='Fe',selectedBattleStage='go',ZONES='ve')
    hook=re.sub(r'\b(?:'+'|'.join(aliases)+r')\b',lambda m:aliases[m[0]],hook)
    # The previous compact tower atlas blocks that release's startup on WebKit.
    # Seed the same old-version save from its working browser edition.
    if device=='webkit-phone':previous=args.baseline_web
for version,source in [('old',previous),('new',current)]:
    data=source.read_bytes()
    marker=b'if(document.hidden)backgroundVisibility12651();'
    assert data.count(marker)==1
    version_hook=original_hook if version=='old' and source==args.baseline_web else hook
    (directory/(version+'.html')).write_bytes(data.replace(marker,version_hook.encode()+marker))
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(directory)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
checks={}; errors=[]
with sync_playwright() as w:
    b=(w.webkit if device=='webkit-phone' else w.chromium).launch(executable_path=args.browser)
    opts=dict(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2,user_agent=w.devices['iPhone 12 Pro']['user_agent']) if touch else dict(viewport={'width':1440,'height':900})
    c=b.new_context(**opts);p=c.new_page();p.set_default_timeout(9000)
    p.on('pageerror',lambda e:errors.append(str(e)))
    def go(version):
        p.goto(f'{base}/{version}.html',wait_until='domcontentloaded',timeout=60000)
        p.wait_for_function('window.qaRare && document.querySelector("#game")')
    def op(key,arg=None):
        return p.evaluate('([key,arg])=>arg===null?qaRare[key]():qaRare[key](arg)',[key,arg])
    card=p.locator('#rareDiscoveryCard');stage=p.locator('#rareDiscoveryStage');name=stage.locator('.rare-caption strong')
    def tap():
        (card.tap if touch else card.click)()
    def check(title,detail=True):
        checks[title]=detail;print(edition,device,title,detail,flush=True)
    go('old');fix=op('fixture');assert fix['treasure']['rarity']=='SSR'
    go('new');op('replayKnown');p.wait_for_timeout(100)
    assert not card.is_visible() and not stage.is_visible()
    saved=op('saved');assert 25 in saved['treasures'] and 26 in saved['materialSeen211']
    check('previous-save-known-with-zero-stock')
    amount=op('drops');card.wait_for(state='visible')
    assert card.count()==1 and '3件' in card.inner_text()
    saved=op('saved');assert saved['treasureStock']['-101']==2 and saved['treasureStock']['-102']==1 and saved['materialStock211'][24]==amount
    assert len(saved['rareDiscoveryQueue'])==3
    boxes=card.evaluate("""el=>{const r=el.getBoundingClientRect();const hit=x=>{const b=x.getBoundingClientRect();return b.width&&b.height&&r.left<b.right&&b.left<r.right&&r.top<b.bottom&&b.top<r.bottom};return {w:r.width,h:r.height,x:r.x,y:r.y,clear:![...document.querySelectorAll('#game,.world-header button,#mobileDock12521 button')].some(x=>x!==el&&hit(x))}}""")
    assert boxes['clear'] and boxes['h']>=44
    check('single-card-input-and-credited',boxes)
    op('route');op('completeWork');before=op('summary')
    p.wait_for_timeout(3350)
    idle=op('summary')
    assert not stage.is_visible() and idle['queue']==before['queue'] and idle['sim']>before['sim'] and idle['ticks']>before['ticks'] and idle['harvest']>before['harvest'] and idle['battle']!=before['battle'] and idle['auto']
    check('idle-town-production-auto-adventure',[round(idle['sim']-before['sim']),idle['harvest']-before['harvest'],before['battle'],idle['battle']])
    # Abandon an in-progress reveal; the saved ranch keeps its reward and unseen item.
    tap();stage.wait_for(state='visible');assert not name.is_visible()
    go('new');card.wait_for(state='visible');assert '3件' in card.inner_text() and not stage.is_visible()
    assert op('summary')['counts']==[2,1,amount]
    check('interruption-and-reload')
    op('route');tap();stage.wait_for(state='visible')
    op('completeWork');before=op('summary')
    p.wait_for_function("document.querySelector('#rareDiscoveryStage .rare-caption strong')?.textContent==='星渡りの天球儀'")
    mid=op('summary')
    assert stage.is_visible() and mid['sim']>before['sim'] and mid['harvest']>before['harvest'] and mid['ticks']>before['ticks'] and before['battle']!=mid['battle']
    assert 'UR' in stage.inner_text() and not p.locator('dialog[open]').count()
    stage.wait_for(state='hidden');assert '2件' in card.inner_text() and op('summary')['counts']==[2,1,amount]
    check('playing-town-production-auto-adventure',[round(mid['sim']-before['sim']),mid['harvest']-before['harvest'],before['battle'],mid['battle']])
    for which in ['boss','tree','raid']:
        # Interrupt after consumption was requested but before acknowledgment.
        tap();stage.wait_for(state='visible');op('priority',which)
        modal=p.locator('.facility-celebration91[open]' if which=='tree' else '#bossJournal[open]')
        modal.wait_for(state='visible');stage.wait_for(state='hidden')
        assert not card.is_visible()
        op('closePriority');card.wait_for(state='visible');p.wait_for_timeout(150)
        assert '2件' in card.inner_text() and not stage.is_visible()
        check(which+'-takes-priority')
    op('closePriority')
    stage.evaluate("""el=>{
        window.discoveryTimes={};
        const title=el.querySelector('.rare-caption strong');
        new MutationObserver(events=>{
            for(const e of events){
                if(e.target===el) discoveryTimes[el.hidden?'end':'start']=performance.now();
                if(e.target===title && !title.hidden) discoveryTimes.title=performance.now();
            }
        }).observe(el,{subtree:true,attributes:true,attributeFilter:['hidden']});
    }""")
    for title,rarity,kind,duration in [('月花のオルゴール','SSR','treasure',2690),('月虹のまゆ糸','SSR','material',1450)]:
        tap();stage.wait_for(state='visible')
        assert stage.get_attribute('data-kind')==kind and stage.get_attribute('data-rank')==rarity
        p.wait_for_function('t=>document.querySelector("#rareDiscoveryStage .rare-caption strong")?.textContent===t',arg=title)
        assert name.inner_text()==title
        stage.wait_for(state='hidden')
        timing=p.evaluate('discoveryTimes')
        elapsed=round(timing['end']-timing['start'])
        assert duration-80<=elapsed<=duration+400,(kind,timing)
        if kind=='treasure':assert timing['title']-timing['start']>=1510
        check('reveal-'+kind,elapsed)
    assert not card.is_visible() and op('summary')['queue']==[]
    repeat=p.evaluate('()=>{const before=qaRare.summary();const qty=qaRare.drops();return [before,qaRare.summary(),qty]}')
    expected=[repeat[0]['counts'][0]+2,repeat[0]['counts'][1]+1,repeat[0]['counts'][2]+repeat[2]]
    assert not card.is_visible() and repeat[1]['counts']==expected and repeat[1]['queue']==[],(repeat,card.is_visible())
    op('flush');go('new');p.wait_for_timeout(200)
    assert op('summary')['queue']==[] and op('summary')['counts']==expected and not card.is_visible()
    check('repeat-and-resave')
    before,after=op('carried',30)
    assert not before['queue'] and after['queue']==[['treasure',30]]
    check('carried-from-adventure-at-clear')
    assert not errors,errors
    b.close()
if args.results:
    args.results.write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
server.shutdown()
working.cleanup()
