"""A4 landscape true-scale layouts. Measurements in mm, origin at paper upper left.
Source of world geometry: released product sections and trial forward kinematics.
"""
from drafting import *
from frames import fk,rr,T,WRIST_TO_FRAME
from reportlab.lib.units import mm
from pypdf import PdfReader
K=mm
OUTNAME='Templates_1to1_zh-TW.pdf'
def m(x):return float(x)*K
class Page(Guide):
 def __init__(self,path):
  super().__init__(path,{'paper':1})
  self.c.setTitle('不可視之手 | UH02H 原尺寸定位與比對圖')
  self.c.setSubject('A4 橫式，以 100% 原尺寸輸出，先用尺檢查橫向及直向比例')
  self.c.setViewerPreference('PrintScaling','None')
  self.results=[]
 def txt(self,x,y,s,sz=9,col=ink,bold=False,w=None,align='l'):
  return self.text(m(x),m(y),s,sz,col,'JB' if bold else 'J',align,None if w is None else m(w))
 def note(self,x,y,w,s,size=9.4,lines=5,col=body):
  return self.para(m(x),m(y),m(w),s,size,1.52*size,col,limit=lines)
 def ln(self,p,q,c=mut,sw=.55,dash=False):self.line(*[m(f) for f in (*p,*q)],c,sw,(4,3) if dash else None)
 def ring(self,p,r,c=ink,sw=.68,fill=None):self.dot(m(p[0]),m(p[1]),m(r),fill,c,sw)
 def arr(self,p,q,c=blue,both=False,sw=.72):self.arrow(*[m(f) for f in (*p,*q)],c,sw,4.7,both)
 def box(self,x,y,u,v,c=faint,stroke=None,sw=.58,rad=0):self.rect(m(x),m(y),m(u),m(v),c,m(rad),stroke,sw)
 def pl(self,p,c=mut,sw=.65,fill=None,close=True):self.poly(np.array(p)*K,fill=fill,stroke=c,sw=sw,close=close)
 def cross(self,x,y,r=2,col=ink,sw=.45):
  self.ln([x-r,y],[x+r,y],col,sw);self.ln([x,y-r],[x,y+r],col,sw)
 def start(self,code,title,sub,acc=sea):
  if self.n:self.c.showPage()
  self.n+=1;self.id=code;self.accent=acc
  self.c.bookmarkPage(code);self.c.addOutlineEntry(code+'   '+title,code)
  self.logo(m(11),m(9),1.02,acc)
  self.txt(24,8.9,title,15.6,ink,True,144)
  self.txt(24,16.65,sub,9.2,mut,False,146)
  self.txt(285,9.1,code+'    /    UH02H    /    A4     1 : 1',11,acc,True,95,'r')
  self.txt(285,16.6,'使用實際尺寸 100% 列印，關閉縮放及符合頁面。',9,ink,False,98,'r')
  self.ln([11,23],[286,23],edge);self.ln([11,23],[33,23],acc,1.65)
  self.ln([11,189.5],[286,189.5],edge)
  self.txt(11,193.5,'不可視之手   /   尺寸單位 mm   /   紙張非量規，精密配合需用實物。',8.8,mut,True,122)
  self.txt(137,193.5,'先量兩端刻線間距',8.6,mut,False,35)
  self.txt(237,190.4,'100 mm',8.3,ink,True,24,'c')
  self.ln([186,196],[286,196],ink,.78)
  for z in range(11):
   self.ln([186+10*z,196-(2.4 if not z%5 else 1.2)],[186+10*z,196+(2.4 if not z%5 else 1.2)],ink,.68)
  self.vcal()
 def vcal(self):
  self.ln([13,74],[13,124],mut,.6)
  for p in [74,124]:self.ln([11,p],[15,p],ink,.68)
  self.txt(13,125.1,'50',8.2,mut,True,10,'c')
 def solid(self,loops,func,col,sw=.6,fill=None):
  c=self.c;p=c.beginPath()
  for loop in loops:
   if len(loop)<3:continue
   for i,pt in enumerate(loop):
    x,y=func(pt);(p.moveTo if i==0 else p.lineTo)(m(x),H-m(y))
   p.close()
  c.setLineWidth(sw);c.setStrokeColor(cval(col));c.setFillColor(cval(fill or white))
  c.drawPath(p,stroke=1,fill=int(bool(fill)),fillMode=0)
 def hd(self,x0,x1,y,y0,label,col=blue):
  for x in (x0,x1):self.ln([x,y0],[x,y+np.sign(y-y0)*1.6],col,.5)
  self.arr([x0,y],[x1,y],col,True)
  self.txt((x0+x1)*.5,y-5.1,label,8.8,col,True,max(x1-x0+21,18),'c')
 def vd(self,y0,y1,x,x0,label,col=blue):
  for y in (y0,y1):self.ln([x0,y],[x+np.sign(x-x0)*1.7,y],col,.48)
  self.arr([x,y0],[x,y1],col,True)
  w=fontw(label,8.8,'JB')/K
  self.box(x-w*.5-1,(y0+y1)*.5-2.4,w+2,5,white)
  self.txt(x,(y0+y1)*.5-1.7,label,8.8,col,True,w+1,'c')
 def hdg(self,x,y,s,width,col=None):
  self.txt(x,y,s,11.1,col or self.accent,True,width)
 def reg(self,center,ids='AB'):
  for ix in ids:
   xoff={'A':40,'B':60,'C':80}[ix]
   for side,n in [(110,'左'),(-110,'右')]:
    x,y=148.5-side,center-xoff
    self.cross(x,y,4,deeps,.68);self.ring((x,y),2.25,deeps,.6)
    self.txt(x+6,y-2,ix+n,8.5,deeps,True,13)
 def base(self):
  self.start('P01','底座與桌緣定位','雙臂共用此圖。由上往下看，面向桌面時左手邊為 +Y。先核對底部幾何。')
  O=148.5;Y=111
  def xy(p):return O-p[0],Y-p[1]
  a=read(M/'desk.json')
  self.ln([21,Y],[279,Y],blue,.58,True)
  self.ln([O,31],[O,182],blue,.6,True)
  outline=curves('outline_F')['F00']
  assert outline==curves('outline_L')['L00']
  self.solid([max(outline,key=len)],xy,mut,.68,'F6FAFA')
  self.solid(curves('foot')['F00'],xy,ink,.69,'E8F1F4')
  self.ln([86,Y],[210,Y],blue,.6,True)
  self.ln([O,74],[O,158],blue,.63,True)
  self.ring([O,Y],5,sea,.85,white);self.cross(O,Y,8,sea,.83)
  self.txt(O+2.5,Y-12,'J1',11,sea,True)
  for i,s in enumerate([1,-1]):
   x=O-s*a['clamp_contact'][1];y=Y-a['clamp_contact'][0]
   self.box(x-7.5,y-9,15,18,sand,rus,.81)
   self.cross(x,y,3,rus,.7)
   self.txt(x,y+4,'夾 '+str(i+1),8.5,rus,True,12,'c')
  self.hd(O-32.75,O+32.75,167.7,161,'65.50',rus)
  self.vd(Y,Y+65,219,206,'65.00')
  self.vd(Y+40,Y+65,78,104,'25.00',rus)
  self.ln([18,176],[282,176],ink,1.6);self.txt(18,179.3,'桌緣   X = -65',9,ink,True)
  self.txt(282,179.3,'先標記，再移走紙張安裝',8.9,rus,True,None,'r')
  self.arr([O,72],[O,32],sea,False,1.3);self.txt(O+5,32,'+X  桌內',10,sea,True)
  self.arr([O-4,73.5],[89,73.5],sea,False,1.2);self.txt(90,67.5,'+Y  左側',9.8,sea,True)
  self.reg(Y,'ABC')
  self.txt(O,26.6,'對位十字左右間距 220 mm，上下間距 20 mm',9.2,mut,True,133,'c')
  self.hdg(20,83,'01　轉印基準',56)
  self.note(20,91,55,'桌緣對黑線，將中心、軸線與前方六個十字位置轉到桌面。勿將紙壓在底座或桌夾下面。',9.25,4)
  self.hdg(20,119,'02　兩臂分開',53)
  self.note(20,127,51,'L 置於 F 左方。中心相距 500 mm，兩個 +X 方向平行，兩軸距桌緣都為 65 mm。',9.25,4)
  self.hdg(233,83,'03　夾點',50,rus)
  self.note(233,91,51,'橘色為每側 15 × 18 mm 壓頭的投影，中心距桌緣 25 mm。已按 24 mm 厚桌板估算。',9.25,4)
  self.hdg(233,121,'04　配對圖紙',51)
  self.note(233,129,51,'一般方件用 P02 至 P04 的 A、B。試重塊用 P08 至 P10 的 B、C。一次只選一組。',9.25,4)
  self.txt(O,183,'外框為 F00、L00 投影，灰色為底部防滑肋的截面。',8.4,mut,False,128,'c')
  self.results.append(dict(sheet=self.id,j1=[O,Y],x_edge=176,within_page_scale=1.,datum='X=40,60 and Y=+/-110 mm'))
 def targets(self,idx,key):
  trial=read(A/'reach/trial_torque.json')[key]['metrics'];R0=int(trial['tip_pick'][0])
  label='起始驗收' if idx==2 else '進階距離'
  self.start(f'P0{idx}','桌面取放   R'+str(R0)+'    /    '+label,'對齊 P01 的 A 與 B 十字。物體寬 40、徑向深 30、高 34 mm，指尖 Z9，俯角 90°。',vio)
  center=220
  self.reg(center)
  def xy(t):return np.r_[148.5-t[1],center-t[0]]
  p=[xy(t) for t in trial['object_centres']]
  q=csvread(A/'reach'/(key+'.csv'))
  G=rr((0,1,0),(1,0,0))@T(0,0,WRIST_TO_FRAME)
  r1=next(r for r in q if float(r['stage'])==4)
  r2=next(r for r in q if float(r['stage'])==10)
  for y0,y1 in [(64,112),(123,136)]:self.ln([148.5,y0],[148.5,y1],mut,.56,True)
  self.txt(154,28,'+X',10,sea,True)
  self.arr([148.5,52],[148.5,29],sea,False,1.05)
  self.box(139.5,68,18,45,None,'ACB9C1',.53)
  for i in range(1,7):self.ln([139.5,67+i*5],[157.5,74+i*5],edge,.42)
  self.txt(148.5,115.4,'X = 107',8,mut,False,None,'c')
  corners=[]
  for i,(row,c,name,sign) in enumerate(zip((r1,r2),(sea,vio),('起點　取','終點　放'),(-1,1))):
   tr=fk([float(row['J'+str(j)]) for j in range(1,6)])[5]@G@trial['object_to_G']
   assert np.allclose(tr[:3,3],trial['object_centres'][i],atol=.00001)
   def pos(x,y):return xy(tr@np.array([x,y,0.,1.]))
   coords=np.array([pos(j,k) for j,k in ((-20,-15),(20,-15),(20,15),(-20,15))])
   lengths=np.linalg.norm(np.roll(coords,-1,axis=0)-coords,axis=1)
   np.testing.assert_allclose(lengths,[40,30,40,30],atol=.00001)
   assert coords.min(0)[0]>18. and coords.max(0)[0]<287 and coords.min(0)[1]>26
   corners.append(coords.tolist())
   self.pl(coords,c,1.05,ice if i==0 else lav)
   for a0 in [-31,31]:self.ln(pos(a0,-11),pos(a0,11),rus,1.05,True)
   self.ln(pos(-31,0),pos(31,0),c,.52,True)
   self.ln(pos(0,-20),pos(0,20),c,.56,True)
   x,y=p[i];self.cross(x,y,4.3,c,.72);self.ring((x,y),1.3,c,.72)
   tx=220 if i==0 else 77
   self.txt(tx,107,name,13.5,c,True,76,'c')
   co=trial['object_centres'][i]
   self.txt(tx,116.7,f'X {co[0]:.2f}    Y {co[1]:+.2f}',9.9,ink,True,89,'c')
   self.txt(tx,124.2,'J1 = +28°' if i==0 else 'J1 = -28°',9.1,mut,True,80,'c')
  self.arr((190,53),(108,53),vio,False,1.1)
  self.txt(148.5,55.4,'兩中心相距 '+short(trial['location_span'])+' mm',9.35,vio,True,79,'c')
  self.ln((26,136),(271,136),edge)
  self.txt(148.5,140,'實線為目標物底面，橘虛線為 62 mm 開爪的中心截線。灰框標示假想隔板，空桌方案須移除路徑上所有障礙物。',9.1,ink,False,238,'c')
  self.txt(148.5,149,'先標出兩個方框與中心，再移走圖紙。低位空跑後逐級試載。兩個方框的方向不同，放下前核對旋角。',9.1,ink,False,238,'c')
  self.txt(148.5,168,'對齊 P01，十字距離應為 220 × 20 mm',9.2,mut,True,148,'c')
  self.txt(148.5,182.1,key+'    /    J1 中心在 A 線下方 40 mm',8.8,mut,False,None,'c')
  self.results.append(dict(sheet=self.id,trial=key,centres_mm=np.array(p).tolist(),corners_mm=corners,expected_sizes_mm=[40,30],datum_center=[148.5,center]))
 def masses(self,idx,key):
  trial=read(A/'reach/trial_torque.json')[key]['metrics']
  R0=int(trial['tip_pick'][0]);label='初次試重' if R0==160 else '進階距離'
  meta=read(A/'blocks/report.json')['cases']['block_'+str(R0)]
  self.start(f'P{idx:02d}',f'B1、B2 試重塊   R{R0}    /    '+label,'對齊 P01 的 B、C 四個十字。凹槽朝上，夾寬 40、深 64、高 34 mm，指尖 Z9，俯角 90°。',rus)
  center=234
  self.reg(center,'BC')
  def xy(t):return np.r_[148.5-t[1],center-t[0]]
  p=[xy(t) for t in meta['centres_mm']]
  q=csvread(A/'reach'/(key+'.csv'))
  G=rr((0,1,0),(1,0,0))@T(0,0,WRIST_TO_FRAME)
  rr0=[next(r for r in q if float(r['stage'])==j) for j in [4,10]]
  self.ln([148.5,74],[148.5,133],mut,.53,True)
  self.txt(154,28,'+X',10,sea,True)
  self.arr([148.5,51],[148.5,29],sea,False,1.05)
  self.box(139.5,82,18,45,None,'ACB9C1',.53)
  for i in range(1,7):self.ln([139.5,81+i*5],[157.5,88+i*5],edge,.42)
  self.txt(148.5,130,'X = 107',8,mut,False,None,'c')
  self.arr((180,60),(117,60),vio,False,1.1)
  self.txt(148.5,62.9,'中心距 '+short(trial['location_span'])+' mm',9.4,vio,True,64,'c')
  corners=[]
  for i,(row,c,name) in enumerate(zip(rr0,(sea,vio),('起點　取','終點　放'))):
   tr=fk([float(row['J'+str(j)]) for j in range(1,6)])[5]@G@trial['object_to_G']
   assert np.allclose(tr[:3,3],meta['centres_mm'][i],atol=.00001)
   def pos(x,y):return xy(tr@np.array([x,y,0.,1.]))
   coords=np.array([pos(j,k) for j,k in ((-20,-32),(20,-32),(20,32),(-20,32))])
   lengths=np.linalg.norm(np.roll(coords,-1,axis=0)-coords,axis=1)
   np.testing.assert_allclose(lengths,[40,64,40,64],atol=.00001)
   assert coords.min(0)[0]>18. and coords.max(0)[0]<287 and coords.min(0)[1]>26
   corners.append(coords.tolist())
   self.pl(coords,c,1.05,ice if i==0 else lav)
   for a0 in [-31,31]:self.ln(pos(a0,-12.9),pos(a0,12.9),rus,1.35,True)
   for sig in [-1,1]:
    self.ln(pos(0,sig*17.5),pos(0,sig*30.5),c,1.45)
    self.ln(pos(11.1*sig,0),pos(18.5*sig,0),c,1.45)
    self.ln(pos(sig*20,-12.9),pos(sig*20,12.9),c,2.5)
   self.ln(pos(-31,0),pos(31,0),c,.52,True)
   self.ln(pos(0,-36),pos(0,36),c,.56,True)
   x,y=p[i];self.cross(x,y,4.3,c,.72);self.ring((x,y),1.3,c,.72)
   tx=224 if i==0 else 73
   self.txt(tx,135.6,name,12.1,c,True,76,'c')
   co=meta['centres_mm'][i]
   self.txt(tx,142.4,f'X {co[0]:.2f}    Y {co[1]:+.2f}',9.9,ink,True,89,'c')
   self.txt(tx,149.1,'J1 = +28°' if i==0 else 'J1 = -28°',9.1,mut,True,80,'c')
  self.ln((26,157),(271,157),edge)
  self.txt(148.5,160.4,'外框為兩款最大投影。粗線標出夾面，橘虛線表示張開 62 mm。灰框是假想隔板，空桌方案需移除路徑上所有障礙物。',9.1,ink,False,251,'c')
  self.txt(148.5,171.7,'本頁對準 B、C 十字。左右間距 220 mm，上下間距 20 mm。',9.45,rus,True,154,'c')
  self.txt(148.5,180.2,'標好中心和外框即移走紙張。先空跑，再由 B1 開始。每次僅擺一件，須先秤重。',9.05,mut,False,180,'c')
  self.results.append(dict(sheet=self.id,trial=key,blocks=['B1','B2'],centres_mm=np.array(p).tolist(),corners_mm=corners,expected_sizes_mm=[40,64],datum_center=[148.5,center]))
 def fit(self):
  self.start('P05','夾爪與安裝介面比對','先用尺核對兩條校正線。外形只用於找差異，孔徑、弧面和軸向尺寸必須另量。',blue)
  ox,oy=89.,77.
  self.hdg(20,27,'F60　導向框與夾爪中心',130)
  self.solid(curves('frame')['F60'],lambda p:(ox+p[0],oy-p[1]),mut,.68,pale)
  self.ln((ox-68,oy),(ox+68,oy),mut,.42,True);self.ln((ox,36),(ox,103),mut,.42,True)
  for x,y in ((0,0),(0,18),(0,-18),(-10.25,29),(10.25,29),(10.25,8.3)):self.cross(ox+x,oy-y,3,ink,.52)
  for dy in [-16,16]:
   self.ln((ox-62.5,oy+dy),(ox+62.5,oy+dy),rus,.92,True)
  self.vd(oy-16,oy+16,162,153,'32',rus)
  self.hd(ox-64,ox+64,111,101,'128.00')
  self.txt(35,116,'橘虛線為兩軸中心。外框按 F60 正投影，局部孔位只顯示穿透部分。',8.45,mut,False,129)
  self.hdg(20,128,'Ø6 × 125　兩支光軸',131)
  for j in [0,1]:
   x=26.5;y=142.+32*j
   self.box(x,y-3,125,6,faint,ink,.76)
   self.ln((x-3,y),(x+128,y),rus,.5,True)
   self.cross(x,y,1.8);self.cross(x+125,y,1.8)
  self.hd(26.5,151.5,160,146,'125.00')
  self.vd(142,174,162,152.5,'32',rus)
  self.txt(90,181,'置於平面比長度和外徑，保留兩端原長。中心距 32 mm。',8.9,mut,True,138,'c')
  self.ln([173,28],[173,183],edge)
  self.hdg(179,27,'PCB　控制板平面',56)
  self.hdg(241,27,'H　輸出舵盤',43)
  def board(p):return 207.+p[0]-3.87,56.-p[1]
  self.solid(curves('board')['FPCB_board'],board,sea,.62,ice)
  for x in [6.37,22.87]:
   for y in [-10.5,10.5]:self.cross(*board([x,y]),2.5)
  self.hd(186,228,77,69,'42')
  self.vd(43.5,68.5,180,185,'25')
  self.hd(209.5,226,38,44,'16.50',sea)
  self.vd(45.5,66.5,234,229,'21',sea)
  # The installed horn is at a nonzero gear phase. Rotate into a convenient four-hole datum.
  horn=curves('horn')['F6horn']
  small=[np.asarray(z) for z in horn if np.linalg.norm(np.mean(z[:-1],axis=0))>5.]
  angle=np.arctan2(*np.mean(small[0][:-1],axis=0)[::-1])
  s,c=np.sin(angle),np.cos(angle)
  self.solid(horn,lambda p:(260+c*p[0]+s*p[1],56+s*p[0]-c*p[1]),blue,.72,sky)
  self.ring([260,56],7,mut,.41)
  for dx,dy in [(0,0),(7,0),(-7,0),(0,7),(0,-7)]:self.cross(260+dx,56+dy,2,ink,.49)
  self.hd(250,270,76,67,'Ø20')
  self.txt(260,36,'四孔圓 Ø14',9.2,blue,True,40,'c')
  self.note(179,83,105,'孔距與相對位置依模型。板上孔徑暫採 Ø2.50。舵盤可自由轉向比對，另量盤高、孔口及 PCD。',9.3,3)
  self.hdg(179,103,'MF106　法蘭朝外',102)
  for j in [0,1]:
   cx=191+j*22;cy=123
   self.ring((cx,cy),5.6,rus,.6,sand);self.ring((cx,cy),5,mut,.64,edge);self.ring((cx,cy),3,ink,.7,white)
   self.cross(cx,cy,8)
  self.box(234,120,11.2,.6,sand,rus,.52)
  self.box(234.6,120.6,10,2.4,pale,ink,.5)
  self.vd(120,123,253,246,'3')
  self.txt(261,120,'側面',8.5,body,True)
  self.txt(179,135,'內徑 6　外徑 10　總寬 3 mm',10,ink,True)
  self.note(179,143,103,'法蘭外徑暫採 11.2，厚度 0.6 mm。實際請用卡尺分別量兩顆，另測內圈可壓面，勿靠標號判斷。',9.2,3)
  for y0,lab in [(162,'法蘭外徑'),(175,'法蘭厚度')]:
   self.txt(179,y0,lab,9.3,body,True)
   for x0,v in [(203,'A'),(242,'B')]:
    self.txt(x0,y0,v,9.3,body,True)
    self.ln((x0+5,y0+4),(x0+33,y0+4),mut,.56)
  self.results.append(dict(sheet=self.id,frame_mm=128,rod_mm=[125,6],pitch_mm=32,pcb_mm=[42,25],horn_nominal_mm=20,pcd_mm=14))
 def wire(self):
  self.start('P06','BUS 線長與線彎比對','以兩端離開硬護套的出線點為準。將可彎段輕放在尺上，不拉伸，也不把插頭算入。',sea)
  rows=csvread(S/'BUS_lengths.csv');orgx=40
  self.hdg(21,28,'柔軟段參照尺　0 至 150 mm',160)
  for i in range(151):
   n=4 if i%10==0 else 2.8 if i%5==0 else 1.4
   self.ln((orgx+i,45),(orgx+i,45-n),ink,.52)
   if not i%10:self.txt(orgx+i,36.2,str(i),8.1,mut,True,10,'c')
  self.ln((orgx,45),(orgx+150,45),ink,.74)
  for i,k in enumerate([0,1,2,3,4,5,11]):
   r=rows[k];id0=r['代碼']
   label=id0 if k in (5,11) else 'L/F '+id0[1:]
   y=54+13*i
   self.txt(21,y-2.2,label,9.2,ink,True,17)
   x=orgx
   for col,key in zip((sky,ice,sand,lav),('前彎','直槽含過渡','後彎','尾段')):
    n=float(r[key])
    if not n:continue
    self.box(x,y-3.6,n,7.2,col,mut,.53)
    if key=='尾段':
     self.txt(x+n/2,y-1.6,'*',8.6,vio,True,None,'c')
    else:self.txt(x+n/2,y-1.6,str(n),8.55,body,True,n-.8,'c')
    x+=n
   assert abs(x-orgx-150)<1.e-5
  for i,(col,lab) in enumerate(zip((sky,ice,sand,lav),('前彎','直槽含過渡','後彎','* 尾段 2.7 mm'))):
   x=22+43*i;self.box(x,143,5.5,3.7,col,mut,.5);self.txt(x+8,143,lab,8.7,body,True,34)
  self.hdg(21,155,'34 段　J3 到 J4 最先量',162,rus)
  self.note(21,163,168,'兩臂參考均為 150 mm 軟線。單獨縮短的幾何試算約需 145.6 mm。若實際較短，先確認兩端出口、彎曲與允許行程。不能靠拉直活動彎或讓接頭受力補足。',9.8,4)
  self.ln([201,28],[201,183],edge)
  self.hdg(209,28,'中心線彎曲半徑比對',74)
  for i,(name,R0,d0,col) in enumerate([('BUS',6.5,3.2,rus),('CAM',14.5,4.,blue)]):
   x=236;y=54+51*i
   a=np.linspace(0.,np.pi,121)
   f=lambda r:[[x+r,y+9]]+np.column_stack((x+r*np.cos(a),y-r*np.sin(a))).tolist()+[[x-r,y+9]]
   self.pl(f(R0+d0/2)+f(R0-d0/2)[::-1],col,.48,sand if not i else sky)
   arc=f(R0)
   for ix in range(1,119,8):self.pl(arc[ix:ix+5],col,.59,close=False)
   self.cross(x,y,1.8,ink,.53);self.arr((x,y),(x,y-R0),col,False,.6)
   self.txt(257,y-9,name,10.2,col,True)
   self.txt(257,y-3,'R '+fn(R0),9.4,ink,True)
   self.txt(257,y+3,'Ø '+fn(d0),9.4,ink,True)
  self.note(209,124,74,'圖為路徑模型的彎曲量級示例。各線規允許的動態半徑需另查，請勿把實線硬彎成圖中形狀。',9.4,5)
  self.note(209,155,74,'相機槽預留 Ø4 mm。腕端與 F13 需滑移，組裝時保留活動餘量。',9.4,4,blue)
  self.results.append(dict(sheet=self.id,bus_lengths_mm=[150]*7,wire_radii_reference_mm=[6.5,14.5]))
 def opening(self):
  self.start('P07','夾指平行與開度比對','以模型中心為基準。斷電且托穩後比對前端面和左右距離，紙張及量具須在試動前移除。',rus)
  self.hdg(20,28,'40 mm 時夾指的側面輪廓',114)
  x=79;y=128
  for p in curves('profile').values():self.solid(p,lambda z:(x+z[0],y-z[1]),rus,.69,sand)
  for a,b in [(43,67.5),(74,109),(117.2,137)]:self.ln((x,a),(x,b),mut,.61,True)
  self.hd(x-20,x+20,41,49.5,'40')
  self.vd(y-78.5,y,x+47,x+37,'78.50',mut)
  for v in (10,32):
   self.arr((x-20,y-78.5+v),(x+20,y-78.5+v),blue,True)
  self.txt(x,69,'兩處量開度',9.2,blue,True,37,'c')
  self.txt(x,112,'中心線',9.1,ink,True,37,'c')
  self.note(21,142,109,'量夾面前、後兩處的開口。左右面各量到中心線，檢查兩指是否對稱。另量反向回到同一開度的差值。',9.4,4)
  self.txt(21,166,'前端開度',9,ink,True);self.txt(74,166,'後段開度',9,ink,True)
  self.txt(21,178,'中心偏移',9,ink,True);self.txt(74,178,'往返差值',9,ink,True)
  for xx in [39,92]:
   for yy in [170,182]:self.ln((xx,yy),(xx+29,yy),mut,.53)
  self.ln([141,28],[141,183],edge)
  self.hdg(148,28,'五點開度與裝配工具寬度',130)
  self.note(148,37,134,'各橫線的兩側短刻線間為標示的總開口。實際校正可縮短，請用卡尺讀取。T74 和 T82 的精度應以列印件實量為準。',9.2,3)
  c=230.
  self.ln((c,57),(c,169),mut,.59,True)
  for j,(lbl,mm0) in enumerate(zip(['點 1','點 2','點 3','點 4','點 5','T74','T82'],[2,22,42,62,82,74,82])):
   y0=63+j*15.8
   co=sea if j<5 else rus
   self.txt(149,y0-2,lbl,9.6,co,True,17)
   self.txt(166,y0-2,str(mm0)+' mm',9.6,ink,True,18)
   self.ln((c-mm0/2,y0),(c+mm0/2,y0),co,.75)
   for sign in [-1,1]:
    xx=c+sign*mm0/2
    self.ln((xx,y0-4.65),(xx,y0+4.65),co,.98)
   if j==4:self.ln((148,y0+8),(282,y0+8),edge,.55)
  self.note(148,170,135,'T74 用於上下合裝及定位銷，T82 用於張開和齒輪相位。兩者均須移除，不能代替實際軟限位。',9.3,3,rus)
  self.results.append(dict(sheet=self.id,reference_widths_mm=[2,22,42,62,82,74,82],profile='40 mm',origin=[x,y]))
 def witness(self):
  self.start('P11','斷電試驗    T90 底座與夾口比對','試件未裝入時先比對尺寸。紙張不可夾在治具和舵盤之間。',vio)
  self.txt(21,30,'俯視　/　T90 外框 123 × 60',11.6,ink,True,128)
  # +x to the right, bench +z toward the front of the base.
  ax=44.;az=77.
  self.box(ax-20,az-36,123,60,faint,ink,.75,4.)
  self.box(ax+25,az-12.5,73,35,pale,blue)
  self.box(ax+37,az-7.8,49,25.3,faint,blue)
  self.box(ax-18,az-32,36,6,ice,sea)
  self.box(ax-18,az-4.55,36,5.55,ice,sea)
  self.box(ax-9,az-22.5,18,15,sand,rus)
  self.cross(ax,az-15,3.,rus)
  self.ring((ax,az-15),8,rus,.6)
  self.ln([ax+9,az-15],[ax+19,az-15],rus,.55)
  self.txt(ax+20,az-16.9,'固定端',8.6,rus,True,23)
  self.txt(ax+62,az+2.5,'下方托台',9.6,blue,True,38,'c')
  self.ln((ax-20,106.6),(ax+103,106.6),mut,.63)
  for xx in [ax-20,ax+103]:self.ln((xx,104.8),(xx,108.4),mut)
  self.txt(ax+41.5,108.5,'123 mm    /    正面朝自己',9.2,mut,True,70,'c')
  self.txt(21,119,'俯視　/　檢查木工夾壓墊',10.8,sea,True,125)
  self.box(29,132,18,15,sand,rus);self.cross(38,139.5,2,rus)
  self.ring((67,139.5),8,blue,.7,sky);self.cross(67,139.5,2,blue)
  self.ring((99,139.5),10,sea,.8,ice);self.cross(99,139.5,2,sea)
  for i in range(4):
   a=i*np.pi/2;self.ring((99+7*np.cos(a),139.5+7*np.sin(a)),1.25,sea,.5,white)
  self.ring((99,139.5),3.15/2,sea,.5,white)
  self.ring((129,139.5),3.03,vio,.65,lav)
  self.cross(129,139.5,4.4,vio,.38)
  self.ring((129,139.5),1.39,vio,.45,lav)
  for xx,title in zip((38,67,99,129),('下 18 × 15','上 Ø16','舵盤 Ø20','導柱 Ø2.78')):
   self.txt(xx,153,title,8.65,body,True,29,'c')
  self.note(21,163,126,'夾墊壓在實體面上。若夾身碰到 T90、舵盤背面花鍵頂住座體，或中心導柱不能自由入孔，就停用此工具。實際型號可能不同。',9.15,4)
  self.ln([154,30],[154,182],edge)
  self.txt(162,30,'正視　/　右側為試重塊',11.6,ink,True,121)
  x=185.;y=73.
  self.box(x-20,y+31.5,123,2.2,pale,ink)
  self.box(x-18,y+14.5,36,17,pale,blue)
  self.box(x-18,y-14.5,36,29,ice,sea)
  self.ring((x,y),10,sea,.55,white)
  self.box(x+25,y+26.7,73,4.8,pale,blue)
  self.box(x+8,y-5.2,21,10.4,lav,vio)
  self.ring((x,y),12.7,vio,.6,lav)
  self.cross(x,y,2.4,vio)
  self.box(x+24.7,y-20.2,70.6,40.4,lav,vio,.69,2.1)
  self.box(x+28,y-16.6,64,34,sand,rus,.67)
  self.cross(x+60,y+.4,3,rus)
  self.txt(x+60,y-10,'B1 或 B2',9.7,rus,True,51,'c')
  self.txt(x+60,y+6.0,'64 × 34',9.15,rus,True,51,'c')
  self.ln([x,43],[x+60,43],vio,.8)
  for xx in (x,x+60):self.ln([xx,41.4],[xx,47],vio,.65)
  self.txt(x+30,37,'力臂 60 mm',9.25,vio,True,48,'c')
  self.ln([163,y-14.5],[163,y+14.5],sea,.68)
  self.ln([162,y-14.5],[166,y-14.5],sea);self.ln([162,y+14.5],[166,y+14.5],sea)
  self.ln([x+85,y+20.2],[x+85,y+26.7],rus,.85)
  self.txt(x+81,y+21.3,'6.5',8.5,rus,True,11,'r')
  self.note(162,112.8,122,'上下夾口 29 mm。圖中為水平起始位置，右下間隙名義 6.5 mm。用照片比對擺臂是否滑落，請勿將尺或手伸到試臂下方。',9.3,4)
  self.txt(162,138,'測試後分開存放 S90',10.8,vio,True,124)
  self.note(162,146,122,'只作斷電試件觀察，沒有實物扭矩校正。先試空框，再分別放入 B1 與 B2，逐次卸載檢查。試件的壓痕與滑移情形填入 Fit_Check.html 的 03 B。正式 F61 須另外檢查。',9.45,5)
  self.results.append(dict(sheet=self.id,station_width=123,clamping_mm=29,lever_mm=60,level_clearance_mm=6.5))
def run():
 file=D/OUTNAME
 g=Page(file)
 g.base()
 for i,key in enumerate(('near_160','table_180','table_190'),2):g.targets(i,key)
 g.fit();g.wire();g.opening()
 for i,key in enumerate(('near_160','table_180','table_190'),8):g.masses(i,key)
 g.witness()
 g.finish()
 r=PdfReader(file)
 assert len(r.pages)==len(g.results)
 assert str(r.trailer['/Root']['/ViewerPreferences']['/PrintScaling'])=='/None'
 assert all(abs(float(p.mediabox.width)/K-297)<.00005 and abs(float(p.mediabox.height)/K-210)<.00005 for p in r.pages)
 check=read(D/'guidecheck.json')
 if '--preview' not in sys.argv:
  assert not check['errors'] and not check['glyphs']
  shutil.copyfile(file,OUTNAME)
  publish_pdf(file,'UnseenHand_UH02H_'+OUTNAME)
  (C/'sections/template_check.json').write_text(json.dumps(dict(page_size=[297,210],print_scaling='None',units='mm',origin='top left',pages=g.results),indent=1),encoding='utf8')
if __name__=='__main__':run()
