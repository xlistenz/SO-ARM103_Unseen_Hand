"""Retrieve pinned hardware sources. Re-run from the v01 directory. No executable input."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from urllib.parse import quote
import json,hashlib,time,os
D=Path('01_inputs')
R={'101':('TheRobotStudio/SO-ARM100','141aea7bcac2744d92998e30268c413202a56f96'),'102':('roboninecom/SO-ARM102','ca29fb446ec1b61cd77f335f83d1ee6abdc58a71')}
def want(k,n):
 if k=='102' and n in ('NOTICE','LICENSING.md','DOCS-LICENSE.txt','SOFTWARE-LICENSE.txt'):return True
 if k=='101':
  if n=='STEP/SO100/STS3215_03a.step':return True
  if n.startswith("Simulation/SO101/assets/sts3215_") and n.endswith(".stl"):return True
  return (n.startswith('STEP/SO101/') and n.endswith('.step')) or n in ['LICENSE','Simulation/SO101/so101_leader_new_calib.urdf','Simulation/SO101/so101_new_calib.urdf']
 return n in ['HARDWARE-LICENSE.txt','LICENSES/CERN-OHL-P-2.0.txt','models/step/SO-ARM102_Follower.STEP','simulation/urdf/so_arm_102.urdf','models/step/follower/SO102.02.090 Wrist holder.STEP','models/step/follower/SO102.02.130 Cable snap.STEP'] or n.startswith('models/step/follower/RB9.')
def grab(pair):
 k,item=pair; repo,rev=R[k]; n=item['path']
 url=f'https://raw.githubusercontent.com/{repo}/{rev}/'+quote(n)
 p=D/k/Path(n).name
 p.parent.mkdir(parents=True,exist_ok=True)
 for i in range(3):
  try:
   a=p.read_bytes() if p.exists() else urlopen(url,timeout=75).read()
   if hashlib.sha1(('blob %d\0'%len(a)).encode()+a).hexdigest()!=item['sha']:raise ValueError(n)
   if not p.exists():p.write_bytes(a)
   print('Verified',p,len(a),flush=True)
   return {'source':url,'filename':p.as_posix(),'sha256':hashlib.sha256(a).hexdigest()}
  except Exception as e:print(n,e,flush=True);time.sleep(1)
 raise RuntimeError(n)
if __name__=='__main__':
 base=json.loads((D/'source_inventory.json').read_text(encoding='utf8'))
 root=os.environ.get('UH_REFERENCE_ROOT') or base.get('參考目錄')
 if root:
  assert all(hashlib.sha256((Path(root)/x['檔案']).read_bytes()).hexdigest()==x['SHA256'] for x in base['檔案'])
 else:print('Local comparison files not supplied. Retrieving the two pinned upstream revisions only.')
 tasks=[]
 for k,(repo,rev) in R.items():
  f=Path(os.environ.get('UH_TEMP','.'))/(k+'.json')
  j=json.loads(f.read_bytes() if f.is_file() else urlopen(f'https://api.github.com/repos/{repo}/git/trees/{rev}?recursive=1').read());assert j['sha']==rev
  tasks.extend((k,o) for o in j['tree'] if o['type']=='blob' and want(k,o['path']))
 with ThreadPoolExecutor(5) as t:lst=list(t.map(grab,tasks))
 (D/'upstream.json').write_text(json.dumps(lst,indent=2),encoding='utf8')
