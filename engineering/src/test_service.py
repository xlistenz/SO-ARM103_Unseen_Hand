"""Local-only UI smoke test. No device access."""
import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(os.environ.get('UH_TEMP','cache'))/'webtest';OUT.mkdir(parents=True,exist_ok=True)
def run(p):
 issues=[];net=[];keys=[]
 p.on('pageerror',lambda msg:issues.append(str(msg)[:400]))
 p.on('requestfailed',lambda r:issues.append(r.url[:160]))
 p.on('request',lambda r:net.append(r.url[:160]) if r.url.startswith(('http:','https:')) else None)
 s=Path('Service.html').absolute().as_uri()
 def picture(name,stage=False):
  p.wait_for_timeout(230)
  if stage:p.locator('#stage').screenshot(path=str(OUT/(name+'.png')),timeout=20000)
  else:p.screenshot(path=str(OUT/(name+'.png')),timeout=20000)
 p.set_default_timeout(11000)
 try:
  p.goto(s+'#F03',wait_until='domcontentloaded',timeout=60000)
  p.wait_for_selector('body[data-ready]',state='attached',timeout=65000)
  assert p.evaluate('document.body.dataset.ready')=='yes',p.locator('#loadMsg').inner_text()
  picture('serviceHome')
  p.locator('#play').click();p.wait_for_timeout(950);p.locator('#play').click()
  assert 0<float(p.locator('#travel').input_value())<1000
  for key in ['FB','FC','LB']:
   p.locator('[data-path='+key+']').click()
   li=p.locator('#grid button').evaluate_all('els=>els.map(a=>a.dataset.lid)')
   assert len(li)==8
   for c in li:
    p.locator('[data-lid='+c+']').click()
    assert p.locator('#part').text_content()==c and p.url.endswith('#'+c)
    assert (Path(p.locator('#source').get_attribute('href'))).exists()
    assert '0%'==p.locator('#pct').text_content()
    p.locator('#travel').evaluate('o=>{o.value=595;o.dispatchEvent(new Event("input"))}')
    assert p.locator('#pct').text_content()=='60%'
    p.locator('#next').click()
    assert float(p.locator('#travel').input_value())>595
    if '--every' in sys.argv or c in ('F03','F43','F24','F13','L43'):picture('svc'+c,True)
    keys.append(c)
    print(c,p.locator('#wire').inner_text(),p.locator('#body').inner_text(),flush=True)
   p.locator('#ghost').click()
   assert p.locator('#ghost').get_attribute('aria-pressed')=='true'
   for st in ['whole','solo','macro']:
    p.locator('#'+st).click()
    assert p.locator('#'+st).get_attribute('aria-pressed')=='true'
   p.locator('#all').click()
   assert p.locator('#all').get_attribute('aria-pressed')=='true'
   p.locator('#reset').click()
   assert p.locator('#all').get_attribute('aria-pressed')=='false'
  assert len(set(keys))==24
  p.locator('[data-path=FB]').click();p.locator('[data-lid=F43]').click()
  for w,h in [(1260,800),(880,780),(700,920),(390,844),(320,707)]:
   p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(180)
   dz=p.evaluate('document.documentElement.scrollWidth-innerWidth')
   picture('service'+str(w))
   assert dz<2,(w,dz)
  assert not net and not issues
  print('PASS',len(keys),flush=True)
 finally:print('errors',issues,'network',net,flush=True)
if __name__=='__main__':
 with sync_playwright() as pw:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  bo=pw.chromium.launch(executable_path=exe,headless=True,args=['--disable-extensions','--disable-background-networking','--enable-unsafe-swiftshader'])
  try:
   p=bo.new_page(viewport={'width':1360,'height':920},device_scale_factor=1);run(p)
  finally:bo.close()
