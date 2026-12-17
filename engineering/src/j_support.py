"""Merge the actual J-plate support toolpaths and the unchanged optional fixture projects.
The independent 143-part reference CSV is kept for comparison. No machine action is issued."""
import peel as p
import csv,json,sys,hashlib
from pathlib import Path
from studio import digest
from edition import current
from browserpack import js,b64
P=p.P;J=P/'colors';V=J/'support';V.mkdir(exist_ok=True)
source=p.read(J/'index.json')
joblist=[item for z in source.values()for item in z['items']]
main={e['code']:e for e in joblist}
firstdir=p.U;second=p.T/'support_J_detail'
kept=['tools','options','blocks','bench']
groups=['LP','LG','FO','FR','Q','JLG','JFR']+kept
def run():
 p.U=second;p.U.mkdir(exist_ok=True)
 data={};original=p.read(p.C/'all_projects.json')
 physical={r['code']:r for r in p.read(Path('04_cad/production_parts.json'))['items']}
 for e in sorted(joblist,key=lambda q:q['code']):
  code=e['code'];folder=p.T/'UH_Hues'/code
  assert digest(folder/e['filename'])==digest(J/e['project'])==e['sha256']
  size=p.read(folder/'centers.json');parts=p.read(folder/'weights.json')['parts']
  job=dict(validation_cache_sha256=digest(folder/'sliced.3mf'))
  for pack in e['plates']:
   for k in pack['codes']:
    base=physical[k];name=base['part'];w=parts[name]
    assert w['plate']==pack['index']
    r=dict(base,project_sha256=e['sha256'],project=code)
    meta=dict(original[k]['meta'],index=str(w['plate']),part_g='%.3f'%w['g'],assigned_extras_g='%.3f'%w['extra_g'],layer_count=str(w['layers']))
    result=p.one(r,folder,size[name],w,meta,job,.42)
    assert result['has_support']==(k in pack['supports'])
    data[k]=result
 p.U=firstdir
 for k,r in original.items():
  if r['project'] in kept:
   assert k not in data
   data[k]=r
 assert set(data)==set(original) and len(data)==143
 (V/'release.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 with (V/'release.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow('part,source,plate,has_support,segments,sample_count,length_mm,access_straight_168,access_flex_168,access_flex_300,worst_168_X,worst_168_Y,worst_168_Z,source_sha256'.split(','))
  for k,r in sorted(data.items()):
   o=r['profile'];a=[k,r['project'],r['plate'],int(r['has_support'])]
   if o:
    a.extend([o['segments'],o['supports_sampled'],o['support_length_mm'],o['axis_1.68']['clear_fraction'],o['flex_1.68']['clear_fraction'],o['flex_3.0']['clear_fraction']])
    a.extend(o['flex_1.68'].get('plate_xyz',['']*3))
   else:a.extend([0,0,0]+['']*6)
   a.append(r['source'][1]);w.writerow(a)
 print('J support complete',len(data),sum(r['has_support'] for r in data.values()),flush=True)
def assemble():
 data=p.read(V/'release.json');items=[];meta={}
 for code in groups:
  if code in kept:
   folder=P/code
   meta[code]=dict(file=current(folder).as_posix(),plates=[s['name']for s in p.rows(folder/'plates.csv')]);binpath=firstdir
  else:
   e=main[code];meta[code]=dict(file=(J/e['project']).as_posix(),plates=[s['name']for s in e['plates']]);binpath=second
  for k,r in sorted(data.items(),key=lambda entry:(entry[1]['plate'],entry[0])):
   if r['project']!=code:continue
   file=binpath/(k+'_0.42.bin')
   assert digest(file)==r['packed']
   items.append(dict(r,blob=b64(file.read_bytes())))
 assert len(items)==143
 h=Path('src/peel.html').read_text('utf8')
 tools="tools:'組裝治具',options:'配合選件',blocks:'測試方塊',bench:'傳動台架'"
 old="{main:'主盤及試片',lids:'J016 備用蓋',"+tools+"}"
 new="{LP:'01　主動臂紫',LG:'02　主動臂綠',FO:'03　從動臂橘',FR:'04　從動臂紅',Q:'00　試片',JLG:'J016　綠蓋',JFR:'J016　紅蓋',"+tools+"}"
 for a,b in [(old,new),("['lids','main']","['LP','LG','FO','FR','Q','JLG','JFR']"),('切片檢視　/　基準盤','切片檢視　/　配色 J'),('選擇基準專案','選擇列印檔'),('基準 3MF','對應 3MF'),('基準盤座標','列印盤座標'),('六個基準專案','七個 J 版用檔及四個配套專案'),('色檔分盤可能改變路徑，請在實際列印檔複查。','這是第一次重開的記錄，每次重切後仍須複查當次預覽。'),('05_bambu/support/all_projects.csv','05_bambu/colors/support/release.csv'),('05_bambu/support/all_projects.json','05_bambu/colors/support/release.json')]:
  assert a in h,a
  h=h.replace(a,b)
 vend=Path('src/vendor')
 h=h.replace('@@THREE@@',b64((vend/'three.module.min.js').read_bytes())).replace('@@CREDITS@@',(vend/'THREE-LICENSE.txt').read_text('utf8'))
 h=h.replace('@@ITEMS@@',js(items)).replace('@@META@@',js(meta))
 assert '@@' not in h
 Path('Supports.html').write_text(h,'utf8',newline='\n')
 print('published',len(h),flush=True)
if __name__=='__main__':
 if '--page' not in sys.argv:run()
 if '--data' not in sys.argv:assemble()
