"""Tool insertion sections, G coordinates before any sample adaptation."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from order import *
def panel():
 s=staged(82)
 fig,ax=plt.subplots(3,2,figsize=(14,14),dpi=135)
 tags=[('F62R','#BC7427'),('F63R','#16797B'),('F64R','#D63946'),('F60','#6A58AB'),('rail2','#333'),('bearing1','#73A2BE')]
 for a,(axis,pos,limits) in zip(ax.ravel(),[(2,1.2,(40,59,-19,-.5)),(0,50.4,(-17,0,-3,10)),(2,-.4,(40,59,-19,-.5)),(0,53.4,(-17,0,-3,10)),(1,-8.44,(40,59,-3,13)),(0,59.6,(-24,-8,0,17))]):
  for k,c in tags:
   m=s[k].m;d=np.eye(3)[axis];x=m.section(d,d*pos)
   if x is None:continue
   for line in x.discrete:
    l=np.delete(line,axis,axis=1);a.plot(*l.T,color=c,lw=1.4)
  a.set(xlim=limits[:2],ylim=limits[2:],aspect='equal',title=f'{"xyz"[axis]} = {pos}')
  a.grid(alpha=.18)
 fig.tight_layout()
 fig.savefig(TMP/'keyxy.png')
if __name__=='__main__':panel()
