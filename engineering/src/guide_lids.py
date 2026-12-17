"""Section E. Option J levels from 24 paired solids, tilt of each printed lid and measured plate metadata."""
from guidebase import *

def selection(g,data):
 g.page('latch','E','扣得太緊時，保留整段遮線外形','主檔 H 的單側名義扣量為 0.21 mm。若試扣過緊，可用較淺的 J 版。兩種扣量都必須在相同材料、方向和實際線槽上確認。','05_bambu/colors/J016/    /    05_bambu/lids/cad_checked.json    /    03_analysis/snap_fitted/covers.csv    /    src/soft_lids.py')
 w=344;x=L+w+23;rw=R-x
 g.h(L,114,'同一個卡口，單側少伸入 0.05 mm',w,ink,12.6)
 g.rect(L,141,w,174,'EFF4F6',6)
 # Magnified geometric profile of the right-hand catch. Not a test gauge.
 X=lambda x:L+140+(x-4.75)*112
 Y=lambda z:303-z*112
 pts=lambda a:[(X(h),Y(z)) for h,z in a]
 shape=lambda b:pts([(5.13,.14),(5.08,.14),(b,.63),(b,.88),(5.08,1.2),(5.13,1.2),(5.13,1.38),(6.39,1.38),(6.39,.14)])
 g.poly(shape(4.70),'D77348')
 g.poly(shape(4.75),'76D6BE',sea,.65)
 g.line(X(4.91),146,X(4.91),307,ink,.86,(3,2))
 g.text(L+11,157,'座側邊界 4.91',10.4,ink,'JB')
 g.line(L+94,163,X(4.91),163,ink,.8)
 for z,b,y,c,tit in [(.82,4.7,203,rus,'H    4.70'),(.69,4.75,246,sea,'J    4.75')]:
  g.text(L+11,y,tit,10.7,c,'MB')
  g.line(L+68,y+6,X(b),Y(z),c,.85);g.dot(X(b),Y(z),1.9,c)
 g.text(L+11,288,'局部放大   mm',9.4,mut,'J')
 g.text(X(5.65),208,'扣舌',12,ink,'JB','c')
 g.text(X(5.65),234,'朝外撐開  →',10.7,ink,'JB','c')
 g.para(L,330,w,'先試 00A 的 Q12、Q13。若有緊澀，先清支撐、查孔邊毛刺及線材是否坐入槽底。冷卻後仍過緊，再用替換專案第 12 盤 VJ 試扣。',10.3,16.1,limit=4)
 g.para(L,405,w,'通過後只選相同位置的 J 件。原蓋 F42 對應 JF42，L43 對應 JL43。K22 到 K24 有 J 版分件圖。短試片 VI、VJ 不可當成完整延伸蓋。',10.3,16.1,limit=4)
 g.h(x,114,'在 Bambu Studio 開啟對應的 J016 備用檔',rw,ink,12.6)
 alt=read(P/'colors/index.json')['alternates']['items']
 for j,d in enumerate(alt):g.text(x,139+j*20,d['filename'],10.15,sea,'MB',maxw=rw)
 ww=(rw-12)/3
 for i in range(3):
  xx=x+(ww+6)*i
  g.fig('!05_bambu/colors/J016/audit/'+['JLG','JFR','JFR'][i]+'/previews/plate_0'+str([1,1,2][i])+'.png',xx,184,ww,113,faint,4,pad=4)
 vals=[]
 for i,v in enumerate([p for d in alt for p in d['plates']]):
  vals.append([['02-1','04-1','04-2'][i],['主臂蓋','從臂蓋','F52 出口'][i],len(v['codes']),short(v['mass_g']),duration(v['seconds'])])
 g.table(x,308,[54,102,53,78,rw-287],['盤名','替代範圍','件數','全盤 g','全盤時間'],vals,22,9.7,'clcrr',(0,2,3),[2])
 g.para(x,413,rw,'紅色備用檔第 2 盤只有 JF52。檔案都在 05_bambu/colors/J016。只印部分備件時，另存副本，取消不需要的零件，再重切確認。',10.2,15.5,limit=3)
 g.band(L,475,B,63,'','逐件比對兩款 CAD，24 件都只減少扣舌內緣，未向外增加材料。每片需能固定、可取下且不白化。測 10 次後再裝線，托住兩端掃過動作。若會脫落，停止使用該片。','warn',10.3)

def comparison(g,data):
 g.page('latchforce','E','逐片比較扣舌反力與局部應力','此處 H 與 J 表示標準及較淺的扣量。角度為列印方向相對蓋面法向的傾斜量。反力為單舌橫向分力，不能用來預測手指按壓力、拉脫力或壽命。','03_analysis/snap_fitted/covers.json    /    src/snap_all.py    /    src/compare_lids.py    /    05_bambu/lids/process_by_part.csv')
 values=[]
 for r in data['rows']:
  h,j=r['H'],r['J']
  values.append([r['key'],'J'+r['key'],fn(abs(r['angle_deg']))+'°',str(r['tabs']),short(h['tab_N']),short(j['tab_N']),
       fn(100*h['avg'])+'%',fn(100*j['avg'])+'%',short(h['raw']),short(j['raw']),fn(100*h['adjusted'])+'%'])
 g.table(L,111,[47,57,56,44,67,67,74,74,72,72,B-630],
   ['主檔','備選','傾角','舌數','H 每舌 N','J 每舌 N','H 區域','J 區域','H 單元','J 單元','H 多撐 0.08'],values,14.1,9.28,'ccrcrrrrrrr',range(11),[i for i,r in enumerate(values) if r[0] in ('L42','F43','F52')])
 g.para(L,482,B,'按實際擺盤轉換材料軸。0.44 mm 網格下，J 平均少 %.1f%% 的反力。「區域」取半徑 0.55 mm 的局部平均最大值，「單元」為未平均利用率，超過 1 代表超出篩選值。最右為額外撐開 0.08 mm 的線性估算。'%data['mean_reduction_pct'],10,15.1,limit=2)
 g.para(L,517,B,'兩款均有單元超標。數位比較只用於選擇試件，不能保證扣件強度。實際接觸、蠕變、變形與反覆拆裝均須另測。',10.3,15.4,rus,True,limit=1)

def make(g):
 data=read(A/'snap_fitted/covers.json')
 selection(g,data)
 comparison(g,data)
