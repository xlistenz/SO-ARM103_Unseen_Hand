"""Generate technical assembly plates from the same component transforms as armsteps.py."""
from photo import *
from armsteps import arm_steps
from functools import lru_cache
import json,sys
ASSEMBLY=OUT/'installation'
ASSEMBLY.mkdir(exist_ok=True)
def source(a):
 coeff={}
 for k,p in {**registry(a),**plugmodels(a)}.items():
  coeff[k]=dict(n=p['node'],arm=a,layer='cover' if p['label'] in CAPS else p['group'],mat=p['tr'])
 for k in ('bit46','bit47'):coeff[k]=dict(n=5,arm='F',layer='jig',mat=np.eye(4))
 return coeff
@lru_cache(2)
def data(a):return arm_steps(a,source(a),fasteners())
def show(a,no):
 st=data(a)[no-1]
 q=st['pose']
 items=arm(a,q,leads=False,accent=True)
 ns=fk(q)
 entry=[st['step']]
 eye=st['desc'][3]
 sc=.86
 p={}
 if st['step']=='port':
  sc=.42
  no2='46' if no==18 else '47'
  spec=text_json(Path('02_mechanism/driver_clearance_3.4.json'))['F6casebolt'+no2]
  driver=ns[5]@GR0@T(spec['pos'])
  items['bit'+no2]=Ref(tm.creation.cylinder(radius=1.70,height=77.88,sections=36),driver@T(0,0,-39.06),'sample')
  eye=(-.48,-1,-.18)
 if st['step']=='upper':eye=[.46,-1,.13]
 if st['step']=='M2':eye=[.45,1,.32]
 if st['step']=='fore':eye=[.28,1,.44]
 if st['step']=='M6' and a=='F':eye=[.67,-1.,.31]
 if st['step']=='wrist':eye=[.45,1.,.49]
 if st['step']=='board':eye=[-.90,-.37,.46]
 if st['step']=='trigger':eye=[.35,1,.39]
 if st['step']=='cuff' and a=='L':eye=[.86,.62,.36]
 if st['step']=='handle':eye=[.54,-1,.52]
 if st['step']=='pinion':eye=[1.,-.78,.32]
 if st['step']=='pan':eye=[.26,-1,.55]
 if st['step']=='plate':eye=[-.72,.68,.51]
 for k in st['fixed']:p[k]=items[k]
 for k,v in st['shift'].items():p[k]=items[k].move(A(v)*sc)
 return p,dict(size=(1260,960),eye=eye,bleed=1.12)
def pilot(k):
 import cadquery as cq
 from geom import mesh
 g=mesh(cq.importers.importStep(str(Path('04_cad/assembly_tools')/(k+'.step'))).val())
 m='FM2' if k=='T20' else 'FM4'
 n='2' if k=='T20' else '4'
 d=arm('F',[0.,0.,0.,0.,2.789,41.475],leads=False,accent=True)
 p={key:d[key] for key in [m,m+'I',m+'H','FJ'+n+'Z']}
 key='F'+k[1:]
 p[k]=Ref(g,d[key].tr,'sample').move([0.,0.,44.] if k=='T20' else [36.,0.,0.])
 return p,dict(size=(1260,960),eye=[.62,-1.,.39] if k=='T20' else [.49,1.,.57],bleed=1.09)
def gauges(k):
 p=gaugepart(k)
 return {k:p},dict(size=(1410,710),eye=[.38,.82,-.99] if k=='T74' else [.40,-.98,.95],up=[0,0,1.])
def sheet(k):
 p=dict(registry('Q'));d=registry('F')
 p.update(d);p.update(registry('L'));b=int(k[1:])
 rows=text_json(TMP/os.environ.get('UH_ACTIVE_STUDIO','hidden_studio')/'centers.json')
 with open('05_bambu/parts.csv',encoding='utf-8-sig') as f:bb=[v['name'] for v in csv.DictReader(f) if int(v['index'])==b]
 pcs={}
 for nm in bb:
  j=nm.split(' - ')[0];v=p[j]
  u=T(-A(rows[nm]['bed_to_mesh']))@A(rows[nm]['source'])
  c=['tool','tool','leader','follower','leader','follower','tool','tool','leader','follower','follower'][b-1]
  if j[0]=='L' and b==9:c='leader'
  if j[0]=='F' and b==9:c='follower' if v['label'].startswith('BUS') else 'cam'
  if b==8:c='tool'
  pcs[j]=Ref(v['mesh'],u,c)
 return pcs,dict(size=(1280,1280),eye=[0.,0.,1.],up=[0.,1.,0.],span=256.,origin=[128.,128.,0.],meta={'origin':[0.,0.,0.]})
ALL=['F%02d'%i for i in range(1,24)]+['L%02d'%i for i in range(15,23)]+['T20','T40','T74','T82']+['P%02d'%i for i in range(1,12)]
def build(k,scale,spp):
 if k[0]=='P':p,c=sheet(k)
 elif k[0]=='T':p,c=pilot(k) if k in ('T20','T40') else gauges(k)
 else:p,c=show(k[0],int(k[1:]))
 c['size']=[round(v*scale) for v in c['size']]
 path=(ASSEMBLY if scale>=1 else SCR/'entry')/(k+'.png')
 path.parent.mkdir(exist_ok=True,parents=True)
 ray(p,path,**c,spp=spp)
if __name__=='__main__':
 for k in sys.argv[3:] if len(sys.argv)>3 else ALL:build(k,float(sys.argv[1]),int(sys.argv[2]))
