"""Unpack a fresh archive in a scratch directory and test local browser use in isolation.
Usage: python src/portable_check.py PATH_TO_ZIP NEW_DESTINATION
No printer connection is made. Dependencies for this optional publication check are
Playwright and an existing Chrome or an executable selected with UH_BROWSER.
"""
from pathlib import Path
import csv,os,sys,json,hashlib,tempfile,re,zipfile,subprocess
from urllib.parse import unquote,urlparse
from playwright.sync_api import sync_playwright
def digest(f):
 with f.open('rb') as b:return hashlib.file_digest(b,'sha256').hexdigest()
def extract(archive,dest):
 archive=archive.resolve();dest=dest.resolve()
 assert not dest.is_relative_to(Path(__file__).resolve().parents[1])
 assert digest(archive)==Path(str(archive)+'.sha256').read_text('utf8').split()[0]
 dest.mkdir(exist_ok=False,parents=True)
 with zipfile.ZipFile(archive)as z:
  keys=z.namelist()
  assert len({s.casefold()for s in keys})==len(keys)
  for k in keys:
   assert (dest/k).resolve().is_relative_to(dest) and ':' not in k and '\\' not in k
  z.extractall(dest)
 root,=dest.iterdir()
 assert root.name in ('J_Print','v02')
 records=[row.split('  ',1)for row in (root/'SHA256SUMS.txt').read_text('utf8').splitlines()]
 for sha,path in records:
  f=(root/path).resolve()
  assert f.is_relative_to(root) and sha==digest(f),(path,sha)
 assert set(p.relative_to(root).as_posix() for p in root.rglob('*')if p.is_file())=={k for _,k in records}|{'SHA256SUMS.txt'}
 print('Local files extracted, checksums verified',root.name,len(records),flush=True)
 return root
def browser(root):
 small=root.name=='J_Print'
 project=datafile=root if small else root/'05_bambu/colors'
 source=json.loads((project/'index.json').read_text('utf8'))
 assert len(list(project.glob('*.3mf')))==4
 for group in source.values():
  for record in group['items']:
   f=project/record['project']
   assert f.is_file() and digest(f)==record['sha256'],f
   with zipfile.ZipFile(f) as z:
    assert not z.testzip()
    assert not any(k.endswith('.gcode')for k in z.namelist())
    assert json.loads(z.read('Metadata/project_settings.config'))['filament_colour']==[record['hue']]
 print('Seven 3MF file digests, colors and project contents verified',flush=True)
 errors=[];requests=[];notfound=[];outside=[]
 with sync_playwright() as p:
  exe=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
  b=p.chromium.launch(executable_path=exe,headless=True,args=['--no-first-run','--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl'])
  def openp(url):
   t=b.new_page(viewport=dict(width=1366,height=910))
   t.on('pageerror',lambda e:errors.append(str(e)))
   t.on('request',lambda r:requests.append(r.url[:160]) if r.url.startswith('http') else None)
   t.on('requestfailed',lambda r:notfound.append(r.url[:160]) if r.url.startswith('file:') else None)
   t.route('http**/*',lambda route:route.abort())
   key,_,tail=url.partition('#')
   t.goto((root/key).as_uri()+('#'+tail if tail else ''),wait_until='load',timeout=100000)
   return t
  def links(t):
   q=t.evaluate('''()=>[...document.querySelectorAll('a[href],img[src]')].map(e=>e.href||e.src).filter(s=>s&&s.startsWith('file:'))''')
   for u in q:
    f=Path(unquote(urlparse(u).path).lstrip('/')).resolve()
    if not f.exists() or not f.is_relative_to(root):outside.append(str(f))
   return len(q)
  try:
   t=openp('START.html'if small else 'Colors.html')
   t.locator('body[data-ready=yes]').wait_for(state='attached',timeout=30000)
   checked=links(t)
   for k in t.evaluate('Object.keys(R)'):
    t.evaluate('k=>find(k)',k)
    t.locator('#image').evaluate('(o)=>o.decode()')
    assert t.locator('tr.hit b').inner_text()==k
    assert t.evaluate('k=>$("go").getAttribute("href")===paths(pr[R[k].project])',k)
   for n in ('LP','LG','FO','FR','Q','JLG','JFR'):
    t.evaluate('k=>jump(k)',n);checked+=links(t)
   for btn in t.locator('#views button').all():
    btn.click();t.locator('#hero').evaluate('e=>e.decode()')
   if root!=Path(__file__).resolve().parents[1]:t.screenshot(path=str(root.parent/'portable.png'))
   t.close();print('Checked colour view, 108 labels, local links',checked,flush=True)
   if not small:
    for path in ['START.html','UnseenHand.html','Supports.html#F52','Fit_Check.html','Engineering.html','Service.html','06_design/Studio.html','06_design/Topology.html','06_design/conceal/paths.html','06_design/conceal/index.html','04_cad/comparison/index.html']:
     t=openp(path)
     if path in ['UnseenHand.html','Supports.html#F52']:
      t.locator('body[data-ready=yes]').wait_for(state='attached',timeout=60000)
     if path=='START.html':assert t.locator('.jfiles a').count()==4
     if path=='UnseenHand.html':assert t.locator('#twoTone').is_checked() and '握把與蓋' in t.locator('#labels').inner_text() and '夾指與蓋' in t.locator('#labels').inner_text()
     if path=='Supports.html#F52':assert t.locator('#project').input_value()=='FR' and t.locator('#pick').input_value()=='F52'
     print(path,links(t),t.title()[:36],flush=True)
     t.close()
  finally:b.close()
 print('errors',errors[:3],'outside',outside[:8],'requests',requests[:3],'missing',notfound[:3],flush=True)
 assert not errors and not notfound and not outside and not requests
if __name__=='__main__':
 if not __debug__:raise SystemExit('Checks require normal Python')
 path=Path(sys.argv[2])
 if '--open' in sys.argv:
  r=path.resolve()
 else:r=extract(Path(sys.argv[1]),path)
 browser(r)
