"""F61 torque transfer sensitivity with unilateral contact in an elastic reduced model.
A centred hub, supported seating face and 4 distributed lateral pressure patches are
assumed, without torque from face friction or preload. The rigid-horn rotation is free.
Gap is *relative* tangential play at the 7 mm pitch radius (not hole diameter error).
This is a screening study. No measured hole positions, thread or fatigue model.
"""
from drive import *
from itertools import combinations
import csv
DIRS=WG/'sharing'
PITCH_HORN=7.
def forces(x,t,sign,diameter=2.25):
 X,Y,Z=x.T
 surf=boundary(t,len(x));angle=np.arctan2(Y,X);r=np.hypot(X,Y)
 mask=np.zeros_like(x,dtype=bool);mask[(r<1.825)&(Z>=-.001)&(Z<1.5)&surf,:2]=True
 mask[(abs(Z)<.001)&(r<8.81),2]=True
 f=[];counts=[]
 for th in np.arange(4)*np.pi*.5:
  a=np.r_[np.cos(th),np.sin(th),0.];b=sign*np.r_[-a[1],a[0],0.]
  d=x-PITCH_HORN*a
  inside=surf&(Z<=-.17)&(Z>=-1.96+.22)&(np.hypot(d[:,0],d[:,1])<diameter*.5+.025)&((d@b)<-.50)
  q=np.zeros_like(x)
  loadpatch(q,inside,b)
  f.append(q/abs(twist(q,x)[2]));counts.append(int(inside.sum()))
 for theta in np.deg2rad(np.arange(9)*20.):
  q=np.zeros_like(x)
  for ph in (theta,theta+np.pi):
   side=sign*((angle-ph+np.pi)%(2*np.pi)-np.pi)
   hit=surf&(r>PR-.27)&(r<PR+.27)&(side>.01)&(side<.147)&(Z>=3.30)&(Z<=7.70)
   ag=np.angle(np.mean(np.exp(1j*angle[hit])))
   press=np.r_[sign*np.sin(ag)-np.tan(PA)*np.cos(ag),-sign*np.cos(ag)-np.tan(PA)*np.sin(ag),0.]
   loadpatch(q,hit,press);counts.append(int(hit.sum()))
  f.append(q/abs(twist(q,x)[2]))
 np.testing.assert_allclose([twist(q,x)[2] for q in f],sign*np.r_[np.ones(4),-np.ones(9)],atol=1.e-9)
 return f,mask,counts

def sharing(G,h,gaps,torques):
 # For every active contact the elastic angular displacement plus gap/r
 # equals the rigid-horn rotation. Other flanks must be clear. Solve all 15 active sets.
 rhs=h[None,:]*torques[:,None]+gaps*(.001/PITCH_HORN)
 W=np.zeros_like(rhs);solved=np.zeros(len(W),bool);limit=1e-10
 for size in [4,3,2,1]:
  for active in combinations(range(4),size):
   sel=np.array(active,dtype=int)
   K=np.zeros((size+1,size+1));K[:size,:size]=G[np.ix_(sel,sel)]
   K[:size,-1]=-1.;K[-1,:size]=1.
   res=np.linalg.solve(K,np.column_stack([-rhs[:,sel],torques]).T).T
   reaction=np.zeros_like(rhs);reaction[:,sel]=res[:,:size]
   clear=rhs+reaction@G.T-res[:,[-1]]
   valid=(np.min(reaction,axis=1)>=-limit)&(np.min(clear,axis=1)>=-limit)&~solved
   W[valid]=reaction[valid];solved|=valid
 assert solved.all() and np.min(W)>-1.e-9
 np.testing.assert_allclose(W.sum(axis=1),torques,rtol=1.e-10)
 gap=rhs+W@G.T
 assert np.max(np.abs((gap-gap.min(1)[:,None])*W))<1.e-8
 return W
def load_series():
 flat=json.loads((D3/'flat/report.json').read_bytes())['cases']
 kinds={'one_early':[0,1,1,1],'two_opposite':[0,1,0,1],'two_adjacent':[0,0,1,1],'one_late':[0,0,0,1],'ramp':[0,1/3,2/3,1]}
 labels=[];gaps=[];tau=[]
 for k,scenario in flat.items():
  tq=1000.*scenario['grip']['nominal']['tau_Nm']
  for delta in [0.,1.,2.,3.,5.,8.,10.,15.,20.,30.,50.,100.]:
   for pattern,v in (kinds.items() if delta else [('equal',[0]*4)]):
    for shift in range(1 if not delta else 2 if pattern=='two_opposite' else 4):
     labels.append([k,pattern,shift*90,delta,tq])
     gaps.append(np.roll(v,shift)*delta);tau.append(tq)
 return labels,A(gaps),A(tau)
def field(sig):
 # Square root metric from stress.strengths, here recast as a dot product.
 x,y,z,xy,yz,zx=sig.T
 return np.column_stack([(x-.5*z)/ALLOW[0],np.sqrt(.75)*z/ALLOW[0],np.sqrt(3.)*zx/ALLOW[0],y/ALLOW[1],xy/ALLOW[2],yz/ALLOW[2]])
def worst(bases,weights):
 # Compute the scalar strength ratio per load combination without multiple FE factorizations.
 # Each row is [pin1,...,pin4,tooth] in N mm.
 n=len(bases[0])
 G=[];c=[]
 for i,j in combinations(range(6),2):
  j-=1
  G.append(np.einsum('ij,ij->i',bases[i],bases[j])*(1 if i==j else 2))
  c.append(weights[:,i]*weights[:,j])
 assert len(G)==15
 M=np.column_stack(G)
 P=np.vstack(c);r2=np.zeros(len(weights))
 for start in range(0,n,2400):
  r2=np.maximum(r2,np.max(M[start:start+2400]@P,axis=0))
 return np.sqrt(r2)
def calc(size,sign=-1,diameter=2.25,prepared=None,part=None):
 DIRS.mkdir(parents=True,exist_ok=True)
 base='close' if sign<0 else 'open'
 name=base+'_'+str(size)
 if part:name=part['id']+'_'+name
 x,t,V=prepare('F61',size) if prepared is None else prepared
 loads,mask,counts=forces(x,t,sign,diameter)
 center=x[t].mean(1);h=center[:,2];r=np.linalg.norm(center[:,:2],axis=1)
 selection={'lug':(h<.65)&(h>-.94)&(r>5.6),'teeth':(h>2.2)&(r>5.72)&(r<6.77),'web':(h>.38)&(r>=2.1)&(r<5.6)}
 print(name,len(x),len(t),[m.sum() for m in selection.values()],flush=True)
 C=np.empty((13,13));basis={k:[] for k in selection};residual=0.
 for i,(stress,u,e) in enumerate(evaluate_load(x,t,V,'F61',loads,mask,np.ones(len(t)))):
  C[:,i]=[np.einsum('ij,ij->',u,force) for force in loads]
  residual=max(residual,e)
  for k,sel in selection.items():basis[k].append(field(stress[sel]))
 np.testing.assert_allclose(C,C.T,atol=1.e-12,rtol=1.e-7)
 assert min(np.linalg.eigvalsh(C))>0.
 labels,gaps,Tq=load_series();rows=[];check=[]
 for j in range(9):
  W=sharing(C[:4,:4],C[:4,j+4],gaps,Tq)
  pin=np.column_stack([W,Tq])
  # Single-flank states bound all non-negative combinations at equal torque by convexity.
  extremes=np.column_stack([np.eye(4),np.ones(4)])
  equal=np.r_[[.25]*4,1.]
  section={};bounds={}
  for k,s in basis.items():
   columns=s[:4]+[s[j+4]]
   if k=='lug':section[k]=worst(columns,pin)
   values=worst(columns,np.vstack([extremes,equal]))
   bounds[k]=dict(worst_single_Nmm=float(1./max(values[:4])),equal_four_Nmm=float(1./values[4]))
   if k=='lug':
    for i in (0,23,len(pin)-1):
     exact=np.max(np.linalg.norm(sum(p*c for p,c in zip(pin[i],columns)),axis=1))
     np.testing.assert_allclose(section[k][i],exact,rtol=1.e-8)
  check.append(dict(phase_deg=j*20,thresholds=bounds))
  for i,label in enumerate(labels):
   rows.append([*label,j*20,*W[i]/Tq[i],int((W[i]>1.e-6).sum()),np.max(W[i])/Tq[i],1./section['lug'][i],
      bounds['teeth']['worst_single_Nmm']/Tq[i],bounds['web']['worst_single_Nmm']/Tq[i]])
  print(name,'phase',j*20,flush=True)
 with (DIRS/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as stream:
  w=csv.writer(stream);w.writerow(['case','gap_pattern','pattern_rotation_deg','max_gap_um','input_Nmm','loaded_tooth_deg','share_0','share_90','share_180','share_270','active','peak_share','root_factor','tooth_bound','web_bound'])
  w.writerows(rows)
 summary=[]
 for key in ['B1','ref','B2']:
  for d in sorted(set(x[3] for x in rows)):
   sub=[x for x in rows if x[0]==key and x[3]==d]
   v=min(sub,key=lambda q:q[12])
   summary.append(dict(case=key,relative_play_um=d,selections=len(sub),min_active=int(min(q[10] for q in sub)),
     peak_share=max(q[11] for q in sub),min_root_factor=v[12],min_tooth_bound=min(q[13] for q in sub),min_web_bound=min(q[14] for q in sub),
     limiting_pattern=v[1],rotation_deg=v[2],phase_deg=v[5],column_shares=v[6:10]))
 info=dict(mesh_mm=size,nodes=len(x),tetrahedra=len(t),direction=base,residual=residual,load_patch_nodes=counts,
           condensed_compliance_rad_per_Nmm=C,independent_equal_and_single=check,rows=len(rows),summary=summary)
 if part:info.update(design=part)
 save_json(DIRS/(name+'.json'),info)
 print(name,'done',len(rows),[(q['relative_play_um'],round(q['min_root_factor'],3)) for q in summary if q['case']=='ref'],flush=True)
if __name__=='__main__':
 from threadpoolctl import threadpool_limits
 with threadpool_limits(limits=1):
  for a in sys.argv[1:]:
   calc(abs(float(a)),1 if a.startswith('+') else -1)
