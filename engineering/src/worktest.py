"""Offline QA for the local fit log. Runs only on a disposable local browser profile.
Fictitious inputs are thrown away, never installed in the user's deliverables."""
import os,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(os.environ.get('UH_TEMP','cache'))/'webtest';OUT.mkdir(exist_ok=True,parents=True)
def run(b):
 context=b.new_context(accept_downloads=True,viewport={'width':1320,'height':890})
 page=context.new_page()
 errors=[];net=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 page.route('http**/*',lambda route:route.abort())
 page.on('dialog',lambda d:d.accept())
 page.goto(Path('Fit_Check.html').resolve().as_uri())
 page.set_default_timeout(6500)
 page.screenshot(path=str(OUT/'logdesk.png'))
 print('load',page.locator('#cards').inner_text(),errors,net,flush=True)
 assert '0 / 17' in page.locator('#cards').inner_text()
 f=page.locator
 def tab(i):f('#tab'+str(i)).click()
 f('#b_M3').fill('88')
 assert f('#balance_M3').inner_text()=='缺 2'
 f('#b_M3').fill('90')
 f('#name').fill('測試 <重要> & 安全')
 f('#kitnotes').fill('檢查\\n第二行'.replace('\\n','\n'))
 tab(1)
 f('#len_F34').fill('120')
 assert '短於' in f('#line_F34').inner_text()
 f('#len_F34').fill('150');f('#od_F34').fill('3.2')
 assert '對應' in f('#line_F34').inner_text()
 f('#wire1').check()
 sw=f('#swap_F');line=f('#swapResult_F')
 for n in ('01','12','23','34','45','56'):
  f('#len_F'+n).fill('150')
  f('#od_F'+n).fill('3.2')
 assert '先核對' in line.inner_text()
 sw.select_option(index=1)
 assert '120 種' in line.inner_text() and '保留原位置' in line.inner_text()
 f('#len_F34').fill('118')
 assert '原 F34（118 mm）移至 F56' in line.inner_text(),line.inner_text()
 assert '原 F56（150 mm）移至 F34' in line.inner_text() and f('#len_F34').input_value()=='118'
 assert '原 L' not in line.inner_text()
 f('#len_F34').fill('80')
 assert '換位不能解決' in line.inner_text()
 f('#len_F34').fill('150');f('#len_F01').fill('118')
 assert '無法滿足' in line.inner_text()
 sw.select_option(index=2)
 assert '720 種' in line.inner_text() and '原 F01（118 mm）移至 F56' in line.inner_text()
 f('#od_F01').fill('3.4');assert '線徑超出' in line.inner_text()
 f('#od_F01').fill('3.2');f('#busr').fill('8')
 assert '彎曲條件' in line.inner_text()
 f('#busr').fill('6');assert '原 F56' in line.inner_text()
 line.scroll_into_view_if_needed()
 page.screenshot(path=str(OUT/'wire_swap.png'))
 sw.select_option(index=3)
 assert '保留原線號' in line.inner_text()
 sw.select_option(index=2)
 tab(2)
 f('#rod').select_option(label='6.1')
 assert 'VB' in f('#rec_rod').inner_text()
 f('#pilot').select_option(label='5.90')
 assert 'VH1' in f('#rec_pilot').inner_text()
 for key,label,expected in [('rod','6.0','VA'),('rod','6.3','VC'),('rod','6.2','主檔'),('rod','6.1','VB'),
    ('mesh','過緊','僅背托過緊才試 VD'),('peg','2.25 過緊','VE'),('peg','2.25 過鬆','VF'),('peg','2.25 合用','主檔'),
    ('pilot','5.70','VG1 ＋ VG2'),('pilot','5.90','VH1 ＋ VH2'),('hood','過緊','VJ · 短蓋試扣 0.16'),('hood','過鬆','VI · 短蓋試扣 0.31')]:
  f('#'+key).select_option(label=label)
  assert expected in f('#rec_'+key).inner_text(),(key,label,expected,f('#rec_'+key).inner_text())
  if key=='peg':
   targetgear={'2.25 合用':'F61','2.25 過緊':'VE','2.25 過鬆':'VF'}[label]
   assert f('.pinCard.focused').get_attribute('id')=='pin_'+targetgear
   if targetgear!='F61':assert 'S90 無法驗證' in f('#pcStatus').inner_text()
 pins=json.loads(Path('03_analysis/grip/sharing/pin_comparison.json').read_text('utf8'))
 f('#pcCase').select_option('ref');f('#pcGap').select_option('8')
 assert abs(float(f('#pin_F61 .ratio b').inner_text().split()[0])-pins['variants']['F61'][f('#pcDir').input_value()]['ref'][pins['steps'].index(8)]['factor'])<.000501
 f('#pinCompare').screenshot(path=str(OUT/'comparepins.png'))
 probe=page.evaluate("""()=>{
 const out=[]
 for(const caseId of ['ref','B1','B2'])for(const mode of Object.keys(modesPin))for(const gap of data.pins.steps){
  $('pcCase').value=caseId;$('pcDir').value=mode;$('pcGap').value=String(gap)
  $('pcGap').dispatchEvent(new Event('change',{bubbles:true}))
  for(const code of gearNames){
   let card=$('pin_'+code)
   out.push([caseId,mode,gap,code,card.querySelector('.ratio b').textContent,card.classList.contains('critical'),Array.from(card.querySelectorAll('.loadSplit b'),x=>x.textContent)])
  }
 }
 return out}""")
 assert len(probe)==324
 for kind,mode,gap,code,ratio,low,counts in probe:
  q=pins['variants'][code][mode][kind][pins['steps'].index(gap)]
  assert abs(float(ratio.split()[0])-q['factor'])<.000501 and low==(q['factor']<1)
  assert len(counts)==4 and all(abs(float(z[:-1])-u*100)<.0501 for z,u in zip(counts,q['worst_shares']))
 print('Verified load displays',len(probe),flush=True)
 f('#pcCase').select_option('ref');f('#pcGap').select_option('0');f('#pcDir').select_option('close_0.27')
 for k,target in [('empty','0.0144'),('B1','0.0436'),('B2','0.0758')]:
  assert f('#prnm_'+k).inner_text()==target
 f('#proof').screenshot(path=str(OUT/'witness_log.png'))
 f('#pr_B1').fill('0')
 assert f('#prnm_B1').inner_text()=='—' and '重量超出' in f('#prState').inner_text()
 f('#pr_B1').fill('50')
 assert f('#prnm_B1').inner_text()=='0.0439'
 f('#pr_gap_B1').fill('0')
 assert '停止試驗' in f('#prState').inner_text()
 f('#pr_gap_B1').fill('3.0')
 f('#pr_pins_B1').select_option(index=2)
 assert '停止試驗' in f('#prState').inner_text()
 f('#pr_pins_B1').select_option(index=1)
 assert '停止試驗' not in f('#prState').inner_text()
 tab(3);f('#p_F62R').check()
 assert '1 / 56' in f('#pcount').inner_text()
 guide=f('#cal_guide')
 for k,vals in [('l',[2420,2000,1510]),('w',[2,22,42,62,82]),('o',[230,1136,2042,2948,3854]),('c',[240,1146,2052,2958,3864])]:
  for i,x in enumerate(vals):f('#cal_'+k+str(i)).fill(str(x))
 f('#cal_probe').fill('2000')
 assert '42.00 mm' in guide.inner_text() and '2042' in guide.inner_text() and '2052' in guide.inner_text()
 f('#cal_probe').fill('0');assert '停止外推' in guide.inner_text()
 f('#cal_probe').fill('2420');assert '2.00 mm' in guide.inner_text()
 f('#cal_c0').fill('3000');assert '單調' in guide.inner_text()
 f('#cal_c0').fill('115');assert '餘量' in guide.inner_text()
 f('#cal_c0').fill('240')
 f('#cal_c4').fill('3333');assert '節距' in guide.inner_text()
 f('#cal_c4').fill('3864')
 f('#cal_jitter').fill('4');assert '0.38 mm' in guide.inner_text()
 page.screenshot(path=str(OUT/'logcal.png'))
 tab(4);f('#more').click()
 tr=json.loads(Path('03_analysis/reach/trial_torque.json').read_text(encoding='utf8'))
 def recheck(k):
  for i,v in enumerate(tr.values()):
   assert abs(float(f('#wtres_'+str(i)+'_1').inner_text())-v[k]['overall'])<=.000051
 recheck('100')
 s=f('#wtState')
 assert 'J1–J5 超額定 0／10' in s.inner_text()
 scale=json.loads(Path('03_analysis/reach/mass_basis.json').read_text(encoding='utf8'))
 for i,scene in enumerate(scale['grip']['scenarios'].values()):
  expected=scene['0.45/0.12/0/0/0']
  for col,first in [(5,3),(6,5)]:
   assert f('#wtres_'+str(i)+'_'+str(col)).inner_text().replace(' ','')=='／'.join(format(x,'.2f') for x in expected[first:first+2])
 page.evaluate("document.querySelector('.bar').style.position='static'")
 res=json.loads(Path('03_analysis/blocks/report.json').read_text(encoding='utf8'))['cases']
 low=json.loads(Path('03_analysis/flat/report.json').read_text(encoding='utf8'))['cases']
 def verifyflat(code):
  result=low[code]
  assert abs(float(f('#wtres_9_1').inner_text())-result['nominal']['peak_Nm'])<.000051
  assert abs(float(f('#wtres_9_3').inner_text())-result['grip']['nominal']['normal_N'])<.005001
 verifyflat('ref')
 for code in ['B1','B2']:
  f('#wt_shape').select_option(code)
  verifyflat(code)
  assert f('#weigh tbody tr:visible').count()==4
  assert code in s.inner_text()
  for j,b in enumerate(res.values()):
   info=b['cases'][code]
   assert abs(float(f('#wtres_'+str(j)+'_1').inner_text())-info['nominal']['peak_Nm'])<=.000051
   assert abs(float(f('#wtres_'+str(j)+'_3').inner_text())-info['grip']['nominal']['normal_N'])<=.0051
   assert abs(float(f('#wtres_'+str(j)+'_4').inner_text())-info['grip']['nominal']['tau_Nm'])<=.00051
 f('#weigh').screenshot(path=str(OUT/'weighB.png'))
 f('#wtCam').click()
 assert '超額定 3／4' in s.inner_text()
 f('#wtBase').click()
 assert f('#weigh tbody tr:visible').count()==10
 f('#weigh').screenshot(path=str(OUT/'weigh.png'))
 f('#wtCam').click();recheck('optional_camera_F')
 n=sum(v['optional_camera_F']['overall']>scale['limit'] for v in tr.values())+int(low['ref']['cam_Nm']>scale['limit'])
 assert '超額定 '+str(n)+'／10' in s.inner_text()
 f('#wt_motor').fill('461');assert '範圍' in s.inner_text() and '—'==f('#wtres_0_1').inner_text()
 f('#wtBase').click();recheck('100')
 f('#wt_load').fill('110');recheck('110')
 f('#wt_face').select_option('0.2');f('#wt_rail').select_option('0.25');f('#wt_cg').select_option('5/3/3')
 assert '四柱模型餘量不足 10／10' in s.inner_text()
 f('#weigh').screenshot(path=str(OUT/'weigh2.png'))
 page.evaluate("document.querySelector('.bar').style.position=''")
 f('#wt_load').fill('125');recheck('125')
 for j in range(10):f('#try_2_'+str(j)).select_option(label='成功')
 f('#mass2').fill('100');f('#range2').fill('160');f('#stable2').select_option(label='通過')
 f('#obj2').fill('小盒／測試')
 assert '本組達門檻' not in f('#grade2').inner_text()
 f('#cycles').fill('100')
 for k in ['empty','halt']:f('#'+k).select_option(label='通過')
 assert '本組達門檻' in f('#grade2').inner_text()
 f('#try_2_9').select_option(label='滑落')
 assert '有異常' in f('#grade2').inner_text()
 tab(5)
 f('#after').fill('測試記錄')
 state0=page.evaluate("Object.fromEntries(fields().map(el=>[el.id,el.type==='checkbox'?el.checked:el.value]))")
 with page.expect_download() as up:f('#save').click()
 p=OUT/'fit_mock.json'
 up.value.save_as(str(p))
 d=json.loads(p.read_text(encoding='utf-8'))
 assert d['values']==state0
 page.reload()
 f('#pick').set_input_files(p)
 page.wait_for_function("document.getElementById('status').textContent.startsWith('已讀入')")
 state1=page.evaluate("Object.fromEntries(fields().map(el=>[el.id,el.type==='checkbox'?el.checked:el.value]))")
 assert state0==state1
 print('restored',len(state0),flush=True)
 old=OUT/'old_mock.json'
 version=dict(d,values={k:v for k,v in d['values'].items() if not k.startswith(('wt_','cal_','swap_','pr_'))})
 old.write_text(json.dumps(version),encoding='utf8')
 f('#pick').set_input_files(old)
 page.wait_for_function("document.getElementById('status').textContent.endsWith('old_mock.json')")
 assert f('#wt_load').input_value()=='' and f('#cal_probe').input_value()=='' and f('#swap_F').input_value()=='' and f('#pr_B1').input_value()==''
 # A foreign project hash must be rejected without clearing form data.
 d['project']='000';d['values']['name']='BAD'
 q=OUT/'other_mock.json';q.write_text(json.dumps(d),encoding='utf-8')
 f('#pick').set_input_files(q)
 page.wait_for_function("document.getElementById('status').textContent.startsWith('無法讀取')")
 assert '重要' in f('#name').input_value()
 page.reload()
 page.pdf(path=str(OUT/'blank.pdf'),prefer_css_page_size=True,print_background=True)
 for size in [1320,840,390,320]:
  page.set_viewport_size({'width':size,'height':880})
  for i in range(6):
   tab(i)
   width=page.evaluate("document.body.scrollWidth")
   assert width<=size+1,(size,i,width)
   if size==390 and i in [0,2,4] or size==1320 and i in [1,2,3,4,5]:
    page.screenshot(path=str(OUT/f'log{size}_page{i}.png'))
 print('errors',errors,'remote requests',net,flush=True)
 assert not (errors or net)
 context.close()
if __name__=='__main__':
 with sync_playwright() as p:
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('UH_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe'),args=['--disable-background-networking'])
  run(b);b.close()
