"""A4 duplex checklist generated from frozen UH02H release. Run while cwd=runs/v02."""
from pathlib import Path
import json, math, re, hashlib
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parent
P=ROOT/'diagrams'
get=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
g=get('05_bambu/colors/index.json')['standard']
dest=ROOT.parents[1]/'pdf'/'UnseenHand_UH02H_J_FieldCard_zh-TW.pdf'
W,H=A4
assert dest.parent.exists() and g['parts']==56 and g['plates']==10
for key,f in [('J','msjh.ttc'),('B','msjhbd.ttc'),('M','consola.ttf'),('K','consolab.ttf')]:
 pdfmetrics.registerFont(TTFont(key,'C:/Windows/Fonts/'+f,subfontIndex=0))
c=canvas.Canvas(str(dest),pagesize=A4,pageCompression=1,invariant=1)
c.setTitle('不可視之手  UH02H  /  J  分色清點與藏線定位')
c.setAuthor('Unseen Hand   /   UH02H')
c.setSubject('SO-101  /  SO-102  ·  PETG  ·  56 件清點與 24 片線蓋定位  ·  A4 雙面長邊')
c.setViewerPreference('PrintScaling','None')
c.setViewerPreference('Duplex','DuplexFlipLongEdge')
ink='#192B34';teal='#12695D';gray='#435C68';faint='#CAD7DB';white='#FFFFFF';bg='#F3F7F7'
lp,lg,fo,fr=colors=[a['hue']for a in g['items']]
deep=['#6944AA','#116F53','#A7450D','#B12337']
C=HexColor
M=25;R=W-M;wid=R-M;tw=(wid-11)/2
fields=[]
def box(x,y,w,h,col,r=0,border=None,width=.6):
 c.setFillColor(C(col));c.setLineWidth(width);c.setStrokeColor(C(border or col))
 c.roundRect(x,H-y-h,w,h,r,stroke=int(bool(border)),fill=1)
def line(x,y,xx,yy,col=faint,w=.65):
 c.setStrokeColor(C(col));c.setLineWidth(w);c.setLineCap(1);c.line(x,H-y,xx,H-yy)
def label(x,y,s,font='J',size=10,col=ink,align='l',limit=None):
 s=str(s);w=pdfmetrics.stringWidth(s,font,size)
 if limit:assert w<=limit+.2,(s,w,limit)
 left=x-w*(0 if align=='l' else 1 if align=='r' else .5)
 assert left>=M-2 and left+w<=R+2 and y>=size and y<=H-12,(left,w,y,s)
 c.setFont(font,size);c.setFillColor(C(col));c.drawString(left,H-y,s)
def check(x,y,k,tag,cl=gray,d=10.8):
 fid=tag+'_'+k
 assert fid not in fields and x+d<R and y+d<H-22
 fields.append(fid)
 c.acroForm.checkbox(name=fid,tooltip=tag+' '+k,x=x,y=H-y-d,size=d,
   buttonStyle='check',borderStyle='solid',borderWidth=.8,borderColor=C(cl),
   fillColor=C(white),textColor=C(ink),annotationFlags='print',fieldFlags='',checked=False,forceBorder=True)
def insert(path,x,y,w,h):
 c.drawImage(str(path),x,H-y-h,w,h,mask='auto')
def head(num,topic,desc):
 box(M,20,4,36,teal,1)
 label(M+13,29,'UNSEEN HAND    /    UH02H    +    J', 'K',10,teal)
 label(M+13,54,topic,'B',19)
 label(R,30,'0'+str(num)+'   /   02','K',11,ink,'r')
 label(R,53,desc,'B',9.3,gray,'r',300)
def footer(msg):
 line(M,805,R,805)
 label(M,821,msg,'J',8.65,gray,'l',435)
 for i,v in enumerate(colors):box(R-66+i*17,813,15,8,v,1)
def duration(s):
 h,m=divmod(round(s/60),60)
 return f'{h:d}h {m:02d}m'
def group(i,a,x,y,h):
 col=colors[i];dc=deep[i];subject=('主動臂' if i<2 else '從動臂')
 plates=a['plates'];n=sum(len(r['codes'])for r in plates)
 info=['骨架、腕組、握把根座與扳機','握把與伺服線蓋','骨架、腕組、夾爪框與傳動件','左右夾指、伺服線蓋與相機線蓋'][i]
 box(x,y,tw,h,white,6,faint)
 box(x+10,y+10,28,27,col,4)
 label(x+24,y+28,f'{i+1:02}','K',14,ink if i in (1,2) else white,'c')
 label(x+47,y+21,subject+'  /  '+a['chinese'],'B',12,dc)
 label(x+tw-11,y+21,str(n)+' 件   ·   '+str(len(plates))+' 盤','B',9.1,gray,'r')
 label(x+47,y+36,info,'J',8.7,gray,'l',tw-52)
 line(x+10,y+45,x+tw-10,y+45)
 nrows=sum(math.ceil(len(r['codes'])/4)for r in plates)
 step=(h-45-26-len(plates)*8)/nrows
 yy=y+45
 for j,r in enumerate(plates):
  nlines=math.ceil(len(r['codes'])/4)
  rh=8+nlines*step
  box(x+10,yy+4,42,rh-8,bg,3)
  label(x+31,yy+rh/2+3.2,f"盤 {r['index']:02}",'B',9,dc,'c',40)
  for k,code in enumerate(r['codes']):
   xx=x+62+(k%4)*49.4
   cy=yy+4+(k//4+.5)*step
   check(xx,cy-5.4,code,'Print',dc)
   label(xx+15,cy+3.3,code,'K',10.25,ink,'l',31)
  yy+=rh
  line(x+10,yy,x+tw-10,yy)
 assert abs(y+h-26-yy)<.1
 label(x+11,yy+17,'PETG    '+format(a['mass_g'],'.2f')+' g','K',10,ink)
 label(x+tw-11,yy+17,duration(a['seconds']),'K',10,gray,'r')
def front():
 head(1,'不可視之手　分色清點','X1 Carbon   /   0.4 mm   /   紋理 PEI   /   PETG')
 insert('06_design/colors/J_cover.png',M,68,wid,wid*1240/3000)
 box(M,301,wid,44,bg,4)
 for i,(s,v) in enumerate([('正式零件','56 件'),('列印盤','10 盤'),('含支撐耗材',f"{g['mass_g']:,.2f} g"),('切片預估時間',duration(g['seconds']))]):
  x=M+wid*(i+.5)/4
  if i:line(M+i*wid/4,310,M+i*wid/4,336)
  label(x,316,s,'B',8.8,gray,'c')
  label(x,336,v,'B'if i<2 else 'K',13.6 if i<2 else 15,ink,'c')
 for i,a in enumerate(g['items']):group(i,a,M+(i%2)*(tw+11),355 if i<2 else 522,156 if i<2 else 201)
 label(M,745,'先印 00 試片','B',10.4,teal)
 label(M+86,745,'從 00A 開始，依序確認配合、傳動與細枝。試片、治具與備用件均另計。','J',9.2,ink,'l',wid-86)
 label(M,765,'核對盤號','B',10.4,teal)
 label(M+86,765,'各色檔都從第 1 盤起算。用 Bambu Studio 開啟專案，保留逐件設定及支撐。','J',9.2,ink,'l',wid-86)
 label(M,785,'逐件勾選','B',10.4,teal)
 label(M+86,785,'拆除支撐、清孔並確認件號後打勾。背面再核對線蓋位置。基準版不用重印。','J',9.2,ink,'l',wid-86)
 footer('A4 雙面列印，長邊翻頁。電子勾選後請另存副本。分色明細見製作手冊第 7–10 頁。')
 c.showPage()
routes=[
 ('LB','主動臂　伺服線','L03 L04 L23 L22 L33 L32 L42 L43',
 [(295,120),(148,176),(154,113),(271,81),(226,8),(145,72),(111,100),(59,10)],
 ['先把線束側放入槽，再扣上綠蓋。','腕部與轉台都要留自然彎。']),
 ('FB','從動臂　伺服線','F03 F04 F23 F22 F33 F32 F42 F43',
 [(298,118),(158,174),(162,119),(274,74),(230,9),(156,78),(128,105),(66,13)],
 ['先接線再合攏 J5。拆 F43 時斜退，','避開 56b，勿直接用力拉起。']),
 ('FC','從動臂　相機預留線','F05 F13 F25 F24 F35 F34 F41 F52',
 [(43,111),(155,153),(146,110),(38,77),(101,8),(158,78),(188,99),(269,15)],
 ['藍線示意 Ø4 mm 預留路徑。','實裝前核對接頭尺寸與彎曲餘量。'])]
def point(x,y,x1,y1,code,dc):
 line(x,y,x1,y1,white,2.6)
 line(x,y,x1,y1,ink,.9)
 c.setFillColor(C(white));c.setStrokeColor(C(ink));c.setLineWidth(.8);c.circle(x,H-y,2.4,stroke=1,fill=1)
 box(x1-14,y1-7.4,28,14.8,dc,3,white,.8)
 label(x1,y1+3.2,code,'K',10,white,'c',25)
def route(i,yy):
 kind,title,seq,coords,note=routes[i]
 seq=seq.split();meta=get(P/(kind+'.json'));assert set(seq)==set(meta['marks'])
 w=312;h=w*1200/1860
 x0=M+1;dy=yy+9
 insert(P/(kind+'.png'),x0,dy,w,h)
 dc=deep[1 if i==0 else 3]
 for code,(u,v) in zip(seq,coords):
  d=meta['parts'][code]
  fx,fy={'F03':(.947,.763),'L03':(.944,.804)}.get(code,d['pos'])
  assert d['a'][0]<=fx<=d['b'][0] and d['a'][1]<=fy<=d['b'][1]
  point(x0+fx*w,dy+fy*h,x0+u,dy+v,code,dc)
 xx=M+330
 box(xx,yy+7,R-xx,207,bg,5)
 label(xx+12,yy+28,title,'B',12.5,dc,'l',165)
 label(R-12,yy+28,'0'+str(i+1),'K',12,dc,'r')
 line(xx+12,yy+38,R-12,yy+38)
 for j,region in enumerate(['底座與轉台','上臂','前臂','腕部與末端']):
  y=yy+54+j*28
  label(xx+12,y+3.4,region,'B',9.3,gray)
  for side in range(2):
   code=seq[2*j+side];x=xx+85+side*57
   check(x,y-5.4,code,'Cover',dc)
   label(x+16,y+3.4,code,'K',11.4,ink)
 line(xx+12,yy+154,R-12,yy+154)
 for j,msg in enumerate(note):label(xx+12,yy+175+j*16,msg,'J',9.15,ink,'l',R-xx-24)
def back():
 head(2,'藏線定位　24 片線蓋','斷電後核對件號　 /　 引線標示零件位置')
 for i in range(3):
  y=68+i*224
  line(M,y,R,y)
  route(i,y)
 line(M,740,R,740)
 label(M,759,'扣合前','B',10.3,teal)
 label(M+62,759,'清除槽內支撐，確認線束沒有壓到扣舌。Q12、Q13 過緊時先試 VJ 短樣，再決定是否換蓋。','J',9.15,ink,'l',wid-62)
 label(M,780,'扣合後','B',10.3,teal)
 label(M+62,780,'逐段慢慢轉動，確認沒有繃線、夾線、跳蓋或白化。供電規格核對前請保持斷電。','J',9.15,ink,'l',wid-62)
 footer('件號用於定位。拆裝方向見 Service.html 與製作手冊第 45–67 頁。100 g 仍待實測，避免全伸。')
 c.showPage()
front();back();c.save()
pdf=PdfReader(str(dest))
assert len(pdf.pages)==2 and len(pdf.get_fields())==80
parts=set(k for a in g['items'] for r in a['plates']for k in r['codes'])
covers=set(k for _,_,seq,_,_ in routes for k in seq.split())
assert len(covers)==24 and covers<=parts and len(parts)==56
assert set(pdf.get_fields())==set(fields)
for i,(page,expected,tag) in enumerate(zip(pdf.pages,[parts,covers],['Print','Cover'])):
 data=page.extract_text()
 assert abs(page.mediabox.width-W)<.01 and abs(page.mediabox.height-H)<.01
 assert set(re.findall(r'\b[LF]\d\d[LR]?\b',data))==expected,(i,expected-set(re.findall(r'\b[LF]\d\d[LR]?\b',data)))
 assert all(tag+'_'+k in fields for k in expected)
 rects=[]
 for a in page['/Annots']:
  f=a.get_object()
  assert f['/V']=='/Off' and f['/F']&4 and '/Yes' in f['/AP']['/N']
  x0,y0,x1,y1=f['/Rect']
  assert not any(x0<b[2]and b[0]<x1 and y0<b[3]and b[1]<y1 for b in rects)
  rects.append((x0,y0,x1,y1))
 assert len(rects)==len(expected)
 print(i+1,'checkboxes',len(expected),'A4',page.mediabox,'text',len(data))
doc=pdfium.PdfDocument(str(dest))
doc.init_forms()
for i in range(2):
 page=doc[i];page.render(scale=2.0,may_draw_forms=True).to_pil().save(ROOT/f'p{i+1}.png');page.close()
doc.close()
print(dest.name,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
