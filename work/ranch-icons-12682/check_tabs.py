from qa import *
def test(page, width, old=False):
 page.set_viewport_size(dict(width=width,height=900))
 page.wait_for_timeout(100)
 mobile=page.locator('[data-mobile-dock12521=build]').is_visible()
 if mobile and not page.locator('#mobileMenu12521').is_visible():
  page.locator('[data-mobile-dock12521=build]').click()
  page.wait_for_timeout(230)
 page.locator('.tabs .tab').first.wait_for(state='visible')
 page.evaluate("window.scrollTo(0,0)")
 tabs=page.locator('.tabs .tab').evaluate_all('xs=>xs.map(x=>x.dataset.tab)')
 assert len(tabs)==10
 for t in (['build'] if old else tabs):
  tap(page,'.tab[data-tab='+t+']')
  if t=='build':
   issues=page.evaluate('''()=>Array.from(document.querySelectorAll('.tabs .tab,#mobileDock12521 button')).filter(b=>b.offsetWidth&&(b.scrollWidth>b.clientWidth+1||b.offsetHeight>54)).map(b=>[b.textContent,b.offsetWidth,b.offsetHeight,b.scrollWidth])''')
   assert not issues,(width,issues)
  result=page.evaluate('''() => {
    const nav=document.querySelector('#mobileMenu12521 .tabs'),rect=nav.getBoundingClientRect();
    const rule=getComputedStyle(nav,'::after'),top=rect.y+parseFloat(rule.top);
    const gap=Math.min(...Array.from(nav.querySelectorAll('button')).map(b=>top-b.getBoundingClientRect().bottom));
    const filters=document.querySelector('#buildFilters80'),body=document.querySelector('#tabBody');
    const start=filters.hidden?body.getBoundingClientRect().top+parseFloat(getComputedStyle(body).paddingTop):filters.getBoundingClientRect().top;
    const panel=nav.parentElement.getBoundingClientRect(),style=getComputedStyle(nav.parentElement);
    return {x:panel.x,y:panel.y,width:panel.width,height:rect.bottom-panel.top+40,
      gap:gap,after:start-top-parseFloat(rule.height),layers:(style.backgroundImage.match(/url\\(/g)||[]).length,
      on:nav.querySelector('.tab.on').dataset.tab,plain:getComputedStyle(nav).backgroundImage==='none',
      overflow:document.documentElement.scrollWidth>innerWidth+1,visible:rect.width>0&&rect.height>0};
  }''')
  r=result
  if not old: assert r['on']==t and r['gap']>=4 and r['after']>=2 and r['layers']==3 and r['plain'] and r['visible'] and not r['overflow'],(width,t,r)
  if t=='build' and width in (390,1420,844):
   page.screenshot(path='proof/'+('before' if old else 'after')+str(width)+'.png',clip={k:r[k] for k in ['x','y','width','height']})
   print(width,t,r,flush=True)
 print('pass',width,len(tabs) if not old else 'before',flush=True)
Path('proof').mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='./browser/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 for mobile,ws in [(False,[1420,781,960,980,1024,1180,1280,1600,1920]),(True,[390,320,375,430,600,768,780,781,844,960])]:
  p=b.new_page(viewport=dict(width=ws[0],height=900),is_mobile=mobile,has_touch=mobile,device_scale_factor=2)
  errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
  p.route('**/*',lambda r:r.abort() if r.request.url.startswith('http') else r.continue_())
  for v in ['out/web.html']:
   p.goto(Path(v).resolve().as_uri(),wait_until='domcontentloaded',timeout=60000);ready(p)
   old=v.startswith('..')
   for width in (ws[:1] if old else ws):test(p,width,old)
   assert not errs,errs
  p.close()
 b.close()
