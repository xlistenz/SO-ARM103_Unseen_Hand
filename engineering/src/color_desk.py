"""Build an offline plate selector and sizing table for the selected colour variant."""
from pathlib import Path
import csv,json,hashlib
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load():
 root=Path('05_bambu/colors')
 data=read(root/'index.json')
 seq={};alt={};records={}
 for category,g in data.items():
  for r in g['items']:
   f=root/r['project'];assert sha(f)==r['sha256']
   q=f.parent/'audit'/r['code']
   meta=read(q/'checked_project.json')
   index={s['part'].split()[0]:s for s in meta['objects']}
   source=Path('05_bambu')/('lids' if category=='alternates' else '')
   order={x['name'].split()[0]:x for x in csv.DictReader((source/'parts.csv').open(encoding='utf-8-sig'))}
   for plate in r['plates']:
    p=plate['index']
    im=q/'previews'/('plate_%02d.png'%p)
    assert im.exists()
    plate['image']=im.as_posix()
    for k in plate['codes']:
     assert k not in records
     part=index[k];assert part['plate']==p
     m=order[k]
     records[k]=dict(name=part['part'],walls=m['walls'],fill=m['infill'],layer=m['layer_height'],pattern=m['pattern'],brim=m['brim_setting_mm'] if m['brim']!='no_brim' else 0,base=plate['source_index'],support=k in plate['supports'],plate=p,project=r['code'])
     if category=='standard':seq[k]=r['code']
     if category=='alternates':alt[k[1:]]=r['code']
   for key in ['stamp','reference_sha256','check']:r.pop(key)
 assert len(seq)==56 and len(alt)==24 and len(records)==108
 assert all('J'+seq[k]==v for k,v in alt.items())
 return dict(data=data,records=records)
def build():
 base=Path('src/colors.html').read_text('utf8');data=load()
 h=base.replace('/*SPLITS*/{}',json.dumps(data,ensure_ascii=False,separators=(',',':')))
 assert '/*SPLITS*/' not in h
 Path('Colors.html').write_text(h,'utf8',newline='\n')
 print('J',len(h),len(data['records']))
if __name__=='__main__':build()
