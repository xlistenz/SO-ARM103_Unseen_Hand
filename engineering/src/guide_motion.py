"""Chapter G. Label all numerical claims as estimates. Joint discharge is out of scope."""
from guidebase import *
from guide_fea import chart,mix
Q=A/'reach'
Rated=.980665
Res=.04
Fmax=1.10
def buf(t,m):
 return t*Fmax+Res+float(m)*9.80665*15.e-6
LABELS=['近端下取','桌面下取','遠端下取','直腕側取','抬腕側取','外緣側取','大件高傾角','窄件低傾角','大件低傾角']
def mapxy(g,x,y,k,table):
 cols=[sea,'6DC9B3',gold,'C6D5DE']
 sx=k/480.
 sy=sx
 X=lambda z:x+z*sx
 Y=lambda z:y+(570-z)*sy
 px=sx*5
 gr=[0,0,0,0]
 for r in table:
  xx=float(r['x']);zz=float(r['z'])
  n=buf(float(r['net_Nm']),100)
  c=0 if n<=.90 else 1 if n<=Rated else 2 if float(r['net_Nm'])<=Rated else 3
  gr[c]+=1
  g.rect(X(xx-2.5),Y(zz+2.5),px+.26,px+.26,cols[c])
 for x1 in [0,100,200,300,400,480]:
  g.line(X(x1),Y(0),X(x1),Y(570),'AABFCB',.44,(1,3))
  g.text(X(x1),Y(0)+5,str(x1),8.9,body,'M','c')
 for y1 in [0,100,200,300,400,500,570]:
  g.line(X(0),Y(y1),X(480),Y(y1),'AABFCB',.44,(1,3))
  g.text(X(0)-6,Y(y1)-4,str(y1),8.9,body,'M','r')
 g.line(X(0),Y(0),X(480),Y(0),ink,.85);g.line(X(0),Y(0),X(0),Y(570),ink,.85)
 g.text(X(240),Y(0)+19,'離 J1 的前向距離 X　mm',9.5,mut,'JB','c')
 g.text(x-18,y-18,'指尖高度 Z　mm',9.7,mut,'JB')
 return zip(gr,cols)
def ranges(rows):
 if not rows:return '-'
 return ' + '.join(str(int(i))+' - '+str(int(j)) if i!=j else str(int(i)) for i,j in rows)
def gplot(g,x,y,w,h,case):
 data=csvread(Q/(case+'.csv'));tmax=float(data[-1]['t_sec'])
 X,Y=chart(g,x,y,w,h,[0,5,10,15,20,25,30,35],[0,.25,.5,.75,1],'時間　秒','含餘量 N·m')
 loaded=[r for r in data if r['carried'] in ['1','1.0']]
 assert loaded
 a=X(float(loaded[0]['t_sec']));b=X(float(loaded[-1]['t_sec']))
 g.rect(a,Y(1),b-a,Y(0)-Y(1),ice)
 g.text((a+b)/2,Y(.36),'夾物',8.8,sea,'JB','c')
 g.line(X(0),Y(Rated),X(35),Y(Rated),rus,1,(3,2))
 for t,c in [('with_reserve2',vio),('with_reserve3',sea)]:
  g.poly([(X(float(r['t_sec'])),Y(float(r[t]))) for r in data[::3]],stroke=c,sw=1.6,close=False)
def make(g):
 d=read(Q/'extrema.json');ext=read(Q/'extension.json')
 grid=csvread(Q/'tip_xz.csv');fp=read(Q/'fixed_pitch.json')
 trials=read(Q/'trial_torque.json');reg=read(Q/'registration.json')['cases']
 resp=read(Q/'path_response.json')['scenarios'];curr=read(A/'electrical/current.json')['cases']
 gap={k:read(Q/(k+'_clearance.json')) for k in trials}
 g.page('reach','G','幾何可以伸多遠，肩部能撐到哪裡','從動臂以 J1 軸為水平距離原點。端點是兩指尖之間的中點。全伸圖供幾何比較，實機請從收臂、低速、無載開始。','03_analysis/reach/extension.json    /    03_analysis/reach/extension_items.csv    /    03_analysis/reach/extrema.json    /    [4] [9]')
 g.fig('ext',L,115,460,183,bg=faint,rad=5,pad=6)
 x=L+477
 g.h(x,118,'全伸 100 g 的肩部重力矩',R-x,vio,12.8)
 y=147
 for k,title in zip(['PETG','motor','object','shaft','screw','wire','bearing'],['PETG 件','伺服','100 g 物品','兩支光軸','螺件等','線束','軸承']):
  v=ext['by_group'][k]
  g.text(x,y,title,9.6,body,'JB')
  g.rect(x+63,y+3,151,6,pale,2);g.rect(x+63,y+3,max(1.,151*v/.60),6,org if k=='object' else vio,1.1)
  g.text(R,y,fnum(v,3)+' Nm',10.2,ink,'MB','r');y+=21
 g.stats(L,315,B,[('幾何半徑','482.8 mm'),('全伸空載肩矩','1.423 N·m',rus),('全伸 100 g 肩矩','1.866 N·m',rus),('12 V 型號額定','0.981 N·m',sea)])
 g.para(L,396,B,'J2 軸位於 X = 30.4 mm、Z = 119.0 mm。全伸時 100 g 物品約有 452.4 mm 的水平力臂。即使把全部 PETG、軸承、螺絲和線材重量設為零，僅馬達、雙軸與 100 g 仍需 1.190 N·m。延伸範圍受伺服能力制約。',10.7,17,limit=3)
 g.band(L,458,B,78,'100 g 取放起點','首次用 H 章空桌 R160 低處空跑，再逐步升載。幾何上界接近 SO-102 公開的 483 mm。C018 的 10 kgf·cm 額定值換算為 0.980665 N·m，不能用停轉值當作連續額度。','warn',10.55)
 g.page('map','G','100 g 靜態可達區','依 5 mm 間距逐點找出使最大關節重力矩最小的姿態。各格可能有不同指向與肘部姿態，兩個綠點之間仍需另外查整段路徑。','03_analysis/reach/tip_xz.csv    /    03_analysis/reach/grid.json    /    src/reach.py    /    Engineering.html')
 vals=mapxy(g,L+25,141,303,grid)
 x=L+358;w=R-x
 g.h(x,116,'6,934 個有幾何解的格點',w,vio,13.6)
 for i,((n,col),lbl) in enumerate(zip(vals,['含餘量後不超過 0.90 N·m','含餘量後介於 0.90 與額定值之間','原重力矩合格，加餘量後超限','原重力矩即超限'])):
  y=147+i*23
  g.rect(x,y,13,13,col,2)
  g.text(x+24,y,lbl,10.7,body,'J')
  g.text(R,y,f'{n:,}',10.7,ink,'MB','r')
 g.line(x,246,R,246)
 g.fact(x,261,w,'如何計算餘量','取 J1 到 J5 的最大絕對力矩，放大 10%，再加 0.040 N·m 阻力與物品偏心 15 mm 的重力矩。100 g 時，原重力矩門檻約 0.842 N·m。J6 夾持另算。',10.6,vio)
 g.fact(x,340,w,'這張圖的條件','J1 = 0°、J5 = 2.789°，腕俯角由 -100° 到 120° 每 2° 嘗試，搜尋兩種肘姿。採用剛體、完整爪掃掠及桌面檢查。留白可能源自角度取樣或干涉，未逐點驗證線材、物件或兩臂互動。',10.5,vio)
 g.band(x,440,w,95,'查一個具體位置','以瀏覽器開啟 Engineering.html 的工作範圍頁，切換空載、50、100、125 g 或相機情境，選取格點讀取姿態與所需扭矩。','blue',10.6)
 g.page('limits','G','指定高度或俯角，距離會跟著改變','上表用多個起始姿態連續搜尋最大半徑。下表改為固定高度與俯角，在 X 方向每 1 mm 檢查一點。俯角 0° 水平，90° 垂直向下。','03_analysis/reach/extrema.json    /    03_analysis/reach/fixed_pitch.json    /    03_analysis/reach/fixed_pitch.csv')
 rows=[]
 for tag,label in zip(['all','low','side','steep80','down'],['Z 8 - 570　自由俯角','Z 8 - 25　自由俯角','Z 60 - 380　水平','Z 8 - 25　俯角 80°','Z 8 - 25　垂直']):
  row=d[tag];best=row['100g_with_margin']
  rows.append([label]+[fn(row[k]['radius']) for k in ['geometry','empty','empty_with_margin','100g','100g_with_margin','100g_camera_margin']]+[fn(best['z'])+' / '+fn(best['pitch'])+'°'])
 g.table(L,114,[170,69,69,85,77,86,97,B-653],['限制　mm','幾何','空載','空載含餘量','100 g','100 g 含餘量','另加相機含餘量','100 g 最遠 Z / 角度'],rows,22,9.5,'lrrrrrrc',range(1,8),[0,4])
 g.para(L,257,B,'最右欄對應無相機且含餘量的 100 g 位置。相機情境另加腕端 30 g 和沿線 15 g，實際只預留線路與空間。',10.1,15.4,limit=1)
 g.h(L,284,'固定條件下的前向區間　mm',B,vio,12.5)
 rows=[]
 for h,deg in [(8,90),(15,90),(25,80),(15,75),(15,30),(100,0),(119,0)]:
  r=fp[f'z{h}_a{deg}'];rows.append([h,str(deg)+'°']+[ranges(r[k]) for k in ('geometry','empty_reserve','100_nominal','100_reserved','100_camera_reserved')])
 g.table(L,308,[62,80,134,117,125,124,B-642],['Z mm','俯角','幾何','空載含餘量','100 g','100 g 含餘量','另加相機含餘量'],rows,21,9.55,'c'*7,range(7),[1,6])
 g.para(L,496,B,'區間只含該高度與俯角下通過的點，未包括進入、離開和搬運。若物體有高度，請用指尖落點的 Z，並為指背、手腕及物體底面另留空間。',10.6,16.5,limit=2)
 g.page('stations','G','九組取放基準與擺放位置','各自以從動臂 J1 中心為原點，+X 向桌內，+Y 向左，Z = 0 是桌面。從 Y 負側送到正側。物品和分隔物只供模擬與實測對照。','src/trial.py    /    03_analysis/reach/trial_torque.json    /    UnseenHand.html')
 rows=[]
 for i,(k,rec) in enumerate(trials.items()):
  m=rec['metrics'];p=m['object_centres'];s=m['tip_pick']
  rows.append([k,LABELS[i],str(int(s[0]))+' / '+fn(s[1])+' / '+str(int(s[2]))+'°',int(m['plate_height']),fn(p[0][0])+' / '+fn(p[0][1]),fn(p[1][0])+' / '+fn(p[1][1]),fn(p[0][2])])
 g.table(L,115,[105,95,145,68,136,136,B-685],['路徑代號','取法','指尖 R / Z / 俯角','台高','起點物心 X / Y','終點物心 X / Y','物心 Z'],rows,22.9,9.7,'llccrrr',(0,2,3,4,5,6),[0,4])
 g.para(L,358,B,'長度單位為 mm。物心和指尖半徑不同。側取 R300 時物心約在 286 mm。取放前先手動合攏判斷接觸方向，物品平面應與夾指內面平行。',10.3,16,limit=2)
 g.h(L,394,'測試件　寬 × 高 × 徑向深度',B,vio,12.5)
 g.table(L,417,[203,133,123,123,B-582],['適用情境','尺寸 mm','接近開口 mm','J1 左右擺角','支承與障礙物'],[
 ['near、table','40 × 34 × 30','62','±28°','桌面，26 mm 高隔板'],
 ['side、level、edge','40 × 44 × 26','62','±22°','兩個 53 × 32 mm 台面'],
 ['tilt','40 × 60 × 26','62','±22°','桌面，26 mm 高隔板'],
 ['cube_232、cube_292','75 × 75 × 75','82','±25° / ±22°','桌面，26 mm 高隔板']],23.4,9.9,'lcccl')
 g.page('path1','G','從桌面下取，再試墊高側取','圖例使用實際裝配、線束及取放序列。黃色為測試件。為方便看清動作，圖中省略了固定桌面的木工夾。','04_cad/illustrations/    /    03_analysis/reach/table_180.csv    /    03_analysis/reach/level_300.csv')
 w=247
 for j,(u,v,title,desc,tag) in enumerate([('pickup','swing','下取　R180','俯角 90°、指尖 Z9。夾妥後抬至 R185、Z51，俯角改為 76°。轉過中線的 26 mm 高隔板，名義上物品最低點與隔板相隔約 12.6 mm。','table_180'),('level','lift','側取　R300','物品放在高 94 mm 的台面。水平接近，指尖 Z116。輕提後仰起 8°，以 Z146 轉移。先放穩、開爪、上移退離物品，再迴轉。','level_300')]):
  y=115+j*212
  for k,f in enumerate((u,v)):
   x=L+k*(w+10);g.fig(f,x,y,w,200,bg=faint,rad=5,cover=True)
   g.tag(x+8,y+8,['接近與合爪','抬起與轉移'][k],deeps,8.6)
  x=L+w*2+28
  g.label(x,y+6,tag,mut,10.5)
  g.h(x,y+31,title,R-x,vio,14.6)
  g.para(x,y+58,R-x,desc,10.5,17.5,limit=6)
  m=trials[tag]['100']
  g.text(x,y+164,'週期 '+fn(m['time_s'])+' s　帶載約 '+fn(m['duration_loaded_s'])+' s',10.2,sea,'JB')
 g.page('path2','G','寬件與低角度側取需要額外對位','75 mm 立方體以 82 mm 開口接近，每側只剩 3.5 mm。低角度的兩例還需要主動臂 J2 的獨立偏置，避免握把碰桌。','03_analysis/reach/cube_232.csv    /    03_analysis/reach/tilt_285.csv    /    03_analysis/reach/cube_292.csv')
 gapx=11;ww=(B-2*gapx)/3
 for j,(name,lbl,sub) in enumerate([('cube','cube_232','俯角 71°　主從 J2 同步'),('tiltclose','tilt_285','俯角 25°　L2 另偏 -24°'),('largebox','cube_292','俯角 15°　L2 另偏 -24°')]):
  x=L+j*(ww+gapx)
  g.fig(name,x,115,ww,179,bg=faint,rad=5,cover=True)
  g.tag(x+8,124,lbl,deeps,8.7)
  g.text(x+ww/2,303,sub,10.5,vio,'JB','c')
 p=g.fig('largepair',L,334,341,202,bg=faint,rad=5,cover=True)
 x=L+360
 g.h(x,337,'左圖兩臂的肩部角度不可直接複製',R-x,vio,12.8)
 g.para(x,362,R-x,'兩例均採 L2 = F2 - 24°，其餘定位軸同角。若沿用一比一控制，請跳過這兩例。需先在控制端定義偏置，再以實際零位和角限驗證，避免切換時跳動。',10.6,16.8,limit=4)
 g.band(x,438,R-x,97,'先確認閉合面','模型使用平整、對稱的兩個平面。實物有圓角、偏心、軟包材或光滑表面時，改用實際尺寸先試。75 mm 方塊的抗偏位能力較低，從窄件逐級放寬。','warn',10.3)
 g.page('demands','G','同一路徑，增加物重或相機會如何','各欄為 J1 到 J5 含餘量後的最大值，單位 N·m。取靜態及運動的較大者，以 0.980665 為門檻。含物件形狀與慣量，未含夾爪 J6。','03_analysis/reach/trial_torque.json    /    03_analysis/reach/registration.json    /    src/trial.py    /    src/guard.py')
 rows=[]
 def demand(v):return fnum(v,3)+(' *' if v>Rated else '')
 for i,(k,t) in enumerate(trials.items()):
  s=t['100'];rows.append([k,'J'+str(1+int(np.argmax(s['reserved'])))]+[demand(t[col]['overall']) for col in ['0','50','100','110','125','optional_camera_F']]+[demand(reg[k]['torque_100g_Nm']['combined'])])
 g.table(L,115,[108,60,72,72,77,77,77,115,B-658],['路徑','主限軸','空載','50 g','100 g','110 g','125 g','100 g + 相機','100 g + 偏重'],rows,20.8,10,'lcrrrrrrr',range(9),[0,4])
 g.para(L,337,B,'* 超過門檻。主限軸按 100 g 計。偏重假設列印件多 5%、每顆伺服 60 g、每段線 8 g，相機與偏重兩欄分開試算。圖中紫線 J2、綠線 J3、淡綠為帶載時段，橘色虛線為額定值。',10.3,15.7,limit=2)
 w=(B-18)/2
 for i,k in enumerate(['near_160','edge_314']):
  xx=L+i*(w+18)
  g.label(xx+w-6-fontw(k,10,'MB'),376,k,vio,10)
  gplot(g,xx,373,w,165,k)
 g.page('clear','G','同步走完整圈後，檢查最小淨距','定位軸、夾爪與物品按五次曲線插補。力矩取樣 100 Hz，幾何與線束檢查 25 Hz。保留預期的指面接觸及物品落桌，單位 mm。','src/cycle.py    /    03_analysis/reach/*_clearance.json    /    03_analysis/reach/*_clearance.csv')
 rows=[]
 for k,m in gap.items():
  r=m['minima'];w=m['while_turning']
  rows.append([k,m['rows'],short(r['table_F']),short(r['table_L']),fnum(min(r['cable_L'],r['cable_F']),3),short(r['interarm_y_bound']),short(r['environment_cap14']),short(r['item_nonjaw_cap20']),short(w['item_to_furniture_cap40'])])
 g.table(L,115,[106,55,72,72,78,99,97,97,B-676],['路徑','幀數','F 對桌','L 對桌','臂內線束','兩臂 Y 間隔','對環境','物對非指部','轉移時物對台'],rows,21.6,9.9,'lrrrrrrrr',range(9),[0,4])
 g.para(L,348,B,'末三欄搜尋上限依序是 14、20、40 mm，到上限代表至少有該距離。兩臂 Y 間隔採外包範圍的分離量。F 和 L 軸心沿 Y 相距 500 mm，兩底座的 +X 方向平行，桌邊在 X = -65 mm。',10.4,16.4,limit=3)
 g.fig('trio',L,401,224,136,bg=faint,rad=5,cover=True)
 x=L+245
 g.h(x,403,'7,239 幀均通過指定的剛體與走線條件',R-x,vio,12.8)
 g.para(x,431,R-x,'兩臂外部線材的最小模擬間隙為 1.65 mm。線束在實體中會滑移、回彈，支撐殘料也可能勾住活動彎。抽樣不保證兩幀間無干涉。組裝後需先斷電、托住重量、慢慢走每段，並按實際情況縮小行程。',10.45,16.7,limit=4)
 g.text(x,515,'兩臂採相同的座標方向。轉移時手和線材都不得進入夾爪或關節間。',10.3,rus,'JB',maxw=R-x)
 g.page('sag','G','下垂和角度誤差會吃掉多少空間','對每條取放路徑取樣。下垂只計連桿。角度偏差在五個定位軸獨立取正負，枚舉 32 種組合。表內長度單位 mm。','03_analysis/reach/path_response.json    /    03_analysis/reach/registration.json    /    03_analysis/reach/*_response.csv')
 rows=[]
 for k,d0 in resp.items():
  z=reg[k]['combined_pose']
  rows.append([k,short(d0['follower']['peak']),short(d0['follower_z_mm']['peak']),short(d0['min_tip_Z_mm_after_link_sag']),short(d0['worst_perturbed_Z_plus_sag_mm']),short(z[0][1]),short(z[2][1]),short(z[3][1])])
 g.table(L,115,[109,93,83,110,105,90,95,B-685],['路徑','端點位移','垂向量','下垂後最低 Z','再加 ±0.5°','單側 0°','單側 ±0.25°','單側 ±0.5°'],rows,20.6,10.05,'lrrrrrrr',range(8),[0,4])
 g.para(L,339,B,'最低 Z 以桌面為基準，在墊高路徑還要扣掉當地台高。最後三欄為閉合前，假設物體另有 1 mm 擺放誤差、±0.25° 轉角及 0.30 mm 開口損失後，兩個理想夾持平面中較小的單側淨距。已計空載彈性平移，未計彈性旋轉。',10.4,16.6,limit=3)
 w=(B-16)/2
 g.band(L,412,w,123,'先處理對位，再提高重量','75 mm 方塊在 ±0.25° 僅約 0.31 到 0.45 mm 單側空間。±0.5° 時兩個大件算例都為負，有撞指風險。先用較窄物件，調整擺放中心與開爪重複性。','warn',10.35)
 g.band(L+w+16,412,w,123,'現場記錄','調整時先移除載荷並托住手臂。量空載位置與夾住後的位置差，再比對表中量級。檢查齒隙、軸承座、桌夾、列印層和手腕螺絲，不能只靠修改座標消除偏差。','blue',10.35)
 g.page('baseforce','G','桌夾與主動臂手感的估計','主動臂假設未施加主動支撐力矩。用等效 60 mm 力臂求平衡所需的手部合力與合矩，忽略齒輪阻力、回差和手指扳機力。','src/response.py    /    03_analysis/reach/path_response.json    /    04_cad/sections/')
 rows=[]
 for k,d0 in resp.items():
  a=d0['base_F'];b=d0['base_L']
  rows.append([k,short(d0['balance_N']['peak']),fnum(d0['balance_M_Nm']['peak'],3),short(d0['leader_held']['peak']),short(a['each_down_N_nominal']),short(a['max_4N_screen_each_N']),short(b['each_down_N_nominal']),short(b['max_4N_screen_each_N'])])
 g.table(L,115,[105,90,98,113,95,98,85,B-684],['路徑','手力 N','手矩 N·m','握把位移 mm','F 單夾 N','F 受擾 N','L 單夾 N','L 受擾 N'],rows,20.9,10.15,'lrrrrrrr',range(8),[0])
 g.para(L,347,B,'以底座和桌面的實際支承外形求平衡，假設兩夾下壓力相同、摩擦係數 0.25。受擾欄另在端點施加 4 N 水平力，掃過 16 個方向，取不致翻倒或水平滑動的較大需求。未核證繞垂直軸的抗滑力。',10.45,16.9,limit=3)
 g.band(L,420,B,114,'表內是每個夾點的理想靜態下限','兩側都要用套件木工夾，確認壓頭接觸完整、桌板平整。不能由這些數字反推實際鎖緊扭矩。用可辨識的桌緣標記確認到位，先空跑再放輕物。若座體滑動、桌板變形或 PETG 變白，立即停下卸載。長時間夾緊後需重查壓痕與鬆動。','warn',10.6)
 g.page('power','G','從動臂電流、線壓降與熱的敏感度','僅試算 12 V C018 系統。假設控制板端電壓固定，以 0.18 A 空轉、2.7 A 停轉兩點線性內插。實際電流和溫度須量測。','03_analysis/electrical/current.json    /    src/supply.py    /    [1] [4]')
 rows=[]
 for k,rec in curr.items():
  z=rec['daisy_chain'];zT=rec['delta_T_proxy']
  rows.append([k,short(rec['peak_simultaneous_A']),short(rec['average_supplied_A'])]+[short(z[r]['lowest_at_J6']) for r in ['0.02','0.05','0.09']]+[fnum(max(z['0.05']['linear_torque_screen_ratio']),3),fn(max(zT[1]['delta_nominal_K']))+' / '+fn(max(zT[3]['delta_nominal_K']))])
 g.table(L,115,[102,87,80,92,92,92,102,B-647],['路徑','同時峰值 A','平均 A','0.02 Ω 末端 V','0.05 Ω 末端 V','0.09 Ω 末端 V','0.05 Ω 比值','60 秒溫升 K'],rows,20.3,9.9,'lrrrrrrr',range(8),[0,4])
 g.para(L,334,B,'每段等效來回電阻含接點，沿六段逐段累加壓降。假設扭矩容量隨電壓線性下降，則比值大於 1 可能超限。立方體 R232、R292 和側取 R314 在每段 0.05 Ω 已超過 1。夾爪全程按代表性夾持扭矩估算，選用表面摩擦 0.45、導向摩擦 0.12。',10.45,16.6,limit=3)
 g.para(L,394,B,'溫升為無間斷重複 60 秒的兩組簡化估計，熱阻與熱容分別取 8 K/W、30 J/K 及 18 K/W、15 J/K。用 I²R 近似發熱，未包含驅動器、減速箱、相機、線材溫升或啟動突波。',10.3,16.2,limit=3)
 g.band(L,451,B,86,'供電驗收要看實物','先核對電源、板卡、線材和接頭的實際額定。不要以這張表設定過流保護或判斷持續夾持時間。避免堵轉，記錄實測電壓、電流和溫升。如有重啟、異味、接頭發熱或電壓異常，立即斷電檢查。','warn',10.35)
