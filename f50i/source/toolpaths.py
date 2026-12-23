"""Inspect actual sliced road segments for four post slots, recesses and support.
Reported stroke widths, round XY ends, single-layer slabs. Slicer geometry only.
"""
from carrier_specs import *
import shapely as sg
def model(folder):
 src=TMP/folder
 names=j(src/'centers.json')
 name=next(iter(names));ref=names[name]
 rot=A(ref['source'])
 assert np.allclose(rot,R('x',-ANGLE))
 def load(a):
  t=inv(CAM)@inv(rot)@T(ref['bed_to_mesh'])
  assert np.allclose(t[:3,:3],np.eye(3))
  p=pts(t,a[:,:3]);d=a[:,3:5]
  q=p[:,:2];lo=p[:,2]-.5*a[:,6];hi=p[:,2]+.5*a[:,6]
  rods=sg.linestrings(np.stack([q-d*.5,q+d*.5],axis=1))
  r=a[:,7]*.5
  return q,rods,r,lo,hi
 a=np.load(src/'paths'/(name+'.npy')).astype('float64')
 b=np.concatenate([np.load(t).astype('float64') for t in (src/'paths').glob('*Support*.npy')])
 q,rods,r,lo,hi=load(a)
 sq,srods,sr,slo,shi=load(b)
 results=[]
 for su,sv in screw_centres(2.):
  ax=sg.LineString([(su*j/2,sv*j/2) for j in (LOW_PITCH,HIGH_PITCH)])
  # scan all model paths for screw shank
  gap=sg.distance(rods,ax)-r
  around=(gap<2.50)
  floor=lo[around].min();seat=hi[around].max()
  rear=(hi<floor+.0001)
  delta=sg.distance(srods,ax)-sr
  recess=float(gap[rear].min())
  bypitch={}
  for p in (27.8,28.,28.5,29.,29.2):
   pt=sg.Point(su*p/2.,sv*p/2.)
   bypitch[str(p)]=float((sg.distance(rods,pt)-r).min()-1.25)
  results.append(dict(signs_UV=[su,sv],slot_min_clear_D_mm=float(2*gap.min()),radial_air_M2p5_mm=float(gap.min()-1.25),recess_min_radial_gap_5mm_head_mm=recess-2.50,radial_M2p5_by_pitch=bypitch,bed_side_counterbore_needs_support_cleanup=bool(delta.min()<3.25),support_segments_near_recess=int((delta<3.25).sum()),floor_N=floor,front_N=seat,as_sliced_landing_thickness_mm=seat-floor))
 out=dict(note='All actual object extrusion capsules, supports counted separately. Lateral distances across the entire P27.8 to P29.2 straight slot axis, including start and end caps. No swelling, droop, fastener tolerance or dimensional correction.',source=folder,slots=results)
 print(folder,[(np.round([u['slot_min_clear_D_mm'],u['radial_air_M2p5_mm'],u['recess_min_radial_gap_5mm_head_mm'],u['as_sliced_landing_thickness_mm']],4),u['support_segments_near_recess'])for u in results],flush=True)
 save(src/'slotcheck.json',out)
if __name__=='__main__':
 for name in sys.argv[1:]:model(name)
