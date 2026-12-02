import argparse,base64,functools,io,json,os,re,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
feature=Path(__file__).resolve().parent
repo=feature.parents[1]
ids=['roundFlowerBlock','roundFlowerBlockWhite','roundFlowerBlockBlue']
catalog=['丸い花咲く花ブロック','丸い花咲く花ブロック（白）','丸い花咲く花ブロック（青）']
aliases={'state':'Se','ZONES':'ve','B':'Q','ranchSheets130':'gn','facilityRoles':'M','placementFacing':'Nc','selectedBuilding':'Te','buildMode':'Re','hover':'ta','VW':'U','T':'P','zoom':'Be'}
def instrument(src,compact):
    data=src.read_bytes()
    hook=(feature/'qa-hook.js').read_text()
    if compact:hook=re.sub(r'\b(?:'+'|'.join(aliases)+r')\b',lambda m:aliases[m[0]],hook)
    before=b'if(document.hidden)backgroundVisibility12651();'
    assert data.count(before)==1
    return data.replace(before,hook.encode()+before).replace(b'requestAnimationFrame(animate)',b'0')

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
def pixels(url):
    return np.array(Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGBA'),dtype=int)
def evaluate(p,method,args=[]):
    return p.evaluate('a=>flowerQA.'+method+'(...a)',args)
def launch_at(p,url,new=False):
    p.goto(url,wait_until='domcontentloaded',timeout=55000)
    p.wait_for_function('window.flowerQA',timeout=30000)
    guide=p.locator('#ranchGuideDialog [data-guide-stop]')
    if guide.is_visible():guide.click()
    if new:p.wait_for_function('flowerQA.ready()',timeout=22000)
def receive(p,expected,is_delivery=True,interrupt=False):
    folio=p.locator('.facility-celebration91'+('.update-delivery' if is_delivery else '')+'[open]')
    folio.wait_for(state='visible',timeout=12000)
    steps=[]
    button=folio.locator('button')
    for _ in range(70):
        if not folio.count():break
        button.click()
        p.wait_for_timeout(295)
        if not folio.count():break
        title=folio.locator('header').inner_text()
        if not title.endswith('を解放！'):continue
        name=title.removesuffix('を解放！')
        if name in catalog:
            assert '装飾' in folio.locator('.ceremony-label91').inner_text()
            got=folio.locator('.stage91 canvas').evaluate('c=>c.toDataURL()');stage=pixels(got)
            ref=pixels(evaluate(p,'art',[ids[catalog.index(name)],0]))
            yy,xx=np.where(ref[:,:,3]>=16)
            ref=ref[yy.min():yy.max()+1,xx.min():xx.max()+1]
            assert stage.shape==ref.shape
            assert np.array_equal(stage[ref[:,:,3]==255],ref[ref[:,:,3]==255])
        steps.append(name)
        if interrupt and name==catalog[2]:break
    assert [n for n in steps if n in catalog]==expected,(steps,expected)
    return steps
def verify_art(p):
    for n,i in enumerate(ids):
        rule=evaluate(p,'rules')[n]
        assert rule==[i,catalog[n],2,55,1,1,True,True,True,True,True],rule
        for face in range(4):
            runtime=pixels(evaluate(p,'art',[i,face]))
            if n:
                reference=feature/'art'/i/(['down','left','up','right'][face]+'.png')
                native=np.array(Image.open(reference).convert('RGBA'),dtype=int)
            else:
                native=np.array(Image.open(repo/'work/flower-wood-12666/art/roundFlowerBlock.png').convert('RGBA'),dtype=int)[:,face*128:(face+1)*128]
            assert runtime.shape==native.shape
            assert np.array_equal(runtime[:,:,3],native[:,:,3])
            solid=native[:,:,3]==255
            assert np.array_equal(runtime[solid],native[solid]),(n,face)
            if face==0:assert np.array_equal(runtime,pixels(evaluate(p,'cardArt',[i])))
def test(br,base,compact):
    name='launcher' if compact else 'web'
    old,new=[f'{base}/{name}-{s}.html' for s in ['previous','current']]
    for lv in [1,2]:
        ctx=br.new_context(viewport={'width':1440,'height':960},reduced_motion='reduce')
        p=ctx.new_page();p.set_default_timeout(6000);errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        launch_at(p,old);before=evaluate(p,'fixture',[lv]);assert before['pending']==[]
        launch_at(p,new,True)
        got=evaluate(p,'snapshot')
        assert got['lv']==lv and got['grant']==lv and got['gold']==before['gold'] and got['roads']==before['roads'] and got['lots']==before['lots'],(before,got)
        print(name,'real previous save',lv,'loaded; ledger',got['pending'],flush=True)
        if lv==1:
            assert got['pending']==[] and not p.locator('.update-delivery[open]').count()
            assert all('解放' in evaluate(p,'available',[i]) for i in ids[1:])
            grown=evaluate(p,'grow');assert grown['lv']==2 and grown['grant']==2
            receive(p,catalog,False)
            print(name,'real Lv1 → Lv2 growth, images and all three flower cards passed',flush=True)
        else:
            assert got['pending']==ids[1:],got
            receive(p,catalog[1:],True,True)
            launch_at(p,new,True)
            assert evaluate(p,'snapshot')['pending']==[ids[2]]
            receive(p,catalog[2:])
            launch_at(p,new,True)
            assert evaluate(p,'snapshot')['pending']==[] and not p.locator('.update-delivery[open]').count()
            verify_art(p)
            menu=evaluate(p,'menu');print(name,'menu',[bool(v) for v in menu],flush=True)
            assert all(v and catalog[i] in v and '55' in v for i,v in enumerate(menu)),menu
            for ci in range(2):
                for face in range(4):
                    x=10+ci*4+face
                    ret=evaluate(p,'plant',[ids[ci+1],x,18,face,1])
                    assert ret['price']==55 and ret['under']==[True] and ret['snapshot']['lots'][-1]==[ids[ci+1],x,18,face],ret
            ret=evaluate(p,'plant',[ids[1],10,19,0,5])
            assert ret['snapshot']['gold']==before['gold']-13*55
            saved=ret['snapshot']
            launch_at(p,new,True);after=evaluate(p,'snapshot')
            assert saved==after,(saved,after)
            if captures and not compact:
                for face in range(4):
                    scene=evaluate(p,'scene',[face])
                    (captures/f'scene-{face}.png').write_bytes(base64.b64decode(scene.pop('image').split(',')[1]))
                    (captures/f'scene-{face}.json').write_text(json.dumps(scene))
            print(name,'old pink preserved, all 8 native frames, real shop and price, placement on wood, five in a row, facings, reload and exactly-once deliveries passed',flush=True)
        assert not errors,errors
        ctx.close()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('which',choices=['web','launcher','both'])
    parser.add_argument('candidate',type=Path,help='output directory from build.py')
    parser.add_argument('--baseline-web',type=Path,default=repo/'releases/1.26.72/game.html')
    parser.add_argument('--captures',type=Path,help='directory for town captures from the tested game')
    args=parser.parse_args()
    which=args.which
    out=args.candidate.resolve()
    doc=out/'qa-pages'
    doc.mkdir(exist_ok=True)
    captures=args.captures
    if captures:captures.mkdir(parents=True,exist_ok=True)
    editions=[x for x in (False,True) if which=='both' or which==('launcher' if x else 'web')]
    for compact in editions:
        name='launcher' if compact else 'web'
        for key,f in [('previous',out/'compact-baseline.html' if compact else args.baseline_web),('current',out/'compact-test-only.html' if compact else out/'web.html')]:
            (doc/f'{name}-{key}.html').write_bytes(instrument(f,compact))
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(doc)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROME'),args=['--no-sandbox','--disable-dev-shm-usage'])
        for c in editions:test(b,f'http://127.0.0.1:{server.server_port}',c)
        b.close()
