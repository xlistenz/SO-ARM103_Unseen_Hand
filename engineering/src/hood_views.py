"""Matched cameras and poses for the extended cable covers, before and after servicing.
The covers are replaced in the digital assembly. No replacement cable hardware."""
from photo import *
from pairview import posed
from pathlib import Path
import time
def run(kind,spp=18):
 a=kind[0];cam=kind=='FC'
 p=arm(a,SHOW,40.,cam=(a=='F'))
 for k,m in list(p.items()):
  if k.startswith(a+'_') and k[2:]!='CAM':p[k]=Ref(m.mesh,m.tr,'wire')
 caps=[k for k,v in registry(a).items() if v['label'] in CAPS and v['label'].startswith('CAM' if cam else 'BUS')]
 assert len(caps)==8
 size=(1750,1132);eye=(.088,-1. if cam else 1.,.195)
 info,uv=view(p,size[0]/size[1],eye,bleed=1.065)
 mark={k:p[k].tr[:3,3] for k in caps}
 for show in (True,False):
  path=OUT/(kind+('_closed' if show else '_open')+'.png')
  if path.is_file() and path.with_suffix('.json').is_file() and os.environ.get('UH_FLEX_REV')!='2':continue
  parts=p if show else {k:v for k,v in p.items() if k not in caps}
  ray(parts,path,eye=eye,origin=info['mid'],span=info['unit'],size=size,spp=spp,meta=mark)
 c,o=[text_json(OUT/(kind+'_'+s+'.json')) for s in ['closed','open']]
 for k in ['mid','unit','matrix','marks']:assert c[k]==o[k]
 print(kind,'registered',len(c['marks']),'marks',flush=True)
def projections():
 p,c=posed('duo8')
 for angle,eye in [('rear',(0.,1.,.10)),('face',(0.,-1.,.01)),('high',(.18,-1.,1.016))]:
  path=OUT/('H_'+angle+'.png')
  if not path.is_file() or os.environ.get('UH_FLEX_REV')=='2':ray(p,path,eye=eye,size=(2290,1110),bleed=1.084,spp=18,ground=True)
if __name__=='__main__':
 for mode in sys.argv[1:] or ['FB','LB','FC','views']:
  if mode=='views':projections()
  else:run(mode)
