"""Evaluate print directions against flat bed contact and downward area. The final choice
also considers bore shape, maximum load directions and access for support removal."""
from packet import *
DIRS={'x':R('y',-90),'-x':R('y',90),'y':R('x',90),'-y':R('x',-90),'z':np.eye(4),'-z':R('x',180)}
def score(m,v):
 u=v[2,:3];r=m.vertices@u;h=r[m.faces].mean(axis=1)-r.min()
 z=m.face_normals@u
 area=m.area_faces
 bed=(z<-.98)&(h<.05)
 over=(z<-np.cos(np.deg2rad(32.)))&(h>.30)
 base=np.sum(area[bed])
 a=np.sum(area[over]*-z[over])
 vol=np.sum(area[over]*-z[over]*h[over])/1000.
 return base,a,vol,np.ptp(r)
def select(m):
 x={k:score(m,v) for k,v in DIRS.items()}
 ranking=sorted(x,key=lambda k:x[k][2]+x[k][1]/80.+x[k][3]*.16+2500/(x[k][0]+14))
 return {k:np.rint(x[k]).astype(int).tolist() for k in ranking}
if __name__=='__main__':
 for arm in 'FL':
  data=read(arm)
  for k,d in data.items():
   if d['group']!='PETG' or k[3:]=='L':continue
   if arm=='L' and k[1:] in ['00','01','02','10','11','20','30','31','40']:continue
   if d['label'] in ('BUS','CAM','CAM_S','BUS_S') and k!='F22':continue
   print(k,' '.join(f'{u}{v}' for u,v in list(select(d['mesh']).items())[:3]))
