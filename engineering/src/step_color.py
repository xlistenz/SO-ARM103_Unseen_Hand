"""Publish the selected appearance only after the geometry matches the assembly reference."""
import os,shutil,sys,gc,json
import deliver as geom
from studio import TMP,Path,np,text_json,save_json,digest
from hue_map import factory
from duotone import colors
import tones
for k,v in colors.items():tones.PALETTE[k]=v[-1]
def paint(k,v):
 return factory(k) if v['group']=='PETG' else tones.paint_id(k,v)
def stage():
 dest=TMP/'Hue_exchange'
 dest.mkdir(exist_ok=True)
 geom.paint_id=paint
 geom.D4=dest
 for a in 'LF':
  geom.assembly(a)
  gc.collect()
 for p in sorted(dest.glob('UH02H_*.step')):
  geom.verification(p);gc.collect()
 publish(dest)
def publish(dest):
 out=Path('04_cad')
 backup=TMP/'Hue_original';backup.mkdir(exist_ok=True)
 files=[];checks={}
 for role,n in [('Leader',125),('Follower',146),('ParallelTool',35)]:
  stem='UH02H_'+role;path=dest/(stem+'.step')
  z=text_json(dest/(stem+'_check.json'))['summary']
  assert z['sha256']==digest(path) and z['read_count']==z['expected_count']==z['unique_names']==n
  assert not z['missing'] and not z['failed_validity'] and not z['changed_solids']
  before=text_json(out/(stem+'.json'))['items'];after=text_json(dest/(stem+'.json'))['items']
  assert before.keys()==after.keys()
  count={}
  for k,a in after.items():
   b=before[k]
   for attr in ['id','node','group','solidCount']:assert b[attr]==a[attr]
   for attr in ['bounds','volume','placed']:assert np.allclose(b[attr],a[attr],atol=.000001,rtol=1e-8),(k,attr)
   if a['group']=='PETG':
    assert a['tone']==factory(a['id'])
    count[a['tone']]=count.get(a['tone'],0)+1
  checks[role]=dict(items=n,regions=count,sha256=digest(path))
  print(role,count,flush=True)
  files.extend([path.name,stem+'.json',stem+'_check.json'])
 for name in files:
  if not (backup/name).exists():shutil.copyfile(out/name,backup/name)
 for name in files:shutil.copyfile(dest/name,out/name)
 save_json(out/'assembly_hues.json',dict(regions={k:v[-1]for k,v in colors.items()if k!='Q'},checks=checks))
if __name__=='__main__':
 if '--publish' in sys.argv:publish(TMP/'Hue_exchange')
 else:stage()
