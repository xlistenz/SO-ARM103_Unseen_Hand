"""Build the 11 parts lists and a standalone offline checklist. Standard library, no network."""
from pathlib import Path
from urllib.parse import quote
import json, csv, base64, argparse, html
ROOT=Path(__file__).resolve().parents[1]
LANG={'en':'English','zh-TW':'繁體中文','hi':'हिन्दी','es':'Español','fr':'Français','ar':'العربية','bn':'বাংলা','ru':'Русский','pt':'Português','id':'Bahasa Indonesia','ja':'日本語'}
URL='https://github.com/xlistenz/SO-ARM103_Unseen_Hand'
REL=URL+'/releases/download/v0.2.0/'
E=ROOT/'engineering'
B=E/'05_bambu/colors'
DATA=json.loads((B/'index.json').read_text('utf-8'))['standard']
TRIAL='00_Calibration_X1C_PETG_04_UH02H.3mf'
def nav(code,page='README.md',base='..'):
    return ' · '.join('**'+name+'**' if other==code else f'[{name}]({base}/{other}/{page})' for other,name in LANG.items())

def read_terms(code):
    return json.loads((ROOT/'tools/i18n'/f'{code}.json').read_text('utf-8'))
T={k:read_terms(k) for k in LANG}
def data():
    items={};plates=[]
    with (E/'03_analysis/colours/print_mass.csv').open(encoding='utf-8-sig')as f:
        mass={row['id']:float(row['colour_g']) for row in csv.DictReader(f)}
    for i,a in enumerate(DATA['items']):
        for plate in a['plates']:
            order=plate['index'];ids=plate['codes']
            plates.append(dict(i=i,p=order,ids=ids,grams=round(plate['mass_g'],2),minutes=round(plate['seconds']/60),supports=plate['supports'],name=a['filename'],color=a['hue']))
            for k in ids:
                assert k not in items
                n=k[1:3]
                if n in ['03','04','22','23','32','33','42','43']:idx=3
                elif n in ['05','13','25','24','35','34','41','52']:idx=4
                elif n=='50':idx=11 if k[0]=='L' else 14
                elif n=='60':idx=13 if k[0]=='L' else 15
                else:idx={'00':0,'01':1,'02':2,'10':5,'11':6,'20':7,'30':8,'31':9,'40':10,'51':12,'61':16,'62':17,'63':18,'64':19,'65':20}[n]
                part=dict(i=i,p=order,t=idx,m=round(mass[k],3))
                for ext in ('stl','step'):
                    path,=(E/'04_cad'/ext.upper()).rglob(f'{k} - *.{ext}')
                    part[ext]=quote(path.relative_to(ROOT).as_posix())
                items[k]=part
    assert len(items)==56 and len(plates)==10 and set(items)==set(mass)
    assert len([v for v in items.values() if v['t'] in (3,4)])==24
    return items,plates
def name(t,k,o):
    part=t['types'][o['t']]
    return part+(' · '+t['left' if k.endswith('L') else 'right'] if k.endswith(('L','R')) else '')
def groups(code,root='../../'):
    t=T[code]
    return ' · '.join(f'[{t[x]}]({href})' for x,href in [('home','README.md'),('build','BUILD.md'),('web',REL+'UnseenHand_J_Checklist.html#'+code),('view',root+'workshop/Service.html'),('guide',root+'engineering/Guide_zh-TW.pdf')])
def render(code,items,plates):
    t=T[code]; s=[f"# SO-ARM103 · {t['parts']}",nav(code,'PARTS.md'),groups(code)]
    if code=='ar':s+=['<div dir="rtl">']
    s += [t['intro'],'> '+t['axis'],f"![{t['back']}](../../engineering/06_design/colors/J_back.png)"]
    for i,a in enumerate(DATA['items']):
        s.append(f"## 0{i+1} · {t['arm'][i//2]} · {t['color'][i]}")
        s.append(f"[{a['filename']}](../../engineering/05_bambu/colors/{a['filename']})")
        for p in [p for p in plates if p['i']==i]:
            m=p['minutes']
            s.append(f"### {t['plate']} {p['p']} · {t['mass']} {p['grams']:.2f} g · {t['time']} {m//60} h {m%60:02d} min")
            s.append(f"**{t['supports']}**　"+(', '.join(p['supports']) or t['empty']))
            table=[f"| ID | {t['name']} | {t['net']} | CAD | STL |",'|---|---|---:|---|---|']
            for k in p['ids']:
                v=items[k]
                table.append(f"| `{k}` | {name(t,k,v)} | {v['m']:.3f} g | [STEP](../../{v['step']}) | [STL](../../{v['stl']}) |")
            s.append('\n'.join(table))
    s += [f"## {t['cover']} · 24",f"![{t['cover']}](../../workshop/cable-map.png)",groups(code)]
    if code=='ar':s+=['</div>']
    return '\n\n'.join(s)+'\n'
def generate(check=False):
    items,plates=data()
    def emit(f,x):
        p=ROOT/f
        if check:assert p.read_bytes()==x.encode('utf8'),str(p)
        else:
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(x.encode('utf8'))
    for code in LANG:
        t=T[code]
        assert set(t)==set(T['en']) and len(t['types'])==21 and len(t['arm'])==2 and len(t['color'])==4
        emit('docs/'+code+'/PARTS.md',render(code,items,plates))
    f=(ROOT/'tools/checklist.template.html').read_text('utf8')
    payload=json.dumps(dict(items=items,plates=plates,lang=LANG,t=T,base=URL,release=REL),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    f=f.replace('@@DATA@@',payload)
    for id,path in [('COVER',E/'06_design/colors/J_cover.png'),('REAR',E/'06_design/colors/J_back.png'),('CABLE',ROOT/'workshop/cable-map.png')]:
        f=f.replace('@@'+id+'@@','data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode())
    assert '@@' not in f
    emit('workshop/UnseenHand_J_Checklist.html',f)
    print(f"{len(T)} locales, {len(items)} parts, {len(plates)} plates, {len(f.encode())} bytes")
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    generate(ap.parse_args().check)
