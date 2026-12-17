"""Check both scenarios in 840 grid cells. Reopen representative pose links in offline WebGL."""
from webtest import *
from angular import T,load
from math import isclose
def test(p):
 base=Path('06_design/conceal')
 fail=[]
 p.on('request',lambda r:fail.append(r.url) if r.url.startswith('http') else None)
 p.on('pageerror',lambda e:fail.append(str(e)))
 p.route('http**/*',lambda r:r.abort())
 p.goto((base/'paths.html').absolute().as_uri())
 print('page',p.title(),flush=True)
 shots=[]
 for width in (1390,1051,980,730,660,465,359,322):
  p.set_viewport_size(dict(width=width,height=905))
  for mode in (1,0):
   p.locator('#kind button').nth(mode).click()
   assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
   if width in [1390,359] and mode==0:p.screenshot(path=str(OUT/('az'+str(width)+'.png')),full_page=True)
 p.set_viewport_size(dict(width=1320,height=845))
 bank=load(T/'result.json')
 for m,tag in enumerate(['BUS','BUS_CAM']):
  p.locator('#scenario button').nth(m).click()
  p.locator('#scope button').nth(1).click()
  assert p.locator('#lines tr').count()==6+m
  assert p.locator('#pct').inner_text()=='%.1f%%'%bank[tag]['pct']
  for id,key in [('weak','min_case'),('best','max_case'),('worst',None)]:
   p.locator('#'+id).click()
   loc=bank[tag][key] if key else load(T/'segments.json')[tag]['largest']
   assert p.evaluate('[route,frame,az]')==loc
   for side in 'FL':
    n=['worst','weak','best'].index(id);p.locator('#caps button').nth(n).click()
    url=p.locator('#arm'+side).evaluate('e=>e.href')
    shots.append((m,n,side,loc,url))
  p.locator('#caps button').nth(2).click()
  for i,name in enumerate(bank['paths']):
   p.select_option('#route',value=str(i))
   assert p.locator('#grid button').count()==84
   check=p.evaluate("""()=>Array.from(document.querySelectorAll('#grid button'),(a,k)=>{
    a.click();const pos=pick(),u=document.getElementById('armF').href.split('#')[1];
    return [document.getElementById('result').textContent,u,document.querySelector('#values div:last-child span:last-child').textContent]
   })""")
   values=load(T/(name+'.json'))['metrics']['with_cam' if m else 'bus']
   for k,(label,u,val) in enumerate(check):
    j,h=divmod(k,12);a=values[j][h]
    assert u==f'lead-{i}-{j}-{h}-F-{m}-2'
    assert abs(float(label.split(' ')[1][:-1])-100*(1-a[2]/a[1]))<.051
    assert abs(float(val)-a[2])<.0505
  p.locator('#goMean').click();assert p.evaluate("az")==[10,11][m]
  p.locator('#goWorst').click();assert p.evaluate("az")==[9,5][m]
  print(tag,840,flush=True)
 for i,(m,n,side,(k,j,h),url) in enumerate(shots):
  p.goto(url)
  p.locator('body[data-ready=yes]').wait_for(state="attached",timeout=50000)
  p.locator(f'[data-arm={side}][aria-pressed=true]').wait_for(state="attached",timeout=6500)
  expected=load(T/(bank['paths'][k]+'.json'))['snaps'][j]
  assert p.locator('#cam').is_checked()==bool(m)
  assert p.locator('#cap').is_checked()==bool(n) and p.locator('#short').is_checked()==(n==1)
  assert isclose(float(p.locator('#width').input_value()),expected['width'])
  for u,d in enumerate(expected['angles'][side][:5]):
   assert abs(float(p.locator('#outJ'+str(u)).inner_text().replace('°',''))-d)<.051
  print('link',i,url.split('#')[1],flush=True)
  if i in [0,3,5,10,11]:
   p.wait_for_timeout(285)
   p.screenshot(path=str(OUT/('matched'+str(i)+'.png')))
 assert not fail,fail
 print('offline checks passed',flush=True)
if __name__=='__main__':
 with sync_playwright() as tool:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  bo=tool.chromium.launch(executable_path=exe,headless=True,args=['--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl','--enable-unsafe-swiftshader'])
  try:test(bo.new_page())
  finally:bo.close()
