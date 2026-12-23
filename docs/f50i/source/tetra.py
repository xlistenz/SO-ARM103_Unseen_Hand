"""Independent tetrahedral checks of the CAD, using SO-ARM103 engineering/src/tets.py."""
from base import *
os.environ['UH_TEMP']=str(TMP)
load_fk()
import tets
def remesh(n,h):
 for retry in range(4):
  try:
   tets.shape(TMP/(n+'.step'),h,retry=retry)
   return
  except Exception as ex:
   print('retry',retry,ex,flush=True)
 raise RuntimeError(n)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  n,h=arg.split(':')
  remesh(n,float(h))
