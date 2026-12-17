"""Independent clearance sweep on complete segment/triangle pairs in each accepted posture.
The routine clips only at a positive reporting cap. Distances below the cap are evaluated
against triangle surfaces of the posed collision meshes. See the JSON for the assumptions.
"""
import numpy as np,sys,os,csv,gc,time,json,hashlib
from scipy.spatial import cKDTree
from pathlib import Path
from numba import njit
from trace3d import template,fixtures,read_bank,fk,splines,reduction,asranges
D=Path('02_mechanism/routes');out=D/'independent'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
@njit(cache=True,inline='always')
def clip(x):return min(1.,max(0.,x))
@njit(cache=True)
def ss(px,py,pz,ux,uy,uz,ax,ay,az,vx,vy,vz):
 # Distance between two finite segments p+su, a+tv. Include degenerate edges.
 wx,wy,wz=px-ax,py-ay,pz-az
 aa=ux*ux+uy*uy+uz*uz
 bb=ux*vx+uy*vy+uz*vz
 cc=vx*vx+vy*vy+vz*vz
 dd=ux*wx+uy*wy+uz*wz
 ee=vx*wx+vy*wy+vz*wz
 if aa<1.e-22:s=0.;t=clip(ee/cc) if cc>1.e-22 else 0.
 elif cc<1.e-22:s=clip(-dd/aa);t=0.
 else:
  det=aa*cc-bb*bb
  s=clip((bb*ee-cc*dd)/det) if det>aa*cc*1.e-14 else 0.
  t=(bb*s+ee)/cc
  if t<0.:s=clip(-dd/aa);t=0.
  elif t>1.:s=clip((bb-dd)/aa);t=1.
 return (wx+s*ux-t*vx)**2+(wy+s*uy-t*vy)**2+(wz+s*uz-t*vz)**2
@njit(cache=True)
def st(px,py,pz,ux,uy,uz,a):
 # The minimum is either a crossing of the triangle, an endpoint projection onto
 # its interior, or a closest pair on an edge. Compare squared distances.
 ax,ay,az,bx,by,bz,cx,cy,cz=a
 vx,vy,vz=bx-ax,by-ay,bz-az
 wx,wy,wz=cx-ax,cy-ay,cz-az
 nx,ny,nz=vy*wz-vz*wy,vz*wx-vx*wz,vx*wy-vy*wx
 nn=nx*nx+ny*ny+nz*nz
 h=1.e40
 if nn>1.e-28:
  dx,dy,dz=px-ax,py-ay,pz-az
  z0=dx*nx+dy*ny+dz*nz
  zd=ux*nx+uy*ny+uz*nz
  t=clip(-z0/zd) if abs(zd)>1.e-30 else 0.
  xx,yy,zz=dx+t*ux,dy+t*uy,dz+t*uz
  # Barycentric weights of the projection of the closest segment point to the plane.
  b=(yy*wz-zz*wy)*nx+(zz*wx-xx*wz)*ny+(xx*wy-yy*wx)*nz
  c=(vy*zz-vz*yy)*nx+(vz*xx-vx*zz)*ny+(vx*yy-vy*xx)*nz
  if b>=0. and c>=0. and b+c<=nn:return (z0+t*zd)**2/nn
  # When the closest projection is outside, a path into the triangle interior
  # crosses an edge before moving farther from the plane.
 h=min(h,ss(px,py,pz,ux,uy,uz,ax,ay,az,vx,vy,vz))
 h=min(h,ss(px,py,pz,ux,uy,uz,ax,ay,az,wx,wy,wz))
 h=min(h,ss(px,py,pz,ux,uy,uz,bx,by,bz,cx-bx,cy-by,cz-bz))
 return h
@njit(cache=True)
def bounds(f,row):
 n=len(f);m=1
 while m*row<n:m*=2
 tree=np.empty((2*m,6))
 for i in range(m,2*m):
  for j in range(3):
   x=1.e14;y=-1.e14
   for k in range(row*(i-m),min(n,row*(i-m+1))):
    x=min(x,f[k,j],f[k,j+3],f[k,j+6]);y=max(y,f[k,j],f[k,j+3],f[k,j+6])
   tree[i,j]=x;tree[i,j+3]=y
 for i in range(m-1,0,-1):
  for j in range(3):
   tree[i,j]=min(tree[i*2,j],tree[i*2+1,j]);tree[i,j+3]=max(tree[i*2,j+3],tree[i*2+1,j+3])
 return tree
@njit(cache=True)
def scan(line,who,tri,tree,row,record,src,group):
 stack=np.empty(64,dtype=np.int64);m=len(tree)//2
 for s in range(len(line)):
  idx=who[s];px,py,pz,qx,qy,qz,rad=line[s]
  ux,uy,uz=qx-px,qy-py,qz-pz
  ax=min(px,qx);bx=max(px,qx);ay=min(py,qy);by=max(py,qy);az=min(pz,qz);bz=max(pz,qz)
  best=(record[idx]+rad)**2
  stack[0]=1;top=1;hit=-1
  while top:
   top-=1;i=stack[top]
   x=max(tree[i,0]-bx,ax-tree[i,3],0.)
   if x*x>=best:continue
   y=max(tree[i,1]-by,ay-tree[i,4],0.)
   if x*x+y*y>=best:continue
   z=max(tree[i,2]-bz,az-tree[i,5],0.)
   if x*x+y*y+z*z>=best:continue
   if i<m:
    stack[top]=2*i;stack[top+1]=2*i+1;top+=2
   else:
    for f in range((i-m)*row,min(len(tri),(i-m+1)*row)):
     d=st(px,py,pz,ux,uy,uz,tri[f])
     if d<best:best=d;hit=f
  if hit>=0:
   record[idx]=max(0.,np.sqrt(best)-rad)
   src[idx,0]=group;src[idx,1]=hit;src[idx,2]=s
@njit(cache=True)
def wires(line,who,allowed,cap):
 best=cap;found=(-1,-1)
 for s in range(len(line)):
  px,py,pz,qx,qy,qz,rad=line[s]
  for i in range(s):
   if not allowed[who[s],who[i]]:continue
   ax,ay,az,bx,by,bz,r=line[i]
   bound=best+rad+r
   if max(min(px,qx)-max(ax,bx),min(ax,bx)-max(px,qx))>=bound:continue
   if max(min(py,qy)-max(ay,by),min(ay,by)-max(py,qy))>=bound:continue
   if max(min(pz,qz)-max(az,bz),min(az,bz)-max(pz,qz))>=bound:continue
   d=ss(px,py,pz,qx-px,qy-py,qz-pz,ax,ay,az,bx-ax,by-ay,bz-az)
   if d<bound*bound:best=max(0.,np.sqrt(d)-rad-r);found=(s,i)
 return best,found
def model(group,row=8):
 names=list(group)
 faces=np.vstack([np.asarray(group[k].vertices)[np.asarray(group[k].faces)].reshape((-1,9)) for k in names])
 indices=np.repeat(np.arange(len(names)),[len(group[k].faces) for k in names])
 kd=cKDTree(faces.reshape((-1,3,3)).mean(1),leafsize=row,balanced_tree=True)
 ix=kd.indices
 triangles=np.ascontiguousarray(faces[ix],dtype=np.float64)
 return (triangles,bounds(triangles,row),row,indices[ix],names)
def caches(a):
 d,p=template(a)
 fields=[]
 for j in range(7 if a=='L' else 6):
  keys=[k for k,v in d.items() if v['node']==j and k!=a+'PCB_socket3']
  fields.append(model({k:p[k] for k in keys}))
 fields.append(model({k:v.m for k,v in fixtures(a).items()}))
 return fields
def pairs(names):
 chain='CG05 C12 CG13 C23 CG25 C34 CG35 C45 CG41 C56 CG52'.split()
 w=np.zeros((len(names),len(names)),dtype=np.bool_)
 for i,x in enumerate(names):
  for j,y in enumerate(names[:i]):
   if x[0]=='C' and y[0]=='C' and abs(chain.index(x)-chain.index(y))<=1:continue
   if x[0]!='C' and x[:2]==y[:2] and 'g' in (x[2],y[2]):continue
   w[i,j]=True
 return w
def evaluate(a,q,bank,fields,cap=.75,tol=.003,cross=True,extra=None):
 ns=fk(q);spl=splines(a,q,bank);names=list(spl)
 rr=asranges(spl);chunks=[]
 for key,p in spl.items():
  lo=reduction(np.ascontiguousarray(p),tol);lo[:,6]+=rr[key];chunks.append(lo)
 world=np.vstack(chunks)
 who=np.repeat(np.arange(len(chunks)),[len(x) for x in chunks])
 rec=np.full(len(names),float(cap));src=np.full((len(names),3),-1,dtype=np.int64)
 for i,key in enumerate(names):
  z=spl[key][:,2].min()-rr[key]
  if z<cap:rec[i]=z;src[i,0]=-2
 local=np.empty_like(world);local[:,6]=world[:,6]
 for g,(tri,tree,row,idx,labels) in enumerate(fields):
  if g==len(fields)-1:local=world
  else:
   R=ns[g][:3,:3];v=ns[g][:3,3]
   local[:,:3]=(world[:,:3]-v)@R;local[:,3:6]=(world[:,3:6]-v)@R
  scan(local,who,tri,tree,row,rec,src,g)
 i=rec.argmin();g,j,h=src[i]
 obj='table' if g==-2 else 'cap' if g<0 else fields[g][4][fields[g][3][j]]
 cg,cx=wires(world,who,pairs(names),3.) if cross else (3.,(-1,-1))
 wire_pair='/'.join([names[who[v]] for v in cx]) if cx[0]>=0 else 'cap'
 result=[float(rec[i]),names[i],obj,float(cg),wire_pair,len(world)]
 if extra is not None:
  physical=np.full(len(names),6.);index=np.full((len(names),3),-1,dtype=np.int64)
  local=np.empty_like(world);local[:,6]=world[:,6]
  for j,(tr,field) in enumerate(extra):
   mat=tr[:3,:3];offset=tr[:3,3]
   local[:,:3]=(world[:,:3]-offset)@mat;local[:,3:6]=(world[:,3:6]-offset)@mat
   scan(local,who,*field[:3],physical,index,j)
  u=physical.argmin();g,face,h=index[u]
  external='cap' if g<0 else extra[g][1][4][extra[g][1][3][face]]
  result.extend([float(physical[u]),names[u],external])
 return rec,names,result
def qualify(arm,bank,fields,n=0):
 high=0.;count=0;tic=time.monotonic()
 with (D/('capsules_'+arm+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  for row in csv.DictReader(f):
   q=np.array([float(row['J'+str(i)]) for i in range(1,7)])
   values,keys,res=evaluate(arm,q,bank,fields,cap=2.,tol=.028,cross=False)
   delta=abs(values-np.array([float(row[k]) for k in keys]))
   if delta.max()>high:high=float(delta.max());pair=(row['id'],keys[delta.argmax()],high,values[delta.argmax()],row[keys[delta.argmax()]])
   count+=1
   if count in [1,10,50] or delta.max()>.001:print(arm,count,res,'max FCL error',high,'t',time.monotonic()-tic,flush=True)
   if delta.max()>.001:print(pair,flush=True)
   if n and count==n:break
 print('FCL matching',arm,count,high,pair,'seconds',time.monotonic()-tic,flush=True)
 if high>.001:raise ValueError('over 1 micron. Check stored clearance')
 return count,high
def run(arm):
 tic=time.monotonic();fields=caches(arm);bank=read_bank(arm,'d5')
 print(arm,'facets',sum(len(q[0])for q in fields),'load',round(time.monotonic()-tic,1),flush=True)
 count,error=qualify(arm,bank,fields)
 poses=D/('poses_'+arm+'.csv')
 stats={};rows=[];minimum={}
 with poses.open(encoding='utf-8-sig',newline='') as f:
  for row in csv.DictReader(f):
   if row['status']!='pass':continue
   q=np.array([float(row[k]) for k in 'q1 q2 q3 q4 q5 q6L'.split()])
   rec,names,r=evaluate(arm,q,bank,fields)
   data=[int(row['i']),*r,*list(rec)]
   for z,value in zip(names,rec):
    if z not in minimum or value<minimum[z][0]:minimum[z]=[value,int(row['i'])]
   rows.append(data)
   if len(rows)%400==0 or len(rows) in [1,40] or min(r[0],r[3])<.25:
    print(arm,len(rows),round(time.monotonic()-tic,1),round(min(x[1] for x in rows),6),round(min(x[4]for x in rows),6),r[:3],flush=True)
 out.mkdir(exist_ok=True,parents=True)
 path=out/(arm+'.csv')
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['i','wire_to_mesh_mm','span','object','wire_pair_mm','pair','segments',*names]);w.writerows(rows)
 answer=dict(arm=arm,poses=len(rows),triangles_per_group=[len(v[0])for v in fields],FCL_count=count,worst_FCL_delta_mm=error,
    cap_mm=.75,pair_cap_mm=3.,max_polyline_chord_error_mm=.003,segment_count=sum(x[6]for x in rows),
    minimum_by_span=minimum,closest=min(rows,key=lambda r:r[1])[:7],closest_pair=min(rows,key=lambda r:r[4])[:7],
    source_csv=sha(poses),result_csv=sha(path),reference=sha(D/('capsules_'+arm+'.csv')),
    chords='Distance from each reduced line segment to the closest triangle on each posed collision mesh, less the cable radius and the maximum excess at all original polyline vertices. Rigid link poses use six-decimal angles from the accepted CSV rows. Segment to segment checks exclude immediately adjoining wire spans. Shared connector socket PCB_socket3 omitted for lead egress. Real slack, wire radius and deformation unmeasured.',
    clear=all(min(q[1],q[4])>0 for q in rows))
 path.with_suffix('.json').write_text(json.dumps(answer,indent=2,default=float),'utf8')
 print('done',arm,len(rows),answer['closest'],answer['closest_pair'],flush=True)
if __name__=='__main__':
 for a in sys.argv[1] if len(sys.argv)>1 else 'FL':
  run(a);gc.collect()
