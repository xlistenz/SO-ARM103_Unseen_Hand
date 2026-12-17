"""Straight insertion access under the final rigid-body assumptions, all dimensions mm.
For an outgoing direction d, project each triangle onto the plane normal to d. At any
projected point, a straight approach requires min(dot(moving,d)) >= max(dot(fixed,d)).
Raster probe only for finding a candidate direction. Use a polygon overlap check for reporting.
Zero seating gap is permitted here; fasteners are checked separately.
"""
from packet import *
from numba import njit
from functools import lru_cache
import csv,itertools,time
OUT=Path('02_mechanism')
@njit(cache=True)
def raster(v,f,lo,delta,nx,ny,sg):
 buf=np.full((nx,ny),-1.e5)
 for k in range(len(f)):
  a,b,c=f[k]
  x0=(v[a,0]-lo[0])/delta;y0=(v[a,1]-lo[1])/delta
  x1=(v[b,0]-lo[0])/delta;y1=(v[b,1]-lo[1])/delta
  x2=(v[c,0]-lo[0])/delta;y2=(v[c,1]-lo[1])/delta
  det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
  if abs(det)<1.e-9:continue
  for i in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(nx,1+int(np.floor(max(x0,x1,x2))))):
   for j in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(ny,1+int(np.floor(max(y0,y1,y2))))):
    t=(i-x0)*(y2-y0)-(j-y0)*(x2-x0);t/=det
    r=(x1-x0)*(j-y0)-(y1-y0)*(i-x0);r/=det
    if t<0. or r<0. or t+r>1.:continue
    z=(v[a,2]*(1.-t-r)+v[b,2]*t+v[c,2]*r)*sg
    if z>buf[i,j]:buf[i,j]=z
 return buf
def basis(d):
 d=A(d,dtype='float64');d=d/np.linalg.norm(d)
 v=np.cross(d,np.eye(3)[np.argmin(abs(d))]);v/=np.linalg.norm(v)
 return np.column_stack([v,np.cross(d,v),d])
def bounds(data):
 v=np.vstack([m.vertices for m in data]);return v.min(0),v.max(0)
def probe(a,b,axis,step=.55):
 rot=basis(axis)
 u=np.vstack([m.vertices@rot for m in a]);v=np.vstack([m.vertices@rot for m in b])
 lo=np.maximum(u.min(0),v.min(0))[:2];hi=np.minimum(u.max(0),v.max(0))[:2]
 if (hi-lo).min()<1.e-6:return -999.
 lo+=step*np.array([.262,.713]);nx,ny=np.ceil((hi-lo)/step).astype(int)
 if min(nx,ny)<1:return -999.
 def group(parts,sg):
  z=np.full((nx,ny),-1.e5)
  for m in parts:
   z=np.maximum(z,raster(A(m.vertices@rot),A(m.faces),lo,step,nx,ny,sg))
  return z
 return max(-999.,round((group(a,-1.)+group(b,1.)).max(),4))
def directions(keys,objects,ns):
 d={}
 def block(tag,u):
  for i,x in enumerate(u[:3,:3].T):
   for sig in [-1,1]:
    c=sig*x
    if all(np.linalg.norm(y-c)>.0001 for y in d.values()):d[tag+('+' if sig>0 else '-')+'xyz'[i]]=c
 block('W',np.eye(4))
 for k in keys:
  v=objects[k];block(k,ns[v['node']]@v['tr']);block('J'+str(v['node']),ns[v['node']])
 return d
def entries(a):
 tags=[
 ('base','M1','00'),
 ('basecap','01','00 M1'),
 ('controller','02','00 01 M1'),
 ('motor2','M2','10'),
 ('saddle2','11','M2 10'),
 ('motor3','M3','20'),
 ('motor4','M4','30'),
 ('saddle4','31','M4 30'),
 ('motor5','M5','40'),
 ('J1','10 M2 11','00 M1 M1H M1I J1Z 01 02'),
 ('J2','20 M3','M2 M2H M2I J2Z 10 11'),
 ('J3','30 M4 31','20 M3 M3H M3I J3Z'),
 ('J4','40 M5','30 31 M4 M4H M4I J4Z'),
 ('J5','50','40 M5 M5H J5Z')]
 if a=='L':
  tags.extend([('motor6','M6','50'),('handle','51','50 M6'),('trigger','60','50 51 M6 M6H J6Z')])
 else:tags.append(('motor6','6servo13 6servo18','50 40 M5 M5H J5Z'))
 return [(tag,[a+n for n in p.split()],[a+n for n in b.split()]) for tag,p,b in tags]
def placed(data,q):
 ns=fk(q)
 return ns,{k:p['mesh'].copy().apply_transform(ns[p['node']]@p['tr']) for k,p in data.items()}
def diagnose(a,q=None,only=None):
 if q is None:q=[0.,0.,0.,0.,2.789,40.]
 data=installed(a)
 ns,P=placed(data,q);out={}
 for tag,mv,hold in entries(a):
  if only is not None and tag not in only:continue
  ds=directions(mv+hold,data,ns)
  p=[P[k] for k in mv];fix=[P[k] for k in hold]
  rank=sorted([(probe(p,fix,d),key) for key,d in ds.items()])
  out[tag]=[(k,ds[k],v) for v,k in rank]
  print(a,tag,' '.join(k+'('+str(v)+')' for v,k in rank[:5]),flush=True)
 return out
if __name__=='__main__':
 for a in sys.argv[1:]:
  save_json(TMP/('insert_probe_'+a+'.json'),diagnose(a))
