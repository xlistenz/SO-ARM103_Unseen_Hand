"""Horizontal base outlines from the final assembly, for P01."""
from profile_cuts import *
def run():
 for a in 'FL':
  k=a+'00';d=installed(a);z=topose(d,[0.,0.,0.,0.,2.789,41.475],40)
  m=d[k]['mesh'].copy().apply_transform(z[k]);p=project(m,1,0)
  print(k,m.bounds,len(p))
  save_json(dst/('outline_'+a+'.json'),dict(frame='base reference',axis=None,value=None,coordinates=[1,0],parts={k:p}))
if __name__=='__main__':run()
