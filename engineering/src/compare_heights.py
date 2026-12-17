"""Compare heights of model extrusions separately from plate-wide layer changes.
This developer audit requires the first pass scratch data retained by duotone.py."""
from reslice_colors import body_heights,P,data,sha
from pathlib import Path
import hashlib,json,os,zipfile,sys
def scan(root,check=None):
 source=P/'colors'
 items=[r for category in data(source/'index.json').values() for r in category['items']]
 records={}
 for r in items:
  code=r['code'];loc=root/'UH_Hues'/code
  assert sha(loc/r['filename'])==r['sha256']
  series=[]
  with zipfile.ZipFile(loc/'sliced.3mf') as z:
   for p in r['plates']:
    raw=z.read('Metadata/plate_%d.gcode'%p['index'])
    assert hashlib.sha256(raw).hexdigest()==p['digest']
    sched=body_heights(raw,z)
    assert sorted(sched)==p['codes']
    vals={k:hashlib.sha256(json.dumps(a).encode()).hexdigest()for k,a in sched.items()}
    series.append(dict(plate=p['index'],plate_changes=p['layers'],model_layers={k:len(a)for k,a in sched.items()},schedule_sha256=vals))
    del raw
  records[code]=series
  print(code,'model layers',sum(sum(p['model_layers'].values())for p in series),flush=True)
 (root/'model_schedules.json').write_text(json.dumps(records,indent=1),'utf8')
def finish(root,check):
 source=P/'colors'
 records=data(root/'model_schedules.json');repeat=data(check/'reslice_colors.json')
 assert set(records)==set(repeat['projects'])
 changed=[];drift=[];same=0
 for k,series in records.items():
  project=repeat['projects'][k]
  assert len(project['plates'])==len(series)
  for p,entry in zip(project['plates'],series):
   assert p['first_pass_layers']==entry['plate_changes'] and entry['plate']==p['plate']
   if p['first_pass_layers']!=p['layers']:drift.append([k,p['plate'],p['first_pass_layers'],p['layers']])
   for name,dig in entry['schedule_sha256'].items():
    if p['height_digests'][name]!=dig:changed.append([k,p['plate'],name,entry['model_layers'][name],p['height_counts'][name]])
    else:same+=1
 repeat['height_check']=dict(first=records,identical_object_schedules=same,changed_object_schedules=changed,changed_plate_schedules=drift,method='Model feature Z positions, excluding support, brim and custom machine actions. Global plate changes include support and mixed layer heights.')
 print('model heights',same,'same',changed,'other. Plate-wide changes',drift,flush=True)
 assert same+len(changed)==108
 (source/'reslice_colors.json').write_text(json.dumps(repeat,indent=1),'utf8')
if __name__=='__main__':
 r=Path(os.environ['UH_TEMP'])
 if '--finish' not in sys.argv:scan(r)
 else:finish(r,Path(sys.argv[2]))
