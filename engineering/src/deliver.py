"""Production STL, neutral assembly solids and editable STEP. All units mm.
Solids are never recovered from tessellations. Assemblies include reference hardware
as separate named children and optional wire envelopes in a separate neutral file.
"""
from geom import *
from packet import read as getset,installed,topose,cachepath,GR0
from studio import save_json,text_json,digest
from tones import *
from OCP.BRepTools import BRepTools
import itertools,os,csv,gc,sys,re
from functools import lru_cache
D4=Path('04_cad')
D2=Path('02_mechanism')
SHORT=['00A','00B','01','02','03L','03F','04','05','06L','06F','00C']
def single(a,k):
 path=cachepath(a,'final')/(k+'.brep')
 shape=cq.Shape.importBrep(str(path))
 BRepTools.Clean_s(shape.wrapped)
 return shape
def col(s):return cq.Color(*rgb(s).tolist(),1.,True)
def segment(a):
 data=installed(a)
 from installation import additions
 from gripper import hardware
 hw=hardware(40.) if a=='F' else {}
 aux=additions(a)
 hh={}
 for k,p in data.items():
  if p['group']=='PETG':s=single(a,k)
  elif k in aux:
   s=aux[k].shape
   assert np.allclose(p['tr'],aux[k].transform),k
  else:
   s=hw[k]
   assert np.allclose(p['tr'],GR0),k
  assert s.isValid() and len(s.Solids())>0,k
  vol=p['mesh'].volume
  b=s.Volume()
  assert abs(b-vol)<max(2.,.006*vol),(k,b,vol)
  hh[k]=s
 return data,hh
def write_parts(folder=TMP/os.environ.get('UH_ACTIVE_STUDIO','final_studio'),do_stp=True,which='QLF'):
 metadata=text_json(folder/'centers.json')
 labels={k.split(' - ')[0]:k for k in metadata}
 output=[]
 dirs=[D4/'STL',D4/'STEP']
 for d in dirs:d.mkdir(exist_ok=True,parents=True)
 cache={}
 for a in which:
  data=getset(a)
  for k,t in data.items():
   if k not in labels:continue
   name=labels[k];cfg=metadata[name];pl=SHORT[cfg['plate']-1]
   for d in dirs:(d/pl).mkdir(exist_ok=True)
   p=dirs[0]/pl/(name+'.stl')
   u=A(cfg['source'])
   m=t['mesh'].copy().apply_transform(u)
   T0=T(-np.r_[m.bounds.mean(axis=0)[:2],m.bounds[0,2]])
   m.apply_transform(T0)
   assert m.is_volume,k
   m.export(str(p),file_type='stl')
   stl=tm.load(str(p),file_type='stl',process=True)
   if not stl.is_volume:
    stl=mend(stl);stl.export(str(p))
    stl=tm.load(str(p),file_type='stl',process=True)
   assert stl.is_volume and stl.body_count==1,(k,stl.is_volume,stl.body_count)
   assert abs(stl.volume/m.volume-1.)<1.e-5,(k,stl.volume,m.volume)
   path=dirs[1]/pl/(name+'.step')
   if do_stp:
    s=single(a,k);assert s.isValid() and len(s.Solids())==1,k
    # Part files stay in design coordinates; STL is centred with its contact face down.
    s.exportStep(str(path),write_pcurves=True,precision_mode=1)
    test=cq.importers.importStep(str(path)).solids().vals()
    # Record a failed round trip explicitly to allow local recovery without losing the manifest.
    from metrology import compare
    from intersect3 import colliding
    selfhits=len(colliding(stl))
    if selfhits:print('STL REVIEW',k,selfhits,flush=True)
    props=compare(s,test,stl.volume,k);rel=props['STEP_relative_error']
    valid=len(test)==1 and all(i.isValid() for i in test)
    if not valid or rel>1.e-5:print('STEP REVIEW',k,len(test),valid,rel,flush=True)
    output.append(dict(id=k,group=pl,stl=p.as_posix(),step=path.as_posix(),stl_volume=stl.volume,stl_triangles=len(stl.faces),stl_volume_ok=stl.is_volume,
        design_to_stl=T0@u,**props,stl_self_hits=selfhits,STEP_valid=valid,STEP_solids=len(test),sha256_stl=digest(p),sha256_step=digest(path)))
   else:
    output.append(dict(id=k,group=pl,stl=p.as_posix(),stl_volume=stl.volume,stl_triangles=len(stl.faces),stl_volume_ok=stl.is_volume,design_to_stl=T0@u,sha256_stl=digest(p)))
   print(k,pl,round(stl.volume,3),len(stl.faces),flush=True)
  gc.collect()
 if len(which)==3:
  assert len(output)==len(labels)==84
  save_json(D4/('validation_parts.json' if do_stp else 'validation_stl.json'),output)
 else:save_json(TMP/('part_subset_'+which+'.json'),output)
def mirror(a,data,s,poses,out,sub=False):
 groups={}
 name='Tool' if sub else tag(a)
 ass=cq.Assembly(name='UH02H_'+name)
 refs={}
 for k in s:
  t=data[k];shape=s[k];m=poses[k];h=t['node']
  if sub and h!=5:continue
  if h not in groups:groups[h]=cq.Assembly(name=a+'_link_%02d'%h)
  c=paint_id(k,t)
  x=readable(k,t)
  groups[h].add(shape,loc=loc(m),name=x,color=col(c))
  w=go(shape,m)
  refs[x]=dict(id=k,node=h,group=t['group'],tone=c,placed=m,solidCount=len(shape.Solids()),volume=shape.Volume(),bounds=bounds(w))
 for h,g in sorted(groups.items()):ass.add(g)
 print('export',out,len(refs),flush=True)
 ass.export(str(out),write_pcurves=True,precision_mode=1)
 print('exported',round(out.stat().st_size/1e6,3),'MB',flush=True)
 save_json(out.with_suffix('.json'),dict(units='mm',view=SHOW,opening=40.,label='Local tool coordinates G' if sub else 'J1 on tabletop, X forward Y left',items=refs))
def assembly(a):
 data,shapes=segment(a)
 w=topose(data,SHOW,40.)
 mirror(a,data,shapes,w,D4/('UH02H_'+tag(a)+'.step'))
 if a=='F':
  M=inv(fk(SHOW)[5]@GR0)
  mirror(a,data,shapes,{k:M@v for k,v in w.items()},D4/'UH02H_ParallelTool.step',True)
def verification(path):
 spec=text_json(path.with_suffix('.json'))['items']
 seen=set();tested=[]
 for i,(s,n,l,c) in enumerate(readtree(path,occurrence=True)):
  k=n.split('/')[-1]
  if k not in spec:
   if i<3:print('Name mismatch',k,n,list(spec)[:4])
   continue
  assert k not in seen,k
  seen.add(k)
  a=spec[k];u=s.moved(l);di=np.max(abs(bounds(u)-A(a['bounds'])))
  extra={}
  dv=abs(u.Volume()/a['volume']-1.)
  if a['group']=='PETG' and (di>.001 or dv>.00002):
   from extents import verify_face_extents
   from metrology import integrate
   ident=a['id'];initial=go(single(ident[0],ident),a['placed'])
   if di>.001:
    extra['support_check']=verify_face_extents(ident,initial,u)
    di=extra['support_check']['plane_delta']
   if dv>.00002:
    extra['volume_delta_fixed_order']=dv
    dv=abs(integrate(u)[0]/integrate(initial)[0]-1.)
  valid=s.isValid();z=len(s.Solids())
  if di>.002 or dv>.00002 or not valid or z!=a['solidCount']:print('STEP REVIEW',k,di,dv,valid,z,a['solidCount'],flush=True)
  tested.append(dict(name=k,bounds_error_mm=di,valid=valid,solids=z,solids_expected=a['solidCount'],volume_rel_error=dv,**extra))
 print('Checked',path,len(spec),len(seen),'of',i+1,'missing',len(set(spec)-seen),flush=True)
 summary=dict(model=path.name,bytes=path.stat().st_size,sha256=digest(path),read_count=i+1,expected_count=len(spec),unique_names=len(seen),
     missing=sorted(set(spec)-seen),largest_bounds_error_mm=max([r['bounds_error_mm'] for r in tested],default=None),
     largest_volume_error=max([r['volume_rel_error'] for r in tested],default=None),failed_validity=[r['name'] for r in tested if not r['valid']],
     changed_solids=[r['name'] for r in tested if r['solids']!=r['solids_expected']])
 save_json(D4/(path.stem+'_check.json'),dict(summary=summary,items=tested))
 print(summary,flush=True)
if __name__=='__main__':
 for op in sys.argv[1:]:
  if op in ['parts','stl']:write_parts(do_stp=op=='parts')
  if op in ('L','F'):assembly(op)
  if op in ['check','Lcheck','Fcheck']:
   for p in D4.glob('UH02H_*.step'):
    if op=='Lcheck' and not 'Leader' in p.stem:continue
    if op=='Fcheck' and 'Leader' in p.stem:continue
    verification(p);gc.collect()
  gc.collect()
