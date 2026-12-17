"""Render the actual witness CAD. No photos or commands to hardware."""
from proof_check import fixture,clamp,mesh,box
from photo import *
def draw(names,spp=44):
 d=fixture();cl=clamp();d.update(cl)
 flip=R('x',90.)
 colors=dict(T90='guide',T91A='rack',T91B='follower',T92='leader',S90='tool',disc='metal',load='sample',
             Cfoot='steel',Cthread='metal',Cknob='steel',Cbase='steel')
 refs={k:Ref(mesh(v),flip,colors.get(k,'housing')) for k,v in d.items()}
 def view(name,eye,sz,take=None,move={},crop={},floor=False):
  if names and name not in names:return
  pose={k:v if k not in move else v.move(flip[:3,:3]@move[k]) for k,v in refs.items() if take is None or k in take}
  ray(pose,OUT/(name+'.png'),eye=flip[:3,:3]@A(eye),size=sz,spp=spp,ground=-33.78 if floor else False,**crop)
 view('witness',(.26,.39,1.),(1660,1230),floor=True)
 view('wcenter',(-.44,.32,1.),(1120,840),take=['T91A','T91B','disc','S90'],
      move={'T91A':[0.,12.,0.],'disc':[0.,2.,1.],'S90':[0.,2.,19.]})
 view('wclamp',(-.55,.32,1.),(1190,910),take=['T90','T91A','T91B','disc',*cl],
      crop=dict(origin=flip[:3,:3]@np.r_[-8.,12.,-13.],span=132.))
 view('wdrive',(-.64,.42,1.),(1150,875),take=['T90','T91A','T91B','disc','S90',*cl],
      crop=dict(origin=flip[:3,:3]@np.r_[.0,2.,1.],span=56.))
 view('wsocket',(.31,.39,-1.),(1410,945),take=['T92','S90'],
      move={'S90':[0.,0.,-24.]})
 view('wload',(.42,.64,-1.),(1300,925),take=['T90','T91A','T91B','T92','S90','disc','load',*cl],
      move={'load':[0.,.4,-48.]},crop=dict(origin=flip[:3,:3]@np.r_[51.,-1.,-19.],span=150.))
 view('wmeasure',(0.,.05,1.),(1770,1020),crop=dict(origin=flip[:3,:3]@np.r_[32.,3.,-2.],span=171.0))
if __name__=='__main__':draw(sys.argv[1:])
