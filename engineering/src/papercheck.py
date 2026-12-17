"""Independent readback of PDF operators and internal destinations. Geometry in mm."""
import hashlib,math,json,sys
import numpy as np
from pathlib import Path
from pypdf import PdfReader
from reportlab.lib.units import mm
target='Templates_1to1_zh-TW.pdf'
def near(v,w):return np.allclose(v,w,atol=.0002,rtol=0.)
def validate(file,template):
 pdf=PdfReader(file,strict=True)
 pages=pdf.pages
 ids={p.indirect_reference.idnum for p in pages};external=[];links=0
 assert pdf.trailer['/Root'].get('/OpenAction') is None
 result=dict(file=file,sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest(),pages=len(pages))
 if template:
  assert str(pdf.trailer['/Root']['/ViewerPreferences']['/PrintScaling'])=='/None'
  result['scale_checks']=[]
  spec=json.loads(Path('04_cad/sections/template_check.json').read_text('utf-8'))['pages']
  assert len(spec)==len(pages)
 for j,p in enumerate(pages):
  assert near([float(p.mediabox.width)/mm,float(p.mediabox.height)/mm],[297,210])
  for ref in p.get('/Annots',[]):
   obj=ref.get_object()
   assert obj['/Subtype']=='/Link'
   if '/Dest' in obj:
    assert obj['/Dest'][0].idnum in ids
    links+=1
   else:
    assert obj['/A']['/S']=='/URI'
    u=str(obj['/A']['/URI'])
    assert u.startswith('https://')
    external.append(u)
  if not template:continue
  # Reportlab uses a fixed, unrotated page transform and straight PDF line segments.
  lines=[];rects=[];poly=[];single=None
  for v,o in p.get_contents().operations:
   if o==b'cm':assert near(v,[1,0,0,1,0,0])
   if o==b're':rects.append(np.array(v,float)/mm)
   if o in (b'm',b'l'):
    pt=np.array([float(v[0])/mm,210-float(v[1])/mm])
    if o==b'm':single=[pt]
    else:lines.append([single[-1],pt]);single.append(pt)
   if o==b'h' and single and len(single)==4:poly.append(single)
  def line(a,b):
   i=np.argmin(np.max(np.abs(np.array(lines)-[a,b]),axis=(1,2)))
   pair=lines[i]
   assert near(pair,[a,b]),(j,a,b,pair)
   return round(float(np.linalg.norm(pair[0]-pair[1])),5)
  z=dict(page=j+1,ref_horizontal=line([186,196],[286,196]),ref_vertical=line([13,74],[13,124]))
  if j==0:
   z['edge_mm']=line([18,176],[282,176])
   z['jaw_spacing_mm']=line([115.75,167.7],[181.25,167.7])
   z['desk_to_axis_mm']=line([219,111],[219,176])
  if j in (0,1,2,3,7,8,9):
   centre=111. if j==0 else spec[j]['datum_center'][1]
   off=(40,60,80) if j==0 else (40,60) if j<=3 else (60,80)
   for x in (38.5,258.5):
    for h0 in off:
     y=centre-h0
     assert near(line([x-4,y],[x+4,y]),8.) and near(line([x,y-4],[x,y+4]),8.)
   z['registration_marks']=2*len(off)
  if 1<=j<=3 or 7<=j<=9:
   assert len(poly)>=2
   for a in spec[j]['corners_mm']:
    assert any(near(a,b) for b in poly)
   z['box_side_mm']=[round(np.linalg.norm(t[0]-t[1]),4) for t in poly]
   z['box_depth_mm']=[round(np.linalg.norm(t[2]-t[1]),4) for t in poly]
   for a in spec[j]['corners_mm']:
    assert near([np.linalg.norm(np.subtract(a[i],a[i+1])) for i in range(2)],spec[j]['expected_sizes_mm'])
   if j>=7:
    old=spec[j-6]
    assert near(np.asarray(old['centres_mm'])-old['datum_center'],np.asarray(spec[j]['centres_mm'])-spec[j]['datum_center'])
  if j==4:
   rods=np.asarray([q for q in rects if abs(q[2]-125)<.001])
   assert len(rods)==2 and near(rods[:,2:4],[[125,6]]*2)
   z['rod_length_diameter_mm']=rods[:,2:4].round(5).tolist()
   z['rod_spacing_mm']=round(abs(rods[0,1]-rods[1,1]),5)
   assert near(z['rod_spacing_mm'],32)
   z['frame_width_mm']=line([25,111],[153,111])
  if j==5:z['lead_ref_mm']=line([40,45],[190,45])
  if j==6:z['open_mm']=[line([230-s/2,63+i*15.8],[230+s/2,63+i*15.8]) for i,s in enumerate((2,22,42,62,82,74,82))]
  if j==10:
   z['station_base_width_mm']=line([24,106.6],[147,106.6])
   z['trial_arm_mm']=line([185,43],[245,43])
   z['clamp_opening_mm']=line([163,58.5],[163,87.5])
   z['lower_gap_mm']=line([270,93.2],[270,99.7])
  result['scale_checks'].append(z)
 result.update(internal_destinations=links,sources=external)
 return result
def parts_validation(file):
 """Reconstruct vector outlines from PDF path operators and compare with an
 independent union of the corresponding triangles in each binary STL file."""
 import shapely as sh
 from scipy.spatial.distance import pdist
 from collections import Counter
 info=validate(file,False)
 spec=json.loads(Path('04_cad/sections/parts_check.json').read_text('utf8'))
 source={d['code']:d for d in json.loads(Path('04_cad/production_parts.json').read_text('utf8'))['items']}
 pdf=PdfReader(file,strict=True)
 assert pdf.trailer['/Root']['/ViewerPreferences']['/PrintScaling']=='/None'
 assert len(pdf.pages)==spec['pages']==24 and info['internal_destinations']==46
 stats=[];chips=0
 for page,p in enumerate(pdf.pages,1):
  labels=p.extract_text()
  ops=p.get_contents().operations
  marked=[d for d in spec['screw_markers'] if d['page']==page]
  if marked:
   assert len(marked)==75
   points=np.array([q['center_mm'] for q in marked])
   assert pdist(points).min()>8.
   chips+=len(marked)
   assert Counter(q['type'] for q in marked)==({'M3':46,'PA2':29} if page==2 else {'M3':44,'PA2':31})
  def line(x,y,a,b):
   return any(op==b'm' and ops[j+1][1]==b'l' and near(np.array([v,ops[j+1][0]],float)/mm,[[x,210-y],[a,210-b]]) for j,(v,op) in enumerate(ops))
  assert line(13,74,13,124) and line(186,196,286,196)
  images=[i for i,op in enumerate(ops) if op[1]==b'Do']
  parts=[q for q in spec['printed_parts'] if q['page']==page]
  assert len(parts)==len(images)
  for record,idx in zip(parts,images,strict=True):
   code=record['code']
   assert code in labels and ops[idx-1][1]==b'cm'
   w,h,z=record['size_mm'];x,y=record['origin_top_left_mm']
   assert near(np.array(ops[idx-1][0],float)/mm,[w,0,0,h,x,210-y-h])
   assert 18<=x and 24<=y and x+w<286 and y+h<188
   paths=[];loop=[]
   for val,op in ops[idx+1:]:
    if op==b'S':break
    if op in (b'l',b'm'):loop.append([float(val[0])/mm-x,210-float(val[1])/mm-y])
    if op==b'h':
     paths.append(loop);loop=[]
   assert record['paths']==len(paths)
   xy=np.vstack(paths)
   assert near(xy.min(0),[0,0]) and near(xy.max(0),[w,h])
   proj=sh.GeometryCollection()
   for r in paths:proj=sh.symmetric_difference(proj,sh.make_valid(sh.Polygon(r)),grid_size=.00001)
   src=source[code];payload=Path(src['stl']).read_bytes()
   assert record['source_sha256']==src['stl_sha256']==hashlib.sha256(payload).hexdigest()
   triangles=np.frombuffer(payload,dtype=[('normal','<3f4'),('vertices','<9f4'),('extra','<u2')],offset=84)['vertices'].reshape(-1,3,3).astype(float)
   if record['view_from']=='below':triangles=triangles*[1,-1,-1]
   if record['turn_deg']==90:triangles=triangles[:,:,[1,0,2]]*[-1,1,1]
   assert near(np.ptp(triangles.reshape(-1,3),axis=0),[w,h,z])
   triangles-=triangles.min(axis=(0,1))
   normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
   plan=triangles[normals[:,2]>1.e-12,:,:2]
   plan[:,:,1]=h-plan[:,:,1]
   geometry=sh.union_all(sh.polygons(plan),grid_size=.00001)
   diff=sh.area(sh.symmetric_difference(proj,geometry,grid_size=.00001))
   assert diff<.15 and diff/geometry.area<.0002,(code,diff,geometry.area)
   stats.append(dict(code=code,page=page,vector_bounds_error_mm=float(abs(np.ptp(xy,axis=0)-[w,h]).max()),
       projected_area_mm2=float(geometry.area),difference_mm2=float(diff),relative_area_difference=float(diff/geometry.area)))
  print('readback',page,len(stats),flush=True)
 assert len(stats)==143 and {q['code'] for q in stats}==set(source)
 assert chips==150
 info.update(screw_locations=chips,part_checks=stats,
  max_relative_area_difference=max(t['relative_area_difference'] for t in stats),
  max_bounds_error_mm=max(t['vector_bounds_error_mm'] for t in stats))
 return info
if __name__=='__main__':
 results=[validate('Guide_zh-TW.pdf',False),validate(target,True),parts_validation('Parts_1to1_zh-TW.pdf')]
 assert results[0]['internal_destinations']>=100 and len(results[0]['sources'])>=19
 print([(m['pages'],m['internal_destinations'],len(m['sources'])) for m in results])
 print(results[1]['scale_checks'][4])
 Path('04_cad/sections/pdf_verification.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
