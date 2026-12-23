"""Pack a completely offline viewer of the engineering data with Three.js 0.169."""
from release import *
from scipy.spatial import cKDTree
import gzip,base64,io
def enc(buf):return base64.b64encode(buf).decode()
def data():
 lib=TMP/'display'
 index=j(lib/'geometry.json')
 parts=index['parts']
 raw=bytearray()
 nt=0
 for k,v in parts.items():
  d=np.load(lib/(k+'.npz'))
  X=d['v'].astype('float64');m=tm.Trimesh(vertices=X,faces=d['f'],process=False)
  # Decimate display copies only. No substitution of these data into mechanical checks/prints.
  nf=len(m.faces)
  fraction=.28 if v['group'] in ['tool','wrist'] else .16 if v['group'] in ['carrier'] else .32
  if nf>3200:
   m=m.simplify_quadric_decimation(face_count=max(2800,int(fraction*nf)),aggression=2)
  m=tm.graph.smooth_shade(m,angle=np.deg2rad(32.),facet_minarea=None)
  o=m.bounds.mean(0);sc=max(m.extents)/65518.
  points=np.round((m.vertices-o)/sc).astype('<i2')
  norm=np.round(m.vertex_normals*127.).astype('i1')
  norm=np.column_stack([norm,np.zeros(len(norm),dtype='i1')])
  idx=m.faces.astype('<u4')
  off=len(raw);raw.extend(points.tobytes())
  raw.extend(norm.tobytes())
  if len(raw)%4:raw.extend(bytes(4-len(raw)%4))
  ii=len(raw);raw.extend(idx.tobytes())
  delta=None
  v.update(offset=off,ioff=ii,flex=delta,count=len(points),tris=len(idx),center=o,scale=sc)
  nt+=len(idx)
  print(k,nf,'->',len(idx),flush=True)
 compressed=gzip.compress(raw,compresslevel=7,mtime=0)
 (lib/'viewmesh.gz').write_bytes(compressed);save(lib/'view-index.json',index)
 print('packed',nt,'triangles',len(raw),len(compressed))
def pack():
 src=(D/'view.html').read_text(encoding='utf8')
 vendor=P/'src/vendor'
 for mark,blob in {
  'THREEBASE':enc((vendor/'three.module.min.js').read_bytes()),
  'THREECOPY':(vendor/'THREE-LICENSE.txt').read_text(encoding='utf8'),
  'METADATA':(TMP/'display/view-index.json').read_text(encoding='utf8'),
  'SCENEDATA':enc((TMP/'display/viewmesh.gz').read_bytes()),
  'FALLBACK':enc((TMP/'renders/hero_1800.png').read_bytes())}.items():
  assert '%%'+mark+'%%' in src
  src=src.replace('%%'+mark+'%%',blob)
 (OUT/'F50_B201_3D.html').write_text(src,encoding='utf8')
if __name__=='__main__':
 if 'mesh' in sys.argv:data()
 if 'page' in sys.argv:pack()
