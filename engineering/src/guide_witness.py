"""Distributed torque transfer and optional off-motor witness trial."""
from guidebase import *
share=A/'grip/sharing'
def sensitivity(g):
 g.page('sharing','D','四柱都入孔，仍要留意哪一柱先接觸','P02 平桌低位，指面摩擦假設 0.45、滑座摩擦假設 0.12。圖表為 Ø2.25 標準柱。試裝表 03 A 可比較 VE 和 VF。','03_analysis/grip/sharing/pin_comparison.json    /    src/sharing.py    /    src/alt_sharing.py    /    Fit_Check.html')
 data=read(share/'close_0.27.json');coarser=read(share/'close_0.34.json')
 def at(code,d,source=data):return next(p for p in source['summary'] if p['relative_play_um']==d and p['case']==code)
 w=376;x=L+w+22;rw=R-x
 g.h(L,116,'平桌 100 g　/　閉合方向的最小倍率',w,ink,12.6)
 left=L+32;right=L+w-9
 X=lambda t:left+(right-left)*t/20.
 Y=lambda b:307.-(b-.30)*85.
 for t in (.5,1.,1.5,2.):
  g.line(left,Y(t),right,Y(t),edge if t!=1. else red,.64 if t!=1. else .97,(3,2) if t==1. else None)
  g.text(left-7,Y(t)-5,f'{t:.1f}',9.3,mut if t!=1. else red,'M','r')
 for t in [0,5,10,15,20]:
  g.text(X(t),310,str(t),9.4,mut,'M','c')
 for z,col in [(coarser,blue),(data,rus)]:
  points=[(X(d),Y(at('ref',d,z)['min_root_factor'])) for d in [0,1,2,3,5,8,10,15,20]]
  for p,q in zip(points,points[1:]):g.line(*p,*q,col,1.45)
  for p in points:g.dot(*p,2.25,col)
 g.text((left+right)/2,328,'柱與孔接觸先後的差距（微米）',9.8,mut,'J','c')
 for j,(color0,txt) in enumerate([(rus,'0.27 mm 網格'),(blue,'0.34 mm 網格')]):
  xx=L+50+j*156;g.line(xx,356,xx+19,356,color0,2.05);g.text(xx+25,350,txt,9.8,body,'J')
 g.para(L,381,w,'每個網格和方向比較 5,373 組情境。以半徑 7 mm 處的切向間隙差和九個受力齒位估算。比較一柱先承力、相鄰兩柱、對向兩柱、一柱較晚及逐柱變化。',10.3,16,limit=4)
 g.h(x,116,'柱根局部倍率　/　0.27 mm 網格',rw,ink,12.6)
 rows=[]
 for t in [0,2,5,8,10,15,30]:
  p=at('ref',t)
  rows.append([str(t),pct(p['peak_share'],0),*[fnum(at(k,t)['min_root_factor']) for k in ('B1','ref','B2')]])
 g.table(x,145,[64,87,63,70,rw-284],['差距 μm','單柱最高','B1','100 g','B2'],rows,21.5,10.15,'ccccc',high=[0,3])
 g.para(x,334,rw,'第二欄是 100 g 各情境中的最大單柱分攤。其餘各欄取該重量的最小倍率。小於 1 代表局部超出材料篩選值。B1、B2 對應試重塊切片重量。',10.35,16,limit=4)
 g.para(x,393,rw,'有別於前頁固定分攤的邊界條件，此處由接觸柔度求分力。未計螺絲預壓、舵盤端面摩擦、螺紋與塑性變形，結果不能當作製造公差。',10.35,16,limit=4)
 g.band(L,459,B,80,'先查配合，勿用肉眼判斷分攤比例','即使換用 VE 或 VF，8 µm 差距的閉合例仍出現低於 1 的情境。先做 Q08，核對端面、相位和螺絲牙深。下頁 S90 僅對應標準柱。若有異常先卸載，勿增加電流或鎖緊力補償。','error',10.4)
 g.see('witness',R-12,515,'看斷電檢查工具')
def witness(g):
 g.page('witness','D','選用工具    在裝上馬達前檢查傳動柱','另開 05_bambu/bench 的專案。第一盤 T90、兩片 T91、T92，第二盤為獨立齒輪試件 S90。試件與主檔 F61 同形同設定，測過即分開收存。','05_bambu/bench/    /    04_cad/bench/Reference.step    /    Templates_1to1_zh-TW.pdf   P11    /    Fit_Check.html   03 B')
 w=388;x=L+w+20;rw=R-x
 g.fig('witness',L,115,w,267,faint,6,cover=True)
 g.caption(L,389,w,'深藍 T90　綠色 T91　紫色 T92　黃色試重塊　灰色為夾具示意',9.4)
 g.fig('wcenter',x,115,177,131,faint,5,pad=4)
 g.fig('wclamp',x+185,115,rw-185,131,faint,5,pad=2)
 g.fact(x,260,rw,'01　先在平整桌面上固定','將 T91B 放到 T90 左端兩條墊面。舵盤輸出面朝前，放入凹口。合上 T91A。後方兩平面相貼，前緣要能限制舵盤向外滑動。',10.3,sea)
 g.fact(x,344,rw,'02　從左邊套入一把木工夾','固定端在下，壓在下片槽底，螺桿端由上方壓住上片中央。只夾兩片 T91，不把桌板夾入。底座需放穩，舵盤不打滑，試件仍可拆出。',10.3,sea)
 g.fig('wdrive',L,414,158,121,faint,5)
 g.fact(L+170,415,w-170,'03　試裝 S90','四柱朝舵盤。先試 Q08，標準柱過緊或太鬆就停止。試件就位時端面要平貼，沒有中心螺絲，過程中全程托住。',10.1,rus)
 g.band(x,432,rw,103,'不合就停，勿加壓硬夾','用套件舵盤與木工夾，不接馬達。夾口 29 mm，壓墊 18 × 15 mm，夾身到軸心按 30 mm。先比對實物、花鍵凸出與底面平穩度。若不相容，略過此工具。','warn',10.1)
def test(g):
 g.page('wtest','D','分三次檢查，托住試臂再逐步放手','每次先托住紫色試臂，放妥後慢慢卸去手的支撐。任何偏斜、滑動、頂住托台、白化、柱裂或底座不穩，立即承托並卸載。','03_analysis/grip/sharing/witness.json    /    04_cad/bench/    /    Fit_Check.html    03 B')
 d=read(share/'witness.json');r=d['gravity'];w=(B-26)/3
 for j,(image,title,desc) in enumerate([('wsocket','04　從正面套入 T92','圖為背面。從正面看長臂朝右。齒槽套在 S90 上，導柱進入舵盤中心。卡住、晃動或會滑脫就停。'),('wload','05　空框後再分開裝 B1、B2','此圖從背面看。刻線朝上，長邊橫放，由後往前推到底。握穩試臂再換塊，不能疊放。'),('wmeasure','06　觀察右下間隙','試臂接近水平開始。看右下邊和托台之間是否仍有空隙。用側面照片比對，不要把手或尺伸到下方。')]):
  xx=L+j*(w+13)
  g.fig(image,xx,115,w,144,faint,5,pad=2)
  g.fact(xx,269,w,title,desc,10.05,[sea,sea,rus][j])
 x=L+374;rw=R-x
 rows=[]
 for k,desc in [('empty','空框'),('B1','加 B1'),('B2','加 B2')]:
  row=r[k];rows.append([desc,short(row['lever_g']),short(row['mass_g']),fnum(row['external_gravity_Nm']['level'],4)])
 g.table(L,368,[71,83,83,113],['順序','試臂 g','試塊 g','外力矩 N·m'],rows,23.3,10.3,'cccc',high=[2])
 g.para(x,369,rw,'試臂重心距軸 44.70 mm，試塊重心約 60 mm。按切片重量估算，B2 外力矩接近平桌模型需求的 0.0757 N·m。只比較量級，摩擦與偏載會改變實際分力。',10.4,16,limit=4)
 g.para(x,428,rw,'名義空程合計約 2.01°，約 4.03° 會碰托台。試臂若落到托台、試件滑脫或舵盤跟著轉動，這次結果無效。',10.25,15.5,limit=3)
 g.band(L,480,B,60,'','卸載再拆下試件，逐柱查壓痕與裂紋。用 Fit_Check 的 03 B 記下結果。S90 試驗只用於找出異常，不能代替 F61 裝機、空載循環與 100 g 實測。','grey',10.3)
 g.see('blocks',L+353,464,'看試重塊')
def make(g):
 sensitivity(g);witness(g);test(g)
