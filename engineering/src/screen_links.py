"""In-process prototype check of the new links before final CAD integration."""
from envelope import *
from prototype import proto
from pathlib import Path
out=Path('03_analysis/shortlist');out.mkdir(exist_ok=True,parents=True)
def survey(a,z,step=2,subs=None,js=None,label=''):
 data=dict(proto(a,z))
 for k,id in (subs or {}).items():
  v=np.load(TMP/'cages'/(id+'.tri.npz'));m=tm.Trimesh(v['V'],v['F'],process=False)
  assert m.is_volume and m.body_count==1
  data[k]={**data[k],'mesh':m}
 t=time.time();qres={}
 for j in js or list(range(2,5)):
  lo,hi=limits[j-1];w=42.
  fixed=Axis(data,a,j,w)
  vals=np.unique(np.r_[lo,hi,0.,np.arange(lo,hi,step)])
  vals=vals[(vals>=lo)&(vals<=hi)]
  d=np.array([fixed.evaluate(q) for q in vals]);g=d.min(axis=1)
  crit=[]
  for idx in np.unique([g.argmin(),*np.argmin(d,axis=0)]):
   ds,x=fixed.evaluate(vals[idx],details=True)
   crit.append(dict(angle=vals[idx],gap=ds,pairs=x))
  print(a,z,j,round(time.time()-t,1),round(g.min(),4),intervals(vals[g==0],step),[(r['angle'],r['pairs'][:3]) for r in crit],flush=True)
  qres[j]=dict(angles=vals,gaps=d,contacts=crit)
  del fixed;gc.collect()
 save_json(out/(a+z+label+'_provisional.json'),qres)
 return qres
if __name__=='__main__':
 for k in sys.argv[1:]:survey(k[0],k[1:],2.0)
