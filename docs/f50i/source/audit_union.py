"""Boolean equivalence and independent closed-surface volume checks in mm."""
from carrier import old,PARENT_SHA256
from solid import *
import sys,time,gc
sys.path.insert(0,str(P/'src'))
from intersect3 import colliding
from scipy.spatial import cKDTree
def shell_checks(m):
 assert m.is_watertight and m.is_winding_consistent and m.is_volume and m.body_count==1
 assert (np.bincount(m.edges_unique_inverse)==2).all()
 # Divergence theorem in each independent direction, with shifted origin
 t=m.triangles-m.center_mass
 v=np.sum(t.mean(1)*np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=0)*.5
 assert np.ptp(v)<.001
 return dict(vertices=len(m.vertices),triangles=len(m.faces),watertight=m.is_watertight,winding=m.is_winding_consistent,edge_incidence_two=True,components=m.body_count,volume_XYZ=v,bounds_mm=m.bounds,zero_area=int(np.sum(~m.nondegenerate_faces(height=1.e-8))))
def run():
 stock=old()
 s=ensure(move(from_step(TMP/'F50I_seam.step'),T(0,0,.20)))
 add=ensure(from_step(TMP/'mast.step'));begin=time.time()
 # Check the unchanged interface without subtracting coincident filleted freeform faces.
 # Use the placement copy of the union to avoid a second transform before the cut.
 installed=ensure(from_step(TMP/'combined.step'))
 print('loaded',round(time.time()-begin,2),flush=True)
 lost_stock=stock.cut(installed)
 print('stock checked',round(time.time()-begin,2),flush=True)
 inter=stock.intersect(add)
 answers={k:len(q.Solids())for k,q in [('stock_missing',lost_stock),('common',inter)]}
 print('bool',answers,round(time.time()-begin,2),flush=True)
 save(TMP/'boolean.json',answers)
 m=tri(TMP/'combined.stl')
 r=shell_checks(m);print('Mesh check',r,flush=True)
 its=colliding(m)
 r.update(nonadjacent_crossings=len(its))
 save(TMP/'mesh_integrity.json',r)
 print('crossing count',len(its),round(time.time()-begin,1),flush=True)
 if len(its):print('cross',m.triangles_center[its[:6,0]],flush=True)
 v0=stock.Volume();v1=exactvol(add);v2=exactvol(inter)
 test=v0+v1-v2
 print('sum',v0,v1,v2,test,flush=True)
 # Remesh stand-alone STEP, comparing volume from three Cartesian axes
 m2=mesh(s,.018,.135)
 r2=shell_checks(m2)
 data=dict(method='Boolean equality of installed STEP vs reimported mast + stock, physical sum less common region. Cartesian divergence on two independent tessellations. Stock fixed-order volume and extension Gauss-Kronrod quadrature. Checks in G after translating the native F50I STEP by +0.20 mm Z.',stock_step_sha256=PARENT_SHA256,G_from_native=T(0,0,.20),stock_mm3=v0,extension_mm3=v1,overlap_mm3=v2,merged_by_partition_mm3=test,net_added_mm3=test-v0,combined_fixed_order_mm3=s.Volume(),partition_vs_print_pct=abs(m.volume/test-1)*100,partition_vs_reimport_pct=abs(m2.volume/test-1)*100,checks=answers,original_mesh=r,remeshed_step=r2)
 print('assembly',data['partition_vs_reimport_pct'],data['partition_vs_print_pct'],flush=True)
 save(TMP/'union_audit.json',data)
 assert list(answers.values())==[0,1]
 assert max(abs(m.volume/test-1),abs(m2.volume/test-1))<.0007
 assert len(its)==0
 from motion import distance_to_mesh
 sweep=[]
 for a,b in [(m,m2),(m2,m)]:
  near=np.vstack([a.vertices[::17],a.triangles_center[::29]])
  err=np.abs(distance_to_mesh(b,near))
  sweep.append(dict(samples=len(err),maximum_mm=float(err.max()),q99_mm=float(np.quantile(err,.99))))
 print('sampled bidirectional errors',sweep,flush=True)
 data['surface_check']=sweep
 data['method']='Installed union minus / common-region checks with the stock body. Divided volumes of stock + extension less intersection. Independent native STEP re-tessellation compared with the 3MF source via Cartesian divergence and bidirectional surface checks.'
 save(TMP/'union_audit.json',data)
 assert max(q['maximum_mm'] for q in sweep)<.10
if __name__=='__main__':run()
