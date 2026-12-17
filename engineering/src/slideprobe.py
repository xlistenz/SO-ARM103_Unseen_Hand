"""Look for obstructing surfaces on subassembly insertions. No CAD changes."""
from insertpath import *
def check_special(a):
 data=installed(a)
 ns,P=placed(data,[0,0,0,0,2.789,41.475])
 sign={'+':1,'-':-1}
 def test(mv,hold,d):
  i=[a+x for x in mv.split()]
  j=[a+x for x in hold.split()]
  a0=np.eye(3)['xyz'.index(d[-1])]*sign[d[0]]
  table=[]
  for m in i:
   for h in j:
    q=probe([P[m]],[P[h]],a0,.21)
    if q>.0002:table.append((m,h,round(float(q),3)))
  print('test',a,mv,d,table,flush=True)
 test('M1 M1H M1I J1Z','00','+x')
 test('11','10','+z')
 test('M2 M2H M2I J2Z','10 11','+z')
 test('20','10 M2 M2H M2I J2Z 11','+z')
 test('M3 M3H M3I J3Z','20','+x')
 test('30','20 M3 M3H M3I J3Z','+x')
 test('31','30','+x')
 test('M4 M4H M4I J4Z','30 31','+x')
 test('40','30 31 M4 M4H M4I J4Z','+x')
 test('M5','40','+y')
 if a=='L':test('M6','50 51','+z')
 for n in [2,3,4,5]:
  if n==5:s=P[a+'40'];m=P[a+'M5'];axis=np.array([0.,1.,0.])
  else:s=P[a+'M'+str(n)];m=P[a+str(n)+'0'];axis=np.array([0.,0.,1.]) if n==2 else np.array([1.,0.,0])
  def intersect(moving,s):
   out=[]
   for dist in [.05,1.5,4.,8.,12.,17.,21.,28.]:
    z=tm.boolean.intersection([moving.copy().apply_translation(axis*dist),s],engine='manifold',check_volume=False)
    if not z.is_empty and abs(z.volume)>.00001:out.append([dist,round(float(z.volume),3),z.bounds.flatten().round(2).tolist()])
   return out
  print('M',n,intersect(m,s)[:5],flush=True)
  if n!=5:
   print('screw',n,intersect(m,P[a+'J'+str(n)+'Z'])[:4],flush=True)
   print('idler',n,intersect(m,P[a+'M'+str(n)+'I'])[:4],flush=True)
if __name__=='__main__':
 for a in sys.argv[1:]:check_special(a)
