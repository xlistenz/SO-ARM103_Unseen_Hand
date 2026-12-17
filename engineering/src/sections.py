from packet import *
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
def section(arm='F',key='final',q=[0.,0,0,0,2.789,40],axis='z',hs=[12.,22.,31.,42.,56.,64.,73.,78.,90.],lim=(-84,64,-58,58),name='base_z',titles=None,extra=None,w=40):
 data=read(arm,key)
 ts=topose(data,q,w)
 ix='xyz'.index(axis);ij=[x for x in range(3) if x!=ix]
 fig,axs=plt.subplots(len(hs)//3,3,figsize=(14,3.8*len(hs)//3),dpi=90)
 for k,p in data.items():
  m=p['mesh'].copy().apply_transform(ts[k])
  box=m.bounds[:,ij]
  if box[0,0]>lim[1] or box[1,0]<lim[0] or box[0,1]>lim[3] or box[1,1]<lim[2]:continue
  for h,ax in zip(hs,axs.ravel()):
   if not m.bounds[0,ix]<h<m.bounds[1,ix]:continue
   n=np.eye(3)[ix];seg=tm.intersections.mesh_plane(m,n,n*h)
   if len(seg):
    co=('#797e87' if p['group']!='PETG' else plt.cm.tab10(p['node']) if not p['label'].startswith(('BUS','CAM')) else '#f04429')
    ax.add_collection(LineCollection(seg[:,:,ij],colors=[co],linewidths=1))
 for h,ax in zip(hs,axs.ravel()):
  ax.axis(lim);ax.set_aspect('equal');ax.grid(True,lw=.4,alpha=.52)
  ax.set_title(axis+' '+str(h),fontsize=10)
  if extra:extra(ax,h,ij)
 fig.tight_layout(pad=.4);fig.savefig(TMP/(name+'.png'));plt.close()
if __name__=='__main__':section()
