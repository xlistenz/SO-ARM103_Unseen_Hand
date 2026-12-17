"""Offline tests. Only opens locally built HTML."""
from pathlib import Path
import os,sys,json,shutil
from playwright.sync_api import sync_playwright
T=Path(os.environ['UH_TEMP'])/'J驗證 單檔'
T.mkdir(exist_ok=True)
local=T/'分色定位.html'
shutil.copy2('../../UnseenHand_J_Service.html',local)
I=json.loads(Path('05_bambu/colors/index.json').read_text('utf8'))['standard']['items']
G={k:(a['hue'],r['index'])for a in I for r in a['plates']for k in r['codes']}
errors=[];network=[]
def run(p):
 p.on('pageerror',lambda e:errors.append(str(e)[:240]))
 p.on('requestfailed',lambda r:errors.append(r.url[:85]))
 p.on('request',lambda r:network.append(r.url[:90]) if r.url.startswith(('http:','https:'))else None)
 p.set_default_timeout(9500)
 pg=local.as_uri()
 def show(name):
  p.wait_for_timeout(125)
  p.screenshot(path=str(T/(name+'.png')),timeout=23000)
 def size(w,h):
  p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(95)
  assert p.evaluate('document.documentElement.scrollWidth-innerWidth')<=1,w
 def tap(sel):p.locator(sel).click()
 def load(h):
  p.goto(pg+h,wait_until='domcontentloaded',timeout=32000)
  p.wait_for_selector('body[data-ready]',state='attached',timeout=34000)
  assert p.evaluate('document.body.dataset.ready')=='yes',errors
 def mark(s):p.locator(s).check()
 def download():
  with p.expect_download(timeout=5500)as info:tap('#exportData')
  return json.loads(info.value.path().read_bytes())
 def upload(v):p.locator('#uploadJ').set_input_files({'name':'check.json','mimeType':'application/json','buffer':json.dumps(v).encode('utf-8')})
 load('')
 print('ready',p.title(),flush=True);show('start')
 tap('#openStock');show('stock')
 assert p.locator('[data-key]').count()==56 and p.locator('.stockCard').count()==10
 p.locator('#filterPart').fill('f52')
 assert p.locator('[data-key]').count()==1
 mark('[data-print=F52]');tap('[data-key=F52]')
 assert '第 1 盤' in p.locator('#pill').inner_text()
 tap('#macro');tap('#light');show('F52');tap('#light');mark('#lidDone')
 tap('#openStock');v=download();print('export',v,flush=True);assert v['printed']==['F52']and v['fitted']==['F52']
 upload({'type':'UH02H-J-1','printed':['L51'],'fitted':['F64L']});p.wait_for_function("document.querySelector('#msgJ').innerText.includes('無法')")
 assert download()==v
 upload({'type':'UH02H-J-1','printed':['L51'],'fitted':['F42']});p.wait_for_function("document.querySelector('#msgJ').innerText.includes('已合併')")
 v=download();assert v['printed']==['F52','L51']and v['fitted']==['F42','F52']
 p.locator('#filterPart').fill('');mark('#toDo');assert p.locator('[data-key]').count()==54;p.locator('#toDo').uncheck()
 tap('[data-key=L20]');show('L20');tap('#itemNear');show('L20near')
 tap('#itemFull');tap('#earlier');tap('#later');tap('#itemReset')
 print('UI verified',flush=True)
 for w,h in [(320,670),(390,844),(760,900),(1080,730),(1480,940)]:
  size(w,h);tap('#openStock')
  assert p.locator('#stock').evaluate("e=>e.scrollWidth-e.clientWidth")<=1
  if w==390:show('smallStock')
  tap('[data-key=F61]');size(w,h)
  if w==390:show('smallPart')
  tap('#toHood');size(w,h)
  if w==390:show('smallLids')
  tap('#openStock');tap('[data-key=L20]')
 print('Sizes verified',flush=True)
 size(1130,770)
 result=p.evaluate("""() => {
  const ticks=[], $=id=>document.getElementById(id), hit=id=>$(id).click();
  hit('openStock');
  const ks=Array.from(document.querySelectorAll('[data-key]'),b=>b.dataset.key);
  for(const k of ks){
    document.querySelector('[data-key="'+k+'"]').click();
    if($('stock').open||$('part').textContent!==k)throw Error(k);
    if(document.body.classList.contains('piece')){
      for(const id of ['itemOnly','itemNear','itemFull','itemReset'])hit(id);
      if($('pieceHead').textContent.indexOf(k)<0)throw Error(k+' info');
      ticks.push([k,'p',$('pieceLoc').textContent,$('sampleHue').style.background]);
    }else{
      for(const id of ['macro','ghost','solo','whole','all','reset'])hit(id);
      for(const n of [0,100,445,930,1000]){
        $('travel').value=n;$('travel').dispatchEvent(new Event('input'));
        if(+$('travel').value!==n)throw Error(k+' travel');
      }
      if(!$('where').textContent||$('where').textContent.includes('NaN')||+ $('wire').textContent.replace('≥ ','')<=0||+$('body').textContent<=0)throw Error(k+' clearance');
      ticks.push([k,'c',$('pill').textContent,$('count').textContent]);
    }
    hit('openStock');
  }
  return ticks;
 }""")
 assert set(v[0] for v in result)==set(G)and len(result)==56
 assert sum(v[1]=='c'for v in result)==24
 assert all(f'第 {G[q[0]][1]} 盤'in q[2]for q in result)
 print('All items',len(result),'covers',sum(v[1]=='c'for v in result),flush=True)
 tap('[data-key=F43]');tap('#macro');tap('#play');p.wait_for_timeout(1100);tap('#play')
 assert 0<float(p.locator('#travel').input_value())<1000
 show('F43')
 tap('#openStock');tap('[data-key=F62L]');show('jaw')
 load('#F64R');p.wait_for_function("document.querySelector('#pieceHead').innerText.includes('F64R')");assert p.locator('#printers').inner_text()=='2 / 56'
 p.goto('about:blank');load('#F64R');assert 'F64R' in p.locator('#pieceHead').inner_text()
 assert p.locator('#printers').inner_text()=='0 / 56'
 tap('#toHood');tap('#openStock');upload(v);p.wait_for_function("document.querySelector('#msgJ').innerText.includes('已合併')")
 assert download()==v
 assert errors==[]and network==[],(errors,network)
 print('PASS',flush=True)
if __name__=='__main__':
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe'),headless=True,args=['--disable-extensions','--disable-background-networking','--enable-unsafe-swiftshader'])
  try:
   p=b.new_page(viewport={'width':1360,'height':910},device_scale_factor=1)
   run(p)
  finally:
   print('errors',errors[:4],'network',network[:2],flush=True)
   b.close()
