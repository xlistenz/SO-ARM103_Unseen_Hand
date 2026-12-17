"""Check all 58 items and accurate SVG profiles with an isolated browser."""
from webtest import *
from studio_gallery import pack
def test(p):
 failures=[]
 p.on('pageerror',lambda msg:failures.append(str(msg)))
 p.on('request',lambda r:failures.append(r.url) if r.url.startswith('http') else None)
 p.on('requestfailed',lambda r:failures.append(r.url))
 p.route('http**/*',lambda r:r.abort())
 p.goto(Path('06_design/Studio.html').resolve().as_uri())
 items,images=pack();total=0
 assert p.locator('#rail button').count()==len(items)==17 and len(images)==46
 for i,a in enumerate(items):
  p.locator('#rail button').nth(i).click()
  assert p.locator('#title').inner_text()==a['title']
  for j,m in enumerate(a['modes']):
   if j:p.locator('#modes button').nth(j).click()
   assert p.url.endswith('#%s-%d'%(a['id'],j))
   if m['file']:
    assert p.locator('#photo').is_visible() and not p.locator('#section').is_visible()
    assert p.locator('#full').get_attribute('href')==m['file']==p.locator('#photo').get_attribute('src')
    assert p.eval_on_selector('#photo','async img=>{await img.decode();return img.naturalWidth}')>180
   else:
    assert p.locator('#section').is_visible() and not p.locator('#photo').is_visible()
    assert p.locator('#section path[fill-rule]').count()==sum(map(len,m['data']['profiles'].values()))
   total+=1
 p.keyboard.press('ArrowRight')
 assert p.url.endswith('#cover-0')
 for w,h in ((1460,980),(1070,814),(801,806),(744,910),(392,840),(321,680)):
  p.set_viewport_size(dict(width=w,height=h))
  p.locator('#groups button').nth(2).click()
  p.keyboard.press('ArrowRight')
  p.locator('#modes button').nth(6).click()
  p.reload()
  assert p.locator('#section').is_visible()
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
  p.screenshot(path=str(OUT/('album'+str(w)+'.png')),full_page=True)
 assert total==58 and not failures,failures
 print('verified',total,len(images),'images, all sections, 6 sizes, no external requests')
if __name__=='__main__':
 with sync_playwright() as pw:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  bo=pw.chromium.launch(executable_path=exe,headless=True,args=['--disable-background-networking'])
  try:test(bo.new_page(viewport=dict(width=1390,height=880)))
  finally:bo.close()
