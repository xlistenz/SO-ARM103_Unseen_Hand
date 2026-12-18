from scan import *
import math
def filterends(m,fn,row):
 c=row['planes']
 if not len(c):return []
 dx=.255
 o,V=volume(fn,m,dx)
 def query(pts):return ndi.map_coordinates(V,((pts-o)/dx).T,order=0,mode='constant',cval=0)
 out=[]
 for e in c:
  x=np.array(e['center']);n=np.array(e['axis']);area=e['area']
  r=np.sqrt(area/np.pi)
  u=np.cross(n,np.eye(3)[np.argmin(abs(n))]);u/=np.linalg.norm(u)
  v=np.cross(u,n)
  a=np.arange(36)*np.pi/18
  tr=np.outer(np.cos(a),u)+np.outer(np.sin(a),v)
  points=x-n*np.array([.38,.95,1.65,2.5])[:,None]*max(.8,min(r/2,1.4))
  core=query(points)
  if not core[:3].all():continue
  ring=lambda f:query((points[:,None,:]+tr[None]*r*f).reshape(-1,3)).reshape(-1,len(a))
  inner=ring(.60).mean(1);outer=ring(1.43).mean(1)
  if inner.min()<.61 or outer[:3].max()>.43:continue
  score=inner[:3].mean()-outer[:3].mean()
  tips=[np.array(t['long']) for t in row['ends']]
  dist=[np.linalg.norm(tt[:,1:]-x,axis=1).min() if len(tt) else 1e3 for tt in tips]
  out.append([round(float(score),2),e['center'],e['axis'],e['area'],e['gap'],[round(float(g),2) for g in dist]])
 return sorted(out,reverse=True)
if __name__=='__main__':
 tag=sys.argv[1] if len(sys.argv)>1 else 'old'
 audit=json.loads((D/(tag+'_audit.json')).read_bytes())
 jobs={r['id']:P/r['stl'] for r in json.loads((P/'04_cad/validation_parts.json').read_bytes()) if r['id'][0] in 'LF'}
 if tag!='old':jobs.update({f.name.split()[0]:f for f in (PACK/'cad').glob('*.stl')})
 logs={};seen={}
 for k,row in sorted(audit.items(),key=lambda kv:(kv[0]!='L10',kv[0])):
  if row['sha256'] in seen:logs[k]=logs[seen[row['sha256']]];continue
  fn=jobs[k]
  a=filterends(tm.load_mesh(str(fn)),fn,row)
  if a:print(k,len(a),a[:3],flush=True)
  logs[k]=a;seen[row['sha256']]=k
 (D/(tag+'_refined.json')).write_text(json.dumps(logs,indent=2))
