"""Goals, decision summary, part inventory and preparation."""
from guidebase import *
def coverpage(g):
 g.begin('cover','A','不可視之手')
 g.rect(0,0,W,88,white)
 g.logo(L,20,1.48,sea)
 g.text(L+54,16,'不可視之手',31,ink,'JB')
 g.text(L+56,57,'UNSEEN HAND    /    UH02H',10,sea,'MB')
 g.text(R,21,'樹枝骨架雙臂製作手冊',18,ink,'JB','r')
 g.text(R,52,'SO-101 Pro     /     SO-102 平行夾爪改造     /     2026.12',10.4,mut,'JB','r')
 g.fig('!06_design/colors/J_high.png',0,86,W,397,cover=True,dpi=220)
 g.rect(0,483,W,H-483,deeps)
 for x,c,s,desc in [(L,'BBA6F0','L    主動臂','紫色骨架、綠色握把與線蓋'),(L+260,'77DDC6','F    從動臂','橘色骨架、紅色指爪與線蓋'),(L+525,'FFB780','X1 Carbon    /    PETG','0.4 mm 噴嘴與紋理 PEI 板')]:
  g.text(x,500,s,11.5,c,'JB');g.text(x,521,desc,11.5,white,'JB')
 g.line(L,547,R,547,'416171')
 g.text(L,559,'數位試製版    /    圖片由裝配模型產生。五金、線材、握感及 100 g 取放仍須實測。',10,'C7DDE4','J')
 g.text(R,559,'進入目錄  →',10.4,white,'JB','r');g.link('contents',R-112,549,119,31)
def contents(g):
 g.page('contents','A','從清點到第一次取放','點選章名跳頁，或用左側書籤找零件。每頁左下角可回到這裡。','STATUS.md    /    UnseenHand.html    /    Engineering.html    /    Fit_Check.html')
 shortcuts=[
 ('目標、硬體、座標','開箱後先分清兩種電源與馬達。','goals'),
 ('列印、試片、公差','四色分盤、試片與選件。','plates'),
 ('底座到腕組','兩臂前段相同，腕組分開裝。','assembly'),
 ('平行夾爪','用 74 與 82 量規分兩次定位。','gripper'),
 ('藏線與相機','用可拆蓋固定，關節留活動彎。','harness'),
 ('拓樸與結構','比較重量、位移與局部風險。','topology'),
 ('帶載範圍與取放','分開看幾何邊界、載重和路徑。','reach'),
 ('校正與驗收','端點、試重塊、扭矩與溫升。','testing'),
 ('圖檔、資料與來源','查證據、版本和改造範圍。','files')]
 ww=(B-28)/3
 for i,((sec,(zh,en)),(title,desc,key)) in enumerate(zip(SECTIONS.items(),shortcuts)):
  x=L+(ww+14)*(i%3);y=118+(i//3)*109
  c=COL[sec];idx=[n for n,t,a in g.book.values() if a==sec]
  no=f'{min(idx):02d} - {max(idx):02d}' if idx else ''
  g.rect(x,y,ww,98,faint,6);g.label(x+13,y+12,sec+'   /   '+en,c,10.1)
  g.text(x+ww-14,y+12,no,10,c,'MB','r')
  g.h(x+13,y+35,title,ww-26,ink,14)
  g.text(x+13,y+63,desc,10.2,mut,'J',maxw=ww-26)
  g.line(x+14,y+87,x+42,y+87,c,2)
  g.link(key,x,y,ww,98)
 g.h(L,458,'先用 Colors.html 選盤，再依工作開啟下列離線工具',B,ink,13)
 for j,(name,detail) in enumerate([('UnseenHand.html','雙臂、拆裝 59 步、取放 18 種情境'),('Engineering.html','切換材料分率、峰值與半徑高度圖'),('Fit_Check.html','登錄量測、重算負荷及匯出紀錄')]):
  x=L+(ww+14)*j
  g.text(x,486,name,12,[sea,blue,vio][j],'MB')
  g.text(x,505,detail,10,body,'J')
 g.para(L,529,B,'若三維畫面無法開啟，請用支援 WebGL 2 的新版 Edge 或 Chrome。檔案沒有硬體控制功能。',9.2,13,mut)
def goals(g):
 g.page('goals','A','第一次製作要先確認什麼','主臂用手示教，從臂透過雙光軸做平行夾取。兩臂共用一套 Pro Kit，額外金屬件只有兩支光軸與兩顆法蘭軸承。','01_inputs/BOM.csv    /    03_analysis/reach/extrema.json    /    05_bambu/roundtrip.json')
 d=read(A/'reach/extrema.json')
 at=lambda q:fn(d[q]['100g_with_margin']['radius'])
 g.stats(L,116,B,[('兩臂正式列印件','56 件'),('夾爪機械開口','0 - 84 mm'),('幾何半徑上限','482.8 mm'),('100 g 靜態含餘量',at('all')+' mm',blue)],61)
 left=351
 checks=[
 ('01    先把五金兩邊分好','兩臂合計用 12 顆伺服、90 顆 M3 和 60 顆 PA2。依下頁逐項清點。若少了螺絲、盤件或線材，暫停對應步驟。'),
 ('02    線蓋分成三條路徑','綠蓋 8 件遮主臂伺服線。紅蓋 16 件，一半遮從臂伺服線，一半留給相機。護蓋下的線從側面放入。'),
 ('03    伸距、夾寬與重量要分開看',f"垂直向下並帶 100 g，靜態含餘量的半徑上界約 {at('down')} mm。全伸空載已超過肩部參考值。實際範圍要由取放試驗確認。"),
 ('04    先開啟 START.html','用 Colors.html 選盤。先試 00A、00B、00C，再用紫綠與橘紅四個色檔列印 56 件。')]
 for j,(tt,desc) in enumerate(checks):
  y=199+86*j;g.fact(L,y,left,tt,desc,10.3,[sea,sea,rus,sea][j])
 x=L+left+24;w=R-x
 g.fig('!06_design/colors/J_back.png',x,195,w,222,rad=6,cover=False)
 g.band(x,431,w,96,'初次取放的目標半徑為 160 mm','在平整空桌從 40 mm 寬平面物開始。先完成斷電驗裝，核對電源、限位與夾持條件後才安排空載、50 g、100 g 分級試驗。成功條件包含不掉落、不跳齒、不移座。','warn',10.4)
def inventory(g):
 g.page('kit','A','硬體清點與電源分流','表內數字是同時組裝兩臂的需求。商品未逐項列出附件數量，請把實收量填進 Fit_Check.html。','01_inputs/BOM.csv   /   01_inputs/Fasteners.csv   /   [1] [2] [3] [4] [5]')
 rows=[
 ('C044','STS3215　7.4 V　1 比 191','2','0','2','L1 底座、L3 肘'),
 ('C001','STS3215　7.4 V　1 比 345','1','0','1','L2 肩'),
 ('C046','STS3215　7.4 V　1 比 147','3','0','3','L4 俯仰、L5 旋腕、L6 扳機'),
 ('C018','STS3215　12 V　1 比 345','0','6','6','F1 至 F6 全部相同'),
 ('XIAO','匯流排板，約 42 × 25 mm','1','1','2','孔距暫採 16.5 × 21 mm。需核對實板'),
 ('DC / USB','各自的電源、DC 線及 USB-C 線','1 組','1 組','2 組','主臂套件標示 5 V，從臂標示 12 V'),
 ('Clamp','木工夾','2','2','4','每座左右各一，核對夾口及桌緣'),
 ('H / I','輸出盤 H、隨動背盤 I','6 / 4','6 / 4','12 / 8','確認盤徑、盤高、孔圓與馬達軸配合'),
 ('BUS','雙端三芯伺服線，軟線暫採 150 mm','6','6','12','量兩端出線口之間的可彎長度'),
 ('M3','M3 × 6　低圓頭，含中心螺絲','46','44','90','頭徑 5.7、高 1.65 mm。核對螺牙及頭型'),
 ('PA2','PA2 × 6　自攻','29','31','60','頭徑 3.8、高 2.0 mm。板件也已計入'),
 ('Bar','Ø6 × 125 mm　直光軸','0','2','2','整根使用，兩指同時跨兩軸'),
 ('MF106','法蘭滾珠軸承　6 × 10 × 3 mm','0','2','2','寬 3 mm。另量法蘭及含凸緣總寬')]
 g.table(L,115,[63,222,53,53,60,B-451],['代碼','規格','主 L','從 F','合計','分配與待查項目'],rows,23.8,9.8,'llcccl',(0,),[11,12])
 g.band(L,465,B,73,'電源請分組，型號未核實前保持斷電','Seeed Pro 指南列主臂 5 V、從臂 12 V。主臂馬達標稱 7.4 V，FEETECH 的 C001 工作範圍列 6 至 7.4 V。按實物與供應商說明核實版本、電壓、極性及電流。勿自行改電壓，主臂切勿接從臂 12 V。','error',10.3)
def before(g):
 g.page('prepare','A','分清舵盤、螺絲與兩套校正值','先分兩個零件盤，再對照編號。L 為主動臂，F 為從動臂。色彩僅協助辨識，整組可以單色 PETG 製作。','01_inputs/design_inputs.json    /    02_mechanism/desk.json    /    04_cad/assembly_tools/')
 g.fig('angle2',L,116,403,236,rad=5,cover=True)
 g.fig('flatpcb',L,367,185,132,faint,5,pad=4)
 g.fig('mount',L+195,367,208,132,faint,5,pad=3)
 g.caption(L,510,185,'XIAO 後板與電源標示')
 g.caption(L+195,510,208,'輸出盤、背盤先配對')
 x=L+426;w=R-x
 for j,(key,s,t) in enumerate([
 ('1','先辨識兩種盤件','每臂 J1 至 J4 用輸出盤和背盤，J5、J6 只用輸出盤。輸出盤外徑暫採 20 mm，四孔位於 Ø14 mm 圓上。中心與外圈螺絲分放。'),
 ('2','檢查螺絲和工具','長度由頭下量。用吻合頭型的手工具，F50 維修孔需約 Ø3.4 mm 的細桿。備游標卡尺、電子秤和溫度量測工具。工具不裝進成品。'),
 ('3','保留舊校正與機體','在拆用原機五金前，先記下每顆伺服的型號、ID、原位、線序和限位。分開保存兩塊控制板的原設定，不要直接把原夾爪的映射套入。'),
 ('4','建立自己的量測表','開啟 Fit_Check.html。填入硬體清單、螺絲、線長和試片結果。每次離開前先匯出 JSON，下次載入同一版本的紀錄繼續。')]):
  y=121+j*106
  g.tag(x,y,'0'+key,sea,10);g.h(x+39,y+1,s,w-40,ink,13)
  g.para(x,y+28,w,t,10.6,16.8,limit=4)
def coords(g):
 g.page('axes','A','先認座標，再看裝入方向','底座朝向桌內為 +X。由使用者看向桌內，左方為 +Y，上方為 +Z。從 +X 裝入表示從前側往後推。','src/frames.py    /    02_mechanism/axis_F.json    /    02_mechanism/axis_L.json')
 x=L;w=447
 g.rect(x,117,w,244,faint,6)
 g.label(x+14,128,'F   /   X-Z',sea)
 g.text(x+w-12,127,'計算零姿勢側視   ·   mm',9.5,mut,'JB','r')
 # Side profile at J1 to J4 = 0. Rotate J5 to level the gripper.
 X=lambda z:x+89+z*.712;Y=lambda z:336-z*.712
 g.line(x+13,Y(0),x+w-14,Y(0),mut,1.2)
 for q in [0,100,200,300,400]:
  g.line(X(q),Y(0)-2,X(q),Y(0)+4,mut)
  g.text(X(q),Y(0)+9,q,8.5,mut,'M','c')
 pts=[(0,64.8),(30.399,119),(58.399,231.57),(193.299,236.77),(254.399,236.77),(394.699,236.77)]
 g.rect(X(-42),Y(38),.712*84,38*.712,'AECFD0',3)
 g.line(X(0),Y(30),X(0),Y(64.8),sea,10)
 for j,(p,q) in enumerate(zip(pts,pts[1:])):
  col=org if j>=4 else sea;g.line(X(p[0]),Y(p[1]),X(q[0]),Y(q[1]),col,8 if j<4 else 5)
 for j,((a,b),tag) in enumerate(zip(pts,['J1','J2','J3','J4','J5','TCP'])):
  xx,yy=X(a),Y(b)
  g.dot(xx,yy,5,white,sea if j<5 else org,2.2)
  g.line(xx,yy+7,xx,Y(0)-5,edge,.7,(2,2))
  dx=[-25,-25,0,0,0,0][j];dy=[-6,-8,-20,-20,-20,-20][j]
  g.text(xx+dx,yy+dy,tag,10.1,deeps,'MB','c')
 g.arrow(x+26,316,x+26,279,mut);g.text(x+19,264,'+Z',9,mut,'MB')
 g.arrow(X(324),Y(23),X(370),Y(23),mut);g.text(X(376),Y(23)-4,'+X',9,mut,'MB')
 g.text(X(247),Y(139),'J5 到指尖中點   140.3 mm',9.1,rus,'JB','c')
 g.table(L,375,[70,100,101,83,93],['中心','X','Y','Z','正向軸'],[
 ('J1','0.00','0.00','64.80','-Z'),('J2','30.40','-18.28','119.00','+Y'),('J3','58.40','-18.28','231.57','+Y'),('J4','193.30','-18.28','236.77','+Y'),('J5','254.40','-0.18','236.77','-X'),('TCP','394.70','-0.18','236.77','G.z')],22.3,10,'lrrrc',(0,1,2,3,4))
 x=L+468;w=R-x
 g.h(x,117,'插入姿勢與數位掃描角度',w,ink,13.2)
 g.para(x,144,w,'插裝基準取 J1 至 J4 為 0°、J5 為 2.789°。表中位置是運動學軸上選點。角度請先換算到實機零位。',10.5,16.1)
 g.table(x,202,[45,72,w-117],['軸','用途','單軸掃描範圍'],[
 ('J1','底座迴轉','-70° 到 +70°'),('J2','肩抬升','-82° 到 +78°'),('J3','肘彎曲','-77° 到 +80°'),('J4','腕俯仰','-83° 到 +84°'),('J5','旋腕','-80° 到 +85°'),('L6','扳機','3° 到 84°'),('F6','開口','0 至 84 mm，另作相位校正')],23.8,9.7,'lll',(0,))
 g.band(x,409,w,121,'不可將各軸極限任意組合','J1、J5 需預留線彎，結束後反向回中。角度只用於模型搜尋。實際限位取決於伺服、線材、裝配相位和桌面。左圖為軸線示意，座標以表格為準。','warn',10.4)
def make(g):
 for fn in (coverpage,contents,goals,inventory,before,coords):fn(g)
