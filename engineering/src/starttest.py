"""Navigate the static project selector on a new offline Chrome profile. Never opens a 3MF."""
import os,json,csv
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(os.environ.get('UH_TEMP','cache'))/'webtest';OUT.mkdir(exist_ok=True,parents=True)
def test(browser):
 ctx=browser.new_context(accept_downloads=True,viewport=dict(width=1440,height=1030),reduced_motion='reduce')
 p=ctx.new_page();net=[];errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 p.route('http**/*',lambda route:route.abort())
 p.goto(Path('START.html').resolve().as_uri());p.set_default_timeout(4800)
 f=p.locator
 def snap(name):p.screenshot(path=str(OUT/(name+'.png')))
 def tab(i):f('#tab'+str(i)).click()
 def preset(k):f('[data-set="'+k+'"]').click()
 def checked(k):return f('input[value="'+k+'"]').is_checked()
 def tick(k):f('input[value="'+k+'"]').click()
 assert f('#total').inner_text()=='97.8 g' and f('#elapsed').inner_text()=='14 小時 53 分'
 assert f('#amount').inner_text().startswith('3 盤')
 snap('start_main')
 preset('build')
 assert f('#total').inner_text()=='1,043.3 g' and f('#elapsed').inner_text()=='111 小時 50 分'
 assert f('#amount').inner_text()=='8 盤　56 件'
 f('summary').filter(has_text='同色兩卷').click()
 f('#stock').fill('1000');assert '還差 148 g' in f('#stockNote').inner_text()
 f('#reserve').fill('0');f('#stock').fill('1050');assert '足夠' in f('#stockNote').inner_text()
 f('#stock').fill('1000');f('#reserve').fill('1000');assert f('#csv').is_disabled()
 f('#reserve').fill('10');preset('main')
 assert f('#total').inner_text()=='1,141.0 g' and f('#elapsed').inner_text()=='126 小時 43 分'
 # Exercise integer-weight split and compare with exhaustive assignment of all eleven main plates.
 import math
 for value in ('400','0'):
  f('#stockB').fill(value)
  assert f('#spools').is_visible()
  assert ('可分完' if value=='400' else '整盤無法分完') in f('#spools').inner_text()
 f('#stockB').fill('-1');assert f('#csv').is_disabled()
 f('#stockB').fill('400');f('#stock').fill('');assert f('#csv').is_disabled()
 f('#stock').fill('1000');assert not f('#csv').is_disabled()
 options=p.evaluate("""()=>{
   const opts=[]
   for(const reserve of [0,10,17,100])for(let a=0;a<2250;a+=31)
    opts.push([a,reserve,allocation(current(),reserve,a,200)])
   return [current().map(q=>[q.id,q.g]),opts]
 }""")
 for a,res,assign in options[1]:
  g={k:math.ceil(v*(1+res/100)*1000) for k,v in options[0]}
  total=sum(g.values())
  abest=max(sum(v for i,v in enumerate(g.values()) if mask&(1<<i)) for mask in range(1<<len(g))
             if sum(v for i,v in enumerate(g.values()) if mask&(1<<i))<=a*1000)
  assert sorted(assign['left']+assign['other'])==sorted(g) and sum(g[k] for k in assign['left'])==abest
  assert assign['first']==math.ceil(abest/100)/10 and assign['second']==math.ceil((total-abest)/100)/10
  assert assign['shortage']==max(0,math.ceil((total-abest-200000)/100)/10)
 print('spool cases',len(options[1]),f('#spools').inner_text()[:100],flush=True)
 with p.expect_download() as down:f('#csv').click()
 roll=OUT/'spools_test.csv';down.value.save_as(str(roll))
 with roll.open(encoding='utf-8-sig',newline='') as fp:rs=list(csv.reader(fp))
 assert len(rs)==19 and {r[11] for r in rs[1:12]}=={'A','B'} and all(len(r)==12 for r in rs)
 assert rs[-1][3]=='整盤可分配'
 for spool,available in (('A',1000),('B',400)):
  assert sum(float(r[6]) for r in rs[1:12] if r[11]==spool)*1.1<available+.001
 p.evaluate("document.getElementById('tabs').scrollIntoView()");snap('spoolplan')
 f('#stockB').fill('')
 hdr=0;codes=[]
 for j,n in enumerate([11,2,2,2,12,3]):
  tab(j)
  assert Path(f('#project').get_attribute('href')).is_file()
  p.wait_for_function("Array.from(document.images).every(im=>im.complete&&im.naturalWidth>0)")
  assert f('.pt').count()==n
  for i in range(n):
   btn=f('.pt button').nth(i);code=btn.get_attribute('data-p')
   btn.click();assert f('#pop').is_visible()
   assert code in f('#popTitle').inner_text()
   keys=json.loads(Path('04_cad/sections/parts_check.json').read_text(encoding='utf8'))['printed_parts']
   codeSet={q.split(' - ')[0] for q in f('#popRows tr td:first-child').all_text_contents()}
   needs=sorted({d['page'] for d in keys if d['code'] in codeSet})
   assert len(needs)>0 and [a.get_attribute('href') for a in f('#pop .psl a').all()]==['Parts_1to1_zh-TW.pdf#page='+str(n) for n in needs]
   if code=='05':snap('start_detail')
   hdr+=f('#popRows tr').count();codes.append(code)
   f('#close').click()
 assert hdr==143 and len(set(codes))==32
 print('32 plate dialogs, 143 parts',flush=True)
 preset('build');tab(5);tick('J-L');tick('J-F');tick('J-C')
 assert 'JF52' in f('#alerts').inner_text()
 assert f('#amount').inner_text()=='9 盤　57 件'
 tab(0);assert not checked('06L') and not checked('06F')
 tick('06L');tab(5);assert checked('J-F') and not checked('J-L')
 preset('none')
 assert f('#csv').is_disabled()
 tab(4)
 tick('VA');tick('VC');assert checked('VC') and not checked('VA')
 tick('VE');tick('VF');assert checked('VF') and not checked('VE')
 tick('VG1');assert checked('VG2')
 tick('VH2');assert checked('VH1') and not checked('VG1') and not checked('VG2')
 tick('VH1');assert not checked('VH2')
 tick('VI');tick('VJ');assert not checked('VI') and checked('VJ')
 f('#autofit summary').click()
 p0=OUT/'selector_mock.json'
 def prepare():
  info={'type':'UnseenHand-fit','version':'UH02H.1','project':p.evaluate('catalog.groups[0].signature'),
        'values':{k:'' for k in ['rod','lip','pilot','thread','peg','mesh','lock','hood','bend']}}
  info['values'].update(rod='6.1',pilot='5.70',hood='過緊',mesh='過緊',peg='2.25 過鬆')
  return info
 def supply(s):
  p0.write_text(json.dumps(s),encoding='utf8')
  f('#pick').set_input_files(p0)
 z=prepare();supply(z)
 p.wait_for_function("!document.getElementById('apply').hidden")
 assert 'VJ' in f('#result').inner_text() and '手選 VD' in f('#result').inner_text()
 f('#apply').click()
 assert set(p.evaluate('Array.from(chosen)'))=={'VB','VG1','VG2','VJ','VF'}
 z['values']['hood']='過鬆';supply(z)
 p.wait_for_function("document.getElementById('result').textContent.includes('VI')")
 f('#apply').click()
 assert 'VI' in p.evaluate('Array.from(chosen)')
 z['project']='bad';supply(z)
 p.wait_for_function("document.getElementById('result').textContent.startsWith('無法')")
 assert 'VI' in p.evaluate('Array.from(chosen)')
 if (OUT/'fit_mock.json').is_file():
  actual=json.loads((OUT/'fit_mock.json').read_bytes());supply(actual)
  p.wait_for_function("!document.getElementById('apply').hidden")
  assert all(i in f('#result').inner_text() for i in ['VB','VH1','VH2','VI'])
  f('#apply').click()
  assert checked('VI')
 snap('start_options')
 preset('start');tab(1);tick('T74+82');tab(2);tick('B1');tick('B2');tab(3);tick('T90–92');tick('S90')
 assert f('#amount').inner_text().startswith('8 盤')
 with p.expect_download() as event:f('#csv').click()
 out=OUT/'planner_mock.csv';event.value.save_as(str(out))
 with out.open(encoding='utf-8-sig',newline='') as fp:rows=list(csv.reader(fp))
 assert len(rows)==12 and len(set(r[-1] for r in rows[1:9]))==4
 assert abs(sum(float(row[6]) for row in rows[1:9])-float(rows[9][6]))<.004
 assert all(Path(q[9]).is_file() for q in rows[1:9])
 print('CSV rows, mass',len(rows),rows[9][6],flush=True)
 f('#autofit summary').click()
 for wid in (1440,1120,980,850,768,540,390,320):
  p.set_viewport_size({'width':wid,'height':910})
  for j in range(6):
   tab(j)
   assert p.evaluate("document.body.scrollWidth")<=wid+1,(wid,j)
  if wid in (390,850):
   tab(0);p.evaluate("window.scrollTo(0,0)");snap('start'+str(wid));f('#tabs').scroll_into_view_if_needed()
   p.evaluate("document.getElementById('tabs').scrollIntoView()");snap('startlist'+str(wid))
 print('offline selector',errors,net,flush=True)
 assert not errors and not net
 ctx.close()
if __name__=='__main__':
 with sync_playwright() as r:
  b=r.chromium.launch(headless=True,executable_path=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe'),args=['--disable-background-networking'])
  try:test(b)
  finally:b.close()
