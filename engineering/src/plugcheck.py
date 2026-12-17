"""Projection behind the idler on the five bus servos, independent of soft wire clearance.
Express the occupied space as several boxes in servo-local coordinates. Measure the hardware
before replacing these bounding gauges by real plug geometry.
"""
from service import *
import itertools
def block(i,s,kind):
 # The local y origin is between two nominal 9.9-pitch outlets. Project from the rear face.
 cy=s*4.95
 def box0(width,x0,x1,zlo,zhi=-16.4):
  return slab(x0,cy-width/2,zlo,x1,cy+width/2,zhi)
 if kind=='stem':return box0(8.3,-3.20,.10,-18.8)
 if kind=='small':return box0(7.8,-3.30,.30,-22.1)
 if kind=='large':return box0(9.60,-4.20,1.0,-22.1)
 if kind=='extra':return box0(9.70,-4.40,1.15,-26.1)
 if kind=='step':
  return compound([box0(8.6,-3.27,.13,-18.4),box0(8.90,-3.45,.45,-20.1,-18.35),
                  box0(9.60,-4.1,.89,-21.11,-20.05),box0(8.3,-2.95,.20,-22.1,-21.06)])
 raise KeyError(kind)
def sweep_test(arm,step=1.,labels=('small','stem','step','large','extra'),use=None):
 d=installed(arm) if use is None else use
 m=linkmeshes(d,40.)
 records={}
 for i in range(1,6):
  children={k:Item(m[k]) for k,t in d.items() if t['node']==i}
  lo,hi=limits[i-1];angles=np.unique(np.r_[np.arange(lo,hi+.00001,step),lo,hi,0.])
  owner=VM[i]
  probes={(k,s):Item(block(i,s,k).apply_transform(owner)) for k in labels for s in [-1,1]}
  results={k:[] for k in probes}
  for angle in angles:
   u=J[i]@R('z',angle)
   for b in children.values():b.update(u)
   for k,obj in probes.items():
    g,j=clearance(obj,children,{},3.)
    results[k].append([angle,g,j])
  desc={}
  for (label,s),values in results.items():
   key=label+('+' if s==1 else '-');a=min(values,key=lambda v:v[1]);n=sum(c[1]<1.e-5 for c in values)
   x=[c[0] for c in values if c[1]<1.e-5]
   desc[key]=dict(minimum=a,hits=n,checked=len(angles),first=min(x) if n else None,last=max(x) if n else None,hit_parts=sorted(set(c[2] for c in values if c[1]<1.e-5)))
  print(arm,i,[(k,round(t['minimum'][1],3),t['hits'],t['first'],t['last']) for k,t in desc.items()],flush=True)
  records[i]=desc
 return records
if __name__=='__main__':
 for a in sys.argv[1]:save_json(D2/('outlets_'+a+'.json'),sweep_test(a,float(sys.argv[2]) if len(sys.argv)>2 else 1.))
