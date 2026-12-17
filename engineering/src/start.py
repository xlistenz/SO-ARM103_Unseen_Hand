"""Build a static local launch page with actual per-plate figures and a project-specific parts planner."""
from pathlib import Path
import csv,json,hashlib,os
from edition import current
from pypdf import PdfReader
P=Path('05_bambu');root=Path(__file__).parent
def data(path):return json.loads(path.read_bytes())
def records(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def release():
 plans=[
 ('main','','三色基準對照','本表為原始盤位與工程分析。紫綠、橘紅分色請用上方 J 版四檔。',[
  ('00A','孔徑、軸座與線蓋','先讓試片完全冷卻。用兩支實軸同時試孔。'),
  ('00B','齒輪、齒條與止退','先試 Q08 的四柱和齒形，逐件檢查自由滑動。'),
  ('01','主動臂與握把','L20、L30 為最佳化連桿，L60 是扳機。'),
  ('02','從動臂連桿與腕座','先檢查兩端安裝面，再檢查可拆線蓋。'),
  ('03L','主動臂底座','核對桌緣、夾口、控制板外形與孔距。'),
  ('03F','從動臂底座','保留從動臂獨立的相機線路。'),
  ('04','平行夾爪主架與滑指','F62 以 Ø6.2 為起點。先依 Q01–Q04 選配。'),
  ('05','齒輪、齒條、銷與墊片','精細傳動件。先分好左右標記再取下。'),
  ('06L','紫色主臂線蓋','L 標號。先將 BUS 線從側面放入，再依序扣合。'),
  ('06F','薄荷綠從臂線蓋','F 標號。相機與 BUS 分槽。橘色 F52 在第 04 盤。'),
  ('00C','樹枝結構與組裝試片','檢查細枝連續性、接合及層間黏合，確認後再印長連桿。')]),
 ('tools','tools','暫用工具與試叉','工具會在裝機前取下，依實際需要選擇。',[
  ('T74+82','齒條間隔與開口量規','T74 協助雙齒條合裝，T82 校對開口。完成後移除。'),
  ('T20+40','肩肘與腕部試叉','先用實機核對兩側盤距、孔距和轉動。')]),
 ('blocks','blocks','試重塊','各印一塊即可。秤淨重後才知道是否符合試驗重量。',[
  ('B1','輕試重塊','單凹槽，40 × 64 × 34 mm。淨件切片估重約 49.5 g。'),
  ('B2','重試重塊','雙凹槽，40 × 64 × 34 mm。淨件切片估重約 104.3 g。')]),
 ('bench','bench','斷電齒輪試驗','選用。借用一個舵盤與木工夾，不需連接馬達。',[
  ('T90–92','托台、上下夾座與試臂','由左方套入木工夾。先用 P11 比對，試臂的右下端應有間隙。'),
  ('S90','獨立齒輪試件','只適用 Q08 標準柱合用時。試後分開收存，禁止裝進正式夾爪。')]),
 ('options','options','試配後的替換件','逐項選用。會替換主檔相同位置，成對的軸承座與墊片會一起勾選。',[
  ('VA','滑指 Ø6.00','替換 F62 一對，導引孔改為 Ø6.00。'),
  ('VB','滑指 Ø6.10','替換 F62 一對，導引孔改為 Ø6.10。'),
  ('VC','滑指 Ø6.30','替換 F62 一對，導引孔改為 Ø6.30。'),
  ('VD','齒條背隙 0.15','只在排除毛邊與彎曲後，確認是背托過緊才更換。'),
  ('VE','驅動柱 Ø2.10','標準四柱過緊時，先確認孔圓與相位。'),
  ('VF','驅動柱 Ø2.35','標準四柱過鬆時，確認四柱可同時進入。'),
  ('VG1','主架定位 Ø5.70','替換 F60，須搭配 VG2。'),('VG2','內圈墊片 Ø5.70','替換 F65 一對，須搭配 VG1。'),
  ('VH1','主架定位 Ø5.90','替換 F60，須搭配 VH2。'),('VH2','內圈墊片 Ø5.90','替換 F65 一對，須搭配 VH1。'),
  ('VI','線蓋扣量 0.31','標準太鬆時試扣。這是短版蓋，對應卡扣介面。'),
  ('VJ','線蓋扣量 0.16','標準太緊時試扣。這是短版蓋，確認能固定與拆卸。')]),
 ('lids','lids','完整延伸蓋　扣量 0.16 mm','僅在標準 0.21 過緊，且 VJ 試扣通過時，單件替換。扣舌內縮 0.05 mm，外形與原蓋相同。',[
  ('J-L','主動臂備用線蓋','8 個紫色蓋。JL 加尾碼對應 L 蓋。若整組更換，略過 06L。'),
  ('J-F','從動臂備用線蓋','15 個薄荷綠蓋。JF 加尾碼對應 F 蓋。若整組更換，略過 06F。'),
  ('J-C','腕端線蓋 JF52','替換橘色 F52。保留 04 盤其他夾爪件，取消重複的 F52 並重新切片。')])]
 groups=[]
 for key,sub,title,note,names in plans:
  path=P/sub;file=current(path)
  snap=data(path/'roundtrip.json');m=data(path/'mass_time.json')
  assert hashlib.sha256(file.read_bytes()).hexdigest()==snap['project_sha256']
  pr=records(path/'parts.csv');out=[]
  assert len(names)==len(m['plates'])
  for i,(code,caption,hint) in enumerate(names,1):
   plate=m['plates'][str(i)];src=path/f'previews/plate_{i:02d}.png'
   assert src.is_file() and not plate['warnings']
   if key not in ('bench','tools'):assert plate['name'].split()[0]==code
   items=[[r[k] for k in ['name','part_g','layer_height','walls','infill','support','brim','last_z']] for r in pr if int(r['index'])==i]
   assert len(items)==plate['objects']
   out.append(dict(id=code,title=caption,hint=hint,plate=plate['name'],index=i,g=plate['plate_g'],net=plate['net_g'],
        sec=plate['time_s'],src=src.as_posix(),items=items))
  groups.append(dict(id=key,title=title,note=note,file=file.as_posix(),process=(path/'process_by_part.csv').as_posix(),signature=snap['project_sha256'],plates=out))
 return groups
def generate():
 groups=release()
 assert sum(len(g['plates']) for g in groups)==32 and sum(len(p['items']) for g in groups for p in g['plates'])==143
 main=PdfReader('Guide_zh-TW.pdf')
 parts=data(Path('04_cad/sections/parts_check.json'))
 lookup={p['code']:p['page'] for p in parts['printed_parts']}
 assert len(lookup)==143
 seen=set()
 for group in groups:
  for plate in group['plates']:
   codes=[item[0].split(' - ')[0] for item in plate['items']]
   plate['sheets']=sorted(set(lookup[k] for k in codes))
   seen.update(codes)
 assert seen==set(lookup)
 screen=dict(groups=groups,guide=len(main.pages),scale=len(PdfReader('Templates_1to1_zh-TW.pdf').pages),sorting=len(PdfReader('Parts_1to1_zh-TW.pdf').pages))
 tpl=(root/'start.html').read_text('utf8')
 for tag,z in data(Path('04_cad/sections/guide_pages.json')).items():tpl=tpl.replace('@@'+tag+'@@',str(z[0]))
 assert '@@' not in tpl
 page=tpl.replace('/*RELEASE*/{}',json.dumps(screen,ensure_ascii=False,separators=(',',':'))).replace('/*APP*/',(root/'start.js').read_text('utf8'))
 Path('START.html').write_text(page,encoding='utf8')
 print('START',len(screen['groups']),screen['guide'],screen['scale'])
if __name__=='__main__':generate()
