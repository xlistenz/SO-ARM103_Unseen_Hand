"""Offline viewer smoke, geometry decoding and controls. --all opens every part."""
from webtest import *
def check(p):
 errors=[];net=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda m:print(m.type,m.text[:240],flush=True) if m.type in ['error'] else None)
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.route('http**/*',lambda route:route.abort())
 p.goto(Path('Supports.html').absolute().as_uri()+'#F20',wait_until='domcontentloaded',timeout=95000)
 def wait(k):
  p.locator('body[data-key="'+k+'"][data-ready=yes]').wait_for(state='attached',timeout=40000)
  assert p.locator('#pick').input_value()==k
  assert not p.evaluate("document.documentElement.scrollWidth>innerWidth+1")
 def snap(name):
  p.wait_for_timeout(400);p.screenshot(path=str(OUT/('peel_'+name+'.png')),full_page=True)
 wait('F20');snap('main')
 p.locator('#top').click()
 p.locator('#z').evaluate('(e)=>{e.value=16;e.dispatchEvent(new Event("input"))}')
 snap('top')
 p.locator('#project').select_option('LP');p.wait_for_timeout(240)
 p.locator('#pick').select_option('L02');wait('L02')
 p.locator('#find').click();snap('narrow')
 p.locator('#reset').click();p.locator('#lines').uncheck();p.locator('#spots').uncheck()
 p.locator('#shell').click()
 k=p.evaluate('U[(U.indexOf(A)+1)%U.length].key');assert k!='L02'
 p.locator('#next').click();wait(k)
 p.locator('#project').select_option('JFR');p.wait_for_timeout(230)
 p.locator('#pick').select_option('JF52');wait('JF52')
 p.set_viewport_size({'width':390,'height':850});snap('mobile')
 p.set_viewport_size({'width':1200,'height':812})
 p.locator('#lines').check();p.locator('#spots').check()
 opts=p.evaluate('I.map(i=>i.key)')
 assert len(set(opts))==len(opts)==143
 print('online',len(net),'errors',len(errors),'parts',len(opts),flush=True)
 if '--all' in sys.argv:
  for j,k in enumerate(opts):
   p.evaluate('k=>showPart(k)',k);wait(k)
   info=p.evaluate('''()=>({geo:lid.geometry.getAttribute("position").count,
   mm:!!A.profile,n:paths.children.reduce((n,v)=>n+v.geometry.getAttribute("position").count,0),
   q:Object.values(A.path_count).reduce((n,v)=>n+v,0),
   s:Object.values(A.samples).reduce((n,v)=>n+v,0),
   t:points.children.reduce((n,v)=>n+v.geometry.getAttribute("position").count,0)})''')
   assert info['geo']>0 and (info['n']>0)==info['mm'] and info['n']==2*info['q'] and info['s']==info['t'],(k,info)
   if j%20==0:print(j,k,info,flush=True)
 assert not errors and not net,(errors,net)
 print('all checks passed',flush=True)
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
