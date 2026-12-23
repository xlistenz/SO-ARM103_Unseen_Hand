"""Reslice the distributed 3MF in a new folder using Bambu Studio. Never print."""
from slicing import *
from release import OUT,JOB
from toolpaths import model
def run():
 root=D.parent if D.name=='source' else OUT
 src=D/'fields/placement.json' if D.name=='source' else TMP/JOB/'centers.json'
 qa=j(root/'verification/print.json')
 out={}
 for name,row in qa.items():
  folder='repeat'
  p=TMP/folder;p.mkdir(exist_ok=True)
  shutil.copyfile(src,p/'centers.json')
  shutil.copyfile(root/'print'/name,p/'project.3mf')
  studio.studio(p,'project.3mf','sliced.3mf',0,prefix='check',timeout=510)
  verify(p,.16)
  result=j(p/'weights.json');paths=j(p/'paths_check.json');pl=result['plates']['1']
  key=next(iter(row['parts']));obj=result['parts'][key];s=paths[key]
  assert not pl['warnings']
  assert not s['weak'] and not s['floating'] and s['components']==s['anchored']
  model(folder)
  out[name]=dict(printed=False,net_g=pl['net_g'],layers=obj['layers'],part=key,anchored=s['anchored'],regions=s['components'],weak=len(s['weak']),floating=len(s['floating']),difference_g=pl['net_g']-row['summary']['net_g'],warnings=pl['warnings'],repeat_slots=j(p/'slotcheck.json'))
  print(name,'difference g',out[name]['difference_g'],flush=True)
 save(TMP/'recheck_slices.json',out)
if __name__=='__main__':run()
