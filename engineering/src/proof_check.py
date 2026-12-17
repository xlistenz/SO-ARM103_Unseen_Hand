"""Geometry and weight check for an optional, off-arm F61 trial. No hardware I/O."""
from proof_fixture import *
from rangecheck import Item
from geom import T,cq,tm
import math,zipfile,json
def clamp():
 # Nominal fit gauge only. In this view the fixed side is down, pressing the lower saddle from below.
 return dict(Cbase=box(-9,9,-17.50,-14.50,-22.5,-7.5),
   Clower=box(-43,5,-28.5,-17.50,-20,-10),
   Cside=box(-43,-30,-25.5,38.5,-20,-10),
   Cupper=box(-39,7,27.5,38.5,-20,-10),
   Cfoot=cy(16,0,-15,14.5,17.5),
   Cthread=cy(8,0,-15,17.5,65.5),
   Cknob=cy(15,0,-15,64.5,75.5))
def transform(k):
 return DIRS[{'T90':'y','T91A':'-y','T91B':'y','T92':'-z','S90':'-z'}[k]]
def compare_stls():
 p0=next(Path('04_cad/STL').rglob('F61*.stl'))
 p1=CAD/'S90.stl'
 a,b=[tm.load_mesh(str(x),process=False) for x in (p0,p1)]
 from scipy.spatial import cKDTree
 dv=max(cKDTree(m.vertices).query(q.vertices)[0].max() for m,q in [(a,b),(b,a)])
 assert dv<.0001 and len(a.faces)==len(b.faces)
 records={}
 for k in ['T90','T91A','T91B','T92','S90']:
  p=CAD/(k+'.step');s=cq.importers.importStep(str(p)).val()
  assert s.isValid() and len(s.Solids())==1
  f=CAD/(k+'.stl');obj=tm.load_mesh(str(f))
  dv0=abs(obj.volume/s.Volume()-1)
  assert obj.is_volume and dv0<.004
  records[k]=dict(step_sha256=digest(p),stl_sha256=digest(f),volume_mm3=s.Volume(),relative_stl_error=dv0)
 ass=cq.importers.importStep(str(CAD/'Reference.step')).val()
 assert ass.isValid() and len(ass.Solids())==7
 sources=[text_json(p/'saved_parameters.json')['per_object_overrides'] for p in [D5,PD]]
 assert sources[1]['S90 - Witness only']==sources[0]['F61 - Pinion 18T']
 return dict(reference_sha256=digest(CAD/'Reference.step'),assembly_solids=7,items=records,S90_to_F61_nearest_vertex_max_mm=dv,identical_overrides=True)
def pose_checks():
 d=fixture();cl=clamp();d.update(cl)
 result={}
 # OCCT volume intersection including intended matching interfaces.
 for i,(key,part) in enumerate(d.items()):
  for k,s in list(d.items())[:i]:
   if k in cl and key in cl:continue
   g=s.distance(part)
   V=sum(m.Volume() for m in s.intersect(part).Solids()) if g<.0001 else 0.
   assert V<1.e-6,(key,k,V)
   result[key+' / '+k]=dict(gap_mm=g,interference_mm3=V)
 print('no overlaps',len(result),flush=True)
 # Unloaded, initial axial insertion. Block enters from rear, 0.4 mm above lower stop.
 parts={k:Item(mesh(p)) for k,p in d.items()}
 def approach(who,delta,targets):
  pos=parts[who];best=1000.;near=None;N=int(np.ceil(max(abs(np.array(delta)))/.25))+1
  for p in np.linspace(1.,0.,N):
   v=p*A(delta)
   if who=='load':v[1]+=.4
   pos.update(T(*v))
   for k in targets:
    t=parts[k]
    if pos.lower(t)>best:continue
    z=0. if pos.contact(t) else pos.distance(t)
    if z<best:best=z;near=k
    assert z>0.0001,(who,k,p,z)
  pos.update(T(0,0,0))
  return dict(positions=N,min_gap_mm=best,nearest=near)
 tested=['T90','T91A','T91B',*cl]
 moves={'witness':approach('S90',[0.,0.,12.],tested),
        'lever':approach('T92',[0.,0.,22.],tested+['S90','disc']),
        'mass':approach('load',[0.,0.,53.],tested+['S90','disc'])}
 # Horizontal gear, loose centre pin. Ignore seating-face coplanarity for angular free play.
 def hitangle(what,other,gmax):
  part=parts[what];goal=parts[other]
  def hits(a):
   part.update(R('z',-a))
   return part.contact(goal)
  assert not hits(0) and hits(gmax),(what,other)
  low=0.;high=gmax
  for j in range(26):
   mid=(low+high)*.5
   if hits(mid):high=mid
   else:low=mid
  part.update(T(0,0,0))
  return low
 angle=hitangle('T92','S90',3.)
 catch=hitangle('T92','T90',6.)
 disc=math.degrees(2*math.asin((2.50-2.25)/(4.*7)))
 total=disc+angle
 assert .4<angle<2.1 and total+.8<catch
 # Up to first nominal stop, disc axis centred. Exclude intentional contact with its own load and drive.
 lower=100.;tight='';mask=['T91A','T91B',*cl,'disc']
 for v in np.arange(0,catch,.025):
  for mobile in ['T92','load']:
   p=parts[mobile];p.update(R('z',-v))
   for k in mask+(['T90'] if mobile=='load' else []):
    o=parts[k]
    if p.lower(o)>lower:continue
    dist=0. if p.contact(o) else p.distance(o)
    if dist<lower:lower=dist;tight=mobile+'/'+k
 assert lower>.1,(lower,tight)
 print('socket free',angle,'disc free',disc,'stop',catch,'clearance',lower,tight,flush=True)
 return dict(initial=result,radial_insertion_clearances=moves,free_rotation_deg=angle,horn_half_play_deg=disc,
       combined_free_nominal_deg=total,catch_contact_deg=catch,remaining_deg=catch-total,min_during_rotation_mm=lower,closest=tight,
       exclusions='T90 and T92 catch measured separately. Nominal centre, no wobble. S90 entry excludes disc seating face. Mass entry 0.40 above lower seat, ignoring final 0.4 mm axial stop. Check real dimensions and free travel before use.')
def mass_checks(pose):
 result={}
 def mass(p,n):
  k=next(r for r in p if r.startswith(n+' - '))
  return p[k]['g'],np.array(p[k]['com'])
 data=text_json(PT/'weights.json')['parts'];blocks=text_json(TMP/'blocks/weights.json')['parts']
 g,t=mass(data,'T92')
 lim=text_json(D3fix/'flat/report.json')['cases']
 for k in ['empty','B1','B2']:
  w,com=mass(blocks,k) if k!='empty' else (0.,np.zeros(3))
  c=pts(set_pos(),com)
  lever=g*t+w*c
  values={label:9.80665e-6*(R('z',-angle)[:3,:3]@lever)[0] for label,angle in
      [('level',0.),('after_play',pose['combined_free_nominal_deg']),('stop',pose['catch_contact_deg'])]}
  result[k]=dict(lever_g=g,lever_com_mm=t,mass_g=w,mass_center_mm=c if k!='empty' else None,
   external_gravity_Nm=values,external_vertical_N=(g+w)*.00980665,
   out_of_plane_moment_Nm=9.80665e-6*lever[2],
   compare_only_model_100g_Nm=lim['ref']['grip']['nominal']['tau_Nm'],
   compare_only_model_block_Nm=lim[k]['grip']['nominal']['tau_Nm'] if k!='empty' else None)
  print(k,w,g,values,flush=True)
 return result
D3fix=Path('03_analysis')
def main():
 check=compare_stls()
 pose=pose_checks()
 z=dict(scope='Optional loose sample, no motor. Gravity loads only, no authority to infer installed torque. Operator, friction, clamp stability, spline shape and actual slip unverified.',
        sha256=text_json(PD/'roundtrip.json')['project_sha256'],blocks_sha256=text_json(D5/'blocks/roundtrip.json')['project_sha256'],
        geometry=check,fit=pose,gravity=mass_checks(pose))
 GD.mkdir(exist_ok=True,parents=True)
 save_json(GD/'witness.json',z)
if __name__=='__main__':main()
