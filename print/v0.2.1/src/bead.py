"""Look for model extrusions traversing the junction in the sliced plate."""
from project import *
import sys
S=Path.cwd()
import math
from shapely.geometry import LineString,box
import shapely
def marks(layer,mid):
    pt=None;kind='';cur=[];ls=[]
    for l in layer:
        if l.startswith('; FEATURE: '):kind=l[11:].strip()
        if not l.startswith(('G1 ','G2 ','G3 ','G0 ')):continue
        d={t[0]:float(t[1:]) for t in l.split(';')[0].split()[1:] if t[0] in 'XYEIJ'}
        if not ('X' in d or 'Y' in d):continue
        before=pt
        pt=np.array([d.get('X',0),d.get('Y',0)])-mid
        if before is None or d.get('E',0)<=0 or not kind or kind in ['Custom','Skirt','Brim'] or 'Support' in kind:continue
        if (np.min([before[0],pt[0]])>9 or np.max([before[0],pt[0]])< -9 or
            np.min([before[1],pt[1]])> -18 or np.max([before[1],pt[1]])< -40):continue
        w=np.stack([before,pt])
        if l.startswith(('G2 ','G3 ')) and 'I' in d and 'J' in d:
            c=before+np.array([d['I'],d['J']])
            a,b=np.arctan2(*(w-c).T[::-1]);sgn=1 if l.startswith('G3') else -1
            t=np.linspace(a,a+sgn*((b-a)*sgn%(math.pi*2)),30)
            w=c+np.stack([np.cos(t),np.sin(t)],1)*np.linalg.norm(c-before)
        ls.append(LineString(w))
    if not ls:return None
    tube=box(-5.3,-35.7,5.3,-23.3)
    seg=shapely.intersection(ls,tube)
    G=shapely.union_all(shapely.buffer(seg,.16,quad_segs=3))
    cover=[p for p in shapely.get_parts(G) if p.bounds[1]<-33.65 and p.bounds[3]>-25.35]
    return len(cover),round(float(G.area),2),[list(q.coords) for q in shapely.get_parts(seg) if not q.is_empty and q.geom_type=='LineString']
def run(src,code,pid):
    print(src.parent.name,code,flush=True)
    with zf.ZipFile(src)as z:
        rec,=[r for r in json.loads(z.read('Metadata/plate_%d.json'%pid))['bbox_objects'] if r['name'].startswith(code+' -')]
        mid=np.round(np.array(rec['bbox'][:2])+[18.98187,30.2262],2)
        rows={};h=0;buf=[]
        with z.open('Metadata/plate_%d.gcode'%pid)as g:
            for b in g:
                if b.startswith(b'; Z_HEIGHT: '):
                    if buf:
                        v=marks(buf,mid)
                        if v and v[1]>0:
                            rows[str(h)]=v[:2]
                            if h==19.6:(src.parent/(code+'_extrusions.json')).write_text(json.dumps(v[2]))
                    buf=[];h=float(b[12:])
                    if h>21.5:break
                elif 17.6<=h<=21.4:buf.append(b.decode('utf8','replace'))
    print(rows,flush=True)
    assert rows['19.6'][0]>0
    (src.parent/(code+'_beads.json')).write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
    for key in sys.argv[1:]:
        src=next((S/key).glob('slice*.3mf'))
        fl=src.with_suffix('.json')
        for plate in json.loads(fl.read_bytes())['sliced_plates']:
            for obj in plate['objects']:
                if '10 - Turret' in obj['name']:run(src,obj['name'][:3],plate['id'])
