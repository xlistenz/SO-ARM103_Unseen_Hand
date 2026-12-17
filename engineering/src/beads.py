"""Extra dimensional audit on actual Bambu extrusion paths. Project recorded widths
as sets of capsules. This is a conservative geometric footprint, not bead metrology."""
from packet import *
import csv
import shapely as sh
from shapely.affinity import rotate,translate
from functools import lru_cache
D5=Path('05_bambu')
OUT=D5/'paths'
OUT.mkdir(exist_ok=True)
@lru_cache(3)
def data(k,source=os.environ.get('UH_ACTIVE_STUDIO','veil_studio')):
 folder=TMP/source
 db=text_json(folder/'centers.json')
 key=next(p for p in db if p.split(' ')[0]==k)
 meta=db[key]
 lines=np.load(folder/'paths'/(key+'.npy')).astype('f8')
 labels=np.load(folder/'features'/(key+'.npz'))
 layer=labels['features'][labels['i']]
 return lines,layer,meta
def freeze(k,r):
 return np.unique(np.round(r[:,[0,1,3,4,7]],4),axis=0)
def placed(k,alias=None,source=os.environ.get('UH_ACTIVE_STUDIO','veil_studio')):
 p,label,meta=data(k,source)
 d=text_json(cachepath('F','final')/'manifest.json')[alias or k]
 mat=inv(GR0)@d['tr']@inv(A(meta['source']))@T(meta['bed_to_mesh'])
 q=p.copy()
 q[:,:3]=pts(mat,p[:,:3])
 a=np.column_stack((p[:,3:5],np.zeros(len(p))))@mat[:3,:3].T
 assert np.max(abs(a[:,2]))<.0001
 q[:,3:5]=a[:,:2]
 return q,label
def profile(k):
 q,l=placed(k)
 sel=(q[:,2]+q[:,6]*.5>-.899)&(q[:,2]-q[:,6]*.5<3.501)&np.isin(l,['Outer wall','Overhang wall'])
 cuts=freeze(k,q[sel])
 m=cuts[:,:2];v=cuts[:,2:4]*.5;r=cuts[:,4]*.5
 segments=sh.linestrings(np.stack([m-v,m+v],axis=1))
 # Round caps with 16 chords per quadrant. Perimeter simplification under 1 micron.
 areas=sh.buffer(segments,r,quad_segs=16)
 u=sh.union_all(areas,grid_size=.0001)
 g=sh.Polygon(max(sh.get_parts(u),key=lambda x:x.area).exterior).simplify(.0008)
 print(k,'paths',len(cuts),'outline',round(g.area,3),np.round(g.bounds,3),len(g.exterior.coords),flush=True)
 assert g.is_valid
 return g,dict(count=len(q[sel]),unique_segments=len(cuts),bounds=g.bounds,outer_area=g.area)
def radial(clear,truth,x,y):
 # Smallest coaxial bore at a fixed axis, before material shrinkage or runout.
 c=clear[:,:2]-[x,y];v=clear[:,3:5]
 s=c-v*.5
 t=np.clip(-np.sum(s*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1.e-16),0.,1.)
 d=np.linalg.norm(s+v*t[:,None],axis=1)-.5*clear[:,7]
 i=np.argmin(d);z=clear[:,2]+.5*clear[:,6]
 return dict(center=[x,y],min_radial_diameter=2.*d[i],gap_to_nominal_6=d[i]-3.,at_z=z[i],
          minimum_after_first_layer=2.*d[z>.21].min(),min_feature=truth[i],min_loc=clear[i,:2])
def rail():
 r={}
 for k0 in ['F62R','F62L','VAR','VAL','VBR','VBL','VCR','VCL','Q01','Q02','Q03','Q04']:
  q,l,m=data(k0,'fit_studio' if k0[0]=='V' else os.environ.get('UH_ACTIVE_STUDIO','veil_studio'))
  if k0[0]=='Q':
   # coupons use the same local reference as the original jaw, shortened at the neck
   z=text_json(TMP/'packet/Q_final/manifest.json')[k0]
   pts0=np.array([[-16.,0.,0.],[16.,0.,0.]])
   v=pts(A(m['source']),pts0)-m['bed_to_mesh']
   if any(not np.all((xy[:2]>=m['box'][0][:2])&(xy[:2]<=m['box'][1][:2])) for xy in v):
    raise ValueError((k0,v,z['box']))
  else:
   t=A(text_json(cachepath('F','final')/'manifest.json')['F62'+k0[-1]]['tr'])
   m0=inv(GR0)@t@inv(A(m['source']))@T(m['bed_to_mesh'])
   v=pts(inv(m0),[[28. if k0[-1]=='R' else -28.,gy,11.] for gy in [-16.,16.]])
  r[k0]=[radial(q,l,*p[:2]) for p in v]
  print(k0,np.round([z['min_radial_diameter'] for z in r[k0]],4),np.round(v[:,:2],2).ravel(),flush=True)
 return r
def lugs():
 p,lb,m=data('F61')
 out=[]
 for u in np.arange(4)*90.:
  center=pts(A(m['source']),pts(R('z',u),[7.,0.,0.]))-m['bed_to_mesh']
  q=p[(p[:,2]>8.04)&(np.linalg.norm(p[:,:2]-center[:2],axis=1)<2.3)]
  z=np.linalg.norm(q[:,:2]-center[:2]+.5*q[:,3:5],axis=1)+.5*q[:,7]
  out.append(dict(axis=center[:2],D_max_footprint=2*z.max(),layer_at_max=q[z.argmax(),2]+q[z.argmax(),6]*.5))
 return out
def drive():
 summaries={};g,summaries['F61']=profile('F61');r,summaries['F63R']=profile('F63R');l,summaries['F63L']=profile('F63L')
 tests=[]
 for w in np.linspace(0,84,1681):
  v=rotate(g,(w-40.)*10./PITCH,origin=(0.,0.))
  a=translate(r,(w-40.)*.5);b=translate(l,-(w-40.)*.5)
  er=v.distance(a);el=v.distance(b)
  ir=v.intersection(a).area if er<.000001 else 0.
  il=v.intersection(b).area if el<.000001 else 0.
  tests.append([w,er,el,ir,il])
 t=np.array(tests)
 print('minimum, maximum',np.round(t.min(axis=0),5),np.round(t.max(axis=0),5),flush=True)
 with (OUT/'printed_drive.csv').open('w',newline='',encoding='utf-8-sig') as fp:
  w=csv.writer(fp);w.writerow(['opening','R_gap_mm','L_gap_mm','R_overlap_mm2','L_overlap_mm2']);w.writerows(tests)
 return dict(footprints=summaries,tests=len(t),min_R=t[t[:,1].argmin()],min_L=t[t[:,2].argmin()],max_area=t[:,3:].max(),steps_with_any_contact=np.sum(np.min(t[:,1:3],axis=1)<1.e-7))
if __name__=='__main__':
 rr=rail()
 lu=lugs();print('lugs',lu,flush=True)
 save_json(OUT/'bead_check.json',dict(rack_pinion=drive(),inscribed=rr,drive_pins=lu,method='Closed outer envelopes of recorded perimeter strokes over the common height range, projected onto G. Nominal widths, round endcaps. Not tolerance guaranteed. Bores refer to all model extrusion strokes including first layer, not support or actual printed PETG.'))
