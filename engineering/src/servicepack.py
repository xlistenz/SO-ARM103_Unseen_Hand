"""Offline close-up viewer for verified cap removal paths, display only."""
from browserpack import Store,js,b64,fl,PALETTE,BASE,SCR
from illustrate import arm,SHOW
import sys,numpy as np,json,zlib
from pathlib import Path
PK=SCR/'travel.bin'
root=Path('02_mechanism')
def read(f):return json.loads((root/(f+'.json')).read_text('utf8'))
def main():
 st=Store();data=dict(arms={},pose=SHOW,meshes=st.meshes)
 for a in 'FL':
  rec=read('clear_service_'+a);assert np.allclose(rec['pose'],SHOW)
  hoods=read('service_'+a)['hood'];out={};moves={}
  assembly=arm(a,cam=True,accent=False)
  for k,p in assembly.items():
   wire=k in [a+'_'+s for s in ['01','12','23','34','45','56','CAM']]
   out[k]=dict(mesh=st.put(p.mesh),m=fl(p.tr),c=PALETTE.get(p.color,p.color),wire=k.split('_')[1] if wire else '')
   if k not in hoods:continue
   mask=hoods[k]
   if k[1:]=='03' or k=='F43':
    r=read('lift_'+k);path=r['knots'];ns=r['n']
    body,wire,desk=r['min_body'][5],r['min_flex'][7],r['min_bed'][9]
    assert np.allclose(r['pose'],SHOW)
   else:
    r=rec['hoods'][k]['standard'];path=[[0.,0.,0.],[0.,18.,0.]];ns=r['steps']
    body,wire,desk=r['body'][0],r['lead'][0],r['bed'][0]
   assert min(body,wire,desk)>0 and np.allclose(mask['exit_direction'],p.tr[:3,2])
   pts=p.mesh.vertices
   moves[k]=dict(guide=mask['parent'],steps=path,checks=ns,body=round(body,5),lead=round(wire,5),bed=round(desk,5),center=(np.max(pts,0)+np.min(pts,0))*.5)
  assert len(moves)==(16 if a=='F' else 8)
  data['arms'][a]=dict(parts=out,moves=moves)
  print(a,len(out),len(moves),sum(x['checks'] for x in moves.values()),flush=True)
 PK.write_bytes(zlib.compress(js(data).encode('utf-8'),7));print(len(st.meshes),PK.stat().st_size,st.worst,flush=True)
def page():
 s=(BASE/'service_view.html').read_text('utf-8')
 js0=(BASE/'service_view.js').read_text('utf-8')
 util=(BASE/'viewer.js').read_text('utf-8')
 code=util[util.index('function bytes('):util.index('async function boot()')]
 s=s.replace('@@SCRIPT@@',code+js0).replace('@@DATA@@',b64(PK.read_bytes())).replace('@@MODULE@@',b64((BASE/'vendor/three.module.min.js').read_bytes())).replace('@@LICENSE@@',(BASE/'vendor/THREE-LICENSE.txt').read_text('utf8'))
 assert '@@SCRIPT@@' not in s
 Path('Service.html').write_text(s,'utf-8')
 print(len(s),flush=True)
if __name__=='__main__':
 if '--page' not in sys.argv:main()
 if '--pack' not in sys.argv:page()
