"""Same-joint candidate screening.  The rest of the assembly is held at v01 for comparability.
Release mechanical verification uses the new bill of mass without this simplification."""
from stiffness import *
import shutil
def run(k,options=('P0','P2','P3'),size=2.4,take=None):
 arm=k[0];p='upper' if k[1]=='2' else 'fore'
 base=text_json('../v01/03_analysis/anchor_'+arm+'.json')
 key=arm+'_'+p+'_'+('Eval' if len(k)==4 else '')+k[3:]
 folder=TMP/('try_'+k+'_'+''.join(options))
 if not (folder/'weights.json').exists():return []
 inp=DIR/(key+'_'+str(size)+'.npz')
 if not inp.exists():
  import tets
  if not (DIR/(k+'_'+str(size)+'.npz')).exists():
   for trial in range(4):
    try:tets.shape(TMP/'cages'/(k+'.brep'),size,retry=trial)
    except Exception as exc:print(exc);continue
    break
  shutil.copy(DIR/(k+'_'+str(size)+'.npz'),inp)
 v=[]
 for code in take or options:
  tag='_'+code
  dest=FOLD/(key+'_'+str(size)+tag+'.json')
  if dest.exists() and dest.stat().st_mtime>max(inp.stat().st_mtime,(folder/'weights.json').stat().st_mtime):
   obj=text_json(dest)
  else:obj=solve(key,size,folder,tag=tag,source_name=k+tag)
  work={}
  for n,c in cases(arm).items():
   load=loads(arm,p,base,obj,c)
   work[n]=dict(mm=np.linalg.norm(load['delta']),delta=load['delta'],angle_deg=np.linalg.norm(np.degrees(load['angles'])))
  print(k,code,round(obj['mass_g'],2),[round(q['mm'],4) for q in work.values()],flush=True)
  v.append(dict(key=k,arm=arm,link=p,kind=code,mesh=size,net_g=obj['mass_g'],results=work))
  gc.collect()
 save_json(FOLD/(k+'_test_'+str(size)+'.json'),v)
 return v
if __name__=='__main__':
 for k in sys.argv[1:]:
  spec=k.split(':')
  run(spec[0],tuple(spec[1:]) if len(spec)>1 else ('P0','P2','P3'))
