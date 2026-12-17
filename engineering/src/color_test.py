"""Open the local J dashboard, inspect every plate and exercise part-to-plate links."""
from webtest import *
def check(p):
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda m:print(m.type,m.text[:300],flush=True) if m.type=='error' else None)
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.route('http**/*',lambda route:route.abort())
 p.goto(Path('Colors.html').absolute().as_uri(),wait_until='load',timeout=90000)
 def snap(k):
  p.wait_for_timeout(160);p.screenshot(path=str(OUT/('hues_'+k+'.png')))
 def checkWidth():
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 def actual(k):
  assert Path('05_bambu/colors').joinpath(p.evaluate('k=>pr[k].project',k)).is_file()
  assert p.evaluate('k=>$("go").getAttribute("href")===paths(pr[k])',k)
 checkWidth();snap('main')
 for i in ['back','G1','J2','cover']:
  p.locator('button[data-view="'+i+'"]').click()
  p.locator('#hero').evaluate('e=>e.decode()');assert p.locator('#hero').evaluate('e=>e.naturalWidth>500')
 p.locator('#zoom').click();assert p.locator('dialog').is_visible();p.locator('#close').click()
 for k in ['LP','LG','FO','FR','Q','JLG','JFR']:
  p.locator('button[data-job="'+k+'"]').click()
  actual(k)
  for page in p.locator('#tabs button').all():
   page.click();p.locator('#image').evaluate('e=>e.decode()')
   assert p.locator('#image').evaluate('e=>e.naturalWidth>=200')
   assert p.locator('#rows tr').count()>0
   checkWidth()
  if k=='FR':snap('red')
 p.locator('#query').fill('f52');p.locator('#query').press('Enter')
 assert p.locator('tr.hit b').inner_text()=='F52';actual('FR')
 snap('F52')
 p.locator('#extra').fill('15');assert p.locator('#moreLP').inner_text()=='509 g'
 keys=p.evaluate('Object.keys(R)')
 assert len(keys)==108
 p.evaluate('''()=>{for(const [k,u]of Object.entries(R)){find(k);if(document.querySelector("tr.hit b")?.textContent!==k||$("go").getAttribute("href")!==paths(pr[u.project]))throw Error(k)}}''')
 for w in (1090,872,736,430,390,345):
  p.set_viewport_size({'width':w,'height':845});p.evaluate('window.scrollTo(0,0)');checkWidth()
  if w in (872,390):snap('mobile'+str(w))
  p.evaluate('find("F52")');checkWidth()
  if w==390:snap('narrow')
 p.goto(Path('Colors.html').absolute().as_uri()+'#JF52',wait_until='load')
 p.locator('tr.hit b').get_by_text('JF52',exact=True).count()
 assert p.locator('tr.hit b').inner_text()=='JF52';actual('JFR')
 assert not errors and not net,(errors,net)
 print('108 records and seven archives checked; no remote requests',flush=True)
if __name__=='__main__':
 with sync_playwright() as p:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  flags=['--no-first-run','--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl']
  if '--cpu' in sys.argv:flags+=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
  b=p.chromium.launch(executable_path=exe,headless=True,args=flags,timeout=40000)
  try:
   page=b.new_page(viewport=dict(width=1512,height=955),device_scale_factor=1.)
   check(page)
  finally:b.close()
