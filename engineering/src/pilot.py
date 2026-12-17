"""Small independent Studio prototypes. No transfer to a printer."""
from press import *
from islands import review
from pathlib import Path
import traceback,json,gc,time
def test(spec):
 k,*p=spec.split(':')
 out=TMP/('try_'+k+'_'+''.join(p))
 print('begin',k,flush=True)
 if not (out/'weights.json').exists() or (out/'weights.json').stat().st_mtime<(TMP/'cages'/(k+'.tri.npz')).stat().st_mtime:
  out=trial(k,p)
 review(out,[k+'_'+x for x in p])
 print('done',k,flush=True)
if __name__=='__main__':
 for item in sys.argv[1:]:
  try:test(item)
  except Exception:traceback.print_exc()
  gc.collect()
