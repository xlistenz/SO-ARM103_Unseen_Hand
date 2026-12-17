"""Batch static condensation. Regenerate a CAD mesh before using it for the first time."""
from fea import *
from tets import remesh
import traceback
def batch(size,keys,mode='missing',folder=None):
 bad=[]
 for key in keys:
  try:
   t=DIR/(key+'_'+str(size)+'.npz');m=TMP/'links'/(key+'.brep')
   res=DIR/(key+'_'+str(size)+'_res.npz')
   if mode=='all' or not t.exists() or t.stat().st_mtime<m.stat().st_mtime:assert remesh(key,size)
   if mode!='missing' or not res.exists() or res.stat().st_mtime<t.stat().st_mtime:solve(key,size,folder)
   gc.collect()
  except Exception as e:
   traceback.print_exc();bad.append(key)
 print('INCOMPLETE',bad,flush=True)
 assert not bad
if __name__=='__main__':
 keys=[p+'_'+key for key in sys.argv[2] for p in sys.argv[3].split(',')]
 mode=sys.argv[4] if len(sys.argv)>4 else 'missing'
 batch(float(sys.argv[1]),keys,mode,TMP/sys.argv[5] if len(sys.argv)>5 else None)
