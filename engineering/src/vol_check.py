"""Independent B-rep volume quadrature comparison (mm³)."""
from forkbody import precise, GProp_GProps, BRepGProp
from deliver import *
import time
def gk(s,eps=1e-6):
 props=GProp_GProps()
 err=BRepGProp.VolumePropertiesGK_s(s.wrapped,props,eps,True,True,False,False,False)
 return props.Mass(),err
if __name__=='__main__':
 for k in sys.argv[1:]:
  t=time.monotonic();s=single(k[0],k);r=text_json(cachepath(k[0],'final')/'manifest.json')[k]
  print(k,'tri',r['volume'],'def',s.Volume(),'adapt',precise(s),round(time.monotonic()-t,2),flush=True)
  print(' gk',gk(s),round(time.monotonic()-t,2),flush=True)
