"""Identify the cable and cover associated with arbitrary-pose proximity."""
from cycle import *
from hood_audit import nearest,IDX
def inspect(a):
 b=read_bank(a,'d5')
 parts=installed(a);p=linkmeshes(parts,40.)
 for k in list(p):
  if k==a+'PCB_socket3':del p[k]
 ob={k:Item(v) for k,v in p.items()}
 q=history(list(testset())[0],25)['q' if a=='F' else 'leader'][0]
 for q in [q,*sequence(146,6)]:
  h=Harness(a,q)
  sp=splines(a,q,b);obs=meshgap(h,sp,1)
  seqs=[(k,round(x[0],4)) for k,x in obs.items() if x[0]<.36]
  if not seqs:continue
  print(a,q.round(2),seqs)
  ns=fk(q)
  for key in ob:
   ob[key].update(ns[parts[key]['node']])
  for k,d in seqs:
   r=2. if k[0]=='C' else 1.6
   print(k,'local',np.round(pts(inv(ns[2]),obs[k][1][None])[0],2),'closest',[(kk,round(dd,3)) for kk,v in ob.items() if (dd:=nearest(sp[k],r,v))<.78],flush=True)
if __name__=='__main__':
 for a in sys.argv[1]:inspect(a)
