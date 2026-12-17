from guidebase import *
from drafting import Diagram
def wirepos(im,a,run,target):
 # Project the exact flexible cable centreline, then pick the nearest requested label target.
 view=read(im.file.with_suffix('.json'))
 pts=np.array([[float(t[k]) for k in ['X_mm','Y_mm','Z_mm']] for t in csvread(C/'wiring'/(a+'_centreline.csv')) if t['route']==run])
 p=(pts-view['mid'])@np.array(view['matrix'])
 xy=.5+p[:,:2]*[1,-im.w/im.h]/view['unit']
 return xy[np.linalg.norm(xy-target,axis=1).argmin()]
def intro(g):
 g.page('harness','E','兩臂各六段伺服線，從臂另留相機槽','橘色是控制板到各馬達的伺服線 BUS。藍色是預留的 CAM。固定段藏進直槽，曲面蓋向彎段延伸。只在關節保留能活動的線彎。','04_cad/wiring/guide_positions.csv    /    04_cad/wiring/UH02_Follower_wiring.step')
 w=469;x=L+w+15;rw=R-x
 p=g.fig('uncap',L,116,w,313,faint,5,pad=5)
 for k,label,xx,y,d in [('F03','03',7,388,'l'),('F13','13',10,300,'l'),('F24','24 / 25',7,181,'l'),('F34','34 / 35',150,119,'l'),('F41','41',305,123,'l'),('F52','52',446,324,'r'),('F43','43',454,160,'r')]:
  g.callout(p,k,label,L+xx,y,d,rus if k in ['F43','F03'] else blue,8.8)
 g.caption(L,439,w,'從動臂拆蓋示意。編號均省略 F，依次從機背走向指尖。')
 g.stats(L,465,w,[('BUS 三短紋','16 片',rus),('CAM 圓環','8 片',blue),('直槽淨寬','6.8 mm')],62)
 g.h(x,120,'先裝線，再裝蓋',rw,ink,13.6)
 for j,(key,s) in enumerate([
 ('01   先認插頭','每臂是獨立的控制板與六顆伺服。先核對插頭方向與極性。電源與 USB 從機背獨立出線。'),
 ('02   先接 J5','裝腕組前先把兩個插頭接入 J5。接好另一端後，再把 42、43 兩處的活動彎放好。'),
 ('03   從側面放入','線蓋卸下時，線束由槽口側放。接頭不穿過閉合線槽。先試全程，再由中間往兩端扣蓋。03 依退蓋圖反向安裝。'),
 ('04   檢查彎曲','沿關節兩端慢慢移動。不可拉直活動彎、黏住線皮，或讓餘線靠近齒輪與夾指。相機槽可先留空。')]):
  y=158+94*j
  g.h(x,y,key,rw,None,11.6)
  g.para(x,y+23,rw,s,10.15,15.7,limit=4)
def bus(g):
 g.page('bus','E','BUS    從控制板依次走到 J6','橘色路徑為每臂六段獨立軟線。圖中朝向 BUS 側，沿線從右邊的控制板看到左邊的末端。數字表示起訖軸。','04_cad/wiring/L_centreline.csv    /    04_cad/wiring/F_centreline.csv    /    01_inputs/BUS_lengths.csv')
 w=(B-14)/2
 for j,(pic,a,name,col) in enumerate([('wireL','L','主動臂',vio),('bus','F','從動臂',sea)]):
  x=L+j*(w+14);p=g.fig(pic,x,116,w,231,faint,5,pad=7)
  g.tag(x+6,122,name,col,9.3)
  for i,(s,u,v) in enumerate([('01',.90,.89),('12',.55,.80),('23',.81,.38),('34',.54,.00),('45',.32,.39),('56',.25,.00)]):
   # Dots anchor directly to the projected centreline on the rendered image.
   uv=([(.86,.84),(.696,.706),(.652,.397),(.508,.126),(.37,.212),(.263,.123)] if j==0 else [(.95,.825),(.737,.71),(.698,.413),(.582,.163),(.36,.253),(.26,.151)])[i]
   g.callout(p,wirepos(p,a,s,uv),s,x+u*w,116+v*231,'c',rus,8.2)
 g.table(L,358,[76,161,168,B-405],['線段','起點到終點','實際蓋件順序','檢查位置'],[
 ('01','板到 J1','03，裝在 02 下方','避開木工夾，桌緣外留插拔空間。'),
 ('12','J1 到 J2','04，裝在 01 上','在底座近軸處留彎，左右迴轉時不纏住。'),
 ('23','J2 到 J3','23 → 22，裝在 20','從肩往肘依序扣。線不進入叉耳和舵盤之間。'),
 ('34','J3 到 J4','33 → 32，裝在 30','從肘往腕走。這段最需要核對實際線長。'),
 ('45','J4 到 J5','42，裝在 40 下側','先插 J5 再合腕，確認向上與向下都能順彎。'),
 ('56','J5 到 J6','43，裝在 40 上側','翻腕時讓餘線繞外側，避開扳機或齒條。')],25.9,9.7,'clll',(0,),[3])
def lengthsheet(g):
 g.page('lengths','E','量線長時，排除兩端硬插頭','以兩個出線口之間的可彎部分為準。模型假設每段 150 mm、外徑包絡 Ø3.2 mm。各組數字都是長度，單位 mm。','01_inputs/BUS_lengths.csv    /    02_mechanism/routes/shortest_F.json    /    02_mechanism/routes/shortest_L.json')
 rows=csvread(S/'BUS_lengths.csv')
 def r(z):
  h=list(z.values());return [h[0][0]+' '+h[0][1]+' → '+h[0][2],h[2]]+[fnum(n,2) for n in h[4:10]]+[h[3]]
 g.table(L,114,[79,111,86,91,78,59,90,100,B-694],['臂及段','對應蓋件','首彎','直槽及過渡','末彎','尾段','弦長下限','短彎試算','名義總長'],[r(row) for row in rows],21.85,9.65,'llrrrrrrr',(2,3,4,5,6,7,8),[3,9])
 g.para(L,410,B,'弦長下限是兩段端點直線距離上限相加並保留直槽。短彎試算分別縮短各彎，未以整套短線重新驗證。兩欄都不是購買長度，也不含抗拉安全餘量。150 mm 是實際跑完模擬的配置。',10.2,15.5)
 g.band(L,459,B,78,'優先把符合長度的線分給 J3 到 J4','這段短彎試算約 145.58 mm。15 cm 若含插頭，實際軟線可能不足。Fit_Check 的 02 可比較同臂內 120 或 720 種排法。先核對線規、接頭與極性，再斷電試配。長線也要查收折，仍不足就縮小動作並重新驗證。','warn',10.4)
def hood(g):
 g.page('hood','E','可拆蓋與直槽剖面','截面取 F20 實際 CAD，穿過卡扣。圓線為假設的最大外徑包絡。兩條線槽在上臂兩側，各自有蓋。','04_cad/sections/bus.json    /    04_cad/sections/camera.json    /    03_analysis/snap_released.json')
 w=(B-16)*.5
 for j,(key,sub,col,fill,r) in enumerate([
 ('bus','BUS  /  三短紋',rus,'E07D41',1.6),('camera','CAM  /  圓環',blue,'2693BB',2.0)]):
  x=L+j*(w+16);g.h(x,111,sub,w,col,12.3)
  d=Diagram(g,x,135,w,203,(-10,-1.61,10,10.18));d.shape(key)
  d.dot(0,3.315,r,fill,col,1)
  g.text(d.X(0),d.Y(3.315)-5,'Ø'+fn(2*r),10.2,white,'JB','c')
  d.dimx(-3.4,3.4,8.86,2.15,'6.80',ink,8.3)
  d.dimy(0.,6.63,7.92,4.5,'6.63',ink,8.2)
  d.mark((-4.89,.73),'卡爪',x+5,239,col)
  d.mark((-5.84,6.35),'PETG 蓋',x+5,149,col)
  g.caption(x,345,w,['直槽下部寬 6.80，線徑 3.20，單側餘 1.80 mm','直槽下部寬 6.80，線徑 4.00，單側餘 1.40 mm'][j])
 g.table(L,372,[118,122,101,116,142,B-599],['蓋件','扣座長 mm','扣舌數','撐開量 mm','每舌平均反力 N','根部平均利用率'],[
 ('短蓋 F04','14.70','2','0.21','3.79','65.6%'),('長蓋 F22','32.54','4','0.21','3.68','63.0%')],24,9.9,'lccccc')
 g.para(L,459,B,'表中只量扣座，不含兩端的曲面。0.33 mm 網格、局部 Z 層向的彈性比較，未套用各蓋的列印傾角。座側單側空隙約 0.22 mm。本章末另列依實際傾角重算的 H 與 J 備用蓋。',10.2,15.6)
 g.para(L,505,B,'拆卸時支撐線槽，由側窗先鬆開一側，逐點抬起。若卡舌白化或裂開，立即換件。反覆 10 次後再放線檢查。',10.2,15.6,sea,True)
def camera(g):
 g.page('camera','E','CAM    八片獨立線蓋，從機背通往腕部','相機線是側放的一條連續預留路徑。未裝相機時保持空槽。這一條不佔用任何伺服端子，不需要新增線夾。','04_cad/wiring/F_centreline.csv    /    04_cad/wiring/F_wiring.json    /    src/harness.py')
 w=431;x=L+w+18;rw=R-x
 im=g.fig('cam',L,116,w,271,faint,5,pad=5)
 for cible,lab,xx,yy in [((.212,.77),'F05',19,357),((.333,.632),'F13',58,261),((.30,.37),'F25 → F24',5,175),((.435,.16),'F35 → F34',156,118),((.605,.158),'F41',317,126),((.693,.346),'F52',336,292)]:
  uv=wirepos(im,'F','CAM',cible);g.callout(im,uv,lab,L+xx,yy,'l',blue,8.4)
 g.h(L,397,'先預留，再比對實線',w,ink,12.8)
 g.para(L,422,w,'路徑長約 684.0 至 684.3 mm，包含底座外 32 mm 與腕部 15 mm 的直段。這只到預留出口，未含到電腦、相機插頭和實物緩拉所需的長度。',10.4,16)
 g.para(L,490,w,'假設外徑 4 mm，曲線庫中的最小半徑約 14.5 mm。實際動態線材需要更大半徑時，應調整線彎及動作範圍。',10.4,16,blue,True)
 g.h(x,119,'沿線的扣蓋順序',rw,ink,13)
 seq=[('05','底座後方','F01','長'),('13','肩部入口','F11','短'),('25','上臂靠肩','F20','長'),('24','上臂靠肘','F20','長'),('35','前臂靠肘','F30','長'),('34','前臂靠腕','F30','長'),('41','腕俯仰側','F40','短'),('52','相機出口','F50','長')]
 g.table(x,148,[56,104,77,rw-237],['線蓋','位置','裝在','長短'],[('F'+k,d,t,s) for k,d,t,s in seq],23.8,9.8,'clcc',high=[1,7])
 g.band(x,380,rw,153,'F13 要讓線材前後滑移','肩部抬降時，一側多需要的線長會從另一側移入。模型按 8.5 × (1 - cos J2) mm 轉移，掃描範圍內最多約 7.3 mm。請在兩端預留行程，不要在這裡把相機線黏住或束緊。','blue',10.8)
def lens(g):
 g.page('lens','E','相機出口、接頭與視野預留','藍線與灰色相機只表示預留空間。沒有指定相機型號。正式件清單不包含相機、固定架、相機線或額外電源。','02_mechanism/camera_space.json    /    02_mechanism/camera_rays.csv    /    03_analysis/optional_camera_F.json')
 w=353;x=L+w+20;rw=R-x
 im=g.fig('space',L,117,w,247,faint,5,pad=4)
 g.callout(im,'camera','假設機身',L+206,127,'l',blue,8.6)
 g.callout(im,'F52','F52',L+11,302,'l',blue,8.6)
 g.h(L,380,'接頭由側面裝入，從腕部退出',w,ink,12.5)
 g.para(L,405,w,'出口 G (-19.72, 50.92, -38.10) mm。接頭包絡沿 -G.x 外移 20 mm，與機身最小間隙約 0.715 mm。旋腕單軸掃描時，相機與接頭距 J4 至少約 17.85 mm。',10.1,15.7)
 g.para(L,485,w,'假設鏡頭中心 G (0, 54, -11.5)，朝向 (0, 0, 65) mm。視線未考慮鏡頭畸變、景深和物體遮蔽。',10.1,15.7,mut)
 g.h(x,118,'腕部預留空間',rw,ink,13)
 g.table(x,143,[145,rw-145],['項目','局部夾爪座標 G，單位 mm'],[
 ('機身外框','30 × 32 × 25，中心 (0, 54, -24)'),('接頭包絡','8 × 16 × 12，沿槽外側進出'),('機身對支架','距 F50 0.65，距 F52 約 3.24'),('獨立重量試算','機身 30 g，另加線材 15 g')],22.9,9.8)
 g.h(x,278,'看見指間的視角需求',rw,ink,12.5)
 d=read(M/'camera_space.json')['field']
 rows=[]
 for a in ['40.0','75.0','82.0','84.0']:
  arr=[a]
  for plane in ['0.0','15.0']:
   b=d[a][plane];arr.append(fn(b['hFOV_deg_min'])+'° × '+fn(b['vFOV_deg_min'])+'°')
  rows.append(arr)
 g.table(x,302,[79,150,rw-229],['開口','G.y = 0','G.y = 15'],rows,22.5,9.8,'ccc',high=[2])
 g.para(x,432,rw,'每格為水平 × 垂直全視角下限。每個平面抽 285 點，G.z 從 50 到 78 mm。表內空夾爪光線均未被剛體遮擋。若要看到兩指外側，視角還需加大。',10,15.5)
 g.para(x,497,rw,'加裝實體後必須重查支架、重心、碰撞、線拖力及工作半徑。',10.15,15.5,rus,True)
def service(g):
 g.page('service','E','維修時，先卸蓋還是先卸腕組','先斷開電源與 USB，托住兩臂並移除物件。確認活動彎沒有張力，再從槽口取線。插頭只拉外殼，不拉線芯。','02_mechanism/extraction_L.json    /    02_mechanism/extraction_F.json    /    02_mechanism/outlets_F.json')
 w=(B-14)/2
 for i,(pic,tt,desc,col) in enumerate([
 ('pathB','BUS    42 在下、43 在上','腕部 42 通往 J5 入線，43 固定送往 J6 的出線。拔下 J5 端需要先卸 J4 八顆外圈螺絲，向前取下獨立腕組。J5 的兩個插頭裝回後才重裝腕組。',rus),
 ('pathC','CAM    F41 到 F52','先拿掉 F52 和 F41，再把相機線自側面抬出。由腕往肩依序拆 34、35、24、25、13 和 05。若只換相機線，可保留另一側的伺服線蓋。',blue)]):
  x=L+i*(w+14)
  g.fig(pic,x,114,w,162,faint,6,pad=2)
  g.h(x,285,tt,w,col,12.8);g.para(x,310,w-3,desc,10.2,15.5,limit=5)
 g.table(L,378,[104,252,B-356],['位置','直拔 12 mm，插頭 8.8 × 4.2 × 5.7','斷電後的拆卸順序'],[
 ('肩 J2','入線側僅 0.047 mm，實物先量','先插 J2 才合上臂。碰到 20 時，先托住並移開上臂組。'),
 ('肘 J3','只拆 22 會再碰 33','先把 22 和 33 都拆下，線身側放後直退。'),
 ('俯仰 J4','直拔到 9 mm 會碰到 32','先卸 32 再退出。不要把插頭硬穿進分枝孔中。'),
 ('旋腕 J5','只拆 42、43 仍受 J4 馬達阻擋','先斷開 J4、J6 線尾，卸腕再拔。裝回採相反順序。')],24.5,9.55,'lll',first=True)
 g.para(L,513,B,'已插妥另驗 9.60 mm 分階外形，最近約 0.30 mm。9.70 mm 且更深的外形在 J2 = 78° 碰撞。先量實物再訂行程。',9.85,14,rus,True)
def sweep(g):
 g.page('sweeps','E','關節行程與線束干涉','單軸掃描、組合姿勢、連續動作分別檢查。單軸的可達範圍不能自由組合。紅色數字列出已排除的姿勢。','02_mechanism/routes/envelope_F.json    /    02_mechanism/routes/capsules_F.csv    /    02_mechanism/routes/poses_L.csv')
 w=384;x=L+w+20;rw=R-x
 g.h(L,119,'每臂 8,263 個姿勢',w,ink,13.2)
 for j,(a,lab,col) in enumerate([('F','從動臂',sea),('L','主動臂',vio)]):
  d=read(M/('routes/envelope_'+a+'.json'));nums=d['counts']
  y=157+85*j;g.text(L,y,lab,11.2,col,'JB');g.text(L+80,y,f"{nums['pass']:,} 通過",11.2,col,'JB')
  g.text(L+w,y,f"{8263-nums['pass']:,} 排除",11.2,red,'JB','r')
  g.rect(L,y+23,w,13,'F6D1C9',2);g.rect(L,y+23,w*nums['pass']/8263,13,col,2)
  g.para(L,y+45,w,f"桌面 {nums['table']:,}　非相鄰相交 {nums['cross']:,}　接近 {nums.get('near',0)}",9.5,14,mut)
 g.para(L,320,w,'8,192 個 Sobol 取樣、64 個端點組合、7 個指定姿勢。活動件離桌至少 4 mm，非相鄰剛體留 2 mm。相鄰關節另以 0.25° 檢查。',10.3,16.2)
 g.fig('f',L,388,w,149,faint,6,pad=1)
 g.h(x,119,'受限彎段優先檢查',rw,ink,13)
 v=read(M/'routes/envelope_F.json')['curve']
 rows=[]
 for k,h in [('12a','基座到肩'),('23a','肩到上臂'),('34a','肘到前臂'),('45b','42 到 J5'),('56a','J5 到 43'),('C12','相機底座'),('C34','相機肘彎'),('C56','相機旋腕')]:
  r=v[k];rows.append((k,h,short(r['radius_min']),fnum(r['gap_min'],3)))
 g.table(x,146,[54,110,93,rw-257],['段','位置','最小 R','模型間隙'],rows,21.8,9.6,'llrr',(0,2,3),[3,5])
 g.para(x,359,rw,'表為 F 曲線庫的中心線半徑與距離場估算，單位 mm。另以膠囊和三角面複查 F 272、L 251 個姿勢，45b 最小間隙約 0.438 mm，對應肩肘接近極限的組合。',10.1,15.6)
 g.band(x,438,rw,95,'低速測試時要看得到活動彎','線束模型不能預測每次運動時的實際扭轉、塌垂和磨耗。若實測需要更大彎曲半徑，應先退回中位、縮限或調整線道，不可拉緊接頭。','warn',10.1)
def conceal(g):
 d=read('06_design/conceal/surface.json')['results'];orb=d['orbit'];prod=d['product']
 g.page('hidden','E','線藏到哪裡，看得到多少','同一組線、相同姿勢比對短蓋及延伸蓋。沿水平方向每 30° 看一次，仰角 16°。只計畫面內可見線身的投影面積，單位 mm²。','06_design/conceal/index.html    /    06_design/conceal/surface.csv    /    src/coverview.py')
 w=(B-14)*.5
 for i,(key,title) in enumerate([('duo7','操作側    通道靠邊，保持枝幹間的透空。'),('H_rear','機背側    延伸蓋順著回彎包住板端和腕端。')]):
  x=L+(w+14)*i
  g.fig(key,x,112,w,192,faint,5,pad=3)
  g.caption(x,311,w,title)
 def row(key,label):
  r=orb[key]
  return (label,)+tuple(f'{r[k]:,.1f}' for k in ['bare','short','extended'])+(f"{r['reduction_percent']:.1f}%",)
 g.table(L,342,[112,71,71,71,76],['12 視角平均','拆蓋','短蓋','延伸蓋','比短蓋少'],[row(*i) for i in [('L','主臂 BUS'),('F','從臂 BUS'),('both','兩臂 BUS'),('CAM','相機預留線'),('all','三路合計')]],26.5,9.65,'lrrrr',(1,2,3,4),[2,4])
 x=L+425;rw=R-x
 g.h(x,345,'在首頁角度，兩臂 BUS 少露 %.1f%%'%prod['both']['reduction_percent'],rw,sea,12.9)
 g.para(x,371,rw,'這是 START 首圖角度下的結果，沒有加裝相機。環繞比較另採維修姿勢。線的長度沒有因此減少。從資料夾開啟藏線對照頁，可放大看相同角度的接縫。',10.2,15.5)
 g.para(x,440,rw,'環繞結果以 01 板端和 34 前臂段最明顯，分別少露 %.1f%%、%.1f%%。45 俯仰段只少 %.1f%%。留出活動線彎，避免硬蓋搭過兩個旋轉件。'%tuple(orb[k]['reduction_percent'] for k in ['01','34','45']),10.2,15.5)
 g.caption(L,519,B,'投影以每像素 0.21 mm 在中心取樣。照片、線色或照明改變，肉眼可見程度也會改變。')
def pairs(g):
 for key,a,title,deck,seq,col,tip in [
 ('LB','L','紫色主臂    握把一側的 BUS','檢查從底座到手掌的一整條路徑。握把側窗和扳機都應維持透空。','03    04    23    22    33    32    42    43',vio,'J6 收於握把上緣。先用手慢慢走完扳機行程，再握住把手測試。線彎不可被拇指推入扳機，也不可穿越握把的分枝。'),
 ('FB','F','薄荷綠從臂    夾爪驅動側的 BUS','肩與腕各保留可滑動的弧線，橘色工具端另有一個馬達。','03    04    23    22    33    32    42    43',sea,'末段 56 線從 43 離開，接入夾爪馬達。轉腕時先看線彎，然後看齒條行程。判斷線是否被拉直，切勿用齒條夾住線尾。'),
 ('FC','F','薄荷綠從臂    相機線獨立走另一面','圖中放入藍色線作為檢查。沒有安裝相機時，保留八片蓋下方的空槽。','05    13    25    24    35    34    41    52',blue,'相機線從機背進入，靠肩的 F13 只限制橫向跳脫。留出縱向的滑動距離。F52 到鏡頭之間預留插頭出入，避開齒輪和導桿。')]:
  g.page('pair'+key,'E',title,deck,'04_cad/illustrations/'+key+'_closed.png    /    04_cad/illustrations/'+key+'_open.png    /    04_cad/wiring/'+a+'_centreline.csv')
  w=(B-14)/2
  for i,(suffix,lab) in enumerate([('closed','裝上延伸蓋'),('open','同一姿勢拆開線蓋')]):
   x=L+(w+14)*i
   g.h(x,114,lab,w,col if not i else ink,12.6)
   g.fig(key+'_'+suffix,x,139,w,274,faint,5,pad=5)
  g.h(L,437,'底座到末端     /     '+a+' 件號',w,ink,11.8)
  g.text(L,467,seq,12.2,col,'MB','l',w)
  g.para(L,499,w,'依各自的外形及圖號裝配。左右不可對換。',10.2,15,mut)
  g.para(L+w+15,437,w-2,tip,10.7,17.5)
def refits(g):
 g.page('refit','E','把活動線彎帶離護蓋邊緣','沿用短蓋時的線彎曾碰到延伸蓋。兩臂各修正肩部 12b、腕部 45a。保持兩端位置與方向，調整中間的彎曲形狀。','02_mechanism/routes/refit_F23.json    /    02_mechanism/routes/refit_F32.json    /    src/refit_audit.py')
 d=[read(M/'routes'/('refit_'+k+'.json')) for k in ['L23','F23','L32','F32']]
 rows=[(r['cover'],r['span'],fnum(r['length_target_mm'],2),fnum(r['largest_path_shift_mm'],3),fnum(r['largest_length_error_mm'],4),fnum(r['bend_min_knots_mm'],2),str(r['counts']['accepted_intervals']),f"{r['counts']['capsule_triangle_queries']:,}") for r in d]
 g.table(L,118,[71,68,99,109,112,103,89,B-651],['延伸蓋','活動段','目標長度','最大位移','最大長差','最小彎半徑','區間','幾何查詢'],rows,24.2,9.9,'ccrrrrrr',(0,1,2,3,4,5,6,7),[0,2])
 w=(B-16)*.5
 for i,(h,txt) in enumerate([('肩部    J1 的迴轉和 J2 的抬降','12b 貼近上臂的 23。移動那一小段線，讓迴轉時線彎不會擦到延伸端。不要把線硬塞入枝幹之間。動作前先緩慢掃過兩個方向。'),('腕部    J4 的上下俯仰','45a 經過前臂的 32。沿長槽放平，鉸鏈外需要有轉彎的活動空間。若線材的動態最小彎曲半徑大於表中半徑，先調大線彎並縮限。')]):
  x=L+i*(w+16);g.h(x,264,h,w,[vio,sea][i],12.3)
  g.para(x,290,w,txt,10.4,16)
 g.stats(L,367,B,[('修正的線段與蓋件','4 組'),('間隙下界','0.325 mm',sea),('查詢合計',f"{sum(r['counts']['capsule_triangle_queries'] for r in d):,}"),('未解區間','0')],58)
 g.band(L,447,B,84,'適用範圍','表內尺寸為 mm，半徑取離散曲線。間隙只涵蓋表內的線對蓋。按 Ø3.2 圓線、0.5° 位置間線性內插，再細分驗證。真實線若更粗、更硬、可用長度不同或因重力下垂，需另做運動與磨耗檢查。','warn',10.1)
def lift_detail(g):
 g.page('underside','E','03    鬆開兩側卡舌，沿回彎斜退','控制板下方的 03 包住約半圈線。保持線在原位，圖中向左是機背。兩臂相同。先拔外接電源及 USB，留出機背空間，托穩底座。','02_mechanism/lift_F03.csv    /    02_mechanism/lift_L03.csv    /    src/lid_travel.py')
 w=(B-20)/3
 for i,(j,tt,desc) in enumerate([(0,'01    鬆扣','從側窗撥開兩片卡舌。直往下拉 2 mm 會碰到上方線段，避免勾住板端插頭。'),(4,'02    沿弧線往後','扣座稍微下移，彎端往上仰。沿機背方向退約 16 mm。保持蓋口朝向線身。'),(7,'03    拉開並回正','退出底座投影後回正，讓彎段從側面滑離。若要拔板端插頭，到這一步才握外殼拔出。')]):
  x=L+(w+10)*i;g.fig('liftF03_'+str(j),x,114,w,163,faint,4,pad=1)
  g.h(x,290,tt,w,sea,11.7);g.para(x,313,w-3,desc,10.1,15.3)
 data=read(M/'lift_F03.json');row=data['knots']
 g.table(L,382,[90,84,86,80],['參考位置','向後 mm','向下 mm','彎端仰角'],[(lab,fnum(row[j][0],2),fnum(row[j][1],2),fn(row[j][2])+'°') for j,lab in [(1,'離扣'),(2,'滑離'),(4,'越過線彎'),(5,'繼續後退'),(7,'退出')]],23,9.45,'lrrr',(1,2,3),[2])
 x=L+360;rw=R-x;g.h(x,383,'實際拆裝以不勾線為準',rw,ink,12.3)
 g.para(x,410,rw,'表列模擬路徑的幾個位置，均相對裝配點。回裝時反向操作。各臂檢查 %d 個位置。距線最近 %.3f mm，離桌至少 %.2f mm。扣舌已釋放，前 2.05 mm 不計卡座。其後距座最近 %.3f mm。'%(data['n'],data['min_flex'][7],data['min_bed'][9],data['min_body'][5]),10.05,15.4)
 g.para(x,489,rw,'這些尺寸用來辨識方向。若碰線或卡住，先停下查看扣舌。未計外接線、手指及印件翹曲。',10.0,15.2,rus,True)
 g.page('wristcap','E','F43    向肘部斜退，讓開指端出線','這裡是從臂的腕部出線。直拔會勾住固定不動的 56b 線彎。圖左為橘色夾爪，圖右通往肘部。主臂 L43 形狀不同，請按件號辨認。','02_mechanism/lift_F43.csv    /    02_mechanism/clear_service_F.json    /    02_mechanism/clear_service_L.json')
 for i,(j,tt,desc) in enumerate([(0,'01    先離扣','鬆開兩側卡舌，垂直蓋座抬起約 2.5 mm。繼續直拉到 8.5 mm 會碰到線。'),(2,'02    同步朝圖右退','每向外 10 mm，同時朝肘部退 7 mm。從座面抬起到 18 mm 時已後退約 11 mm。'),(3,'03    讓彎段滑出','保持方向，讓線從曲面下方滑出。檢查末端有無刮痕，再把 56 線從側面取出。')]):
  x=L+(w+10)*i;g.fig('liftF43_'+str(j),x,114,w,165,faint,4,pad=1)
  g.h(x,293,tt,w,sea,11.7);g.para(x,316,w-2,desc,10.1,15.3)
 d=read(M/'lift_F43.json')
 g.stats(L,386,B,[('檢查位置',str(d['n'])),('離座面終點','56 mm'),('剛體最近','%.3f mm'%d['min_body'][5]),('距線下界','1.5 mm')],58)
 g.band(L,461,B,73,'其餘 21 片按座面法向卸下','本姿勢下，另 21 片各自向外 18 mm 均通過幾何抽查。按住槽座、釋放卡扣再取蓋。F43 退蓋數字採局部座標。線距查到 1.5 mm 即停止。實物還需測插拔力與人手可達性。','info',10.15)
def make(g):
 for func in (intro,conceal,pairs,bus,lengthsheet,hood,camera,lens,service,lift_detail,refits,sweep):func(g)
