"""Measured cut sections from the actual release meshes including the line covers.
The span is bounded by the two retained end blocks. Drawing units mm."""
from silhouette import *
from PIL import ImageFont
import shapely as sh
from shapely import GeometryCollection
FRONT,REAR=-21.64,44.82
DRAW=Path('06_design')/'sections';DRAW.mkdir(exist_ok=True,parents=True)
def normal(k):
 return rr((1,0,0),(0,-1,0),p=(0,-20.,0)) if k[1]=='3' else np.eye(4)
def polygons(m,x):
 if not m.bounds[0,0]<x<m.bounds[1,0]:return GeometryCollection()
 sect=m.section([1,0,0],[x,0,0])
 p=GeometryCollection()
 if sect is not None:
  for v in sect.discrete:
   if len(v)<4:continue
   assert np.linalg.norm(v[0]-v[-1])<.001
   z=Polygon(v[:,[2,1]])
   if not z.is_valid:z=sh.make_valid(z)
   p=p.symmetric_difference(z)
 return sh.set_precision(p,.00001)
def polys(p):
 for s in sh.get_parts(p):
  if s.geom_type=='Polygon' and s.area>.0001:yield s
def info(p):
 areas=list(polys(p))
 return dict(area_mm2=p.area,islands=len(areas),z_width_mm=p.bounds[2]-p.bounds[0],h_depth_mm=p.bounds[3]-p.bounds[1],
             min_piece_area_mm2=min(j.area for j in areas),perimeter_mm=p.length)
def meshes(k,data):
 a=k[0];idx=data[k]['node']
 ns=topose(data,SHOW);tr=normal(k)@inv(ns[k])
 items={'core':[data[k]['mesh'].copy().apply_transform(normal(k))],'cover':[],'bus':[],'cam':[]}
 for key,v in data.items():
  if v['label'] in CAPS and v['node']==idx:
   items['cover'].append(v['mesh'].copy().apply_transform(tr@ns[key]))
 sp=splines(a,SHOW,read_bank(a,'d5'))
 for tag,label,r in [('bus',str(idx)+str(idx+1)+'g',1.6)]+([('cam','CG'+str(idx)+'5',2.)] if a=='F' else []):
  items[tag].append(tube(sp[label],r,52).apply_transform(tr))
 return items
def points(p):
 out=[]
 for poly in polys(p):
  out.append([np.round(c.coords,4).tolist() for c in [poly.exterior]+list(poly.interiors)])
 return out
def section(k,d):
 objs=meshes(k,d);ans=[]
 for frac in [.25,.50,.75]:
  x=FRONT+(REAR-FRONT)*frac
  pieces={k:sh.union_all([polygons(m,x) for m in lst]) for k,lst in objs.items()}
  q=info(pieces['core'])
  row=dict(part=k,fraction=frac,x_mm=x,**q,cap_area_mm2=pieces['cover'].area,bus_area_mm2=pieces['bus'].area,cam_area_mm2=pieces['cam'].area)
  ans.append(dict(values=row,profiles={code:points(p) for code,p in pieces.items()}))
  print(k,frac,q['islands'],round(q['area_mm2'],2),round(q['h_depth_mm'],2),round(row['bus_area_mm2'],2),flush=True)
 save_json(DRAW/(k+'.json'),ans)
 return ans
def page():
 bg='#F7F6F1';muted='#4E5F63';fg='#20363B';line='#D6DDDA'
 W,H=2020,1604
 im=Image.new('RGB',(W,H),bg)
 d=ImageDraw.Draw(im)
 def txt(x,y,msg,size=27,col=fg,bold=False,align='la'):
  path='C:/Windows/Fonts/msjh'+('bd' if bold else '')+'.ttc'
  f=ImageFont.truetype(path,size)
  d.text((x,y),str(msg),fill=col,font=f,anchor=align)
 txt(62,47,'分枝與雙線槽',54,fg,True)
 txt(62,132,'連桿跨距  /  同比例橫截面',28,muted)
 for a0,h0,c in [(1080,'分枝截面','#997AD0'),(1290,'線蓋',fg),(1456,'匯流排','#F29748'),(1654,'相機線預留','#098ED1')]:
  d.ellipse((a0,104,a0+23,127),fill=c)
  txt(a0+38,97,h0,26)
 for j,s in enumerate(['25%','50%','75%']):
  x=538+j*585
  txt(x,207,s,39,fg,True,'ma')
 for i,k in enumerate(['L20','L30','F20','F30']):
  items=text_json(DRAW/(k+'.json'))
  y=305+i*295
  color='#8D6BC7' if k[0]=='L' else '#2B9D85'
  txt(65,y+49,k,45,color,True)
  txt(65,y+117,('主動' if i<2 else '從動')+('上臂' if i%2==0 else '前臂'),29)
  d.line([62,y-39,W-62,y-39],fill=line,width=2)
  for j,rec in enumerate(items):
   v=rec['values'];cx=538+j*585;cy=y+155
   scale=5.12
   d.line([cx-202,cy,cx+202,cy],fill='#AFBDBE',width=1)
   for name,t in rec['profiles'].items():
    c={'core':color,'cover':fg,'bus':'#F29748','cam':'#098ED1'}[name]
    for poly in t:
     for h,u in enumerate(poly):
      pp=[tuple(z) for z in np.rint(np.array([cx,cy])+np.array([scale,-scale])*np.array(u)).astype(int).tolist()]
      d.polygon(pp,fill=c if h==0 else bg)
   txt(cx,y+191,'%.0f mm²   /   %d 區   /   深 %.1f mm'%(v['area_mm2'],v['islands'],v['h_depth_mm']),25,muted,False,'ma')
 d.line((62,1455,W-62,1455),fill=line,width=2)
 txt(62,1497,'以保留端座之間的 66.46 mm 為基準。每格列出單件實料面積、相離區域數與最大深度。',27)
 txt(62,1540,'線蓋與線材不計入截面面積。橘色表示直徑 3.2 mm 的線束空間，藍色表示直徑 4 mm 的獨立相機線空間。',25,muted)
 d.line((1709,1536,1709+10*5.12,1536),fill=fg,width=4)
 txt(1790,1514,'10 mm',26)
 im.save(DRAW/'sections.png')
def run():
 rows=[]
 for a in 'LF':
  d=installed(a)
  for k in [a+'20',a+'30']:rows.extend([u['values'] for u in section(k,d)])
  del d;gc.collect()
 with (DRAW/'sections.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 page()
if __name__=='__main__':page() if 'page' in sys.argv else run()
