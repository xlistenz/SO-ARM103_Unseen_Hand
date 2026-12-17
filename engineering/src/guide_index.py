"""Chapter I. File and part index, sources, provenance."""
from guidebase import *
from edition import current
URLS=[
 "https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/",
 "https://wiki.seeedstudio.com/lerobot_so100m_new/",
 "https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/",
 "https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/",
 "https://files.seeedstudio.com/wiki/reComputer-Jetson/lerobot/bus_servo_xiao.pdf#page=3",
 "https://huggingface.co/docs/lerobot/so101",
 "https://microduck-robot.com/zh-cn/shop/lerobot-sts3215/",
 "https://akizukidenshi.com/goodsaffix/STS3215-C018.pdf#page=6",
 "https://github.com/roboninecom/SO-ARM102/blob/main/docs/specifications.md",
 "https://github.com/roboninecom/SO-ARM102/blob/main/docs/assembly-guide.md",
 "https://github.com/roboninecom/SO-ARM102/blob/main/docs/printing.md",
 "https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96",
 "https://github.com/roboninecom/SO-ARM102/tree/ca29fb446ec1b61cd77f335f83d1ee6abdc58a71",
 "https://media.distrelec.com/Web/Downloads/_d/wg/5037-5043_eng_dwg.pdf",
 "https://tobuseiko.com/product/nmb/radial_03.html",
 "https://3d.nice-cdn.com/upload/file/PolyLite_PETG_TDS_V5.2.pdf#page=4",
 "https://pubmed.ncbi.nlm.nih.gov/40808122/",
 "https://github.com/bambulab/BambuStudio",
 "https://www.nsk.com/au-en/engineering/mf106zz1mc3p6-apn.html"
]
DESCR=[
 ('機器人王國　SO-ARM101 PRO','本案指定的套件、馬達組合、附件與電源。實收數量仍須清點。'),
 ('Seeed Studio　SO-ARM101','組裝及校正順序、主從馬達位置及兩種電源配置。'),
 ('FEETECH　ST-3215-C001','主動臂肩部型號的額定條件與工作電壓。'),
 ('FEETECH　ST-3215-C018','12 V、額定與停轉扭矩、電流及傳動資料。'),
 ('Seeed　Bus Servo Driver XIAO','控制板與接頭外形。須辨識出貨版本及實際安裝孔。'),
 ('Hugging Face　LeRobot SO-101','馬達 ID、組裝與校正參考。平行夾爪的相位另行建立。'),
 ('Microduck　STS3215','同系列附件包的舵盤、線長與螺絲數例，不能代替本套件庫存。'),
 ('STS3215-C018 尺寸圖','機殼與介面尺寸交叉核對。建模基準為 03a STEP。'),
 ('Robonine　SO-102 規格','85 mm、483 mm 及方盒、圓柱、球的尺寸參考。'),
 ('Robonine　裝配說明','雙軸、齒條、法蘭軸承的安裝參考。改版步序請依 D 章。'),
 ('Robonine　列印說明','原型列印方向與配合背景。製作參數依目前的 Bambu 專案。'),
 ('TheRobotStudio　SO-ARM100','SO-101 STEP、馬達模型與校正 URDF。固定版本見下頁。'),
 ('Robonine　SO-ARM102','SO-102 整機、平行夾爪、腕件與 URDF。固定版本見下頁。'),
 ('Molex　5037 / 5043 圖面','3 芯端子尺寸參考。實際系列、護套長度和出線方向須核對。'),
 ('東武精工　NMB 法蘭軸承表','同尺寸 DDLF-1060ZZ 的法蘭 Ø11.2 × 0.6 mm 參照。'),
 ('Polymaker　PolyLite PETG TDS','列印方向與材料剛性量級參考。未指定此品牌或採用其保證值。'),
 ('PETG 列印試片潛變研究','2025 年試片研究，供保持與卸載後復位試驗設計參考。'),
 ('Bambu Studio　原始專案','軟體與版本背景。本次採用本機 02.08.02.61。'),
 ('NSK　MF106ZZ1MC3P6','法蘭型微型軸承外形對照。軸承 6 × 10 × 3 mm 依使用者確認。')]
def make(g):
 g.page('files','I','由工作目的找檔案','解壓後開啟 v02 裡的 START.html。所有互動檔均可在本機使用，無需上傳。3D 圖形需要瀏覽器支援 WebGL。','STATUS.md    /    src/README.md    /    SHA256SUMS.txt    /    NOTICE.md')
 rows=[
 ['先看更新與限制','START.html    /    STATUS.md','列印選擇、所需用料及目前的驗證狀態。'],
 ['看裝配與姿態','UnseenHand.html','逐步插入、旋轉、走線與取放，無實機控制。'],
 ['查藏線與拆蓋','Service.html    /    06_design/conceal/','24 片拆裝方向、活動間隙與線材外露比較。'],
 ['查材料與受力','Engineering.html','密度場、有限元素、熱點及 6,934 格工作區。'],
 ['記錄實測','Fit_Check.html','填入硬體、試片、夾爪與取放，下載 JSON。'],
 ['定位參考圖','Templates_1to1_zh-TW.pdf','A4 使用實際尺寸列印，先量校正線。'],
 ['清點及分件','Parts_1to1_zh-TW.pdf','兩臂 150 個鎖點，以及 143 個物件實寸俯視圖。'],
 ['查材料與鎖點','01_inputs/    /    02_mechanism/','BOM、逐孔螺絲、裝入方向、走線與維修。'],
 ['查計算與極限','03_analysis/','載荷、解、逐時資料、靈敏度及限制。'],
 ['改 CAD','04_cad/STEP/    /    04_cad/wiring/','分件及線路。整機 STEP 在 04_cad 根目錄。'],
 ['查切片','05_bambu/    /    parts.csv    /    plates.csv','完整列印參數、逐件覆寫、重開與分層紀錄。'],
 ['查枝形與比較','06_design/Topology.html    /    04_cad/comparison/','體積密度場、外形及版本比較。'],
 ['重建與查證','src/README.md    /    src/requirements.txt','造型、計算、出圖及測試環境。']]
 g.table(L,116,[134,295,B-429],['工作','路徑或名稱','內容'],rows,18.45,9.65,'lll',(1,),[1,2,5,6,10])
 g.h(L,384,'其他基準與工具專案　 /　 正式分色版請用 Colors.html',B,sea,12.9)
 g.table(L,406,[105,406,B-511],['用途','相對路徑','列印原則'],[
 ('基準',current(P).name,'三色對照。四色檔見第 7 頁'),
 ('工具','tools/'+next((P/'tools').glob('*.3mf')).name,'T74、T82 及試叉，用完移除'),
 ('替換','options/'+next((P/'options').glob('*.3mf')).name,'按試片結果選件，避免重複安裝'),
 ('試重','blocks/'+next((P/'blocks').glob('*.3mf')).name,'選印 B1、B2，使用前秤重'),
 ('試柱','bench/'+next((P/'bench').glob('*.3mf')).name,'斷電試驗，S90 不可裝到成品'),
 ('延伸蓋 J','lids/'+current(P/'lids').name,'原扣量過緊才用，24 件單獨列出')],18.9,9.5,'lll',(1,),[0])
 g.link('blocks',L,482,B,18)
 g.link('witness',L,501,B,18)
 g.link('latch',L,520,B,18)
 g.page('index','I','用零件代碼找基準盤位與裝配頁','以下全為正式件，L 主動臂 20 件，F 從動臂 36 件。格內為專案盤名。點選右欄跳到裝配或維修圖。','01_inputs/Printed.csv    /    05_bambu/parts.csv    /    04_cad/STEP/    /    04_cad/STL/')
 index=[
 ('00','桌面底座','base'),('01','迴轉支座','base'),('02','控制板座','base'),('03 04','底部 BUS 短蓋','bus'),('05 13','底部相機線長蓋、活動短蓋','camera'),
 ('10 11','迴轉座、肩壓座','turn'),('20','上臂','lift'),('22 23','上臂 BUS 長蓋','bus'),('24 25','上臂相機線長蓋','camera'),
 ('30 31','前臂、腕壓座','elbow'),('32 33','前臂 BUS 長蓋','bus'),('34 35','前臂相機線長蓋','camera'),
 ('40','腕俯仰與旋轉座','roll'),('41 52','相機線腕部短蓋與出口長蓋','camera'),('42 43','腕部 BUS 短蓋','bus'),
 ('L50 L51 L60','握把根部、握把、扳機','leader'),('F50 F60','夾爪馬達座、導向框','gripper'),('F61','18 齒小齒輪','motor6'),
 ('F62L F62R','左右滑動夾指','shafts'),('F63L F63R','左右齒條','comb'),('F64L F64R','左右定位銷','lock'),('F65L F65R','左右軸承墊片','bearing')]
 parts={r['name'].split(' - ')[0]:r for r in csvread(P/'parts.csv') if 3<=int(r['index'])<=10}
 plates={r['index']:r['name'].split()[0] for r in csvread(P/'plates.csv')}
 used=[];rows=[]
 for n,title,p in index:
  names=[s for a in n.split() for s in ([a] if a[0] in 'FL' else ['L'+a,'F'+a]) if s in parts]
  used+=names
  def plate(ab):return ' / '.join(dict.fromkeys([plates[parts[ii]['index']] for ii in names if ii.startswith(ab)])) or '-'
  rows.append([n,title,plate('L'),plate('F'),len(names),short(sum(float(parts[x]['part_g']) for x in names)),str(g.book.get(p,(0,))[0]).zfill(2)+' →'])
 assert Counter(used)==Counter(list(parts)) and len(used)==56
 g.table(L,111,[120,233,72,70,60,118,B-673],['尾碼或全碼','類別','L 盤','F 盤','合件數','合計淨重 g','回查頁'],rows,18.1,9.65,'llcccrc',(0,2,3,4,5),[6,9,16])
 for i,(_,_,p) in enumerate(index):g.link(p,L+673,135+i*18.1,B-673,18.1)
 g.page('sources','I','外部規格與設計參照','點選藍綠色名稱開啟原始來源。硬體數量以本次套件實收為準。參考資料未涵蓋的摩擦、材料、電阻與加工偏差，都以假設標示。','01_inputs/source_inventory.json    /    01_inputs/upstream.json    /    01_inputs/design_inputs.json')
 for j,((name,desc),url) in enumerate(zip(DESCR,URLS)):
  y=113+j*22.3
  if j%2==0:g.rect(L,y,B,22.3,faint)
  g.text(L+7,y+5,f'[{j+1:02d}]',10,mut,'MB')
  g.text(L+44,y+5,name,10,sea,'JB',maxw=252);g.link(url,L+39,y,271,22.3)
  g.text(L+305,y+5,desc,9.7,body,'J',maxw=B-313)
 g.page('trace','I','版本、改動與驗證界線','UH02H    /    v02H    /    2026-12-16    /    一主一從數位試製版。模型、分析與切片均留存，可另存新版本後修改。','01_inputs/upstream.json    /    04_cad/*_check.json    /    05_bambu/roundtrip.json    /    NOTICE.md')
 for i,(tt,sha,desc) in enumerate([('SO-101   /   TheRobotStudio','141aea7bcac2744d92998e30268c413202a56f96','保留關節基準及介面。重建三維分枝、叉耳、雙槽、延伸蓋、握把、扳機與板座。參閱 01_inputs/101/LICENSE。'),('SO-102   /   Robonine','ca29fb446ec1b61cd77f335f83d1ee6abdc58a71','沿用平行夾爪架構與部分原件。更新腕部安裝、軸承配合、驅動、拆裝及走線。參閱 01_inputs/102/HARDWARE-LICENSE.txt。')]):
  x=L+i*(B+18)/2;w=(B-18)/2
  g.h(x,116,tt,w,[sea,rus][i],13)
  g.text(x,143,sha,10.4,mut,'M')
  g.para(x,168,w,desc,10.25,16.1,limit=4)
 g.line(L,233,R,233)
 g.h(L,248,'已核對的檔案',B,sea,12.9)
 counts=[read(C/('UH02H_'+t+'_check.json'))['summary']['read_count'] for t in ('Leader','Follower','ParallelTool')]
 g.stats(L,276,B,[(label,str(n)) for label,n in zip(['主動臂 STEP 項目','從動臂 STEP 項目','夾爪 STEP 項目','基準重切盤數','切片警告'],counts+[sum(len(csvread(q/'plates.csv')) for q in [P,*[P/s for s in ('options','tools','blocks','bench','lids')]]),0])],55)
 g.text(L,348,'基準 3MF    SHA-256',10.8,body,'JB')
 g.text(L+130,348,read(P/'roundtrip.json')['project_sha256'],11,ink,'M',maxw=B-136)
 g.para(L,374,B,'STEP 項目包括硬體參照，夾爪是從臂的子裝配，不另印一組。未使用實機控制、代送列印或改寫原型設定。完整性檢查請依 SHA256SUMS.txt，原始來源和授權詳見 NOTICE.md。',10.4,16.4,limit=3)
 g.band(L,436,B,99,'下一個決策點在實物試配','清點零件後先做 00A、00B、00C。核對可彎線長、軸承法蘭與盤件實物，再試 T20、T40 或選替換件。實際 100 g 工作距離、壽命、溫升和夾持可靠性都要以 H 章紀錄為準。','info',10.65)
 g.see('testing',R-13,510,'回驗收流程')
