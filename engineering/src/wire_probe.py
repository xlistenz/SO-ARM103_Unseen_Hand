from trace3d import *
def report(arm):
 d,models=template(arm);b=read_bank(arm,'d5')
 obs={k:Item(m) for k,m in models.items() if k!=arm+'PCB_socket3'}
 for iq,q in enumerate(sequence(146,1)[:3]):
  ns=fk(q)
  for k,it in obs.items():it.update(ns[d[k]['node']])
  h=Harness(arm,q)
  sp=splines(arm,q,b);o=meshgap(h,sp,1)
  for key,(g,x) in o.items():
   if g>.32:continue
   p=sp[key];r=asranges(sp)[key]
   v={k:t for k,t in obs.items() if np.all((x>=t.b0-6.)&(x<=t.b1+6.))}
   print(arm,iq,key,round(g,4),'world',x.round(2),flush=True)
   for tag,u in v.items():
    gap,w=caps_check(p,r,{tag:u},cap=1.5,tol=.003)
    if gap>.7:continue
    loc=inv(ns[d[tag]['node']]@d[tag]['tr'])
    print('  ',tag,'cap',round(gap,4),'point',pts(loc,x).round(2),'cap ctr',pts(loc,w[1]).round(2),flush=True)
if __name__=='__main__':
 for a in sys.argv[1] if len(sys.argv)>1 else 'FL':report(a)
