"""Evaluate sensitivity to longer optimization without replacing the design snapshot."""
import numpy as np, json
from pathlib import Path
import simp
def main():
 old=simp.FOLDER
 out=old/'continuation';out.mkdir(exist_ok=True);simp.FOLDER=out
 result={}
 with simp.threadpool_limits(limits=1):
  for key,target in [('F_fore_E',.49),('L_fore_D',.67)]:
   a,p,scheme=key.split('_')
   c=simp.Design(a,p,step=1.5,nh=3,ht=28.,rad=4.5)
   c.opt(scheme,target,650,old/key)
   def read(root):
    d=np.load(root/(key+'.npz'))
    history=np.genfromtxt(root/(key+'.csv'),delimiter=',',skip_header=1)
    return d['rho'][d['mask']],len(history),history[-1,3],json.loads((root/(key+'.json')).read_bytes())['stop']
   x,n,f,s=read(old);y,m,g,t=read(out)
   assert s=='limit' and n==190
   result[key]=dict(original=n,extended=m,stop=t,objective_change=g/f-1.,mean_abs_density_shift=np.abs(x-y).mean(),max_abs_density_shift=np.abs(x-y).max(),
                   changed_columns={str(z):int(np.count_nonzero((x>z)!=(y>z))) for z in (.49,.5,.55,.67,.70,.72,.74,.76,.78,.8,.82)},columns=len(x))
   print(json.dumps(result[key]),flush=True)
   (out/'convergence.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__': main()
