"""Image extent and framing sensitivity. Angles use hypothetical centred pinhole
or equidistant cameras. No calibration, lens occlusion, image crop or distortion data.
The transmission of light through the actual B201 lens is unknown.
"""
from hardware import *
import itertools
def halfdims(aspect,axis,family):
 scale=np.array([aspect,1.],dtype=float)
 if axis=='diagonal':scale/=np.linalg.norm(scale)
 else:scale/=aspect
 return scale*(np.tan(np.pi/3) if family=='pinhole' else np.pi/3)
def frustum_hits(m,node,au,av):
 # Triangle vs five half spaces. Include a triangle intersecting an edge or corner.
 pp=pts(inv(CAM),m.vertices)-[0.,0.,node]
 h=np.array([[0,0,1.],[1.,0,au],[-1.,0,au],[0,1.,av],[0,-1.,av]])
 d=pp@h.T
 candidates=m.faces.copy()
 for j in range(5):
  candidates=candidates[np.max(d[:,j][candidates],axis=1)>=-1.e-8]
 if not len(candidates):return 0
 inside=(d>=-1.e-8).all(axis=1)
 accept=inside[candidates].any(1);n=int(accept.sum())
 for face in candidates[~accept]:
  poly=pp[face]
  for plane in h:
   if len(poly)==0:break
   q=poly@plane
   ans=[]
   for i,b in enumerate(poly):
    a=poly[i-1]
    if (q[i-1]>=0)!=(q[i]>=0):ans.append(a+(b-a)*(q[i-1]/(q[i-1]-q[i])))
    if q[i]>=0:ans.append(b)
   poly=np.asarray(ans)
  if len(poly)>0:n+=1
 return n
def run():
 models={**casing(),**envelope(29.2,4,True)}
 nodes=[SHIFT+x for x in [10.,15.,20.,24.,25.75]]
 a=np.array([[x,y,z] for x,y,z in itertools.product([-41.,41.],[0.,15.],[50.,78.])])
 offsets=np.array(list(itertools.product([-.24,.24],[-.24,.12],[-.23,.23])))
 d=pts(inv(CAM),a)[None,None,:,:]-offsets[None,:,None,:]-np.asarray(nodes)[:,None,None,None]*[0,0,1.]
 assert d[...,2].min()>0
 rect=d[...,:2]/d[...,2:]
 t=np.linalg.norm(rect,axis=-1,keepdims=True)
 eq=rect*(np.arctan(t)/t)
 data={'scope':'Centered hypothetical camera. 120 degrees. Eight extreme target corners (X = +/-41, Y = 0 or 15, Z = 50 or 78). Five candidate axial node positions. Eight independent corners of the board translation box. Point framing only, with no tilt, no visibility/obstruction test for displaced positions. Screen-space fractions relative to half-image, less than one means inside.',
       'nodes_N_from_CAM_origin_mm':nodes,'translation_limits_UVN_mm':[offsets.min(0),offsets.max(0)],'frames':[]}
 for ratio,aspect in [('16:9',16/9),('4:3',4/3)]:
  for mode,rays in [('pinhole',rect),('equidistant',eq)]:
   for axis in ['diagonal','horizontal']:
    half=halfdims(aspect,axis,mode);w=np.max(abs(rays)/half,axis=(0,1,2))
    r=dict(aspect=ratio,model=mode,fov_basis=axis,peak_fraction_x_y=w.round(5),all_points_in_frame=bool(w.max()<=1.))
    data['frames'].append(r)
 # An exact frustum clipping test of the new mount only, in the viewer projection.
 dims=halfdims(16/9,'diagonal','pinhole')
 data['mount_frustum_screen']={'scope':'Number of new F50I extension and bounding fastener triangles in a nominal 16:9 rectilinear 120 degree diagonal frustum, before occlusion by the original arm. No board displacement. No claim about lens barrel or actual sensor.','angles_H_V_deg':np.degrees(2*np.arctan(dims))}
 counts=data['mount_frustum_screen']['triangle_counts']={}
 for k,m in models.items():counts[k]=[frustum_hits(m,node,*dims) for node in nodes]
 def aim(deg):
  o=BOARD_TO_G[:3,3]
  return float(o[2]+o[1]/math.tan(math.radians(deg)))
 data['aim']={'angles_deg':[35,36,37,38,39],'tip_back_from_z78p5_mm':[round(78.5-aim(ang),5) for ang in (35,36,37,38,39)],
              'explanation':'Hypothetical pitch variation about the PCB centre. Aim at G.Y=0. The printed mount is fixed at 37 degrees.'}
 save(TMP/'optical_margin.json',data)
 print(counts,data['aim'],flush=True)
if __name__=='__main__':run()
