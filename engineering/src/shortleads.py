"""Estimate the consequences of a supplier counting plugs in a nominal cable length.
Chord bounds are necessary. Individually optimised short curves are constructive single-span
estimates only, never substituted for the fixed-length bank in the validated models."""
from loftwire import *
from trial import testset,history
from studio import save_json
STORE=Path('02_mechanism/routes')
def estimate(arm,step=10):
 scenarios={}
 for key,d in [('table',[i for i,tr in enumerate(testset()) if tr.lip]),('side',[3,4,5]),('all',list(range(len(testset()))))]:
  allq=np.vstack([history(testset()[i],25)['leader' if arm=='L' else 'q'] for i in d])
  scenarios[key]=(allq.min(0),allq.max(0))
 results={};records=[]
 for key,j in FLEX.items():
  if key.startswith('C'):continue
  data=np.load(folder(arm,key,'d5'))
  a=data['a'];start=data['X'];given=data['score'][0,2]
  if j:
   angs=np.unique(np.r_[a[::step*2],a[0],a[-1],a[np.argmin(abs(a))],
                   [a[np.argmin(abs(a-side[j-1]))] for bounds in scenarios.values() for side in bounds]])
  else:angs=np.array([0.])
  refs=[]
  for z in angs:
   q=ZERO.copy()
   if j:q[j-1]=z
   h=Harness(arm,q)
   cur,l=pathspec(h,key)
   chord=np.linalg.norm(cur.p-cur.q)
   ix=np.argmin(abs(z-a))
   assert abs(a[ix]-z)<.001
   x=start[ix]
   best=(given,data['score'][ix,4],data['score'][ix,5],True)
   for guess in [x,None]:
    y,r,p=cur.optimize(h.ff,None,warm=guess,clear=.57,maxiter=185,factor=1.8)
    if r['L']<best[0] and r['R']>=cur.R-.12 and r['clear']>=.375 and not selfclash(p,cur.r):
     best=(r['L'],r['R'],r['clear'],False)
   refs.append([z,chord,*best])
   records.append([arm,key,j,z,given,chord,*best])
  lines=np.asarray(refs);outlines={}
  for mode in ['all','side','table','range']:
   group=lines
   if j and mode in scenarios:
    lo,hi=scenarios[mode];group=lines[(lines[:,0]>=lo[j-1]-.26)&(lines[:,0]<=hi[j-1]+.26)]
   outlines[mode]=dict(chord=group[:,1].max(),optimized=group[:,2].max(),angle=group[group[:,2].argmax(),0],
      nominal_used_count=int(group[:,5].sum()),samples=len(group))
  results[key]=dict(fixed_length=given,variable=j,screen=outlines)
  print(arm,key,'ref',given,'short (full / trial paths)',np.round([outlines[k]['optimized'] for k in ['range','all']],2),flush=True)
 with open(STORE/('shortest_'+arm+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['arm','span','varies_J','angle_deg','reference_fixed_mm','straight_lower_bound_mm','short_trial_mm','radius_mm','gap_mm','fallback']);w.writerows(records)
 chains={};h=Harness(arm,ZERO)
 spans=splines(arm,ZERO,read_bank(arm,'d5'))
 for chain in ['01','12','23','34','45','56']:
  a,b=[results[chain+k] for k in 'ab']
  guide=length(spans[chain+'g']);add=2.7 if arm=='F' and chain=='56' else 0.
  sub=dict(reference_A=a['fixed_length'],straight_guide=guide,reference_B=b['fixed_length'],tip=add)
  sub['total']=sum(sub.values())
  for mode in ['all','side','table','range']:
   sub[mode]={k:guide+add+sum(t['screen'][mode][k] for t in [a,b]) for k in ['chord','optimized']}
  chains[chain]=sub
  print(arm,chain,'ref',round(sub['total'],2),'opt and lower',np.round([sub['range']['optimized'],sub['range']['chord'],sub['table']['optimized']],2),flush=True)
 save_json(STORE/('shortest_'+arm+'.json'),dict(model='mm. Fixed split at guide. Straight line lower bound on each side regardless of radius or interference; separate maxima summed. Individually shortened bends are not tested as a collective fixed-length harness. Full validation requires the reference bank. Range covers joint endpoints and selected intermediate knots; all covers the pick paths only. Plugs excluded from all lengths.',angles=scenarios,chains=chains,bends=results))
if __name__=='__main__':
 for a in sys.argv[1] if len(sys.argv)>1 else 'FL':estimate(a)
