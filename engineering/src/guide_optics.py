"""Visibility results. Use sums, not the mean of percentage gains."""
from guidebase import *
folder=Path('06_design/conceal/poses')
def projection(g,p,r):
 g.page('posevisibility','E','十條取放路徑，逐一比較短蓋與延伸蓋','每條路徑各選 7 個時刻，從 12 個方位同角度對照。下圖的百分比只計伺服線，顏色愈深，改用延伸蓋後露線減幅愈大。','06_design/conceal/paths.html    /    06_design/conceal/poses/pairs.csv    /    src/pose_cover.py')
 bus=p['BUS'];cam=p['BUS_CAM']
 g.stats(L,111,B,[('露線減少組數',str(bus['improved'])+' / 840'),('伺服線合計減幅',fn(bus['pct'])+'%'),('含相機線合計減幅',fn(cam['pct'])+'%'),('伺服線最小減幅',fn(bus['minimum'])+'%')],56)
 name=['平桌低位 160','越障直取 160','越障直取 180','越障直取 190','平移側取 300','仰腕側取 300','邊界側取 314','方盒側取 232','偏移斜取 285','偏移方盒 292']
 x=L+108;w=(B-108-114)/12
 g.text(L,185,'路徑半徑   mm',9.8,mut,'JB')
 for a in range(12):g.text(x+w*(a+.5),185,str(a*30)+'°',9.8,body,'MB','c')
 for i,s in enumerate(['伺服線','含相機']):g.text(R-85+i*57,185,s,9.7,mut,'JB','c')
 for i,key in enumerate(p['paths']):
  y=204+i*21.6
  g.text(L+1,y+2.5,name[i],10.1,ink,'JB')
  sel=[q for q in r if q['path']==key]
  assert len(sel)==84
  def saving(group,suf):return 100*(1-sum(float(v['H_'+suf]) for v in group)/sum(float(v['short_'+suf]) for v in group))
  for a in range(12):
   z=saving([v for v in sel if int(v['az_deg'])==a*30],'BUS')
   f=np.clip((z-16)/42,0.,1.)
   col=''.join('%02X'%round(a*(1.-f)+b*f) for a,b in [(231,3),(245,95),(242,83)])
   g.rect(x+a*w,y,w-2,19.4,col,2.2)
   g.text(x+w*(a+.5)-1,y+3.6,fn(z),9.8,white if f>.602 else ink,'MB','c')
  for j,u in enumerate(['BUS','all']):g.text(R-85+57*j,y+2.8,fn(saving(sel,u))+'%',10,sea if j==0 else blue,'MB','c')
 g.para(L,430,B,'方位從桌面 +X 指向 +Y，每 30° 取樣，視點仰角 16°。每格將七次投影分別加總後計算減幅，最右兩欄彙總整條路徑。相機欄是假設預留線已裝入。',10.3,15.6,body,limit=2)
 g.band(L,473,B,63,'在互動圖中找出露線的位置','開啟 06_design/conceal/paths.html，點選格子或使用方向鍵。選擇主臂或從臂的 3D 按鈕，即可從相同角度查看該姿勢。開關「短蓋對照」可以直接比較。','info',10.1)
def residual(g,p,r):
 g.page('azimuths','E','從哪個方向看，線最不明顯','延伸蓋主要遮住直線段與彎線起點。轉台和腕部仍需要一小段能自由活動的線，以免旋轉時拉扯接頭。','06_design/conceal/poses/result.json    /    06_design/conceal/poses/segments.json    /    src/angular.py')
 data=read(folder/'segments.json')['BUS']['by_segment']
 w=381;x=L+w+25;rw=R-x
 g.h(L,115,'從 12 個方位看雙臂合計露線面積',w,ink,12.5)
 g.text(L,139,'每個方向各 70 組，單位 mm²。數值愈小，露線愈少。',10.2,mut,'J')
 rows=[]
 for z in range(0,360,30):
  sel=[q for q in r if int(q['az_deg'])==z]
  row=[str(z)+'°']
  for u in ['BUS','all']:
   a=np.array([float(q['H_'+u]) for q in sel])
   assert len(a)==70
   row.extend([str(round(a.mean())),str(round(a.max()))])
  rows.append(row)
 g.table(L,163,[54,80,80,81,w-295],['方位','只算伺服','伺服峰值','含相機線','合計峰值'],rows,18.6,10.1,'crrrr',range(5),[9,10])
 g.para(L,430,w,'只有伺服線時，從 300° 看平均露線最少，從 270° 看峰值最小。加入相機線後，對應的方位是 330° 與 150°。這些是觀看角度，不是馬達設定。',10.45,16.1,body,limit=4)
 g.h(x,115,'安裝延伸蓋後，哪些線還看得到',rw,ink,12.5)
 g.text(x,139,'紫色為主動臂，綠色為從動臂。分母為全體伺服線投影。',10,mut,'J')
 for i,(key,name) in enumerate(zip('01 12 23 34 45 56'.split(),['底座','轉台','上臂','前臂','腕彎','末端'])):
  y=168+25*i
  g.text(x,y,key,10.8,mut,'MB');g.text(x+24,y,name,10.2,ink,'JB')
  l,f=[data[a+'_'+key]['share_H_pct'] for a in 'LF']
  unit=(rw-115)/35
  g.rect(x+61,y+1,unit*35,11.3,faint,2)
  g.rect(x+61,y+1,unit*l,11.3,'9179CD')
  g.rect(x+61+unit*l,y+1,unit*f,11.3,'40AE96')
  g.text(R,y,fn(l+f)+'%',10.4,ink,'MB','r')
 g.line(x,322,R,322,edge)
 g.fact(x,338,rw,'先看 12、45、56 三段','三處加起來占約 82.6%。先查轉台出線、腕部彎折與末端轉圈。把線推入對應導槽，留出自然弧度。請勿把活動彎塞進分枝，或自行封住出口。',10.4,sea)
 g.fact(x,422,rw,'投影面積的限制','兩臂分別用 0.24 mm 的網格作正投影，再相加。排除互遮、接頭與陰影，線束以名義外形計。這些面積無法代表裸線長度、疲勞壽命或防夾能力。',10.4,rus)
 g.see('wristcap',R,522,'看 F43 拆蓋方向')
def make(g):
 p=read(folder/'result.json');r=csvread(folder/'pairs.csv')
 projection(g,p,r);residual(g,p,r)
