"""Views of the chosen J colour layout. Uses the original engineering solids and cable paths."""
from hues import *
def set_shots():
 for tag,eye in [('high',(.185,-1.,.93)),('back',(-.04,1.,.19)),('cover',(.0,-1.,.225))]:
  p,_=posed('duo8')
  p=recolor(p,'J')
  path=out/('J_'+tag+'.png')
  size=(2940,1410) if tag=='high' else (3000,1240)
  ray(p,path,eye=eye,size=size,spp=34,ground=True,bleed=1.085)
 for tag in ['duo7','L0','L1','F0','F1','G0','J2','J1','G1']:
  draw('J',tag,32)
if __name__=='__main__':set_shots()
