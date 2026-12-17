"""UH assembly changes relative to the two pinned reference designs."""
from links import *
from guides import apply_guides
from horns import drill,entrance
from casefix import apply as casefix
from seating import relief
from plugrelief import apply_clearance
from landing import ledge
CHOICE={'L':('R2','R2'),'F':('R2','R2')}
def alter(o,arm,version,w):
 apply_guides(o,arm)
 for idx,k in [('10','shoulder'),('40','wrist')]+([('50','roll'),('60','trigger')] if arm=='L' else []):
  tag=arm+idx
  o[tag]=o[tag].withshape(drill(k,o[tag].shape))
 for p in ['base','basecap','shoulder','j2cap','j4cap','wrist']+(['roll','handle'] if arm=='L' else []):
  tag=arm+PRINTED[p]
  s=casefix(p,o[tag].shape)
  if p!='basecap':s=relief(p,s)
  s=apply_clearance(p,s)
  o[tag]=o[tag].withshape(ledge(entrance(p,s)) if p=='wrist' else s)
 keys=CHOICE[arm] if version=='final' else version*2 if len(version)==1 else version
 if version=='final':
  import finish
  for tag in list(o):
   if tag in finish.CHOICES+list(finish.DUP) and tag not in finish.LINKS:
    o[tag]=o[tag].withshape(finish.ready(tag))
 for p,key in zip(['upper','fore'],keys):
  o.update(components(arm,p,getlink(p,arm,key)))
 if version=='final':
  import shade
  for tag,v in o.items():
   if v.label in ('BUS','BUS_S','CAM','CAM_S'):
    piece=v.withshape(shade.shroud(tag))
    piece._tri=mesh(piece.shape,.018,.12)
    o[tag]=piece
