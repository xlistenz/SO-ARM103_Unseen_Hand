"""Sensitivity only. Torque balance between a hypothetical horn annulus and four lugs.
We prescribe the share, not a friction coefficient, clamping force or screw setting.
A sliding, symmetric face traction is a basis load, not a stick/slip contact model.
"""
from sharing import *
from threadpoolctl import threadpool_limits
import hashlib
DST=DIRS/'transfer'
RINGS=[(2.10,3.30),(2.10,5.50)]
FRACTIONS=[0.,.125,.25,.375,.5,.625,.75,.875,1.]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rim(x,t,ri,ro,sign=-1):
 # Integrate constant magnitude tangential tractions with triangle centroid quadrature.
 # Select only underside faces. Correct the small quadrature imbalance in X and Y
 # using a positive minimal perturbation of the tangential magnitudes.
 idx=np.flatnonzero((abs(x[t,2])<1.e-5).sum(1)>=3)
 face=np.concatenate([t[idx][:,z] for z in combinations(range(4),3)],axis=0)
 face=face[(abs(x[face,2])<1.e-5).all(1)]
 face,multiplicity=np.unique(np.sort(face,1),axis=0,return_counts=True)
 face=face[multiplicity==1]
 points=x[face].mean(1);r=np.linalg.norm(points[:,:2],axis=1)
 face=face[(r>=ri)&(r<ro)]
 a,b,c=x[face].transpose(1,0,2)
 d=(a+b+c)/3.;r=np.linalg.norm(d,axis=1)
 area=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
 assert abs(area.sum()/(np.pi*(ro**2-ri**2))-1.)<.055
 v=sign*np.column_stack([-d[:,1],d[:,0]])/r[:,None]
 pos=area[:,None]*v
 corr=1-v@np.linalg.solve(v.T@pos,pos.sum(0))
 assert np.max(abs(corr-1))<.05
 w=area*corr
 f=np.zeros_like(x)
 for j in range(3):np.add.at(f[:,:2],face[:,j],v*w[:,None]/3.)
 f/=abs(twist(f,x)[2])
 np.testing.assert_allclose(f.sum(0),0.,atol=2.e-11)
 np.testing.assert_allclose(twist(f,x),[0.,0.,sign],atol=2.e-11)
 assert np.max(abs(x[np.linalg.norm(f[:,:2],axis=1)>0,2]))<1.e-5
 return f,dict(inner=ri,outer=ro,area_mm2=float(area.sum()),effective_mm=float(w@r/w.sum()),
  selected_faces=len(area),max_quadrature_correction=float(np.max(abs(corr-1.))))
def run(size):
 key='close_'+str(size)
 DST.mkdir(exist_ok=True,parents=True)
 x,t,V=prepare('F61',size)
 loads,mask,counts=forces(x,t,-1,2.25);ring=[]
 for ri,ro in RINGS:
  f,desc=rim(x,t,ri,ro)
  assert np.max(abs(f[mask]))<1.e-9
  loads.append(f);ring.append(desc)
 center=x[t].mean(1);h=center[:,2];r=np.linalg.norm(center[:,:2],axis=1)
 nodes={'lug':(h<.65)&(h>-.94)&(r>5.6),'teeth':(h>2.2)&(r>5.72)&(r<6.77),'web':(h>.38)&(r>=2.1)&(r<5.6)}
 C=np.empty((len(loads),len(loads)));basis={k:[] for k in nodes};residual=0.
 print(key,len(x),len(t),ring,flush=True)
 for i,(sig,u,e) in enumerate(evaluate_load(x,t,V,'F61',loads,mask,np.ones(len(t)))):
  C[:,i]=[np.einsum('ij,ij->',u,b) for b in loads]
  residual=max(residual,float(e))
  for k,sel in nodes.items():basis[k].append(field(sig[sel]))
 np.testing.assert_allclose(C,C.T,atol=1.e-12,rtol=1.e-7)
 assert min(np.linalg.eigvalsh(C))>0.
 src=DIRS/(key+'.json');prior=json.loads(src.read_bytes())
 np.testing.assert_allclose(C[:13,:13],prior['condensed_compliance_rad_per_Nmm'],rtol=1.e-7,atol=1.e-11)
 labels,G,Q=load_series();pick=np.array([q[0]=='ref' for q in labels])
 labels=[q for i,q in enumerate(labels) if pick[i]]
 G,Q=G[pick],Q[pick];T0=Q[0]
 assert np.all(Q==T0) and len(Q)==199
 rows=[];direct=0.;compact=[];replica=0.
 for ch,annulus in enumerate(ring):
  for alpha in FRACTIONS:
   tv=Q*(1-alpha);start=len(rows)
   for j in range(9):
    if alpha==1:W=np.zeros((len(Q),4))
    else:W=sharing(C[:4,:4],(C[:4,j+4]+alpha*C[:4,13+ch])/(1-alpha),G,tv)
    assert W.min()>-1.e-9
    np.testing.assert_allclose(W.sum(1)+alpha*Q,Q)
    coeff=np.column_stack([W,Q])
    # Convex bound over all admissible nonnegative splits of the residual torque.
    ext=np.column_stack([(1.-alpha)*np.eye(4),np.ones(4)])*T0
    bounds={}
    for k,s in basis.items():
     b=s[:4]+[s[j+4]+alpha*s[13+ch]]
     bounds[k]=1./np.max(worst(b,ext))
     if k=='lug':
      factor=1./worst(b,coeff)
      assert factor.min()>=bounds[k]-1.e-7
      for i in (0,87,len(W)-1):
       exact=np.max(np.linalg.norm(s[13+ch]*(alpha*Q[i])+s[j+4]*Q[i]+sum(W[i,a]*s[a] for a in range(4)),axis=1))
       direct=max(direct,abs(exact*factor[i]-1))
    for i,(_,pattern,rotation,gap,_) in enumerate(labels):
     rows.append([annulus['outer'],alpha,gap,pattern,rotation,20*j,*list(W[i]/T0),factor[i],bounds['lug'],bounds['teeth'],bounds['web']])
   group=rows[start:]
   assert len(group)==1791
   by_gap=[]
   for delta in sorted(set(q[2] for q in group)):
    ss=[q for q in group if q[2]==delta];w=min(ss,key=lambda q:q[10])
    by_gap.append(dict(gap_um=delta,count=len(ss),factor=w[10],worst_shares=w[6:10],pattern=w[3],rotation=w[4],phase=w[5]))
    if alpha==0:
     ref=next(q for q in prior['summary'] if q['case']=='ref' and q['relative_play_um']==delta)
     replica=max(replica,abs(ref['min_root_factor']/w[10]-1))
   r=dict(outer=annulus['outer'],fraction=alpha,by_gap=by_gap,arbitrary_split={k:min(a[11+i] for a in group) for i,k in enumerate(['lug','teeth','web'])})
   compact.append(r)
   print('R',r['outer'],'fraction',alpha,'8um',round(by_gap[5]['factor'],4),'lug',round(r['arbitrary_split']['lug'],4),flush=True)
 assert direct<1.e-7 and replica<1.e-6
 dest=DST/(key+'.csv')
 with dest.open('w',encoding='utf-8-sig',newline='') as stream:
  wr=csv.writer(stream)
  wr.writerow('outer_radius_mm,torque_fraction_on_face,gap_um,pattern,rotation_deg,phase_deg,share0,share90,share180,share270,min_lug_factor,lug_lower_bound,tooth_lower_bound,web_lower_bound'.split(','))
  wr.writerows(rows)
 save_json(DST/(key+'.json'),dict(size_mm=size,part='F61',sha256_no_face_reference=sha(src),sha256_csv=sha(dest),torque_Nmm=T0,rows=len(rows),
    description='P02 closing. Hypothetical annular shear transfer combined with unilateral lug contact. No screw load, friction coefficient, slip transition, fatigue or temperature. A prescribed load fraction does not establish a real joint capacity.',
    nodes=len(x),tets=len(t),rings=ring,residual=residual,replica_error=replica,direct_relative_error=direct,condensed_C=C,cases=compact))
 print('complete',len(rows),direct,replica,flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):
  for val in sys.argv[1:] or [.34,.27]:run(float(val))
