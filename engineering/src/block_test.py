"""Check the two optional test blocks on identical straight-down trajectories.
The collision model encloses both blocks with a full box. The X faces remain flat
for |y| < 28.8 mm. Inertial data are integrated on the sliced PETG paths.
"""
from cycle import *
import cycle,contact
import csv
from shapely import box as rectangle
BD=Path('03_analysis/blocks');BD.mkdir(exist_ok=True,parents=True)
class TrialBlock(Trial):
 @property
 def object(self):return A([40.,64.,34.])
def desktop():return [TrialBlock('block_'+str(x),float(x),True) for x in [160,180,190]]
def moves(hz=25):
 cycle.OUT=BD
 cell=Cell()
 for tr in desktop():cell.check(tr,hz,write=True)
if __name__=='__main__' and 'moves' in sys.argv:moves()
def sliced(tr,h,b,rescale=None,cam=False,other=False,stream=False,raw=False,custom=None):
 # Transform from plate design axes to item local axes. Marked side faces up.
 u=np.diag([1.,-1.,-1.])
 r=GR0@tr.item
 cg=u@(A(b['com'])-[0.,0.,17.])
 m=b['g'] if rescale is None else float(rescale)
 I=u@A(b['inertia'])@u.T*(m/b['g'])
 g=dict(id='PETG test block',node=5,g=m,com=pts(r,cg),inertia=r[:3,:3]@I@r[:3,:3].T)
 on=h['on']
 rows=anchor('F') if not cam else text_json(D3/'optional_camera_F.json')
 if custom is not None:rows=custom
 if other:
  def mult(r):return {'motor':60./55.,'wire':8./5.,'PETG':1.05}.get(r['kind'],1.)
  rows=[dict(v,g=v['g']*mult(v),inertia=A(v['inertia'])*mult(v)) for v in rows]
 masses=grouped(rows+[g])
 ref=demand(tr,h,0.,rows)
 s,d=[ref[k].copy() for k in ['static','dyn']]
 s[on]=gravity(h['nodes'][:6,on],masses)
 d[on]=motion(h['q'][on,:5],h['qd'][on,:5],h['qdd'][on,:5],masses)
 if raw:return dict(static=s,dyn=d)
 u=np.maximum(held(s,m*on[:,None]),held(d,m*on[:,None]))
 if stream:return u
 t,j=np.unravel_index(np.argmax(u),u.shape)
 ref=demand(tr,h,m,rows)
 return dict(g=m,cg=cg,inertia=I,static_axis_Nm=np.max(abs(s),axis=0),dynamic_axis_Nm=np.max(abs(d),axis=0),
           reserved_axis_Nm=u.max(axis=0),peak_Nm=u[t,j],joint_index=j+1,peak_s=h['t'][t],fraction=u[t,j]/TRATED,
           uniform_box_peak_Nm=ref['summary']['overall'])
def grip(tr,h,main,limits):
 # Side faces x=+-20. R3.2 corners remain outside the ideal contact patches.
 land=rectangle(-28.8,tr.center[2]-17.,28.8,tr.center[2]+17.)
 overlap=contact.pads().intersection(land)
 assert abs(contact.cop(tr)[0]-overlap.area)<1.e-6
 f0=main['g']*.001
 scenarios=[]
 for delta in (np.zeros(3),np.array([1.,1.,1.]),np.array([-1.,-1.,-1.]),np.array([5.,0.,0.]),np.array([0.,3.,0.]),np.array([0.,0.,3.]),np.array([5.,3.,3.])):
  cg0=main['cg']+delta
  peak,lo,f,tq,c=contact.traction(tr,h,cg0,mass=f0,inertia_kgmm2=main['inertia']*.001)
  for face in [.20,.30,.40,.45,.50,.60]:
   N=contact.normal(peak,f,face)
   for rail in [.08,.12,.18,.25]:
    force,tau=contact.rack(N,c[1],rail,np.linalg.norm(f,axis=1))
    ft=force.max()/contact.EFF
    scenarios.append(dict(delta=cg0-main['cg'],face=face,rail=rail,normal_N=N.max(),rack_N=force.max(),
        tau_Nm=tau.max(),**{'lug'+str(p):1./(limits[p]['lugs']['raw_ratio']*ft) for p in [1,2,4]},tooth=1./(limits[4]['teeth']['raw_ratio']*ft)))
 nominal=next(z for z in scenarios if not any(z['delta']) and z['face']==.45 and z['rail']==.12)
 return dict(overlap_mm2=overlap.area,nominal=nominal,scenarios=scenarios)
def report():
 source=Path('05_bambu/blocks')
 tag=text_json(source/'roundtrip.json')['project_sha256']
 bb=text_json(source/'mass_time.json')['parts']
 data={k.split()[0]:v for k,v in bb.items()}
 assert 48.4<data['B1']['g']<51.6 and 102.4<data['B2']['g']<109.
 cases={}
 c=text_json(D3/'grip/pinion.json')
 limits={p:next(v for v in reversed(c) if v['pins']==p) for p in [1,2,4]}
 plain=text_json(OUT/'trial_torque.json')
 for tr,prev in zip(desktop(),testset()):
  h=history(tr,100);basic=plain[prev.name]['metrics']
  assert np.allclose(h['center'][[0,-1]],basic['object_centres'])
  rec=text_json(BD/(tr.name+'_clearance.json'));assert rec['rows']==691
  out=cases[tr.name]=dict(reference=prev.name,clearance_mm=rec['minima'],centres_mm=basic['object_centres'],cases={})
  for code,block in data.items():
   main=sliced(tr,h,block);gr=grip(tr,h,main,limits)
   assert main['fraction']<1.
   cam=sliced(tr,h,block,cam=True)
   heavy=sliced(tr,h,block,other=True)
   out['cases'][code]=dict(nominal=main,additional_cam=cam['peak_Nm'],heavier_arm=heavy['peak_Nm'],grip=gr,
                  rescale={str(m):sliced(tr,h,block,m)['peak_Nm'] for m in ([45,50,55] if code=='B1' else [95,100,105,110,115])})
   print(tr.name,code,main['g'],main['peak_Nm'],heavy['peak_Nm'],cam['peak_Nm'],gr['nominal'],flush=True)
 save_json(BD/'report.json',dict(project_sha256=tag,
  method='Place on the 40 x 64 face with grooves on top. The gripped width is 40 mm. 25 Hz collision clearance for a full 40 x 64 x 34 box encloses both blocks, including during transfer. Jaws intentionally touch the two undisturbed flat sides. 100 Hz arm and grip loads use the sliced net mass and tensor (g mm^2). Arm reserve +10%, 0.040 N m and 15 mm. 1.5 contact load factor, uniform pressure and 82% rack efficiency. Nominal friction coefficients 0.45 and 0.12. Alternative cases add 30 g camera and 15 g cable, or 5% arm plastic plus 60 g motors and 8 g leads. Actual mass, centre, friction, grip force and registration require tests. Not motor commands.',
  cases=cases))
if __name__=='__main__' and 'report' in sys.argv:report()
