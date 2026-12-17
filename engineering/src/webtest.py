"""Smoke and interaction tests for the self-contained viewer with a disposable browser context.
No device connection, user profile, printer, embedded control page or network requests are used."""
import sys,os,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(os.environ.get('UH_TEMP','cache'))/'webtest';OUT.mkdir(exist_ok=True)
def run(page,which):
 failures=[];net=[]
 page.on('pageerror',lambda msg:failures.append(str(msg)))
 page.on('console',lambda msg:print(msg.type,msg.text[:200],flush=True) if msg.type not in ['warning','debug'] else None)
 page.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 page.route('http**/*',lambda route:route.abort())
 page.goto(Path('UnseenHand.html').absolute().as_uri(),wait_until='domcontentloaded',timeout=60000)
 def shot(k):
  page.wait_for_timeout(330)
  page.screenshot(path=str(OUT/(k+'.png')),timeout=30000)
  print(k,' | '.join([page.locator('#'+i).inner_text() for i in ('titleMode','tau','stepIndex','infoLine','phase')]),len(failures),flush=True)
 def click(sel):page.locator(sel).click(timeout=16000)
 def slider(k,x):page.locator('#'+k).evaluate('(o,z)=>{o.value=z;o.dispatchEvent(new Event("input"))}',x)
 def mode(k):click('[data-mode="'+k+'"]')
 def arm(k):click('[data-arm="'+k+'"]')
 try:
  page.locator('body[data-ready]').wait_for(state='attached',timeout=60000)
  shot('desk')
  assert page.evaluate("document.body.dataset.ready")=='yes'
  def compare_covers():
   return list(map(int,page.locator('#coverAlert').get_attribute('data-models').split(',')))
  assert compare_covers()==[24,0]
  click('#short');assert compare_covers()==[0,24] and page.locator('#coverAlert').is_visible()
  shot('shortcompare')
  click('#short');assert compare_covers()==[24,0] and not page.locator('#coverAlert').is_visible()
  if which in ['all','trial']:
   mode('trial')
   shot('trial')
   click('#short');assert compare_covers()==[0,24]
   click('#short');assert compare_covers()==[24,0]
   assert page.locator('#case option').count()==18
   assert page.locator('#case').input_value()=='15'
   for i in range(18):
    page.locator('#case').select_option(str(i))
    slider('time',238)
    if i in [0,3,5,6,7,8]:shot('trial'+str(i))
    if i>=15:
     assert ('P02' if i==15 else 'P08') in page.locator('#scenario').inner_text()
     assert '12 mm' in page.locator('#sweepNote').inner_text()
     assert page.locator('#compareArc').is_visible()
     shot('flat'+str(i))
     click('#compareArc')
     assert int(page.locator('#case').input_value())==[0,9,12][i-15]
     assert page.locator('#time').input_value()=='238'
     click('#compareArc')
     assert int(page.locator('#case').input_value())==i
    elif i>=9:
     code='B1' if i<12 else 'B2'
     assert code in page.locator('#caseTitle').inner_text()
     assert ('P%02d'%(8+i%3)) in page.locator('#sweepNote').inner_text()
     assert '每指' in page.locator('#trialRow').inner_text() and '64' in page.locator('#scenario').inner_text()
     if i in (9,12,14):shot('test'+str(i))
    elif i>=6:
     slider('time',140);shot('box'+str(i))
   arm('F')
   page.locator('#case').select_option('5')
   assert '100 g' in page.locator('#caseTitle').inner_text()
   slider('time',340);shot('transfer')
   click('#play');page.wait_for_timeout(420);click('#play')
   assert int(page.locator('#time').input_value())>340
   click('#rewind')
   assert page.locator('#time').input_value()=='0'
  if which in ['all','step']:
   mode('steps')
   for i in range(11):
    click('[data-step="'+str(i)+'"]')
    if i in [0,3,7,10]:shot('step'+str(i))
    slider('portion',1000)
   shot('complete')
   for a,n in [('F',25),('L',23)]:
    page.locator('#track').select_option(a)
    assert page.locator('[data-step]').count()==n,(n,a,page.locator('[data-step]').count())
    for i in range(n):
     page.locator('[data-step="'+str(i)+'"]').evaluate('o=>o.click()')
     assert str(i+1).zfill(2)+' / '+str(n)==page.locator('#stepIndex').inner_text()
     if i in ([0,7,16,17,20,22,24] if a=='F' else [15,18,21,22]):shot('fit'+a+str(i))
     slider('portion',1000)
     if i==16 and a=='F':shot('seated47')
    shot('complete'+a)
   page.locator('#track').select_option('tool')
   mode('pose')
  if which in ['all','model']:
   mode('pose');arm('F')
   click('#harness');shot('leads')
   click('[data-att="extend"]');shot('full')
   assert float(page.locator('#tau').inner_text().split()[0])>1.84
   click('[data-att="reach"]');shot('reach')
   click('[data-att="work"]')
   click('#desk');slider('payload',110);click('#weightCam');shot('work')
   arm('L');slider('apart',.8);shot('leader')
   slider('apart',0);arm('tool');slider('width',2);shot('jaw')
   slider('width',82);slider('apart',1);shot('split')
   page.locator('#lookup').select_option('F63R')
   click('#isolate');shot('iso')
   click('#cancelFocus');click('#reset')
   arm('both')
  if which in ['all','size']:
   for w,h in [(1366,768),(1030,680),(768,1024),(390,844),(320,700)]:
    page.set_viewport_size(dict(width=w,height=h));shot('w'+str(w))
    print('overflow',page.evaluate('document.documentElement.scrollWidth-innerWidth'),flush=True)
    assert page.evaluate('document.documentElement.scrollWidth-innerWidth')<2
   click('#filesBtn');shot('files')
 finally:
  print('failures',failures[:6],'network',net,flush=True)
 assert not failures and not net
if __name__=='__main__':
 with sync_playwright() as p:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  flags=['--no-first-run','--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl']
  if '--cpu' in sys.argv:flags+=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
  b=p.chromium.launch(executable_path=exe,headless=True,args=flags,timeout=40000)
  try:
   page=b.new_page(viewport=dict(width=1512,height=955),device_scale_factor=1.)
   run(page,sys.argv[1] if len(sys.argv)>1 else 'desk')
  finally:b.close()
