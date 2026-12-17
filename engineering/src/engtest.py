"""Offline interaction and field rendering tests with a private test profile."""
from playwright.sync_api import sync_playwright
import sys,os,json
from pathlib import Path
OUT=Path(os.environ.get('UH_TEMP','cache'))/'webtest'
OUT.mkdir(exist_ok=True)
def run(page):
 fails=[];net=[];count=0;states=[]
 page.on('pageerror',lambda msg:fails.append(str(msg)[:200]))
 page.on('request',lambda r:net.append(r.url[:200]) if r.url.startswith('http') else None)
 page.route('http**/*',lambda route:route.abort())
 page.goto(Path('Engineering.html').absolute().as_uri(),wait_until='domcontentloaded',timeout=60000)
 def shot(k):
  page.wait_for_timeout(140);page.screenshot(path=str(OUT/('eng'+k+'.png')),timeout=30000)
 def clip(id,k):
  page.locator('#'+id).screenshot(path=str(OUT/('eng'+k+'.png')),timeout=30000)
 def click(s): page.locator(s).click(timeout=12000)
 def choose(s,k):click('[data-'+s+'="'+str(k)+'"]')
 def sel(s,k):page.locator('#'+s).select_option(k)
 def val(s):return page.locator('#'+s).inner_text()
 def check():
  nonlocal count
  dz=page.evaluate('document.documentElement.scrollWidth-innerWidth')
  assert dz<=1, dz
  count+=1
  if fails: raise ValueError(fails[:2])
 try:
  page.locator('body[data-ready]').wait_for(state='attached',timeout=60000)
  assert page.evaluate("document.body.dataset.ready")=='yes'
  shot('simp');check()
  for arm in 'FL':
   sel('arm',arm)
   for link in [0,1]:
    choose('link',link)
    for scheme in 'ABCD':
     choose('rho',scheme);check()
     if scheme=='C':clip('rho',arm+str(link)+'rho')
     assert len(val('progress'))>0
  sel('arm','F');choose('link',0);choose('view',1);check()
  assert page.locator('#viewport canvas').count()==1
  assert page.evaluate("(()=>{const s=document.querySelector('#viewport canvas');return Math.abs(s.width-s.clientWidth*devicePixelRatio)<=1})()")
  shot('stress');click('#front');clip('viewport','front');click('#iso')
  box=page.locator('#viewport').bounding_box()
  page.mouse.click(box['x']+box['width']*.5,box['y']+box['height']*.5)
  print('point',val('spot'),flush=True)
  for arm in 'FL':
   sel('arm',arm)
   cases=page.locator('#load option').evaluate_all('(els)=>els.map(x=>x.value)')
   assert len(cases)==6
   for link in [0,1]:
    choose('link',link)
    key=arm+str(link)
    for case in cases:
     sel('load',case)
     choose('field','stress');check()
     states.append([key,case,val('feaVals'),val('stressVals')])
     if case in ['straight_100','teach_down','pickup_100','trigger']:
      clip('viewport',key+case)
      click('#hot');check();clip('viewport',key+case+'Peak');click('#hot')
      assert page.locator('#mag').is_enabled()
    sel('load',cases[0]);choose('field','shape');check();clip('viewport',key+'buck')
    choose('design','reference');choose('field','rho');check()
    choose('field','delta');check()
    page.locator('#mag').evaluate('(el)=>{el.value=4;el.dispatchEvent(new Event("input"))}')
    clip('viewport',key+'delta')
    choose('design','sliced');choose('field','stress');check()
  choose('view',2);shot('reach');check()
  page.locator('#cloud').focus()
  page.keyboard.press('ArrowRight')
  assert '185' in val('where')
  for w in [0,1,2,3,4]:
   choose('weight',w)
   print(w,val('mapstats').replace('\n',' '),flush=True);check()
  choose('weight',2)
  click('#reserve');check();click('#reserve');check()
  for width,height in [(1024,768),(820,1024),(390,844),(320,780)]:
   page.set_viewport_size(dict(width=width,height=height))
   for n in [0,1,2]:
    choose('view',n);check()
    if width in [1024,390,320]:shot(str(width)+'_'+str(n))
  print('passed',count,'checks',flush=True)
 finally:
  print('errors',fails[:5],'network',net[:2],flush=True)
  (OUT/'engineering_states.json').write_text(json.dumps(states,ensure_ascii=False),encoding='utf-8')
 assert not fails and not net
if __name__=='__main__':
 with sync_playwright() as p:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  flags=['--no-first-run','--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl']
  if '--cpu' in sys.argv:flags+=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
  b=p.chromium.launch(executable_path=exe,headless=True,args=flags,timeout=40000)
  try:
   page=b.new_page(viewport=dict(width=1460,height=990),device_scale_factor=1.5 if '--hd' in sys.argv else 1.)
   run(page)
  finally:b.close()
