"""The exact list of comparison meshes for the final revision. Angles and mounting datums
are shared with the existing SO-101 STEP; all T through Y include rear connector clearance.
"""
from asprinted import *
from tets import remesh
def jobs(group):
 for size in LEVELS:
  for a,choice in SELECT.items():
   for p,key in zip(['upper','fore'],choice):
    series=[key] if group=='final' else ['T']
    for k in series:yield a+'_'+p+'_'+k,size
def reset(key,size):
 fn=DIR/(key+'_'+str(float(size))+'.npz')
 f=TMP/'links'/(key+'.brep')
 if not fn.is_file() or fn.stat().st_mtime<f.stat().st_mtime:
  assert remesh(key,size),(key,size)
 return fn
def benchsolve(bench='bench7'):
 folder=TMP/bench
 for key,size in jobs('rest'):
  data=reset(key,size)
  rec=FOLD/(key+'_'+str(float(size))+'.json')
  if not rec.exists() or rec.stat().st_mtime<max(data.stat().st_mtime,(folder/'weights.json').stat().st_mtime):
   solve(key,size,folder)
   gc.collect()
 print('benchmark solutions complete',flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  if arg in ['final','rest']:
   for key,size in jobs(arg):reset(key,size)
  if arg=='bench':benchsolve()
  if arg=='report':solve_all('final_studio');report('final_studio')
