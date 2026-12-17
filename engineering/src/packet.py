"""Precision mesh packet for collision checks, visualisation and print preparation (mm).
Only content created for this project is cached. The canonical parts are CAD solids in rig.assembly."""
from frames import *
import trimesh as tm
from studio import text_json,save_json
import math,sys
PITCH=2.512
GR0=rr((0,1,0),(1,0,0))@T(0,0,WRIST_TO_FRAME)
def cachepath(arm,key):
 if key=='final' and arm in ('L','F') and os.environ.get('UH_OVERLAY')=='H':
  key='H'
 return TMP/'packet'/(arm+'_'+key)
def write(arm,key='final'):
 from rig import assembly
 o=assembly(arm,key,w=40,hw=True)
 loc=cachepath(arm,key);loc.mkdir(exist_ok=True,parents=True)
 out={}
 for k,p in o.items():
  m=p.mesh();m.remove_unreferenced_vertices()
  print(k,len(m.faces),round(m.volume,2),m.is_volume,flush=True)
  assert m.is_volume
  np.savez(loc/(k+'.npz'),V=m.vertices,F=m.faces)
  if p.group=='PETG':p.shape.exportBrep(str(loc/(k+'.brep')))
  out[k]=dict(label=p.label,node=p.node,tr=p.transform,group=p.group,box=m.bounds,volume=m.volume,triangles=len(m.faces))
 save_json(loc/'manifest.json',out)
def read(arm,key='final'):
 loc=cachepath(arm,key)
 data=text_json(loc/'manifest.json')
 for k,p in data.items():
  v=np.load(loc/(k+'.npz'));p['mesh']=tm.Trimesh(v['V'],v['F'],process=False);v.close();p['tr']=np.asarray(p['tr'])
 return data
def installed(arm):
 data=read(arm);data.update(read(arm,'kit'))
 return data
def change_width(k,width):
 if k[:3] in ('F62','F63','F64'):
  return GR0@T((width-40)*(.5 if k[-1]=='R' else -.5),0,0)@inv(GR0)
 if k in ('F61','F6horn','F6screw'):
  return GR0@R('z',(width-40)*10/PITCH)@inv(GR0)
 return np.eye(4)
def linkmeshes(data,width=40):
 return {k:p['mesh'].copy().apply_transform(change_width(k,width)@p['tr']) for k,p in data.items()}
def topose(data,q,width=40):
 nodes=fk(q)
 return {k:nodes[p['node']]@change_width(k,width)@p['tr'] for k,p in data.items()}
if __name__=='__main__':write(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'final')
