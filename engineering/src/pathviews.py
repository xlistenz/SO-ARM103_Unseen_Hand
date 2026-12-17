"""Review the actual extruded paths of crucial layers. Coordinates in Studio bed space."""
from islands import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
def font(n,b=True):
 return ImageFont.truetype('C:/Windows/Fonts/msjh'+('bd' if b else '')+'.ttc',n)
colors={'previous':'#CBD3D6','Support':'#F1B547','Brim':'#BAAD7D','Outer wall':'#143A48','Inner wall':'#17757B',
 'Overhang wall':'#E2534A','Bridge':'#E2534A','Floating vertical shell':'#C64866','Gap infill':'#8E62BE',
 'Sparse infill':'#4CA897','Top surface':'#418DD3','Bottom surface':'#418DD3','Internal solid infill':'#4899B1'}
ed=TMP/'canopy_studio'
out=D5/'paths';out.mkdir(exist_ok=True)
def poly(grid,origin,w,h,res):
 ox,oy=origin
 def func(part,color,stroke=.94):
  if len(part)==0:return
  mask=(abs(part[:,0]-ox)<=w/2.+abs(part[:,3])*.5+1.)&(abs(part[:,1]-oy)<=h/2.+abs(part[:,4])*.5+1.)
  g=part[mask]
  if len(g)==0:return
  xy=g[:,:2]-[ox,oy];dr=g[:,3:5]*.5
  a=np.rint((xy-dr)*[res,-res]+[w*res/2,h*res/2]).astype(int)
  b=np.rint((xy+dr)*[res,-res]+[w*res/2,h*res/2]).astype(int)
  wt=np.maximum(1,np.rint(g[:,7]*res*stroke).astype(int))
  for p,q,t in zip(a,b,wt):
   grid.line([tuple(p),tuple(q)],color,int(t))
   if t>2:
    r=.45*t
    for x,y in (p,q):grid.ellipse((x-r,y-r,x+r,y+r),color)
 return func
def layers(folder):
 a=text_json(folder/'weights.json')['parts']
 return {name.split(' - ')[0]:(name,v) for name,v in a.items()}
@lru_cache(2)
def stuff(key):
 name,v=layers(ed)[key]
 a,e=getpaths(ed,name,v)
 r=np.load(ed/'features'/(name+'.npz'))
 z=np.round(a[:,2]+.5*a[:,6],3)
 return a,e,r['features'],r['i'],z
def cut(key,xy,zcmd,box,pw=740,ph=490):
 zcmd=float(zcmd)
 a,e,c,ids,z=stuff(key)
 zs=np.unique(z)
 n=abs(zs-zcmd).argmin()
 pick=zs[n]
 h=box*ph/pw
 im=Image.new('RGB',(pw*2,ph*2),'#F7F9F8')
 paint=poly(ImageDraw.Draw(im),xy,box,h,2*pw/box)
 if n>0:
  paint(a[z==zs[n-1]],colors['previous'],1.12)
  if len(e):paint(e[(e[:,2]+.5*e[:,6]>=pick-.64)&(e[:,2]+.5*e[:,6]<pick-.09)],colors['Support'],.9)
 for k,tag in enumerate(c):
  if tag in ['Overhang wall','Bridge','Floating vertical shell']:continue
  paint(a[(ids==k)&(z==pick)],colors.get(tag,'#6C819B'),.84)
 for k,tag in enumerate(c):
  if tag in ['Overhang wall','Bridge','Floating vertical shell']:paint(a[(ids==k)&(z==pick)],colors[tag],.9)
 return im.resize((pw,ph),Image.Resampling.LANCZOS),n+1,pick
PANELS=[
 ('01','懸垂與橋接',[
 ('F40',(201.49,69.98),65.2,30,'腕座頂部'),
 ('L40',(207.72,68.23),55.6,28,'腕座橋接'),
 ('L20',(42.42,67.39),9.2,32,'上臂橋接'),
 ('L51',(104.97,182.11),5.4,38,'握把內牆'),
 ('L20',(137.53,193.71),5.,26,'扳機分枝'),
 ('L00',(125.69,209.6),25.2,27,'底座橋接')]),
 ('02','平行夾爪與傳動',[
 ('F61',(128.,128.),.2,30,'齒輪首層'),
 ('F61',(128.,128.),2.0,30,'齒面填滿'),
 ('F61',(128.,128.),8.6,28,'傳動柱'),
 ('F63R',(117.,167.),2.4,25,'齒條'),
 ('F62R',(62.,122.),6.5,54,'雙孔滑座'),
 ('F60',(128.,184.25),8.64,75,'承座與支撐')]),
 ('03','卡扣與孔座',[
 ('F22',(128.,155.),.36,52,'長蓋第二層'),
 ('F22',(128.,155.),5.,45,'扣舌與延伸段'),
 ('F50',(201.,84.),4.0,33,'腕接沉座'),
 ('F60',(185.,189.),5.32,27,'導桿卡槽'),
 ('F20',(89.,71.),10.8,102,'上臂加強筋'),
 ('F30',(98.,183.),12.4,112,'前臂線槽')])]
def sheet(panel):
 key,hdr,items=panel
 im=Image.new('RGB',(1640,1942),'white');d=ImageDraw.Draw(im)
 d.text((62,36),'UH   /   '+key+'     '+hdr,font=font(39),fill='#142F3C')
 d.text((1576,60),'X1C  ·  0.4  /  PETG',font=font(22),anchor='rm',fill='#17757B')
 for j,(tag,xy,z,w,cap) in enumerate(items):
  x=62+(j%2)*774;y=120+j//2*578
  cutout,n,p= cut(tag,xy,z,w)
  d.text((x,y),tag+'   '+cap,font=font(28),fill='#142F3C')
  d.text((x+736,y+20),f'L{n:03d}    Z {p:.2f}     {w} mm',font=font(22),fill='#3E6371',anchor='rm')
  im.paste(cutout,(x,y+52))
 x=62;y=1852
 for label,c in [('前層','previous'),('支撐','Support'),('外牆','Outer wall'),('內牆','Inner wall'),('橋接 / 懸垂','Bridge'),('懸空直壁','Floating vertical shell'),('填充','Sparse infill'),('表面','Top surface')]:
  d.rounded_rectangle((x,y+4,x+25,y+29),radius=4,fill=colors[c])
  d.text((x+37,y),label,font=font(24),fill='#284657')
  x+=int(d.textlength(label,font=font(24)))+93
 im.save(out/(key+'.png'))
def plate(n,folder=ed):
 dim=2400
 img=Image.new('RGB',(dim,dim),'#F7F9F8')
 d=ImageDraw.Draw(img)
 for q in np.arange(8.,256.,10.):
  i=int(dim*q/256.)
  d.line([(i,0),(i,dim)],'#EDF0F1',2);d.line([(0,i),(dim,i)],'#EDF0F1',2)
 painter=poly(d,(128.,128.),256.,256.,dim/256.)
 data=layers(folder)
 for f in (folder/'paths').glob(str(n)+'_*.npy'):
  a=np.load(f,mmap_mode='r')
  painter(a[a[:,2]+.5*a[:,6]<.21],colors['Brim' if 'Brim' in f.name else 'Support'])
 text=[]
 for key,(name,v) in data.items():
  if int(v['plate'])!=n:continue
  a=np.load(folder/'paths'/(name+'.npy'),mmap_mode='r')
  layer=a[a[:,2]+.5*a[:,6]<.21]
  painter(layer,{1:'#805CA7',2:'#137D71',3:'#D67030'}[int(text_json(folder/'centers.json')[name]['filament'])])
  cen=(layer[:,:2].min(axis=0)+layer[:,:2].max(axis=0))*.5
  text.append((key,int(cen[0]*dim/256.),int(dim-cen[1]*dim/256.)))
 for label,x,y in text:
  rad=len(label)*13+5
  d.rounded_rectangle((x-rad,y-29,x+rad,y+26),radius=10,fill='#FFFEFC',outline='#31505D',width=3)
  d.text((x,y-2),label,font=font(35),anchor='mm',fill='#143A48')
 name='first_'+str(n).zfill(2)+'.png'
 img.resize((1550,1550),Image.Resampling.LANCZOS).save(out/name)
 print(name,len(text),flush=True)
if __name__=='__main__':
 if 'plots' in sys.argv:
  for panel in PANELS:sheet(panel)
 if 'first' in sys.argv:
  for i in range(1,12):plate(i)
