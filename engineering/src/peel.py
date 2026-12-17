"""Toolpath-derived, per-part support inspection. Reads the Studio re-open verification cache.
No transfer of G-code, device configuration or personal paths into the offline viewer.
A new reproduction uses final_studio as its principal cache, with the same auxiliary names.
"""
from pathlib import Path
import csv,gc,json,hashlib,os,time,sys,zlib,base64,io
import numpy as np
import trimesh as tm
from egress import profile
from browserpack import Store,js,b64
from edition import current
P=Path('05_bambu')
T=Path(os.environ['UH_TEMP']);U=T/'support_detail';C=P/'support'
projects={'main':os.environ.get('UH_ACTIVE_STUDIO','final_studio'),'lids':'low_latch_studio','tools':'jig_plate','options':'fit_studio','blocks':'blocks','bench':'witness'}
def read(f):return json.loads(f.read_bytes())
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def packed(z):return b64(zlib.compress(z,7))
def one(rec,folder,c,w,meta,data,step):
 name=rec['part'];key=rec['code']
 assert name.split(' - ')[0]==key
 stmt=U/(key+'_%.2f.json'%step)
 stamp=[rec['stl_sha256'],rec['project_sha256'],data['validation_cache_sha256'],sha(Path('src/egress.py')),sha(Path(__file__))]
 save=stmt.with_suffix('.bin')
 if stmt.is_file() and save.is_file() and read(stmt)['source']==stamp:return read(stmt)
 stl=Path(rec['stl'])
 assert sha(stl)==rec['stl_sha256']
 obj=tm.load_mesh(stl)
 assert obj.is_volume
 box=np.array(c['box'])
 obj.apply_translation(box.mean(axis=0)-obj.bounds.mean(axis=0))
 assert np.max(abs(box-obj.bounds))<.002,(name,obj.bounds,box)
 base=box.mean(0);mesh=obj.copy().apply_translation(-base)
 S=Store();S.put(mesh)
 assert S.worst<.002
 files=sorted((folder/'paths').glob('%d_%d_Support*.npy'%(w['plate'],w['identify_id'])))
 profile_data=None;seg=[];paths={};maps={}
 if files:
  for f in files:
   arr=np.load(f).astype('f8');seg.append(arr)
   kind=f.stem.split('_',2)[2]
   v=arr[:,:5].copy();v[:,:3]-=base
   assert np.max(abs(v))<163.8
   lines=np.rint(v*200).astype('<i2')
   paths[kind]=dict(data=b64(lines.tobytes()),count=len(lines))
  s=np.concatenate(seg)
  assert np.max(abs(s[:,:3]-base),axis=0).max()<164.
  profile_data=profile(obj,s,np.eye(4),step,[.84,1.50])
  points,flags=profile_data.pop('map')
  for flag,idx in [('bent',flags[:,0]),('axis',flags[:,1]&~flags[:,0])]:
   pts=points[idx]-base
   assert len(pts)==0 or np.max(abs(pts))<163.8
   maps[flag]=dict(data=b64(np.rint(pts*200).astype('<i2').tobytes()),count=len(pts))
 label=dict(key=key,part=name,project=rec['project'],source=stamp,plate=int(w['plate']),meta=meta,
    box=box,center=base,profile=profile_data,has_support=bool(seg),display_vertex_error=S.worst,
    path_count={k:v['count'] for k,v in paths.items()},samples={k:v['count'] for k,v in maps.items()})
 save.write_bytes(zlib.compress(js(dict(mesh=S.meshes[0],paths=paths,points=maps)).encode(),7))
 label['packed']=sha(save)
 stmt.write_text(js(label),'utf8')
 print(key,sum(x['count']for x in paths.values()),label['samples'],round(profile_data['exterior']['clear_fraction'],6) if profile_data else '-',flush=True)
 gc.collect()
 return read(stmt)
def job(step=.42,keys=()):
 U.mkdir(exist_ok=True,parents=True);C.mkdir(exist_ok=True)
 production=read(Path('04_cad/production_parts.json'))['items'];allrec={}
 for project,cache in projects.items():
  work=[r for r in production if r['project']==project and (not keys or r['code'] in keys)]
  if not work:continue
  source=P if project=='main' else P/project
  folder=T/cache;data=read(source/'roundtrip.json');studio=current(source)
  assert data['project_sha256']==sha(studio)
  assert data['validation_cache_sha256']==sha(folder/'sliced.3mf'),folder
  c=read(folder/'centers.json');w=read(folder/'weights.json')['parts'];meta={r['name']:r for r in rows(source/'parts.csv')}
  checked=read(source/'islands.json')
  for rec in sorted(work,key=lambda r:(-r['stl_faces'],r['part'])):
   n=rec['part'];k=rec['code']
   entry=one(rec,folder,c[n],w[n],meta[n],data,step)
   assert k not in allrec and entry['has_support']==checked[k]['has_support'],(n,k)
   allrec[k]=entry
 if not keys:
  assert len(allrec)==143
  (C/'all_projects.json').write_text(json.dumps(allrec,indent=1,ensure_ascii=False),'utf8')
  with (C/'all_projects.csv').open('w',encoding='utf-8-sig',newline='') as dst:
   wr=csv.writer(dst)
   wr.writerow('project,plate,part,has_support,segments,points,path_length_mm,exterior_percent,straight_1.68_percent,flex_1.68_percent,straight_3_percent,flex_3_percent,plate_x_mm,plate_y_mm,plate_z_mm'.split(','))
   for k,d in sorted(allrec.items()):
    row=[d['project'],d['plate'],k,int(d['has_support'])]
    p=d['profile']
    if p:
     row+=[p['segments'],p['supports_sampled'],round(p['support_length_mm'],3),*[round(p[x]['clear_fraction']*100.,4) for x in ['exterior','axis_1.68','flex_1.68','axis_3.0','flex_3.0']]]
     if 'plate_xyz' in p['flex_1.68']:row+=np.round(p['flex_1.68']['plate_xyz'],4).tolist()
    else:row+=[0,0,0]
    wr.writerow(row+['']*(15-len(row)))
  print('complete',len(allrec),sum(v['has_support'] for v in allrec.values()),flush=True)
 else:(C/('extra_%.2f.json'%step)).write_text(json.dumps(allrec,indent=1,ensure_ascii=False),'utf8')
def assemble():
 h=Path(__file__).with_suffix('.html').read_text('utf8')
 allrec=read(C/'all_projects.json')
 order=sorted(allrec,key=lambda k:(list(projects).index(allrec[k]['project']),allrec[k]['plate'],k))
 meta=[allrec[k]for k in order]
 for entry in meta:
  k=entry['key'];f=U/(k+'_0.42.bin')
  assert sha(f)==entry['packed']
  entry['blob']=b64(f.read_bytes())
 groups={}
 for family in projects:
  p=P if family=='main' else P/family
  groups[family]=dict(file=current(p).relative_to(P.parent).as_posix(),plates=[r['name'] for r in rows(p/'plates.csv')])
 vend=Path('src/vendor')
 h=h.replace('@@THREE@@',b64((vend/'three.module.min.js').read_bytes())).replace('@@CREDITS@@',(vend/'THREE-LICENSE.txt').read_text('utf8'))
 h=h.replace('@@ITEMS@@',js(meta)).replace('@@META@@',js(groups))
 assert '@@' not in h
 target=Path('Supports.html');target.write_text(h,'utf8',newline='\n')
 print(target,target.stat().st_size)
if __name__=='__main__':
 if '--page' in sys.argv:assemble()
 elif '--extra' in sys.argv:job(float(sys.argv[2]),sys.argv[3:])
 else:job()
