from guidebase import *
pn=['00A','00B','01','02','03L','03F','04','05','06L','06F','00C']
purpose=['橘 · 滑孔及配合','橘 · 齒輪及小件','紫 · 主動臂','綠 · 從動臂','紫 · 主動臂底座','綠 · 從動臂底座','橘 · 平行夾爪','橘 · 傳動件','紫 · 主臂線蓋','綠 · 從臂線蓋','綠 · 分枝試件']
def overview(g):
 import guide_hues
 guide_hues.overview(g)
def beds(g):
 import guide_hues
 guide_hues.beds(g)
def process(g):
 g.page('process','B','X1 Carbon 與一般 PETG 的製程','以下是四色檔與基準檔共用的設定。首層統一 0.20 mm。實際溫度與流量須用同一批線材及紋理 PEI 板校正。','05_bambu/saved_parameters.json    /    05_bambu/process_by_part.csv    /    05_bambu/checked_project.json')
 sets=[
 ('材料與成形',[
 ('噴嘴 / 板材','0.4 mm / Textured PEI'),
 ('材料 / 密度','Generic PETG / 1.27 g/cm³'),
 ('噴嘴 / 熱床','首層與其餘層均 255 °C / 70 °C'),
 ('流量比 / 體積上限','0.95 / 10 mm³/s'),
 ('牆生成器 / 精度','Arachne / 0.008 mm'),
 ('首層 / 內牆線寬','0.46 / 0.45 mm'),
 ('外牆 / 頂面線寬','0.42 / 0.42 mm'),
 ('填充與牆搭接','15%，稀疏填充線寬 0.45 mm'),
 ('象腳 / 孔 / 外形補償','0.14 / 0 / 0 mm'),
 ('回抽 / 擦拭 / 抬升','0.8 mm，30 mm/s / 2 / 0.4 mm')]),
 ('速度與散熱',[
 ('首層外輪廓 / 填充','25 / 38 mm/s'),
 ('預設外牆 / 內牆 / 頂面','44 / 73 / 36 mm/s'),
 ('小周長','12 mm 門檻，速度設 50%'),
 ('稀疏 / 內部實心填充','90 / 73 mm/s'),
 ('橋接 / 流量比','22 mm/s / 0.95'),
 ('懸垂四段','34 / 26 / 18 / 12 mm/s'),
 ('預設 / 外 / 內加速度','3800 / 1300 / 2800 mm/s²'),
 ('首層 / 空移加速度','500 / 6500 mm/s²'),
 ('零件風扇 / 懸垂','前三層關，35% 至 75% / 85%'),
 ('冷卻減速 / 輔助風扇','14 s，最低 12 mm/s / 0%')])]
 w=(B-16)/2
 for j,(title,rows) in enumerate(sets):
  x=L+j*(w+16);g.table(x,116,[145,w-145],[title,'全域設定'],rows,23.9,10,'ll',first=True)
 g.band(L,394,w,86,'支撐接觸面','一般自動支撐，貼合型，全域臨界角 32°，線蓋 37°。上、下 Z 間隙均為 0.24 mm，XY 間隙 0.38 mm。上接觸面 3 層、間距 0.42 mm。外側邊緣與物件相隔 0.16 mm。','blue',10.1)
 g.band(L+w+16,394,w,86,'換料後重做試片','先依耗材與板材說明準備乾燥 PETG、清潔列印面及校正流量。換品牌、噴嘴、板材或批次時重做滑配與卡扣。流量偏高會縮小滑孔和齒隙。','warn',10.1)
 g.para(L,495,B,'若匯入後跳出是否使用本機預設，請保留專案內的設定。逐件有不同的層高、速度、支撐和填充率。切片會因最小層時間、體積流量上限及加速度而低於設定速度。',10.4,16)
def overrides(g):
 g.page('overrides','B','依零件設定外牆與填充','表中為物件值，另有十個局部修改器。除傳動實心組外使用 Gyroid。列印時的線速另受冷卻與體積流量限制。','05_bambu/process_by_part.csv    /    05_bambu/saved_parameters.json')
 r={i['part'].split()[0]:i for i in csvread(P/'process_by_part.csv')}
 groups=[('L00','兩臂 00、01 座'),('L02','兩臂 02 板座'),('L10','兩臂 10 及 F11'),('L11','L11'),('L20','L20、L30'),('F20','F20、F30'),('L31','L31'),('F31','F31'),('L40','L40'),('F40','F40'),('L50','L50'),('L51','L51 握把'),('L60','L60 扳機'),('F50','F50'),('F60','F60 夾爪框架'),('F62R','F62L、F62R'),('F61','F61、63、64、65'),('F05','24 片線蓋')]
 rows=[]
 for k,title in groups:
  d=r[k];su='無' if d['enable_support']=='0' else '僅從板' if d['support_on_build_plate_only']=='1' else '可落件上'
  rows.append((title,d['height'],d['walls'],d['base']+' / '+d['top'],d['infill'],su,'無' if d['brim_type']=='no_brim' else d['brim_width'],d['outer_wall_speed']+' / '+d['inner_wall_speed']))
 g.table(L,111,[158,69,63,91,80,105,91,B-657],['零件','層高 mm','牆圈','底 / 頂','填充','支撐','外邊 mm','外 / 內 mm/s'],rows,18.55,9.7,'lccccccc',high=[4,5,14,17])
 g.band(L,477,B,65,'叉根與夾爪座另有局部補強','四支長臂的驅動叉根為 7 圈、58%。L20、L30、F20 另一端與 Q20 試件為 7 圈、54%。F60 兩個導桿鎖座均為 7 圈、45%。其餘細枝保留鏤空。','blue',10.1)
def fits(g):
 g.page('testholes','B','00A    先選雙軸滑孔，再選軸承柱','冷卻到室溫再取下。只移除支撐、邊緣和明顯毛絲。先量原始尺寸，試片與正式件保持相同擺向、製程和耗材。','src/coupons.py    /    05_bambu/paths/bead_check.json    /    03_analysis/grip/rail_clip.json')
 w=404;x=L+w+21;rw=R-x
 photo=g.fig('q1',L,125,w,266,faint,6,pad=12)
 for key,s,xx,yy in [('Q01','01-04',L+7,119),('Q05','05',L+141,119),('Q06','06',L+221,119),('Q07','07',L+329,119),('Q12','12',L+36,368),('Q13','13',L+141,368),('Q15','15',L+227,368),('Q14','14',L+322,368)]:
  g.callout(photo,key,s,xx,yy,'l',blue,8.4)
 g.h(L,408,'Q07 的刻線數就是欄位',w,ink,12.5)
 g.table(L,430,[125,93,93,93],['由上往下讀','一線','二線','三線'],[
 ('柱徑 / M3 底孔','5.70 / 2.54','5.80 / 2.66','5.90 / 2.78'),('PA2 底孔','1.56','1.68','1.80'),('M3 通孔 / 頭座','3.20 / 6.0','3.32 / 6.2','3.45 / 6.4')],26.1,9.5,'lccc')
 g.h(x,119,'Q01 至 Q04    滑孔',rw,ink,13)
 g.para(x,145,rw,'兩支實軸同時穿過星形孔，中心距 32 mm，導向厚 16 mm。選全程順滑、側晃最小的一組。孔徑標在試片背面的刻線數。',10.3,15.5,limit=4)
 ins=read(P/'paths/bead_check.json')['inscribed']
 rows=[]
 for j,d in enumerate([6.,6.1,6.2,6.3]):
  code='Q0'+str(j+1);v=min(r['min_radial_diameter'] for r in ins[code]);rows.append((code,fn(d),fnum(v,3),['VA','VB','主檔','VC'][j]))
 g.table(x,203,[60,70,105,rw-235],['片號','設計 Ø','擠出包絡 Ø','對應版本'],rows,22.4,9.6,'lccc',high=[2])
 g.para(x,325,rw,'包絡以切片線寬估算。Q01 可能偏緊，先從 Q03 試。實際孔徑受流量、象腳及材料收縮影響。',9.7,14.7,mut)
 g.fact(x,373,rw,'Q05    試端座','以實軸對準開口，支撐兩側再均勻壓入。卡唇應回彈、無白化，光軸不應沿軸向滑出。先確認能退回再試。',10.1)
 g.fact(x,458,rw,'Q06、Q07    試軸承與螺絲','從二線欄開始。先用 Q07 選配合，再用 Q06 搭 Q10。鎖好後外圈需能自由轉動，柱根不可開裂。',10.1)
def tests(g):
 g.page('testdrive','B','00B    先測傳動，再測插銷與蓋件','試片組用來分辨滑配、齒形、舵盤和卡榫問題。每項分開試，合格再合併。不要用馬達磨合。','05_bambu/parts.csv    /    05_bambu/paths/printed_drive.csv    /    src/coupons.py')
 w=385;x=440;rw=R-x
 im=g.fig('q2',L,119,w,243,faint,6,pad=14)
 for key,label,xx,y in [('Q09A','09A',L+26,124),('Q11A','11A',L+303,124),('Q10A','10A',L+18,234),('Q08','08',L+169,200),('Q10B','10B',L+335,234),('Q16','16',L+18,334),('Q11B','11B',L+117,334),('Q09B','09B',L+323,334)]:
  g.callout(im,key,label,xx,y,'l',blue,8.3)
 g.h(L,377,'合併 00A 的線槽與卡扣',w,ink,12.4)
 g.para(L,403,w,'Q12 是短線槽，Q13 是蓋。先不放線試扣 10 次，目視根部。再放入實線，扣上後應可沿軸向微動。拆卸只抬單側扣舌，勿撬住線皮。',10.4,16)
 g.para(L,469,w,'Q14 有 Ø4 量孔、3.2 與 4.0 mm 槽口、R7 及 R15 外弧。外弧只供比對，真正允許的彎曲半徑需查線材規格。',10.4,16)
 for i,(title,s) in enumerate([
 ('Q08    舵盤與小齒輪','將 4 支 Ø2.25 mm 柱同時放進四個螺孔，確認齒輪端面貼平。以手感檢查四柱是否共同承扭，不能只靠中心螺絲壓緊。'),
 ('Q09A、Q09B    齒面','兩條短齒條放在相反兩側，齒尖朝向 Q08。手推觀察數個齒距。若有週期性卡點，先查偏心、接縫和拉絲。'),
 ('Q10A、Q10B    內圈墊片','放在 Q06 與兩顆 MF106 的法蘭側。定位柱朝內圈，M3 × 6 從外側鎖入。兩片都要查外圈和法蘭是否被夾住。'),
 ('Q15、Q16、Q11    肩部與鎖鍵','將 Q16 送入 Q15，推到肩部就位後再插 Q11。尖端先進，確認穿過窗口且能退出。Q11A、Q11B 各試一次。')]):
  y=120+i*104;g.fact(x,y,rw,title,s,10.4)
def branchprobes(g):
 g.page('branches','B','00C    同一盤比較平放枝、跨層枝與原尺寸切段','Q17 與 Q18 各三件。背墊上的一、二、三道刻痕依序代表名義直徑 2.4、3.2、4.0 mm。Q19 至 Q21 是正式件的局部。','src/ytest.py    /    05_bambu/parts.csv    /    03_analysis/throats/')
 w=415;xx=L+w+22;rw=R-xx
 g.fig('q11',L,114,w,269,faint,6,pad=5)
 g.table(L,394,[63,123,w-186],['試件','原尺寸位置','檢查方式'],[
  ('Q19','F62R 右夾指','從指根到分叉確認沒有離層'),
  ('Q20','F20 上臂根部','看粗枝與叉口接合處的內壁'),
  ('Q21','F30 前臂叉','先試拆支撐，再檢查根部')],32,10,'lll',(0,))
 for j,(h,s) in enumerate([
 ('01    放平與抬高 9 mm','Q17 兩支皆平放。Q18 將一支抬高 9 mm，對照同直徑下的層紋、拉絲與拆支撐後的白化。平段底面削平 0.30 mm 方便貼床。'),
 ('02    量三處，記下失敗位置','完全冷卻後清除支撐。量根部、中段和末端，轉 90° 再量一次。先核對線寬與接縫，再看枝梢有無缺層。不要用尖嘴鉗夾住細枝。'),
 ('03    確認能搬到正式件','正式件根部有局部修改器。Q20 保留一處 7 圈牆區。對照擺向、小孔與支撐退路，不合格先修製程後重印試片。'),
 ('04    每個顏色分開驗','依受測零件換上紫、綠、橘或紅料卷。多印的材料需另計。記錄線材、乾燥、縮痕及斷面，試片只能篩選列印條件。')]):
  g.fact(xx,117+106*j,rw,h,s,10.45)
def tools(g):
 g.page('tools','B','四件可移除的 PETG 工具','另開工具專案。第一盤用於平行夾爪，第二盤檢查叉口與舵盤。先試配再印大件，工具不留在運轉中的機器上。','05_bambu/tools/UnseenHand_Assembly_Tools_X1C_PETG_v02.3mf    /    04_cad/assembly_tools/')
 rows=[
 ('T20','肩關節試叉','剪裁自 F20，背部另有暫時連橋。兩條刻紋辨識。把已裝兩面盤的 J2 固定，將試叉由上向下滑入。','盤 2   /   17.66 g'),
 ('T40','俯仰關節試叉','剪裁自 F40。模擬整個腕組沿 -X 推上 J4。雙面需能同時入槽，螺孔對正。不得掰開叉耳。','盤 2   /   14.19 g'),
 ('T74','齒條安裝隔塊','本體寬 73.72 mm。夾口先設 74 mm，帶導肋的一面朝向鬆置的齒條。卡入軸座後從指尖方向抽出。','盤 1   /   11.00 g'),
 ('T82','對齒開口量規','長 82.00 mm，厚 2.60 mm。量好實際長度再定位。兩側缺口讓出螺絲刀。合上主架後取走。','盤 1   /   2.38 g')]
 w=(B-14)*.5
 for i,(code,title,s,net) in enumerate(rows):
  x=L+(w+14)*(i%2);y=119+175*(i//2)
  g.rect(x,y,w,163,faint,6)
  g.fig('@'+code,x+5,y+20,145,119,faint)
  g.label(x+158,y+15,code,blue,14.1);g.h(x+204,y+15,title,w-215,ink,12.8)
  g.para(x+158,y+45,w-170,s,10.2,15.4,body,limit=5)
  g.text(x+158,y+134,net+' 淨件',9,mut,'J')
 g.band(L,470,B,65,'配合尺寸優先','第一盤含附加料 13.72 g、約 1 小時 38 分。第二盤 41.24 g、約 4 小時 02 分。若兩盤間距或外徑不符，先記錄量測值再修局部槽面。禁止藉由強鎖螺絲把兩叉拉攏。','warn',10)
def alternatives(g):
 g.page('options','B','試配後只替換必要的零件','替換專案內有 12 盤、24 件。盤名與主檔不同，所有替換都要同步更新料表和驗收紀錄。','05_bambu/options/UnseenHand_Fit_Options_X1C_PETG_v02.3mf    /    05_bambu/options/plates.csv')
 info=[
 ('VA','F62 左右指','Ø6.00','Q01 順滑且沒有明顯擺動'),
 ('VB','F62 左右指','Ø6.10','Q02 較 Q03 合適'),
 ('VC','F62 左右指','Ø6.30','Q03 卡住，Q04 全程順滑'),
 ('VD','F63 齒條一對','背隙 0.15','背托太緊，排除彎曲和毛邊後試用'),
 ('VE','F61 齒輪','柱 Ø2.10','Q08 四柱無法平貼，先確認同心'),
 ('VF','F61 齒輪','柱 Ø2.35','柱與孔明顯過鬆，且四柱可同時進孔'),
 ('VG1','F60 主架','柱 Ø5.70','Q07 一線合適，需搭配 VG2'),
 ('VG2','F65 內圈墊片一對','柱 Ø5.70','與 VG1 一同換，確認內圈能夾牢'),
 ('VH1','F60 主架','柱 Ø5.90','Q07 三線合適，需搭配 VH2'),
 ('VH2','F65 內圈墊片一對','柱 Ø5.90','與 VH1 一同換，確認外圈能轉'),
 ('VI','四款試扣片','扣量 0.31','用於試扣，無延伸翼，先檢查根部'),
 ('VJ','四款試扣片','扣量 0.16','標準件過緊時試扣，無延伸翼')]
 rows=[]
 for d,(code,part,dims,s) in zip(csvread(P/'options/plates.csv'),info):
  assert d['name'].split()[0]==code
  rows.append((d['index'],code,part,dims,short(d['total_g']),duration(d['seconds']),s))
 g.table(L,114,[40,53,123,92,57,89,B-454],['序號','代碼','替換件','尺寸 mm','用料 g','時間','何時試用'],rows,25.8,9.9,'cclcrcl',(0,1,4,5))
 g.band(L,462,B,75,'換尺寸只解決該處的配合','標準滑孔 Ø6.2、承座 Ø5.8、傳動柱 Ø2.25、扣量 0.21 mm。修改承座柱徑不會改變 M3 自攻底孔。若底孔、法蘭、盤距或外形不同，須回參數檔調整並重做相應測試。替代件的承載與耐久需分別驗證。','warn',10)
def slicecheck(g):
 g.page('slicer','B','重開切片後，檢查首層與齒根','Bambu Studio 02.08.02.61 已用命令列另存可編輯專案，結束該程序後再載入正式檔切完所有盤。六案均正常完成，警告共 0 筆。','05_bambu/roundtrip.json    /    05_bambu/layer_checks.csv    /    05_bambu/paths/01.png - 03.png')
 for i in range(3):
  w=(B-18)/3;x=L+(w+9)*i
  g.fig('!05_bambu/paths/'+str(i+1).zfill(2)+'.png',x,113,w,220)
 rows=[]
 for name,d in [('三色基準',P),('工具',P/'tools'),('替換',P/'options'),('試重塊',P/'blocks'),('斷電試驗',P/'bench'),('延伸蓋 J',P/'lids')]: 
  log=read(d/'checked_project.json')['summary'];isle=csvread(d/'layer_checks.csv')
  rows.append((name,log['plates'],log['objects'],log['project_settings_checked'],f"{log['process_overrides_checked']:,}",f"{sum(int(z['layer_components']) for z in isle):,}",sum(int(z['disconnected']) for z in isle)))
 g.table(L,335,[100,76,76,133,130,138,B-653],['專案','盤數','物件','全域核對項數','逐件覆寫值','逐層連通區','未接觸區'],rows,17.8,9.25,'lcccccc')
 g.para(L,467,B,'依記錄線寬，以 0.10 mm 格網逐層核對成形區與床面、前層或支撐接觸。局部仍有橋接。先檢查細枝背面、蓋件第二層與齒面，拆支撐後確認無殘料。',10.1,14.5)
 g.para(L,504,B,'齒輪與齒條共同高度的切片外周投影抽查 1,681 個開口，最小間隙約 0.125 mm。線寬、支撐和孔徑的數位結果，仍需用同批 PETG 確認實際成形。',10.1,14.5,mut)
def make(g):
 for f in (overview,beds,process,overrides,fits,tests,branchprobes,tools,alternatives,slicecheck):f(g)
