"""Generate the offline gallery from assembly ray traces, masks and actual section polygons."""
from pathlib import Path
import csv,json,hashlib
D=Path('06_design')
def pack():
 proj=list(csv.DictReader((D/'projection/summary.csv').open(encoding='utf-8-sig')))
 defs=[
 ('cover','全貌','雙臂總成','主臂示教，從臂夾取','紫色主動臂擷取手勢，薄荷綠從動臂帶動橘色夾爪。配色跟著零件走。圖中的姿勢用來看結構與比例，位置並非操作指令。','conceal/extended.png',''),
 ('high','全貌','俯看','讓分枝跨過厚度','從上面看，主枝沿兩側離開軸座，次枝在中途錯層相接。固定線段收進側緣，保留中間的透空。','H_high',''),
 ('rear','全貌','背面','線蓋與臂身連在同一條輪廓上','兩臂的固定槽各自朝向可拆的一面，腕端保留活動線彎。兩個底座各自裝一片控制板。','H_rear',''),
 ('Lbase','主動臂','底座','讓夾持面保持連續','底部用短拱把桌夾壓力傳到轉台。控制板、螺絲與接頭各保留可進出的空間。','', 'L00'),
 ('Lupper','主動臂','上臂','從肩到肘，分成兩層','由圓弧端座往臂身分岔，支枝朝另一面交會。以槽側的材料銜接兩端，避免線路穿過最顯眼的透空。','','L20'),
 ('Lfore','主動臂','前臂','透空延伸到邊緣','側面能看見前後兩排支枝，臂中段輪廓略收窄。切到剖面可看蓋片、線與主體在不同深度的位置。','','L30'),
 ('Lgrip','主動臂','握把','讓掌心握住連續的曲面','側壁在虎口與掌根之間分岔。抓握面保留寬帶，凹槽內可以看穿。裝回前先除去接縫與支撐毛邊。','','L51'),
 ('Ltrigger','主動臂','扳機','在指環和轉軸之間分岔','四個盤面鎖孔周圍保留整圈材料，軸座至指環之間增加三個透孔。量測範圍排除既有指環與鎖孔。','','L60'),
 ('Fbase','從動臂','底座','讓線路沿著底座轉彎','環形線蓋繞開控制板，開口朝向進線處。右側仍要留下插頭和轉台活動線彎的空間。','','F00'),
 ('Fupper','從動臂','上臂','在肩部預留第二條線路','由肩部沿長臂通往腕端。長槽內的伺服線與預留的相機線分開，兩者都能從側面裝入。','','F20'),
 ('Ffore','從動臂','前臂','把蓋片貼近分枝輪廓','相機槽沿側緣延伸，蓋片上的圓圈標示相機線。此處顯示未裝相機線的實體配置，剖面另畫出預留位置。','','F30'),
 ('Fbridge','從動臂','手腕','藏住固定段，讓彎段轉得動','線蓋從直段延伸到出槽弧面。此處的黑色活動彎給旋腕留長度，不能硬塞入鏤空。拆 F43 要先向外抬，再往肘側退。','','F43'),
 ('Fclaws','平行夾爪','夾爪座','用兩根完整光軸導向','兩根 Ø6 × 125 mm 光軸不裁短。齒輪帶動上下齒條，兩個法蘭軸承支撐齒條背面。此處顯示 40 mm 開口。','','F60'),
 ('Fjaw','平行夾爪','夾指','左右分枝，夾面相向','左右滑指使用相同幾何，其中一件繞夾爪軸轉 180°。分枝從兩個滑孔座往指尖匯合，導孔長度和夾持平面保持完整。','','F62R'),
 ('LB','藏線','主臂線槽','主動臂有八片線蓋','切換裝蓋與拆蓋即可追蹤橘紅色伺服線。扣回前沿槽底放平，確認線不橫跨分枝。','LB_closed','L'),
 ('FB','藏線','從臂線槽','伺服線有自己的通道','為方便辨識，伺服線以橘紅色顯示。只移除伺服線這側的八片蓋，另一側的相機蓋留在原位。','FB_closed','F'),
 ('FC','藏線','相機預留','沿手腕保留獨立相機線','藍色表示外徑 4 mm 的假想相機線，一側八片蓋。先實測插頭和彎曲半徑，確認全程不拉扯。相機與相機線不計入實裝清單。','FC_closed','F')]
 items=[];checksums={}
 for key,group,label,heading,detail,pic,part in defs:
  modes=[]
  def add(tag,path,desc='',data=None):
   p=D/path
   assert p.is_file(),p
   modes.append(dict(label=tag,file=path,note=desc,data=data))
   checksums[path]=hashlib.sha256(p.read_bytes()).hexdigest()
  lead=group=='藏線'
  fp=('../04_cad/illustrations/'+pic+'.png') if pic and '/' not in pic else pic or 'details/'+key+'.png'
  add('裝蓋' if lead else '裝配',fp)
  if lead:add('拆蓋','../04_cad/illustrations/'+key+'_open.png')
  if key=='cover':add('正面','../04_cad/illustrations/H_face.png')
  ids=[part] if part!='F62R' else ['F62R','F62L']
  for p in ids:
   for v in [q for q in proj if q['part']==p and q['projection_deg']=='0' and q['mode']=='part']:
    if part=='F62R' and p=='F62L' and v['version']=='v01':continue
    tag='v01' if v['version']=='v01' else '單件' if part!='F62R' else '左指' if p=='F62L' else '右指'
    add(tag,'projection/'+p+'_'+v['version']+'_part.png','量測區透空 %.1f%%　/　可辨識分岔 %s 組'%(float(v['background_pct']),v['junctions']),dict(mask=True))
  if part in ('F20','L20','F30','L30'):
   for mode,tag in [('closed','帶蓋輪廓'),('uncovered','卸蓋輪廓')]:
    v=next(q for q in proj if q['part']==part and q['version']=='v02' and q['mode']==mode and q['projection_deg']=='0')
    add(tag,'projection/'+part+'_v02_'+mode+'.png','量測區透空 %.1f%%　/　可辨識分岔 %s 組'%(float(v['background_pct']),v['junctions']),dict(mask=True))
  sec=D/'sections'/(part+'.json')
  if sec.is_file():
   for cut in json.loads(sec.read_bytes()):
    v=cut['values']
    modes.append(dict(label='切面 %d%%'%round(v['fraction']*100),file='',data=cut,note='承力本體截面 %.1f mm²　/　厚度方向外廓 %.1f mm'%(v['area_mm2'],v['h_depth_mm'])))
  items.append(dict(id=key,group=group,label=label,title=heading,body=detail,part=part,modes=modes))
 return items,checksums
def build():
 items,checks=pack()
 src=Path(__file__).with_suffix('.html').read_text('utf8')
 page=src.replace('@@ITEMS@@',json.dumps(items,ensure_ascii=False,separators=(',',':')))
 assert '@@' not in page
 out=D/'Studio.html';out.write_text(page,encoding='utf8',newline='\n')
 (D/'details/gallery.json').write_text(json.dumps(dict(images=checks,views=sum(len(u['modes']) for u in items),items=len(items),file_sha256=hashlib.sha256(out.read_bytes()).hexdigest()),indent=1),'utf8')
 print('Gallery',len(items),len(checks),sum(len(u['modes']) for u in items))
if __name__=='__main__':build()
