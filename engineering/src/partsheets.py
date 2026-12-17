"""Unseen Hand. A4, 1:1 pick sheets for 143 printed parts and 150 kit screws.
Draws contours from shipped STL and links them to actual saved project labels.
Run python src/partsheets.py --preview, then python src/partsheets.py.
"""
from templates import Page,K,m
from guidebase import *
from partviews import render
from pypdf import PdfReader
OUTNAME='Parts_1to1_zh-TW.pdf'
source=read(C/'production_parts.json')['items']
rows={q['code']:q for q in source}
assert len(rows)==len(source)==143
weights={}
for group in ('main','tools','options','blocks','bench','lids'):
 folder=P if group=='main' else P/group
 for p in csvread(folder/'parts.csv'):
  code=p['name'].split(' - ')[0]
  assert rows[code]['part']==p['name'] and rows[code]['project']==group
  weights[code]=float(p['part_g'])
catalog=[
 ('螺絲分配    主動臂 L','M3 × 46     PA2 × 29',vio),
 ('螺絲分配    從動臂 F','M3 × 44     PA2 × 31',sea),
 ('00A    雙軸與配合','11 件    主專案第 1 盤',blue),
 ('00B    傳動與插銷','8 件    主專案第 2 盤',blue),
 ('01    主臂連桿與腕座','5 件    主專案第 3 盤',vio),
 ('01    握把與扳機','3 件    主專案第 3 盤',vio),
 ('02    從臂連桿與腕座','5 件    主專案第 4 盤',sea),
 ('03L    主臂底座','4 件    主專案第 5 盤',vio),
 ('03F    從臂底座','4 件    主專案第 6 盤',sea),
 ('04    夾爪與導軌','4 件    另見 K15 的 F52',rus),
 ('05    齒輪及齒條','7 件    主專案第 8 盤',rus),
 ('06L    主臂延伸護蓋','8 件    主專案第 9 盤',vio),
 ('06F    從臂延伸護蓋','8 件    主專案第 10 盤',sea),
 ('06F + 04    相機護蓋','8 件    第 10、7 盤',blue),
 ('工具和試重塊','4 件工具    2 件試重塊',blue),
 ('斷電檢查與試件','5 件    齒輪試驗專案',blue),
 ('VA – VC    夾指選配','6 件    替換第 1 – 3 盤',rus),
 ('VD – VH    齒形與軸承座','10 件    替換第 4 – 10 盤',rus),
 ('VI – VJ    線蓋選配','8 件    替換第 11、12 盤',rus),
 ('00C    樹枝試片','9 件    主專案第 11 盤',blue),
 ('J-L    主臂淺扣延伸蓋','8 件    J 第 1 盤',vio),
 ('J-F    從臂淺扣延伸蓋','8 件    J 第 2 盤',sea),
 ('J-F + J-C    相機淺扣延伸蓋','8 件    J 第 2、3 盤',blue)]
def pg(i):return 'K'+str(i).zfill(2)
def mass(k):
 v=weights[k]
 return (f'{v:.3f}' if v<10 else f'{v:.2f}')+' g'
def t(s):return s.rstrip('0').rstrip('.') if '.' in s else s
def dim(u):return ' × '.join(t(f'{x:.1f}') for x in u)
class Sorting(Page):
 def __init__(self,path):
  super().__init__(path)
  self.c.setTitle('不可視之手 | UH02H 原尺寸分件與螺絲清點')
  self.c.setSubject('依件號及盤別分類，逐一核對實際零件。')
  self.context=[];self.screws=[];self.rectangles=[]
  self.book={pg(i):(i,) for i in range(1,len(catalog)+2)}
 def enter(self,note):
  title,amount,acc=catalog[self.n-1]
  self.start(pg(self.n+1),title,note,acc)
  self.txt(201,9.6,amount,9.6,acc,True,50,'r')
  self.txt(201,16.6,'返回分件目錄',8.85,acc,False,35,'r')
  self.link('K01',m(174),m(14.8),m(28),m(6.8))
  self.rectangles=[]
 def info(self,x,y,w,h,title,sub,c=None):
  c=c or self.accent
  self.box(x,y,w,h,faint,None,rad=1.5)
  self.ln((x,y+2),(x,y+h-2),c,1.6)
  self.txt(x+4,y+2.8,title,10.2,c,True,w-7)
  end=self.note(x+4,y+9.3,w-8,sub,9.15,8)
  if h>=31 and end<m(y+h-11):
   self.txt(x+4,y+h-8,'核對紀錄   '+('_'*int((w-28)/1.85)),8.7,mut,False,w-8)
  if end is not None and float(end)>m(y+h-.15):self.warn('text beyond info',sub[:20],end/K,y+h)
 def inventory(self):
  self.start('K01','分件清點    143 件與 150 個鎖點','點選下列盤別。以 START 的盤面明細核對，依次取下零件後對照本圖。',sea)
  self.info(20,28,84,28,'量好比例再用','橫線 100 mm、直線 50 mm。列印 A4 橫式，關閉「符合頁面」。紙樣只能辨識外形。')
  self.info(110,28,84,28,'移除支撐，底面朝下','格內可平轉。線蓋與小齒輪翻面，刻紋與齒面朝上。標示圖面寬 × 高 × 件厚。',blue)
  self.info(200,28,85,28,'先清點，再打勾','重量為單件切片估計，單位 g。試片和替代件分開存放。僅 K06 – K15 是標準雙臂正式件。',rus)
  for i,(title,amount,acc) in enumerate(catalog):
   j=i//12;x=20+j*135.5;y=59+(i%12)*10.65
   self.box(x,y,129,10.05,'F3F7F9' if i%2==0 else white,rad=1)
   self.box(x+1.4,y+.85,15,8.35,acc,rad=1)
   self.txt(x+8.9,y+2.9,pg(i+2),9.4,white,True,13,'c')
   self.txt(x+20,y+2.7,title,9.9,ink,True,60)
   self.txt(x+125,y+2.95,amount,8.9,body,False,42.5,'r')
   self.link(pg(i+2),m(x),m(y),m(129),m(10.05))
 def hardware(self,arm):
  self.enter('依原套件核數。每個標記放一顆，或以筆點記。標記為計數位置，螺桿長度皆為 6 mm。')
  names={'centre':'舵盤中心','drive':'驅動盤','idler':'背面盤','case':'伺服外殼','joint':'結構件','pcb':'控制板','bearing':'內圈墊片','pinion':'齒輪中心'}
  data=[q for q in csvread(S/'Fasteners.csv') if q['臂']==arm]
  for typ,x,color in [('M3',20,self.accent),('PA2',156,blue)]:
   raw=[v for v in data if v['螺絲']==typ]
   blocks=[]
   for v in raw:
    ids=v['對照 screws.csv 鎖點'].split(' / ')
    typ0=v['用途']
    if typ0=='centre':
     if not blocks or blocks[-1][0]!='centre':blocks.append(('centre',arm+'M1 – '+arm+'M'+('6' if arm=='L' else '5'),[]))
     blocks[-1][2].extend(ids)
    else:blocks.append((typ0,v['穿過零件'],ids))
   n=sum(len(s[2]) for s in blocks)
   self.box(x,27.5,129,10.7,color,rad=1.4)
   self.txt(x+3,30.1,typ+' × 6     '+('低圓頭機牙' if typ=='M3' else '自攻'),10.8,white,True,92)
   self.txt(x+125,30.1,str(n)+' 顆',11.2,white,True,27,'r')
   step=137.0/len(blocks)
   for r,(mode,holder,ids) in enumerate(blocks):
    y=39.4+r*step
    if r%2==0:self.box(x,y,129,step,'F4F7F8',rad=1)
    self.txt(x+3,y+step/2-2.1,holder,9.7,color,True,24)
    self.txt(x+29,y+step/2-2.1,names[mode],9.45,body,False,21)
    self.txt(x+53,y+step/2-2.1,'× '+str(len(ids)),9.8,ink,True,11)
    for k,identifier in enumerate(ids):
     a=x+69+k*10.3;b=y+step*.5
     if typ=='M3':self.ring([a,b],3.8,color,.56,white)
     else:self.box(a-3.8,b-3.8,7.6,7.6,white,color,.56,1)
     self.txt(a,b-1.76,str(k+1),8.6,'9EAEB6',False,6.3,'c')
     self.screws.append(dict(page=self.n,type=typ,id=identifier,center_mm=[a,b]))
  self.txt(20,177.7,'盤件中心螺絲每顆馬達一支。'+('F6 中心 M3 已列在 F61。' if arm=='F' else 'L6 中心 M3 包含在 LM1 – LM6。')+'鎖點順序見 01_inputs/Fasteners.csv。',9.5,self.accent,True,264)
  self.txt(20,183.1,'數完整理成兩臂各自的份量。斷電工具若暫用舵盤或桌夾，先歸還再組裝。請勿將紙片留在定位面或電路板下。',9.25,body,False,264)
 def part(self,k,title,x,y,w,h,*,compact=False,sub='',col=None):
  row=rows[k];color=col or self.accent
  back='cover' in row['part'].lower() or k[:2] in ('VI','VJ') or k in ('Q08','S90','F61','VE','VF')
  turn=k in ['L40','F40','T20','VAL','VAR','VBL','VBR','VCL','VCR']
  path,meta=render(row,'143545',turn=turn,back=back)
  sx,sy,sz=meta['size']
  top=(19 if w<42 else 8.25) if compact else 13.55
  assert x>=18 and y>=25 and x+w<=286.1 and y+h<=188,(k,x,y,w,h)
  for k2,a,b,d,e in self.rectangles:assert min(x+w,d)-max(x,a)<.01 or min(y+h,e)-max(y,b)<.01,(k,k2)
  self.rectangles.append((k,x,y,x+w,y+h))
  if w-sx<2 or h-top-sy<1.4:self.warn('check space',k,w-sx,h-top-sy)
  px=x+(w-sx)*.5;py=y+top+(h-top-sy)*.5
  self.box(x,y,w,h,white,edge,.5,1.15)
  self.box(x+2.7,y+2.5,3.3,3.3,white,color,.66,.36)
  weight=mass(k)
  if compact and w<42:
   self.txt(x+8,y+2.15,k+'  '+title,9.3,color,True,w-10)
   self.txt(x+2.6,y+7.85,dim(meta['size']),8.35,body,False,w-5)
   self.txt(x+2.6,y+13.6,weight,8.62,mut,False,w-5)
  elif compact and w>=98:
   msg=dim(meta['size'])+'   /   '+weight
   self.txt(x+8.2,y+2.18,k+'   '+title,9.45,color,True,w-68)
   self.txt(x+w-2.6,y+2.4,msg,8.7,body,False,54,'r')
  elif compact:
   self.txt(x+8,y+2.18,k+'  '+title,9.1,color,True,w-29.3)
   self.txt(x+w-2.7,y+2.42,weight,8.4,body,False,17,'r')
  else:
   self.txt(x+8,y+2.12,k+'   '+title,9.6,color,True,w-11)
   msg=sub or dim(meta['size'])
   self.txt(x+2.65,y+7.85,msg,8.62,body,False,w-22)
   self.txt(x+w-2.6,y+7.85,weight,8.62,mut,False,16.6,'r')
  self.c.drawImage(str(path),m(px),H-m(py+sy),m(sx),m(sy))
  self.solid(meta['loops'],lambda p:(px+p[0],py+p[1]),color,.56)
  self.context.append(dict(page=self.n,code=k,project=row['project'],source_sha256=row['stl_sha256'],view_from='below' if back else 'above',turn_deg=90 if turn else 0,origin_top_left_mm=[px,py],size_mm=[sx,sy,sz],single_part_g=weights[k],paths=len(meta['loops'])))
 def row(self,y,h,cells,*,x=20,width=265,gap=2,compact=False):
  w=(width-gap*(len(cells)-1))/len(cells)
  for i,p in enumerate(cells):
   self.part(*p[:2],x+i*(w+gap),y,w,h,compact=compact,**(p[2] if len(p)>2 else {}))
 def trials(self):
  self.enter('先按列印板位置分清 Q01 – Q04，再用實軸核對。四件的外觀相近，差異在滑孔直徑。')
  self.row(27,37,[(f'Q0{i+1}',f'雙軸孔 Ø6.{i}') for i in range(4)])
  self.row(66,79,[('Q05','端座卡唇'),('Q06','MF106 試座'),('Q07','螺絲試孔'),('Q14','彎曲比對')])
  self.row(147,39,[('Q12','線槽'),('Q13','刻紋面朝上'),('Q15','夾指插座')])
  self.enter('Q08 翻面，齒面朝上。Q08、S90 和 F61 的幾何相近，離板時就分開存放。')
  self.row(28,48,[('Q08','舵盤與齒輪'),('Q16','齒條插頭')])
  self.row(78.5,42,[('Q09A','短齒條 A'),('Q10A','內圈墊片 A'),('Q11A','短插銷 A')])
  self.row(123,42,[('Q09B','短齒條 B'),('Q10B','內圈墊片 B'),('Q11B','短插銷 B')])
  self.info(20,168,265,18,'分組試配','Q09A、B 與 Q08 嚙合。兩片 Q10 搭配上一盤 Q06。先把 Q16 插入 Q15，再分別用 Q11A、B 試穿。配合時請勿強押。')
 def arm(self,a):
  self.enter('從列印方向俯視。右下腕座在紙面轉了 90°。刻紋或槽口相似時，再確認零件編號與腕側方向。')
  self.part(a+'20','上臂',20,26.5,150,79.5,compact=True)
  self.part(a+'30','前臂',20,108,150,78.5,compact=True)
  self.part(a+'11','肩座',172,26.5,113,51.5,compact=True)
  self.part(a+'31','腕座',172,80,113,51.5,compact=True)
  self.part(a+'40','腕架',172,133.5,113,53,compact=True)
 def handle(self):
  self.enter('本頁與上一頁同一盤。核對 L50、L51 與 L60 後，在斷電狀態組合，先確認扳機周圍的手指空間。')
  self.part('L50','握把連座',20,28,78,102)
  self.part('L51','手握柄',101,28,104,102)
  self.part('L60','扳機',208,28,77,102)
  self.info(20,134,129,51,'L50 與 L51    核對兩種螺絲','L50 使用 4 顆 M3 連接驅動盤，另用 4 顆 PA2 固定伺服。L51 另有一顆 PA2 鎖點。實際順序與插入方向請看3D 裝配 L16 – L19。',vio)
  self.info(156,134,129,51,'L60    先確認行程與使用者手型','本件接到主臂第 6 軸。斷電托住手臂，確認扳機不夾手、連接線沒有受力。用試裝表 04 B 記錄三個扳機位置，搭配五組從動指距量測。',blue)
 def base_set(self,a):
  self.enter('兩臂的底座外形相近，請按盤別清點。正式固定前另核對控制板孔位和桌夾。')
  self.part(a+'00','桌面底座',20,27,118,107.5)
  self.part(a+'01','回轉支座',140,27,56,107.5)
  self.part(a+'02','板架',198,27,32,107.5,compact=True)
  self.part(a+'10','轉座',232,27,53,107.5)
  self.info(20,138,129,47,'桌面接口    每臂兩把原套件木工夾','另印原尺寸定位圖 P01，對準桌緣比對底座。核對夾口、喉深與底部避空。夾緊前移除紙張，不能把紙張用作防滑墊。')
  self.info(156,138,129,47,a+'02    控制板與接頭','另用定位圖 P05 和實板比對。核對接頭朝向、孔距、螺絲與板背淨空。先確認主從兩側供電標籤和極性，再依供應商說明處理。',blue)
 def gripper(self):
  self.enter('從動臂。F62L、F62R 按檔名分組，L 和 R 是裝入位置。若選用替換件，逐一註記原件與新件。')
  self.part('F60','雙光軸主架',20,27,139,81)
  self.part('F50','腕部連座',20,110,63,76)
  self.info(85,110,74,76,'光軸與法蘭軸承','主架使用兩根原長 125 mm 光軸。軸距為 32 mm。兩顆 MF106 裝在齒條背面。\n\n軸承的 6 × 10 × 3 mm 指內徑、外徑與總寬，另量法蘭直徑和厚度。兩片內圈墊片在下一盤。')
  self.part('F62L','夾指 L',161,27,61,108)
  self.part('F62R','夾指 R',224,27,61,108)
  self.info(161,137,124,49,'滑孔    標準 Ø6.2','先以 Q01 – Q04 比較。保留相同中心距、擺放方向及 PETG 設定。需要其他孔徑時看 K18，只選一對。不要為調孔徑等比縮放整件。',blue)
  self.enter('F61 翻面，齒面朝上。左右兩組按列清點。齒條、軸承和插銷的方向見3D 裝配。')
  self.part('F61','18 齒小齒輪',20,27,66,55)
  self.info(88,27,197,55,'F61、Q08 和 S90 要分開保管','05 盤 F61 是正式傳動件。00B 盤 Q08 是試配件。斷電工具第二盤 S90 是獨立試件，試驗後不可裝回成品。\n翻回四柱面，確認傳動柱都能進入套件舵盤，貼面平整。中心螺絲對應 K03 的 F61，勿用鎖緊力補償接觸不良。',rus)
  for i,s in enumerate('LR'):
   y=84+i*52
   self.part('F63'+s,'齒條 '+s,20,y,98,50)
   self.part('F64'+s,'齒條插銷 '+s,120,y,81,50)
   self.part('F65'+s,'內圈墊片 '+s,203,y,82,50)
 def caps(self,light=False):
  for side in 'LFC':
   cam=side=='C'
   codes=('F05 F13 F25 F24 F35 F34 F41 F52'.split() if cam else [side+i for i in '03 04 42 22 23 32 33 43'.split()])
   if light:
    codes=['J'+k for k in codes]
    self.enter('本頁翻面。J 版扣舌內收 0.05 mm，僅在 VJ 試扣通過後選印。'+('JF52 為橘色，在 J-C 盤。' if cam else '不要和標準 H 蓋混放，外型幾乎相同。'))
   else:self.enter('從列印板底面方向看。請逐個取下，依盤面位置及輪廓確認代碼。'+('F52 為橘色，位於 04 盤。' if cam else '留意轉角與長度方向，延伸端不能互換。'))
   tags=['底座','肩口','腕口','上臂','上臂','前臂','前臂','腕部'] if not cam else ['底座','肩口','上臂','上臂','前臂','前臂','腕口','腕部']
   for i,j in enumerate(codes):
    x=20+(i%3)*89;y=[26,88,138][i//3]
    self.part(j,tags[i],x,y,87,[60,48,48][i//3],compact=i//3==0)
   self.info(198,138,87,48,'相機預留    8 件' if cam else '伺服線    8 件',('預留 Ø4 mm 線槽。先核對線徑和插頭方向。未裝相機時可保留空槽。' if cam else '套件線材側向放入槽內，再依對應端扣上。裝好後手動轉動，確認關節處的線圈可以自由移動。'))
 def branches(self):
  self.enter('先依 A、B、C 分好三組厚度。下排為夾指、上臂根部及前臂的局部實寸試件，不能替代裝機零件。')
  for i in range(2):
   self.row(26+40*i,38,[(f'Q{17+i}'+a,('平放' if i==0 else '斜向')+f' {d:.1f}') for a,d in zip('ABC',[2.4,3.2,4.0])],compact=True)
  self.row(106,80,[('Q19','滑指細枝'),('Q20','上臂根部'),('Q21','前臂分岔')])
 def aids(self):
  self.enter('工具兩盤各兩件，試重塊兩盤各一件。全部為選用件，運轉前從手臂與路徑移除工具。')
  self.part('T74','工具 1    齒條定位',20,27,100,64)
  self.part('T82','工具 1    開口',20,93,100,60)
  self.part('T20','工具 2    上臂試叉',122,27,80,64)
  self.part('T40','工具 2    腕部試叉',122,93,80,60)
  self.part('B1','試重塊 1',204,27,81,79.5)
  self.part('B2','試重塊 2',204,108.5,81,79.5)
  self.info(20,155,182,32,'同尺寸、不同重量    個別秤重','以實秤數值填入試裝表。B1 可能低於 50 g，B2 須實秤達 100 g 才能用於百克驗收。試重塊長 64 mm，請用 P08 – P10 定位。')
 def bench(self):
  self.enter('第一盤 T90、T91A、T91B、T92，另印第二盤 S90。S90 翻面，齒面朝上。先確認木工夾適用。')
  self.part('T90','接落底座',20,27,134,83)
  self.part('T92','試臂',20,112,134,74)
  self.part('T91A','上夾座',156,27,63.5,57)
  self.part('T91B','下夾座',221.5,27,63.5,57)
  self.part('S90','獨立試件',156,86,129,44)
  self.info(156,132,129,54,'僅使用未裝馬達的獨立舵盤','見定位圖 P11。試臂逐次放入實秤試重塊，試驗後卸載、取出試件並歸還套件舵盤和木工夾。所得結果只供觀察，無法校正馬達輸出。',rus)
 def alt(self):
  self.enter('以下各欄為一對。每欄只改滑孔，依試片結果選擇。三種孔徑不能靠外觀辨識，需在拿下時分組。')
  for i,di in enumerate(['6.0','6.1','6.3']):
   x=20+i*89.1;s='V'+('ABC'[i])
   self.part(s+'L','替換 F62L    Ø'+di,x,27,86.8,65)
   self.part(s+'R','替換 F62R    Ø'+di,x,94,86.8,65)
   self.txt(x+1,162.6,f'第 {i+1} 盤    {s}    /    Ø{di} mm',10,rus,True,83)
   self.txt(x+1,171.6,'替換紀錄 _____________________',9.4,mut,False,84)
   self.txt(x+1,179.7,'實測孔徑    L ________    R ________',9.2,ink,False,84)
  self.enter('VG1 搭 VG2，VH1 搭 VH2。墊片與主架保持同一柱徑。VE、VF 翻面，齒面朝上。')
  for i,s in enumerate(['VG','VH']):
   dia=['5.70','5.90'][i]
   self.part(s+'1','主架    Ø'+dia,20,27+81*i,133,78.5)
   self.part(s+'2L','墊片 L',155,27+81*i,48,38,sub='Ø'+dia)
   self.part(s+'2R','墊片 R',155,67.5+81*i,48,38,sub='Ø'+dia)
  self.part('VDL','調整背隙    齒條 L',205,27,80,37)
  self.part('VDR','調整背隙    齒條 R',205,66,80,37)
  self.part('VE','齒輪    柱 Ø2.10',205,105,80,39)
  self.part('VF','齒輪    柱 Ø2.35',205,146,80,40.5)
  self.enter('本頁翻面。VI、VJ 僅供試扣。VJ 合適時改用 J 系列延伸蓋，外形查原件號。')
  for i,d in enumerate('IJ'):
   s='V'+d;y=27+i*81
   self.txt(20,y,s+'    第 '+str(11+i)+' 盤    /    '+['扣量 0.31 mm    標準件偏鬆時試用','扣量 0.16 mm    標準件偏緊時試用'][i],10.6,rus,True,200)
   self.row(y+8,48,[(s+str(j+1),a,dict(col=(sea if j<2 else blue))) for j,a in enumerate(['BUS 長','BUS 短','CAM 長','CAM 短'])])
   self.txt(20,y+60,'安裝位置與複印份數    _______________________________________________________________________________________________',9.4,body,False,262)
   self.txt(20,y+68,'斷電手動檢查扣合、取出、變形與白化。確認可拆卸、走線沒有受壓。',9.1,mut,False,263)
 def generate(self):
  self.inventory();self.hardware('L');self.hardware('F');self.trials()
  self.arm('L');self.handle();self.arm('F');self.base_set('L');self.base_set('F')
  self.gripper();self.caps();self.aids();self.bench();self.alt();self.branches();self.caps(True)
  self.finish()
  assert len(self.context)==143 and set(r['code'] for r in self.context)==set(rows)
  assert len(self.screws)==150 and {r['id'] for r in self.screws}=={r['id'] for r in csvread(M/'screws.csv')}
  assert self.n==len(self.book)==24
  assert Counter(q['page'] for q in self.context)==dict(enumerate([11,8,5,3,5,4,4,4,7,8,8,8,6,5,6,10,8,9,8,8,8],4))
  return dict(paper_mm=[297,210],printing='100%, landscape, no fit to page',pages=self.n,
    description='XY orthographic outline of released STL. Covers and pinions viewed from below. Rotation only about Z. Width and height are paper extents without stroke.',
    printed_parts=self.context,screw_markers=self.screws)
def run():
 path=D/OUTNAME
 g=Sorting(path)
 result=g.generate()
 proof=read(D/'guidecheck.json')
 (D/'parts_check.json').write_text(json.dumps(result,indent=1),'utf8')
 if '--preview' not in sys.argv:
  assert not proof['errors'] and not proof['glyphs']
  shutil.copyfile(path,OUTNAME)
  publish_pdf(path,'UnseenHand_UH02H_'+OUTNAME)
  shutil.copyfile(D/'parts_check.json',C/'sections/parts_check.json')
if __name__=='__main__':run()
