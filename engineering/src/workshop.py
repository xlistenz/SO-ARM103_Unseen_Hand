"""Generate a local, dependency-free fitting log for the owner. No inventory is pre-certified."""
from pathlib import Path
import json,csv,hashlib,collections
HERE=Path(__file__).resolve().parent
OUT=Path("01_inputs")
R=Path("02_mechanism/routes")
B=Path("05_bambu")
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def csvput(name,header,rows):
 with (OUT/name).open('w',newline='',encoding='utf-8-sig') as file:
  w=csv.writer(file);w.writerow(header);w.writerows(rows)
def incoming():
 source='商品出貨表'
 motor='STS3215-'
 return [
 ['C044',motor+'C044 · 7.4 V · 1∶191',2,0,'L1、L3',source,2,'按標籤分軸，先確認主臂電源搭配'],
 ['C001',motor+'C001 · 7.4 V · 1∶345',1,0,'L2',source,1,'獨立核對 L2 型號與可用電壓'],
 ['C046',motor+'C046 · 7.4 V · 1∶147',3,0,'L4、L5、L6',source,3,'扳機馬達與從臂分開'],
 ['C018',motor+'C018 · 12 V · 1∶345',0,6,'F1–F6',source,6,'從臂六軸，同一型號'],
 ['XIAO','Seeed Studio XIAO 匯流排控制板',1,1,'L02、F02',source,2,'比對 42 × 25 外形與 16.5 × 21 孔距、接頭朝向'],
 ['PS5','套件主臂電源 · 5 V',1,0,'主臂控制板',source,1,'5 V 與馬達規格有差異，確認套件版本允許後再上電'],
 ['PS12','套件從臂電源 · 12 V',0,1,'從臂控制板',source,1,'核對極性、額定電流、壓降與接口'],
 ['DC','隨附直流線',1,1,'兩控制板',source,2,'分組標示，確認極性'],
 ['USB','USB-C 資料線',1,1,'控制板至主機',source,2,'確認可傳資料，不將線垂掛到擺臂範圍'],
 ['Clamp','木工夾',2,2,'兩底座',source,4,'實物核對喉深、夾口與桌緣空間'],
 ['H','驅動舵盤 · 外徑 20 · 孔圓 14',6,6,'所有關節','馬達附屬品，待清點',None,'四個鎖孔，F6 以四柱嵌合，另用中心螺絲'],
 ['I','背面隨動盤 · 外徑 20',4,4,'各 J1–J4','馬達附屬品，待清點',None,'不可與 MF106 混算，外圈可自由轉動'],
 ['BUS','雙端三芯匯流排線',6,6,'每臂控制板至 J1 至 J6','商品提及訊號線，長度與條數待查',None,'逐條量兩插頭出線口間的軟線，模型 150 mm'],
 ['PA2','PA2 × 6 自攻 · 頭徑 3.8 高 2.0',29,31,'殼、連接件、控制板','商品含螺絲，分規格數量待查',None,'含 PCB 各 4，分配詳見 screws.csv，確認頭徑及牙型'],
 ['M3','M3 × 6 低圓頭 · 頭徑 5.7 高 1.65',46,44,'舵盤、F61、F65','商品含螺絲，分規格數量待查',None,'中心螺絲亦計入，核對頭型和有效長度'],
 ['Bar','Ø6 × 125 mm 直光軸',0,2,'兩夾指共用','使用者指定',2,'不裁切，同時通過左右滑座'],
 ['MF106','MF106 法蘭軸承 · 6 × 10 × 3',0,2,'兩齒條背托','使用者指定',2,'法蘭朝 F65，法蘭外徑與厚度待量，非直線軸承']]
def motor_count():
 with Path('02_mechanism/screws.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 summaries=[]
 for arm in 'LF':
  for type0 in ['M3','PA2']:
   tally=collections.Counter((q['application'],q['through']) for q in rows if q['arm']==arm and q['type']==type0)
   assert sum(tally.values())==next(r[2 if arm=='L' else 3] for r in incoming() if r[0]==type0)
   for (app,through),n in sorted(tally.items()):
    ids=[q['id'] for q in rows if q['arm']==arm and q['type']==type0 and q['application']==app and q['through']==through]
    summaries.append([arm,type0,6,through,app,n,' / '.join(ids)])
 csvput('Fasteners.csv',['臂','螺絲','桿長 mm','穿過零件','用途','顆數','對照 screws.csv 鎖點'],summaries)
def leads():
 rows=[];m=[]
 for arm in 'LF':
  data=read(R/('shortest_'+arm+'.json'))['chains']
  env=read(R/('envelope_'+arm+'.json'))
  for j,(tag,v) in enumerate(data.items()):
   k=arm+tag
   if tag not in ['01','12','23','34','45','56']:continue
   guides={'01':'03','12':'04','23':'22/23','34':'32/33','45':'42','56':'43'}[tag]
   row=[k,(arm+'板' if tag=='01' else arm+tag[0])+' → '+arm+tag[1],arm+guides.replace('/','/'+arm),v['total'],v['reference_A'],v['straight_guide'],v['reference_B'],v['tip'],v['range']['chord'],v['range']['optimized'],v['all']['optimized'],env['wire_lengths_min_mm'][j],env['wire_lengths_max_mm'][j]]
   row=[round(p,4) if isinstance(p,float) else p for p in row]
   rows.append(row)
 assert len(rows)==12
 csvput('BUS_lengths.csv',['代碼','起訖','線蓋','參考軟線 mm','前彎','直槽含過渡','後彎','尾段','關節範圍弦長下限','分段縮短情境','各動作縮短情境','標準線全域最小','標準線全域最大','實測軟線','實測線徑','插頭寬','插頭厚','插頭伸出','換線及運動檢查'],[r+['']*6 for r in rows])
 return rows
def witnessinfo():
 from PIL import Image
 from io import BytesIO
 import base64
 data=read(Path('03_analysis/grip/sharing/witness.json'))
 assert data['sha256']==read(B/'bench/roundtrip.json')['project_sha256']
 dst=BytesIO()
 with Image.open('04_cad/illustrations/witness.png') as im:
  im.thumbnail((790,585))
  im.convert('RGB').save(dst,format='JPEG',quality=91,optimize=True)
 return dict(grav=data['gravity'],fixture=data['sha256'],image='data:image/jpeg;base64,'+base64.b64encode(dst.getvalue()).decode())
def output():
 parts=incoming()
 csvput('BOM.csv',['代碼','規格','主動臂 L','從動臂 F','總需求','位置','依據','標示數量','備註','實際可用','實際餘量','驗收紀錄'],
        [r[:4]+[r[2]+r[3]]+r[4:]+['','',''] for r in parts])
 motor_count()
 routes=leads()
 with (B/'parts.csv').open(encoding='utf-8-sig') as f:p=list(csv.DictReader(f))
 assert len(p)==84
 q=[i for i in p if 3<=int(i['index'])<=10]
 assert len(q)==56
 pins=sum(int(r[2]+r[3]) for r in parts if r[0] in ['PA2','M3'])
 assert pins==150
 cfg=dict(version='UH02H.1',bom=parts,pins=read(Path('03_analysis/grip/sharing/pin_comparison.json')),witness=witnessinfo(),leads=routes,parts=[[z['name'],z['index'],z['part_g']] for z in q],
          project=read(B/'roundtrip.json')['project_sha256'],scale=read(Path('03_analysis/reach/mass_basis.json')))
 csvput('Printed.csv',['實體盤','代碼與名稱','安裝量','淨件 g','裝入前簽認'],[[i['index'],i['name'],1,i['part_g'],''] for i in q])
 html=HERE/'workshop.html'
 if html.exists():Path('Fit_Check.html').write_text(html.read_text(encoding='utf-8').replace('/*DATA*/{}',json.dumps(cfg,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
 print('BOM lines',len(parts),'screws',pins,'leads',len(routes),'printed',len(q),'3MF',cfg['project'][:10])
 return cfg
if __name__=='__main__':output()
