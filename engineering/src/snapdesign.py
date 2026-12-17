"""Compare interference at the guide lip. Small overlap avoids pushing tabs to a PETG Z-limit."""
from snapcheck import *
from channel import cover
def study():
 out=[];p=TMP/'snap';p.mkdir(exist_ok=True)
 for dx in [.16,.21,.25,.31]:
  for k in ['S','L']:
   key='snap_'+k+'%02d'%int(round(dx*100))
   s=cover(4.91-dx,'bus',k=='S')
   f=p/(key+'.brep')
   if not f.exists():s.exportBrep(str(f))
   for size in ([.46,.33,.25] if dx in [.21,.31] else [.46]):
    val=snap(f,size,key,dx)
    val['worst_assumed_plus_0p08']=val['peak_build_normal_stress_MPa']*((dx+.08)/dx)
    out.append(val);gc.collect()
    save_json(D3/'snap_options.json',out)
if __name__=='__main__':study()
