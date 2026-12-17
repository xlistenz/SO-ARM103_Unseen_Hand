from guidebase import *
from drafting import Diagram,COLORS
def intro(g):
 g.page('gripper','D','平行夾爪    一個齒輪帶動兩指','先完成 F50 的四顆背面螺絲與 F61 驅動，再另組 F60 滑動模組。兩者在 82 mm 開口時接合。','04_cad/UH02H_ParallelTool.step    /    02_mechanism/assembly_sequence.json    /    src/gripper.py')
 w=391;fig=g.fig('exG',L,115,w,422,faint,6,pad=8)
 for key,label,x,y,side in [('F62L','F62L',4,122,'l'),('F62R','F62R',386,131,'r'),('rail1','光軸 × 2',194,123,'c'),('F63L','F63L',11,241,'l'),('F64R','F64R',384,249,'r'),('F61','F61',6,290,'l'),('F65L','F65',386,315,'r'),('F60','F60',13,376,'l'),('F50','F50',370,461,'r')]:
  g.callout(fig,key,label,L+x,y,side,rus if key!='rail1' else blue,9)
 x=L+w+18;rw=R-x
 g.h(x,117,'分開三個動作方向',rw,ink,13.3)
 g.para(x,143,rw,'以下用夾爪的局部座標 G。從指尖看向主架，讓高耳朝上。右方為 +G.x，上方為 +G.y，朝自己為 +G.z。翻到背面後，畫面左右相反。',10.5,16.5)
 g.table(x,211,[86,45,rw-131],['零件','數量','功能'],[
 ('F50','1','接 J5 輸出盤，承接 F6 後座'),('F60','1','固定光軸、軸承與 F6 前面'),('F61','1','18 齒小齒輪，四柱嵌入舵盤'),('F62R/L','2','左右滑指，各跨兩支光軸'),('F63R/L','2','齒條沿 G.x 反向等量移動'),('F64R/L','2','壓住齒條卡肩的定位銷'),('F65R/L','2','只壓軸承內圈的墊片')],23.8,9.8,'lcl',(0,))
 g.band(x,418,rw,112,'可用的額外五金到此為止','兩支 Ø6 × 125 mm 完整光軸，加兩顆內徑 6、外徑 10、總寬 3 mm 的 MF106。光軸由星形滑孔直接導向。MF106 在齒條背面滾動支承，不裝在光軸上。','warn',10.3)
def bearing(g):
 g.page('bearing','D','01    法蘭朝外，墊片只壓內圈','先把兩顆 MF106 放到 F60，再裝兩個 F65 和兩顆 M3 × 6。兩端的外圈都要能轉，外圈不應跟著螺絲一起被鎖死。','04_cad/sections/bearing.json    /    02_mechanism/tool_sweep.json    /    src/gripper.py')
 w=392;im=g.fig('seat',L,113,w,258,faint,6,pad=5)
 for key,label,dx,y,side in [('bearing_bolt18','M3 × 6',365,119,'r'),('F65R','F65',8,176,'l'),('bearing1','MF106',9,257,'l'),('F60','F60',366,307,'r')]:
  g.callout(im,key,label,L+dx,y,side,rus if key.startswith('F') else blue,9)
 g.h(L,386,'實物要再量兩個法蘭尺寸',w,ink,12.8)
 g.para(L,411,w,'6 × 10 × 3 mm 是你指定的軸承主尺寸。剖面按參考模型的法蘭外徑 11.2、厚 0.60 mm。若實物不同，先用 Q06 和 Q10 檢查座高、齒條讓位及墊片接觸圈。',10.3,16.2)
 g.para(L,482,w,'側向背隙名義 0.065 mm，法蘭下方另讓出 0.21 mm。毛邊、偏心或軸承壓歪均足以卡住齒條。',10.2,15,rus,True)
 x=L+w+17;rw=R-x
 d=Diagram(g,x,113,rw,252,(-25.75,-4.84,-8.53,7.12));d.shape('bearing')
 d.line((-18,-3.8),(-18,6.53),mut,.6,(3,2))
 d.mark((-20.58,2.9),'F65',x+10,127,rus)
 d.mark((-23.23,2.19),'法蘭',x+6,172,blue)
 d.mark((-11.92,.4),'齒條背面',x+rw-8,141,sea,'r')
 d.mark((-16,1.14),'定位柱',x+rw-17,324,rus,'r')
 d.dimy(-.5,2.5,-24.31,-23.05,'3.0',ink,8.5,'l')
 d.legend(x+3,377,[('F60','F60'),('bearing1','MF106'),('F65R','F65'),('bearing_bolt-18','M3'),('F63R','F63R')],74)
 g.table(x,405,[149,rw-149],['剖面尺寸','名義值 mm'],[
 ('F60 定位柱 / 底孔','Ø5.80 / Ø2.66'),('F65 外徑 / 環厚','Ø6.92 / 0.96'),('F65 內伸柱 / 插入','Ø5.80 / 0.70'),('兩定位柱端面間隙','0.26，避免互相頂住')],24.5,9.8)
def rails(g):
 g.page('shafts','D','02    兩指共用兩支完整光軸','同一支軸先穿過一個滑座，再穿過另一個。兩根軸保持平行，先在框架外移動兩指。遇阻查兩孔同軸度和支撐。','04_cad/sections/slide.json    /    04_cad/sections/sockets.json    /    03_analysis/grip/rail_clip.json')
 w=373;x=L+w+20;rw=R-x
 g.fig('rods',L,115,w,235,faint,6,pad=6)
 g.h(L,365,'先設成 74 mm 開口',w,ink,13)
 g.para(L,391,w,'將 F62R 放在 +G.x，F62L 放在 -G.x。兩指內側平面相對。以主架中心為零，內側面暫在 ±37 mm，滑座中心約 ±45 mm。兩根光軸的中點要對齊。',10.5,16.5)
 g.band(L,456,w,80,'光軸不裁短、不夾磨','軸端在 ±62.5 mm，主架外側到 ±64 mm。軸端靠主架兩側擋住。不可因為卡住就擴孔、磨軸或用螺絲頂緊。','warn',10.1)
 g.h(x,116,'指座截面   /   F62R',rw,ink,12.4)
 d=Diagram(g,x,140,rw,145,(-26,-3,26,17.65));d.shape('slide')
 for a in [-16,16]:d.center(a,11)
 d.dimx(-16,16,15.5,11,'32.0',ink,8.5)
 d.legend(x+4,296,[('F62R','滑指'),('rail1','光軸'),('F63R','齒條'),('F64R','定位銷')],91)
 g.h(x,327,'框架端截面   /   F60',rw,ink,12.4)
 d=Diagram(g,x,350,rw,134,(-26,-.5,26,17.9));d.shape('sockets')
 d.mark((16,11),'Ø6.00',x+rw-6,359,blue,'r',8.5);d.mark((-19.35,12.39),'卡唇',x+7,358,rus,'l',8.5)
 g.para(x,496,rw,'端座槽名義 Ø6.1，入口約 5.90 mm。Q05 要能回彈。兩側星形孔先按 Ø6.2 候選，雙軸滑順後再繼續。',9.8,14.5)
def jig(g):
 g.page('comb','D','03 - 04    放入 T74，齒條先往內移','先完成兩支光軸與夾指的組合。兩條齒條都保留橫向移動量。這一步先不插 F64，也不要讓齒輪進入。','02_mechanism/key_motion_occt.json    /    02_mechanism/assembly_sequence.json    /    src/jig.py')
 w=(B-16)/2
 for j,(name,title,desc) in enumerate([
 ('comb','03   指尖側放入 T74','T74 平面朝指尖，帶刻字與導肋的一面朝齒條。將它由 +G.z 放入。73.72 mm 本體與 74 mm 開口名義上每側留 0.14 mm。'),
 ('loose','04   從框架背側放兩條 F63','由 -G.z 往指尖方向送入滑座。齒面朝中央，放在 T74 的兩條導肋之間。R 側齒條沿 +G.y 內移 0.84 mm，L 側沿 -G.y 內移 0.84 mm。')]):
  x=L+(w+16)*j
  im=g.fig(name,x,117,w,226,faint,6,pad=8)
  for k,txt,xx,y,side in ([('T74','T74',155,125,'l'),('F62R','F62R',374,236,'r')] if not j else [('F63L','F63L',353,125,'r'),('F63R','F63R',32,311,'l')]):
   g.callout(im,k,txt,x+xx,y,side,rus if k!='T74' else deeps,8.8)
  g.h(x,355,title,w,ink,13.2);g.para(x,380,w-3,desc,10.5,16.3,limit=4)
 g.band(L,461,B,77,'先留 0.84 mm，是為了越過法蘭','如果一開始把齒條推到最外側，74 mm 開口時，裝配路徑與法蘭會有約 0.952 mm³ 的實體重疊。先沿導肋留在內側，整組下降時相距約 0.305 mm。右圖為背面，F63R 在畫面左側。','warn',10.4)
def drop(g):
 g.page('drop','D','05 - 06    垂直壓入四個端座，抽走 T74','齒條還在內移位置。先對準兩側軸槽，均勻托住光軸與齒條，避免讓齒尖受力。','02_mechanism/assembly_sequence.json    /    03_analysis/grip/rail_clip.json    /    04_cad/sections/sockets.json')
 w=(B-14)*.5
 for j,(pic,tt,desc) in enumerate([
 ('drop','05    朝 F60 壓入','讓高耳和 F62 的正反方向對應。沿 -G.z 靠近，兩支軸同時落到四個端座，壓住軸端附近。先看法蘭是否讓開，再逐側查軸端是否完全就座。'),
 ('release','06    從指尖方向取走 T74','托住兩條齒條，保持 74 mm 開口，沿 +G.z 直拔隔塊。兩條導肋和齒條的最小計算間隙約 0.12 mm。若有阻力，先退回檢查。')]):
  x=L+j*(w+14)
  im=g.fig(pic,x,116,w,233,faint,6,pad=4)
  g.h(x,359,tt,w,ink,13);g.para(x,384,w-3,desc,10.4,16.4,limit=4)
 g.band(L,462,B,75,'先看 Q05 的卡口有沒有變白','按 0.10 mm 撐開量、0.48 mm 網格，卡唇根部平均利用率約 76% 至 77%，原始單元峰值略超篩選值。每唇法向反力約 25 N，不能當成手壓力指標。熱熔線偏厚或卡口過窄時先停下，不敲擊。','warn',10.1)
def pin(g):
 g.page('lock','D','07 - 08    外推到卡肩，再由背窗插銷','保持 74 mm。滑座和光軸都已入座，兩條齒條才推回外側。每條有一支 F64，兩端做法相差 180°。','02_mechanism/key_motion_occt.json    /    02_mechanism/assembly_sequence.json    /    src/gripper.py')
 x=L;w=389
 im=g.fig('seatkey',x,119,w,176,faint,6,pad=4)
 g.callout(im,'F63R','R',x+20,250,'l',sea)
 g.callout(im,'F63L','L',x+w-20,135,'r',blue)
 g.fig('nails',L,307,237,158,faint,5,pad=2)
 g.fig('pin',L+247,307,142,158,faint,5,cover=True)
 g.caption(L,476,237,'由背窗進入，窄端先入')
 g.caption(L+247,476,142,'銷與齒條窗口')
 g.para(L,503,w,'背面視角。F62R 在畫面左側，F62L 在右側。兩指維持等距。',9.5,14.2,mut)
 x=L+w+19;rw=R-x
 g.fact(x,122,rw,'07    把齒條推回外側','F63R 朝 -G.y，F63L 朝 +G.y，各外推 0.84 mm。齒條背面靠近軸承外圈。確認肩部跨過約 0.60 mm 的止退邊，再從背窗看到對齊的方孔。',10.4)
 g.fact(x,223,rw,'08    F64 窄端先入','由 -G.z 往 +G.z 送入。定位銷穿過框架開窗、滑座及齒條方孔。與齒條局部名義餘量約 0.05 mm。若塞不進去，先看卡肩有沒有到位。',10.4)
 g.fact(x,333,rw,'兩銷入位後再開大','手托住兩端，輕推測試少量來回行程，確認卡肩沒有退出，定位銷不自行後退。移動時留意上下齒條都還在外圈旁邊。',10.4)
 g.band(x,431,rw,96,'不能先開到 82 mm 才裝銷','82 mm 時窗口會擋住定位銷的進入路徑。維修拆卸也要先退回 74 mm，取出銷，再解除齒條的橫向卡肩。','warn',10.4)
def close(g):
 g.page('close','D','09 - 11    以 T82 對齒，固定前架','固定前要先能看見三個螺絲孔。確認左右夾持面各距中心 41 mm，齒面均勻貼合，預留 F6 編碼器兩端餘量。','02_mechanism/front_access.csv    /    02_mechanism/tool_installation.json    /    02_mechanism/assembly_sequence.json')
 w=(B-14)*.5
 for i,(pic,tt,desc) in enumerate([
 ('gauge','09    間距調到 82 mm','兩指對稱向外拉開。把 T82 的缺口對好螺絲通道，放在夾面間，量規中心約在 G.z = 57 mm。用卡尺複查實際開口。'),
 ('engage','10    沿 -G.z 合入驅動座','F61 已裝好。讓齒輪在兩齒條中央，檢查兩側齒槽同時入齒。遇阻退回，依斷電允許方式微調相位，勿強行壓入。')]):
  x=L+(w+14)*i
  g.fig(pic,x,115,w,166,faint,5,pad=3)
  g.h(x,293,tt,w,ink,12.6);g.para(x,316,w-2,desc,10.1,15.3,limit=4)
 im=g.fig('tight',L,386,365,152,faint,6,pad=3)
 for key,dx,y,c in [('42',12,397,'l'),('49',355,397,'r'),('50',341,508,'r')]:
  g.callout(im,'F6casebolt'+key,key,L+dx,y,c,rus,9.5)
 x=L+380;rw=R-x
 g.h(x,391,'11    PA2 × 6 三顆，固定後取走量規',rw,rus,12.6)
 g.para(x,416,rw,'從指尖看向主架，上排 42、49，下方靠右 50。確認 F60 貼齊外殼，再分次旋入。三孔在 G 平面的中心位置依次為 (-10.25, 29)、(10.25, 29)、(10.25, 8.30) mm。',10.2,15.6)
 g.para(x,481,rw,'Ø3.9 mm 頭部包絡距框架最窄約 0.149 mm。T82 取出，確認 T74、T82 和工具全離開才可試動。',10.1,15.4,rus,True)
def drive(g):
 g.page('phase','D','齒輪相位與工作開口','所有角度都以工程模型的相位為基準，實際讀值要量。從指尖看向框架，G.z 正向轉動使夾爪張開。','02_mechanism/gear_sweep.csv    /    02_mechanism/tool_sweep.json    /    src/gripper.py')
 w=376;x=L+w+20;rw=R-x
 d=Diagram(g,L,116,w,240,(-37.,-24.5,37.,24.5));d.shape('mesh')
 d.line((-35.,0),(35.,0),mut,.54,(3,2));d.line((0,-23.8),(0,23.8),mut,.54,(3,2))
 d.dot(0,0,7.196,None,rus,.52)
 g.arrow(*d.at((-13,15.4)),*d.at((-29.,15.4)),blue,1.6,6)
 g.arrow(*d.at((13,-15.4)),*d.at((29.,-15.4)),sea,1.6,6)
 d.legend(L,370,[('F63L','左齒條'),('F61','小齒輪'),('F63R','右齒條'),('bearing1','外圈')],95)
 g.para(L,399,w,'圖取開口 40 mm、G.z = 0.352 mm 截面，箭頭示張開。齒輪 18 齒、壓力角 20°、齒距 2.512 mm、節圓半徑約 7.196 mm。',10.4,16.2)
 g.band(L,461,w,76,'兩端不要撞止擋','幾何端點 0 與 84 mm 都會接觸機構。先以 2 至 82 mm 作校正候選，實際端點還要再扣掉回差與停止餘量。','warn',10.2)
 g.h(x,116,'開度變化與齒輪角度',rw,ink,13.4)
 g.text(x,142,'Δw = 2 × 18 × 2.512 × Δθ / 360',13,sea,'JB',maxw=rw)
 g.para(x,170,rw,'每轉 1°，兩指總開度改變約 0.2512 mm。每指最大滑移 42 mm。從 0 到 84 mm 需 334.4°，理想單圈若置中，兩端各餘約 12.8°。',10.4,16)
 rows=[]
 for width in [0,2,22,40,42,62,82,84]:
  rows.append((width,fn(width*.5),fnum((width-2)*10/2.512,1)+'°',fn(3+(width-2)*81/80)+'°' if 2<=width<=82 else '界外'))
 g.table(x,236,[72,96,99,rw-267],['開度 mm','單指位移','相對 2 mm','L6 目標'],rows,22,9.9,'cccc',high=[1,6])
 g.para(x,449,rw,'單指位移從閉合算起。L6 暫用線性映射，開度 w = 2 + (L6 - 3) × 80 / 81。正式映射要用兩端實測開合資料分別插值。',10.4,16)
 g.see('mapping',R,517,'對照校正表')
def fitforce(g):
 g.page('contact','D','能放進指間，還要看接觸和偏心','接觸幾何按剛體模型計算。指尖由一般 PETG 直接接觸物件，沒有額外橡膠或膠帶。', '03_analysis/grip/samples.json    /    03_analysis/grip/jaw.json    /    03_analysis/grip/contact_model.json')
 w=289
 g.fig('cube',L,115,w,223,rad=5,cover=True)
 x=L+w+16;rw=R-x
 g.h(x,118,'82 mm 開口的單側餘量',rw,ink,13.1)
 s=read(A/'grip/samples.json')
 rows=[]
 for title,z in zip(['桌取方件','側取方件','方盒','圓柱','球','圓筆'],s['samples']):
  k=z['ideal_support'];sup=('面 '+fn(z['ideal_face_overlap_mm2'])+' mm²' if k=='area' else '線 '+fn(z['ideal_line_mm'])+' mm' if k=='line' else '點接觸')
  rows.append((title,('Ø' if k!='area' else '')+str(z['box_in_G_mm'][0]),fn(z['clear_each_at_82']),sup))
 g.table(x,147,[91,82,110,rw-283],['參考物','寬 mm','每側 mm','每指理想接觸'],rows,25,9.8,'lccr',high=[2])
 g.para(L,354,B,'75 mm 立方體有最大接觸面，但單側只多 3.5 mm。圓柱與筆的軸線沿 G.y，線接觸容易轉動。光滑球近似點接觸，沒有防滾幾何。上述物件均須分別測試，不能以方件的摩擦模型推定圓件可穩定夾持。',10.5,16.7)
 jaws=read(A/'grip/jaw.json')
 jdelta={r['normal_force_N']:fnum(r['width_compliance_mm'],3)+' mm' for r in jaws if r['mesh_mm']==.75}
 g.stats(L,409,B,[('單指 2 N，總開度變化',jdelta[2]),('單指 3 N',jdelta[3]),('單指 5 N',jdelta[5]),('夾指有限元素網格','0.75 mm')],61)
 g.para(L,485,B,'夾指估算使用每指另加 0.5 N 剪力，孔位約束，平均變形以左右對稱相加。實際還有孔隙、光軸不平行、導面磨損及夾持面斜度，應量上下端開度差、中心漂移和抓取後滑動量。',10.2,16.3,mut)
def gripforce(g):
 g.page('gripforce','D','100 g 夾持時，先查四柱是否分攤扭矩','按每指法向力和導向摩擦估算。載物重力與慣性放大 1.5 倍，傳動效率暫採 82%。表面摩擦和軸孔滑動阻力仍未知。','03_analysis/grip/contact_sensitivity.csv    /    03_analysis/grip/pinion.json    /    03_analysis/grip/studies/')
 w=316;x=L+w+17;rw=R-x
 d=Diagram(g,L,115,w,192,(-11.6,-9.9,11.6,5.1));d.shape('lug')
 d.mark((-7,-5.41),'傳動柱',L+5,269,rus,'l')
 d.mark((6.9,-4.98),'柱',L+w-4,267,rus,'r')
 d.legend(L+1,321,[('F61','F61'),('F6horn','舵盤'),('F6screw','中心螺絲')],101)
 g.h(L,350,'一支柱先受力會怎樣',w,ink,12.6)
 g.para(L,376,w,'0.27 mm 網格計算，四柱共同受力時，達單元篩選值的扭矩約 0.131 N·m。只剩兩柱約 0.065 N·m，單柱約 0.033 N·m。',10.4,16.1)
 g.para(L,453,w,'已比較柱長、直徑與根部圓角。短柱的理想彎矩較低，但對孔口倒角及有效嵌合深度更敏感。保留 Ø2.25 × 1.96 mm，先試 Q08。',10.3,16)
 g.h(x,119,'桌取 160 與側取 300   /   導向摩擦暫取 0.12',rw,ink,12)
 vals=csvread(A/'grip/contact_sensitivity.csv')
 data=[]
 for name,loc in [('近','near_160'),('側','side_300')]:
  for r in vals:
   if r['case']!=loc or float(r['mu_rail'])!=.12 or float(r['mu_face']) not in [.2,.3,.45,.6] or any(abs(float(r['cg_'+k]))>.001 for k in 'xyz'):continue
   data.append((name,short(r['mu_face']),short(r['trial_field_N_per_jaw']),fnum(r['tau_Nm'],3),short(r['lug4_raw']),short(r['lug2_raw']),short(r['tooth4_raw'])))
 g.table(x,150,[42,47,61,74,68,67,rw-359],['取向','摩擦','每指 N','軸 N·m','四柱','兩柱','齒根'],data,22.4,9.6,'ccccccc',high=[2,6])
 g.para(x,367,rw,'後三欄是篩選值除以受力需求的倍率，低於 1 代表局部超標。兩柱是分攤失衡的比較情境。含偏心及不同導向阻力的結果另見 CSV。',10.2,15.6)
 g.band(x,434,rw,99,'不可把額定扭矩直接當成可用夾力','摩擦係數僅 0.30 時，側取的四柱倍率降到 0.84。若相位不均或物件打滑，先卸載並檢查。不要以加大夾緊電流來補償。','error',10.3)
def make(g):
 for fn in (intro,bearing,rails,jig,drop,pin,close,drive,fitforce,gripforce):fn(g)
