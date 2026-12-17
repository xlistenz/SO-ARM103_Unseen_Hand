"""v02 CAD recipes. Run after packet L T and F T in an empty cache. Both the
reconstruction fields and the source solids are local. Lengths in mm."""
from leaf import *
from rootplate import save
from veins import replace_ports
from floret import small
from flower import shoulder,frame
from studio import save_json
import sys,time
from forkbody import precise
ROOT=TMP/'cages'
LINKS={'F20':'CX','L20':'C5','F30':'CK','L30':'CY'}
DUP={'F00':'L00','F10':'L10','F31':'L31','F62L':'F62R'}
CHOICES=['F20','L20','F30','L30','L00','L10','L11','F11','L31','F40','L40','L50','F50','L02','F02','F01','L01','L51','L60','F60','F62R']
def fname(k):
 return ROOT/(DUP.get(k,k)+('P' if k=='F30' else 'N' if LINKS.get(k) in ('CX','CY') else 'M')+'.brep')
def ready(k):
 return solid(cq.Shape.importBrep(str(fname(k))))
def build(k,cache=False):
 def baseversion(tag,generate):
  src=ROOT/(k+tag+'.brep')
  if cache and src.exists():
   print('read unpolished',src.name,flush=True)
   return solid(cq.Shape.importBrep(str(src)))
  return generate()
 s=stock(k)
 if k in LINKS:
  tag=LINKS[k]
  def gen():
   import trunk_test,forkbody
   c=trunk_test.check(k+tag,.835,1,False)
   assert not len(colliding(c.a.mesh(2)))
   return forkbody.merge(k+tag)
  t=baseversion(tag,gen)
  if k=='F20':
   # Extend the bed trim across the entire bell, including the portion
   # embedded in the cheek. Never let its round end lift the rest of the part.
   t=solid(t.cut(box(-29.0,-21.75,-5.,0.,-39.,39.)).clean())
  return replace_ports(k,t)
 if k[1:] in ('11','31'):
  # Wrist saddle enters from the negative local X side. Pull the free edge
  # back past all three roots of the forearm branch. Preserve the M4 seat,
  # four pilot axes and the original loading direction. Flat face prints down.
  if k=='L31':s=solid(s.cut(box(-28.17,-18.,-65.,-10.,-44.,44.)).clean())
  return replace_ports(k,s)
 if k=='L00':
  from rootplate import build as sole
  # The new bridge crosses the original M1 lead rebate. Restore the full
  # keep-out after fusing BOTH feet so the cable can enter cap 04.
  trunk=baseversion('D',lambda:sole(s,.917))
  return solid(trunk.cut(cx(12.80,18.85,30.60,7.40,24.80)))
 if k=='L10':return replace_ports(k,baseversion('C',lambda:shoulder(s,'C')))
 if k=='F60':return baseversion('P',lambda:frame(s,'P'))
 if k in ('F62R','L51','L60'):
  u='C' if k=='F62R' else 'B'
  return baseversion(u,lambda:leaflet(k,s,u))
 return small(k,s,'M')
def make(k,cache=False):
 ROOT.mkdir(parents=True,exist_ok=True)
 tic=time.monotonic();print('build',k,flush=True)
 s=build(k,cache)
 assert s.isValid() and len(s.Solids())==1
 save(fname(k).stem,s)
 if k in LINKS:
  from links import linkpath
  from sapwood import arm_part
  a,p=arm_part(k)
  s.exportBrep(str(linkpath(p,a,'R2')))
 print('solid',k,round(precise(s),3),'seconds',round(time.monotonic()-tic,2),flush=True)
if __name__=='__main__':
 args=sys.argv[1:];cache='--cache' in args;keep='--keep' in args
 for k in [k for k in args if not k.startswith('--')] or CHOICES:
  if keep and fname(k).exists():continue
  make(k,cache)
