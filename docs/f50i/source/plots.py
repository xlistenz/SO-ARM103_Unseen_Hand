"""SIMP density and actual print paths. All panels draw from the archived numerical data."""
from release import *
from carrier_specs import *
from contours import data
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import patches
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager as fm
for f in ('msjh.ttc','msjhbd.ttc'):
 p=Path('C:/Windows/Fonts')/f
 if p.exists():fm.fontManager.addfont(str(p))
plt.rcParams['font.sans-serif']=['Microsoft JhengHei','DejaVu Sans']
plt.rcParams['axes.unicode_minus']=False
ink='#1d343a';a='#dc591e';green='#007e76';muted='#607279'
def topology():
 fill=LinearSegmentedColormap.from_list('dens',['#fbf8f1','#f3d3a3','#ee9856','#d75c2a','#872f0d'])
 f,mask,rho,pr=data('H1')
 contours=j(TMP/'H1_contours.json')['holes']
 mat=rho.copy();mat[~mask]=np.nan;mat[pr]=np.nan
 x,y=f['yy'],f['zz'];span=(x[0],x[-1],y[0],y[-1])
 reg,port,slots=geometry()
 fig,ax=plt.subplots(1,3,figsize=(10.8,4.85))
 fig.patch.set_facecolor('#f6f7f4')
 for i,b in enumerate(ax):
  b.axis('off');b.set_xlim(-22,22);b.set_ylim(-35,22);b.set_aspect('equal')
  if i<2:
   b.fill(*reg.exterior.xy,color='#26454a',zorder=-3)
   # Density samples shown by nearest lattice cells. Preserve mask in dark teal.
   shown=mat if i else np.where(mask&(~pr),.20,np.nan)
   b.imshow(shown.T,extent=span,interpolation='nearest',origin='lower',cmap=fill,vmin=0,vmax=1,zorder=-2)
  else:b.fill(*reg.exterior.xy,color='#ed8147',zorder=-3)
  for ring in reg.interiors:b.fill(*ring.xy,fc='#f6f7f4',ec=ink,lw=.66)
  b.plot(*reg.exterior.xy,color=ink,lw=.72)
  for u,v in screw_centres(28.5):
   b.add_patch(plt.Circle((u,v),3.75,fill=False,lw=.8,ec='white' if i<2 else '#8d3a18'))
   if not i:b.add_patch(plt.Circle((u,v),2.5,fill=False,lw=1.0,ec='#ff9d5d',ls=(0,(2,2))))
  for q in contours:
   q=np.array(q)
   if i==1:b.add_patch(patches.Polygon(q,ec='#02736a',fc='none',lw=1.25))
   if i==2:b.add_patch(patches.Polygon(q,ec='#9c3f17',fc='#f6f7f4',lw=.75))
  b.set_title(['01   設計範圍','02   計算密度','03   列印輪廓'][i],color=ink,fontsize=14,loc='center',pad=8,weight='bold')
  b.text(0,-36.5,['深綠保留固定面與邊框','綠線標出修整後的開孔','十處鏤空與中央出線口'][i],ha='center',va='top',color=muted,fontsize=10.2)
 fig.subplots_adjust(left=.018,right=.982,top=.88,bottom=.115,wspace=.08)
 fig.savefig(dest('images')/'03_Density.png',dpi=180)
 plt.close(fig)
def printing():
 job=TMP/JOB;meta=j(job/'centers.json');n=next(iter(meta))
 a=np.load(job/'paths'/(n+'.npy'))
 sup=np.concatenate([np.load(i)for i in (job/'paths').glob('*Support*.npy')])
 brim=np.concatenate([np.load(i)for i in (job/'paths').glob('*Brim*.npy')])
 fig,ax=plt.subplots(1,2,figsize=(11.6,4.8));fig.patch.set_facecolor('#f6f7f4')

 def strokes(b,r,col,axes,level=None,al=.84):
  if level is not None:
   z=r[:,2]+r[:,6]*.5;r=r[z<=level+.001]
  p=r[:,:3];dv=np.c_[r[:,3:5]*.5,np.zeros(len(r))]
  lines=np.stack([(p-dv)[:,axes],(p+dv)[:,axes]],axis=1)
  b.add_collection(LineCollection(lines,colors=col,linewidths=.61,linestyle='solid',capstyle='round',alpha=al))
 for i,b in enumerate(ax):
  b.set_aspect('equal');b.axis('off');b.set_xlim(70.,186.)
  b.set_ylim((97,156) if i==0 else (-6.,48.))
  if i==0:
   for d,col in [(brim,'#928379'),(sup,'#278982'),(a,'#dc6426')]:strokes(b,d,col,[1,0],.201)
   b.text(150,99,'相機座',ha='center',fontsize=10.5,color=a_color(),weight='bold')
   b.text(96,99,'腕部支撐',ha='center',fontsize=10.5,color=green,weight='bold')
  else:
   for d,col in [(sup,'#2c8b85'),(a,'#e9793e')]:strokes(b,d,col,[1,2])
   b.plot([71,185],[-.18,-.18],color=ink,lw=.9)
   b.text(155,8,'背面貼板',ha='center',fontsize=10.7,color=ink)
   b.annotate('清除支撐',xy=(80,5),xytext=(71,37),color=green,fontsize=10.6,arrowprops={'arrowstyle':'->','lw':1,'color':green})
  b.set_title(['首層俯視','全層側視'][i],fontsize=15,color=ink,weight='bold',pad=16)
 fig.subplots_adjust(left=.02,right=.98,top=.89,bottom=.03,wspace=.064)
 fig.savefig(dest('images')/'04_Paths.png',dpi=162);plt.close(fig)
def a_color():return '#b64c18'
if __name__=='__main__':topology();printing()
