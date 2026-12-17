"""Render three J-variant cable runs from source solids. Run from the complete v02 release."""
import sys
sys.path.insert(0,'src')
from hues import *
directory=Path('../../J_card/diagrams')
directory.mkdir(exist_ok=True,parents=True)
def shoot(a,cam):
 kind=a+('C' if cam else 'B')
 p=arm(a,SHOW,40.,cam=(a=='F'))
 recolor(p,'J')
 caps=[k for k,v in registry(a).items() if v['label'] in CAPS and v['label'].startswith('CAM' if cam else 'BUS')]
 assert len(caps)==8
 look=(.088,-1. if cam else 1.,.195)
 dest=directory/(kind+'.png')
 ray(p,dest,eye=look,size=(1860,1200),spp=32,bleed=1.092,meta={k:p[k].tr[:3,3] for k in caps})
 print(kind,caps)
for armcode,cam in [('L',False),('F',False),('F',True)]:shoot(armcode,cam)
