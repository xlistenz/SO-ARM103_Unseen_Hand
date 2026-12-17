"""Fit topology-guided, branching two-skin cages to SO-101 fork and cable interfaces.
The fork graph is a human reconstruction, not extracted isosurfaces. Its coordinates
and gauges are driven by the 3D density solution. Evaluation uses the actual final solid.
Coordinates in this module are (x,z,h). h is print height in the baseline pose.
"""
from grove import Arbor,brep,limitmesh,unit
from pathlib import Path
import os,json,time,sys,numpy as np
from scipy.spatial import cKDTree
A=np.asarray
TMP=Path(os.environ.get('UH_TEMP','cache'))
def arm_part(part):
 return part[0],{'20':'upper','30':'fore'}[part[1:3]]
class Field:
 def __init__(self,part,scheme):
  arm,p=arm_part(part)
  self.name=arm+'_'+p+'_'+scheme
  with np.load(Path('03_analysis/volume')/(self.name+'.npz')) as v:
   self.v=v['coords'];self.rho=v['rho'][v['mask']]
  self.kd=cKDTree(self.v)
 def field(self,coord,sigma=3.6):
  ids=self.kd.query_ball_point(coord,sigma*2.85)
  if not ids:return .36,np.zeros(3)
  d=self.v[ids]-coord
  w=np.exp(-np.sum(d*d,axis=1)/(2*sigma**2));rho=self.rho[ids]
  p=w@rho/w.sum()
  # Density-dependent centroid drift relative to the available design domain.
  delta=(((rho-p)*w)[:,None]*d).sum(0)/((p+.14)*w.sum())
  return p,delta
class Branch:
 def __init__(self,part,scheme='A',gauge=1.,field=None):
  arm,p=arm_part(part)
  self.part=part;self.scheme=scheme;self.fore=p=='fore';self.fol=arm=='F'
  self.width=30.2 if self.fore else 31.7
  self.gauge=gauge;self.density=Field(part,field or scheme[0])
  self.tall=scheme[0] in ('C','D')
  self.fifth=scheme[1:] in ('5','7','8','9','X','Y','Z','K')
  self.a=Arbor();self.measures={}
 def multiplier(self,name,x):
  if not self.fifth:return 1.
  # Same print heights on the mating half-rings. Concentrate the material
  # at the seat transition and the driven half of the high-energy chord.
  drive=name[0]==('m' if self.fore else 'p')
  axial=min(abs(x+21.64),abs(x-44.82))
  increase=.113*np.exp(-(axial/8.2)**2)
  if drive:increase+=.042+.074*np.exp(-((x-28)/17.5)**2)
  elif x>7:increase-=.05
  else:increase+=.014
  if self.scheme[1:] in ('7','X') and drive:increase+=.04
  if self.scheme[1:]=='8':increase*=.68
  return 1.+increase
 def warped(self,p):
  if not self.tall:return np.asarray(p)
  x,z,h=np.asarray(p,dtype=float).T
  from scipy.interpolate import PchipInterpolator
  # Preserve the straight removable guide, arch the upper chord between joints.
  ds=PchipInterpolator([-30,-26.,-21.64,-13.,1.,18.,31.,40.,45.,49.,54.],
     [0,0,.75,3.75,6.73,7.77,7.22,5.5,3.25,1.45,0.])(np.clip(x,-30,54))
  g=np.clip((h-15.3)/7.,0.,1.)
  return np.stack([x,z,h+ds*g*g*(3-2*g)],axis=-1)
 def point(self,n,x,z,h,r,role):
  f,d=self.density.field(self.warped([x,z,h]))
  P=A([x,z,h],dtype=float)
  fixed=role in ['end','rail']
  change=np.zeros(3) if fixed else np.clip(d*[.66,.62,.38],[-.58,-.54,-.27],[.58,.54,.27])
  factor=1. if fixed else np.clip(1+.40*(f-.44),.864,1.155)*self.gauge
  if role=='chord':factor*=self.multiplier(n,x)
  if self.fifth and role=='end':
   factor*=1.046
  if not fixed and h<7.:
   # Place the lower skin so that the underside of the neck is close to the print plane.
   change[2]*=.38
  v=P+change
  self.measures[n]=dict(type=role,template=P,density=f,drift=change,chosen=v,control_halfspan=A(r)*factor)
  self.a.node(n,v,A(r)*factor)
 def edge(self,a,b,waist=None,arc=(0.,0.,0.)):
  via=()
  if waist is not None:
   x,y=self.a.nodes[a][0],self.a.nodes[b][0]
   pos=(x+y)/2+A(arc)
   f,d=self.density.field(self.warped(pos))
   d=np.clip(d*[.43,.40,.26],-.42,.42)
   pos+=d
   r=max(1.78,waist*self.gauge*np.clip(1+.46*(f-.42),.868,1.17))
   if a[0]==b[0] and waist>=2.64:
    r*=self.multiplier(a,pos[0])
   if x[2]<6 and y[2]<6:pos[2]=min(pos[2],r-.55)
   self.measures[a+'->'+b]=dict(type='waist',chosen=pos,density=f,drift=d,control_halfspan=r)
   via=((pos,r),)
  self.a.edge(a,b,*via)
 def skin(self,side,top):
  fore=self.fore;B=self.scheme[0] in 'BD' or self.scheme[0]=='C' and self.scheme[1]!='1'
  # The two faces are offset, and the load-carrying paths are non-prismatic.
  lag=(1.5 if top else -1.5)*side
  w=self.width
  y=(24.15 if top else 2.18)
  label=('p' if side>0 else 'm')+str(top)
  def n(name,x,z,h,r,role='chord'):
   self.point(label+name,x,z*side,h,r,role)
  def e(a,b,r=None,bow=0,shift=0):self.edge(label+a,label+b,r,(0,side*bow,shift))
  def near(d):
   return y+d if top else y+.24*d
  # End ports penetrate the preserved fork lands. Avoid motor and fastener swept zones.
  for s,x,z1,z2 in [('L',-26.2,12.1,20.4+fore*.44),('R',48.2,20.05,w-3.38)]:
   # At the upper end of the L30 pocket the cylinder/loft cut is nearly tangent.
   # Seat this port deeper to avoid a nonmanifold contact at the perimeter.
   h=(19.64 if self.part=='L30' and self.tall and s=='L' else 20.38) if top else 3.57
   if self.fifth and top:
    h=(19.64 if s=='L' else 21.47)
   n(s+'i',x,z1,h,(2.9,3.08,3.06),'end');n(s+'o',x,z2,h,(2.90,3.14,3.10),'end')
  # Outer arches. Their positions align with the service strip without meeting the catches.
  for k,(x,z,h,r) in enumerate([(-10.7+.63*lag,22.3 if fore else 23.25,-.3,3.18),
                              (4.7+lag,22.64 if fore else 26.35,.22,3.38),
                              (20.8+.90*lag,w-4.53,-.42,3.46),
                              (34.25+.63*lag,w-3.95,-1.1,3.55)]):
   n('o'+str(k),x,z,near(h),r)
  # Inner path follows the motor clearance. One or two cross-ties meet in the narrow throat.
  for k,(x,z,h,r) in enumerate([(-14.65+lag*.46,11.62,-.83,2.98),
                (2.4+lag*.55 if fore else -2.53+.65*lag,6.6 if fore else 6.25,-.04,3.04),
                (12.33+.42*lag,7.96,.04,3.27),
                (24.2-.53*lag,13.88,-.56,3.05),
                (36.54-lag*.68,18.58,-1.02,3.13)]):
   n('i'+str(k),x,z,near(h),r)
  for tag,count in [('o',4),('i',5)]:
   seq=['L'+tag]+[tag+str(j) for j in range(count)]+['R'+tag]
   for k,(a,b) in enumerate(zip(seq,seq[1:])):
    r=(3.29 if tag=='o' else 3.05) if k==0 or k==count else (2.87 if tag=='o' else 2.64)
    if not B:r+=.40
    e(a,b,r,.38 if tag=='o' else -.15,.53 if top else 0.)
  # Inclined splits into dissimilar teardrop openings.
  e('o0','i0',2.32 if not B else 1.94,-.22,-1.10 if top else -.10)
  n('j0',5.00+.50*lag,14.63 if fore else 15.25,near(-1.42),2.62 if not B else 2.27,'fork')
  e('j0','o1');e('j0','i1');e('j0','i2')
  if B:
   e('j0','o0',1.89,-1.45,-.72 if top else 0.)
   if len(self.scheme)==1:
    n('j1',23.55+.36*lag,20.35 if fore else 21.17,near(-1.36),2.13,'fork')
    e('j1','o2');e('j1','i3');e('j1','i4')
   elif self.scheme[1]=='2':
    n('j1',26.95+.16*lag,20.65 if fore else 21.27,near(-1.34),2.24,'fork')
    e('j1','o2');e('j1','i3');e('j1','o3')
   elif self.scheme[1] in '35789XYZK':
    e('o2','i3',2.12,.62,-.87 if top else -.04)
   else:
    n('j1',16.3+.26*lag,16.25 if fore else 17.10,near(-1.34),2.31,'fork')
    e('j1','o2');e('j1','i3');e('j1','i2')
  else:
   e('o2','i3',2.27,.12,-1.1 if top else -.1)
  e('o3','i4')
 def core(self):
  B=self.scheme[0] in 'BD' or self.scheme[0]=='C' and self.scheme[1]!='1'
  for side in [-1,1]:
   for t in (0,1):self.skin(side,t)
  for t in [0,1]:
   for j in [1,2]:
    l=str(t)+'i'+str(j)
    self.edge('p'+l,'m'+l,2.79 if B else 3.22,(.12,0.,.74 if t else -.56))
  for side in [-1,1]:
   t='p' if side>0 else 'm'
   # Narrow web struts between the two load-carrying faces transfer torsion.
   # Position of the optional camera channel is on the opposite side to the bus.
   cable=self.fol or side==(1 if self.fore else -1)
   for k,x in enumerate([-9.4,12.8,31.2]):
    z=self.width-(4.15 if cable else (7.1 if k<1 else 5.1))
    self.point(t+'s'+str(k),x,side*z,12.1,3.55 if cable else 2.83,'rail' if cable else 'web')
   for j,k in enumerate([0,1,1,2]):
    for h in [0,1]:
     i=k
     if j==1 and h==0:i=0
     if j==2 and h==1:i=2
     self.edge(t+str(h)+'o'+str(j),t+'s'+str(i),2.42 if not B else 2.07,(-.55 if h else .55,side*.25,0.))
   if not cable and len(self.scheme)==1:
    self.edge(t+'s0',t+'s1',2.04,(0.,-.8*side,-1.));self.edge(t+'s1',t+'s2',2.03,(0.,.5*side,1.4))
   if B:
    # Diagonals along the inside of the fork give an open third dimension.
    self.edge(t+'0i3',t+'1i4',2.11,(-.20,side*.53,.51))
    self.edge(t+'0i0',t+'1i1',2.17,(-.62,side*1.7,.21))
   else:
    self.edge(t+'0i1',t+'1i1',2.54,(1.1,side*.42,.22))
    self.edge(t+'0i3',t+'1i3',2.53,(-1.86,side*.60,.23))
  P,F=self.a.build(False)
  if len(self.scheme)>1:
   from grove import cc
   # Fair out crossover curvature, retaining control of the two motor-end junctions.
   # A single relaxation step has bounded shrinkage. Do not turn this into unlimited smoothing.
   P+=.48*(cc(P,F)[0][:len(P)]-P)
  if self.tall:
   P[:]=self.warped(P)
  if self.scheme[1:] in ('7','9','X','Z'):
   # The transition of the outer distal rail must start from the very first
   # layer. Lower the local bell through the trim plane instead of bridging
   # from y=0.4. The later exact CAD cut keeps the bed plane unchanged.
   below=np.clip((9.45-P[:,2])/4.,0.,1.)
   P[:,2]-=below*(.92*np.exp(-((P[:,0]+19.75)/6.75)**2)+.11)
  if self.scheme[1:] in ('X','Y','Z','K'):
   # The trimmed inner junction near the distal seat must retain a viable
   # cross section. Lift the lower branch field with a smooth bell centred
   # at the clipped throat. Keep the unmodified bed plane and end seats.
   for side in ('p','m'):
    a,b,c=self.a.rings[(side+'0o0',side+'0i0')]
    if P[a,2].mean()<.8:
     self.lift(P,side)
  if self.scheme[1:]=='K':
   # Printed crop Q21 exposed a low overhang just above the first layer.
   # Turn this exact junction into a flat foot without trimming either throat.
   x,y,h=P.T
   foot=(np.clip((9.-abs(x+12.65))/5.,0.,1.)*
         np.clip((6.15-abs(abs(y)-10.82))/2.95,0.,1.)*
         np.clip((4.7-h)/2.95,0.,1.))
   P[:,2]-=.84*foot*foot*(3.-2.*foot)
  return P,F
 def lift(self,P,side):
  x,y,z=P.T
  g=np.clip((18.-z)/10.,0.,1.)
  h=1.30 if self.part=='F20' else .93
  q=np.clip((14.-abs(x+11.4))/6.,0.,1.)
  r=np.clip((15.6-abs(y*(1. if side=='p' else -1.)-18.4))/7.,0.,1.)
  P[:,2]+=h*q*q*(3.-2.*q)*r*r*(3.-2.*r)*g*g*(3.-2.*g)
 def save(self,folder,tag):
  folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
  np.savez_compressed(folder/(tag+'.npz'),P=self.a.points3,F=self.a.faces)
  d=dict(part=self.part,scheme=self.scheme,factor=self.gauge,field=self.density.name,nodes=self.measures,port_deviation_deg=self.a.err,edges=[[a,b] for a,b,q in self.a.edges])
  (folder/(tag+'.json')).write_text(json.dumps(d,indent=1,default=lambda o:o.tolist()),encoding='utf8')
def preview(key='F20',scheme='A',gauge=1.):
 c=Branch(key,scheme,gauge);P,F=c.core();t=key+scheme
 g=c.a.mesh(2)
 print(t,len(P),len(F),g.euler_number,g.is_volume,g.volume,g.bounds.round(2),flush=True)
 c.save(TMP/'cages',t)
 return c
if __name__=='__main__':
 for x in sys.argv[1:]:
  fields=x.split(':');preview(fields[0][:3],fields[0][3:],float(fields[1]) if len(fields)==2 else 1.)
