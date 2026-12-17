"""The optional blocks are separate test objects. Never add them to the installed BOM."""
from guidebase import *
def low_page(g):
 flat=A/'flat';report=read(flat/'report.json')['cases'];cases=[report[k] for k in ('ref','B1','B2')]
 g.page('lowdesk','H','首次帶載先走平整空桌，直立低位轉移','R160 起點與終點固定。標準方件用 P02，試重塊用 P08。只在轉移時維持低位，空手先抬高再回程。須清空桌面並移走所有圖紙和量具。','03_analysis/flat/choice.json    /    03_analysis/flat/dense/    /    03_analysis/flat/report.json    /    UnseenHand.html')
 w=208
 for j,(key,txt) in enumerate([('massflat','空桌　指尖 Z21　俯角 90°'),('massfly','越障　指尖 Z51　俯角 76°')]):
  xx=L+j*(w+9)
  g.fig(key,xx,115,w,160,bg=faint,rad=5)
  g.caption(xx,282,w,txt,9.4)
 xx=L+2*w+27;rw=R-xx
 g.h(xx,116,'100 g 方件　最大需求力矩 N·m',rw,ink,12.35)
 xl=xx+30;xr=R-5
 xx0=lambda s:xl+(xr-xl)*float(s)/27.6
 yy=lambda t:255-(float(t)-.45)*181
 for tick in (.5,.7,.9):
  g.text(xl-6,yy(tick)-4.7,f'{tick:.1f}',8.6,mut,'M','r')
  g.line(xl,yy(tick),xr,yy(tick),edge,.55)
 g.line(xl,yy(.980665),xr,yy(.980665),red,.8,(3,2))
 g.text(xl-6,yy(.980665)-4.5,'額定',8.5,red,'JB','r')
 for f,c in [(A/'reach/near_160.csv',rus),(flat/'flat_160.csv',sea)]:
  z=csvread(f)
  vals=[(xx0(r['t_sec']),yy(max(float(r['with_reserve'+str(i)]) for i in range(1,6)))) for r in z]
  g.poly(vals,None,c,1.35,False)
 g.line(xl,255,xr,255,mut,.5)
 for tick in [0,5,10,15,20,25,27.6]:
  x0=xx0(tick)
  g.line(x0,255,x0,258,mut,.55)
  g.text(x0 if tick!=27.6 else R,261,str(tick),8.15,mut,'M','c' if tick!=27.6 else 'r')
 g.text(xx,282,'時間 s',9.2,mut,'J')
 for dx,txt,c in [(88,'平整空桌',sea),(202,'越過隔板',rus)]:
  g.line(xx+dx,287,xx+dx+18,287,c,1.6);g.text(xx+dx+23,281.8,txt,9.4,c,'JB')
 rows=[]
 for label,v in zip(('方件 100 g','B1　單槽','B2　雙槽'),cases):
  rows.append([label,fnum(v['reference_high_Nm'],4),fnum(v['nominal']['peak_Nm'],4),fnum(v['cam_Nm'],4),fnum(v['cam_and_heavy_Nm'],4),
       fnum(v['flex']['min_underside_mm_at_yaw']['0.5'])+' mm',fnum(v['grip']['nominal']['normal_N'])+' N'])
 g.table(L,311,[105,90,90,119,133,120,B-657],['物件','越障','空桌','空桌加相機線組','空桌全加重情境','底面離桌估計','空桌單指力'],rows,21.,9.9,'lcccccc',high=[0])
 g.para(L,409,B,'四欄力矩單位 N·m。相機線組為相機 30 g 和線 15 g，全加重另加上前頁的較重手臂。底面離桌欄只看未加重的空桌轉移，名義 12 mm 扣除臂段下撓及五軸各 ±0.5° 的 32 種角落組合影響。單指力採指面摩擦 0.45、滑座摩擦 0.12。',10.05,15.)
 g.band(L,462,B,77,'轉移全程清空，放下時依實際桌面停止','空桌路線的 J4 最高約 82.48°，距本案檢查上限 84° 還有 1.52°。以 100 Hz 抽查兩種外框共 5,522 幀。誤差估算不含機座晃動、齒隙以外的伺服誤差和滑移。空載先走完整路線，再試 B1。3D 檢視器可在同一時刻切換空桌與越障。','warn',10.2)
def make(g):
 path=P/'blocks'
 stages=read(A/'blocks/report.json')['cases']
 runs=csvread(path/'parts.csv')
 times=read(path/'mass_time.json')['totals']
 g.page('blocks','H','同一夾寬，分兩次試重','可用現成方件，也可用 PETG 選印以下兩件。試重塊不裝在手臂上，不需要螺絲、嵌件或配重。顏色只用於圖解。','05_bambu/blocks/    /    04_cad/blocks/    /    03_analysis/blocks/report.json')
 w=399;x=L+w+17;b=B-w-17
 g.fig('masspair',L,115,w,230,bg=faint,rad=6,cover=True)
 g.caption(L,352,w,'左為 B1 單槽，右為 B2 雙槽。兩件底面 40 × 64，高 34 mm。',9.6)
 g.h(x,116,'用 Bambu Studio 開啟獨立專案',b,ink,13.1)
 g.text(x,141,next(path.glob('*.3mf')).name,9.2,sea,'MB',maxw=b)
 vals=[]
 for k,z in zip(runs,('light','heavy')):
  item=times[z]
  vals.append([k['name'][:2],k['infill'],fnum(item['net_g']),fnum(item['plate_g']),item['time']])
 g.table(x,166,[43,57,68,71,b-239],['識別','填充','淨件 g','全盤 g','預估時間'],vals,25.6,10,'ccccc',(0,),[1])
 g.para(x,258,b,'兩盤均用 0.20 mm 層高、4 道牆、上下各 6 層，無支撐。B1 採 Gyroid 填充，B2 採實心往復線。淨件重量按物件的擠出路徑計算，包含備料的全盤耗用量不能當成夾取重量。',10.3,16.)
 g.see('plates',R,346,'回到主專案排程')
 g.fact(L,389,w,'長邊對夾指，凹槽向上','沿兩個 64 mm 長的側面夾持，開口方向跨 40 mm。短刻線指向每一邊的中點。先量兩側是否平行，再找四個刻線的交點。若底面翹曲或側面有凸點，先停用該塊。',10.4,sea)
 g.fact(x,389,b,'冷卻後逐件秤重','同一卷 PETG 也可能因流量和含水量而改變淨重。記錄秤的解析度、實測重量和版本。若 B2 實際不足 100 g，仍按實重登錄，不計入達標次數。',10.4,rus)
 g.band(L,482,B,57,'','兩件選印合計約 '+fn(sum(x['plate_g'] for x in times.values()))+' g、'+duration(sum(x['time_s'] for x in times.values()))+'。只需要試裝與空載檢查時可跳過。無論用哪件物品，都先確認桌夾、夾爪相位、停止方式、限速與限力，再從低位測試。','grey',10.25)
 g.page('blocktrack','H','用定位十字比較三組越障取放','P01 先標出基座軸與 A、B、C 三對十字。B1 或 B2 用 B、C 對齊 P08 至 P10。一般 40 × 30 × 34 mm 方件才用 A、B 對齊 P02 至 P04。','Templates_1to1_zh-TW.pdf    /    03_analysis/blocks/    /    UnseenHand.html')
 w=(B-24)/3
 for j,(key,label) in enumerate([('massdown','01　從 P08 的 R160 低位對中'),('massclose','02　指尖距桌面 9 mm，兩側貼合'),('massfly','03　低速轉移，灰色隔板只供驗算')]):
  u=L+j*(w+12)
  g.fig(key,u,115,w,170,bg=faint,rad=5,cover=key=='massclose')
  g.caption(u,291,w,label,9.55)
 rows=[]
 for i,(name,v) in enumerate(stages.items()):
  a,b=[v['cases'][z] for z in ['B1','B2']]
  rows.append([f'P{i+8:02}','R'+name[-3:],'J'+str(b['nominal']['joint_index']),fnum(a['nominal']['peak_Nm'],4),fnum(b['nominal']['peak_Nm'],4),fnum(b['heavier_arm'],4),fnum(b['additional_cam'],4)])
 g.table(L,318,[70,103,103,110,110,139,B-635],['圖號','指尖 mm','B2 最高軸','B1 峰值','B2 峰值','B2 + 較重手臂','B2 + 相機與線'],rows,21.5,10.25,'ccccccc',(0,),[0])
 g.para(L,417,B,'表中為含設計餘量的全程峰值，單位 N·m，額定參考 0.9807。較重手臂假設 PETG 增重 5%、每顆馬達 60 g、每段線 8 g。最右欄另以標準手臂加 30 g 相機與 15 g 線材。兩組加重情境各自計算。',10.05,15.3)
 g.band(L,465,B,75,'B2 搭配相機的三條越障路徑都超過額定參考','先保留線槽，不安裝相機。下頁另列空桌方案。R160 與 R180 轉移時都經過同一段姿勢，最大扭矩都在 J3。R190 主導軸改成 J2。夾持時也要看滑移和傳動柱。三條路徑各取樣 691 幀，接觸與裝配誤差仍需實驗確認。','warn',10.3)
 low_page(g)
 g.page('weigh','H','把秤到的重量帶回試算','Fit_Check.html 的「05 取放試驗」下方提供 05 B。試算與實測分開儲存。變更試算輸入不會勾選驗收項目，也不會向設備傳送指令。','Fit_Check.html    /    03_analysis/reach/mass_basis.json    /    03_analysis/reach/reweigh_validation.json')
 w=426;x=L+w+19;b=B-w-19
 g.fig('$weighB',L,114,w,350,bg=faint,rad=5)
 g.caption(L,470,w,'B2 試算畫面。灰字為預設值，沒有實測資料。按「清空試算欄」可復原。',9.35)
 g.fact(x,116,b,'01　選物件，填實重','標準方件與方盒共十條路徑。改選 B1 或 B2 後，使用試重塊切片所得的重心、慣性及四條桌面路徑。輸入過的物件重量仍會保留，換物件要重填。',10.15,sea)
 g.fact(x,213,b,'02　分辨平均和總和','馬達和伺服線輸入單件平均值。光軸、軸承各秤兩個的總重。從動臂 PETG 輸入 36 個淨件的總重，同組內重量按原比例調整。超過試算範圍時停止顯示結果。',10.15,sea)
 g.fact(x,311,b,'03　看最吃力的軸，也看夾爪','B2 越障時假設指面摩擦 0.45、滑座摩擦 0.12，單指法向力峰值約 2.16 N。四柱受力相當時局部餘量約 1.39 倍，只分到兩柱時降到 0.70 倍。這些是接觸假設，無法作為電流設定。',10.15,rus)
 g.see('gripforce',R,428,'查看齒輪與傳動柱')
 g.see('cyclelog',R,453,'列印十次試驗表')
 g.band(L,499,B,41,'','每組重量沿固定姿勢和速度計算。更換幾何、抓取位置或速度時，重新驗證力矩與碰撞。模型沒有包含鬆動、熱衰退或反覆夾持造成的磨耗。','grey',9.95)
