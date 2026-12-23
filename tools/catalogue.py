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
BASE='print/v0.2.1'
ACTIVE='print/v0.2.2'
PACK=ROOT/ACTIVE
UPDATES=read_terms('f50i-update')
def project_dir(i):
    return ACTIVE if i==2 else BASE

def notice(code,root='../../'):
    link=root+BASE+'/'
    p=' · '.join(f"[{i+1:02d} {T[code]['color'][i]}]({root}{project_dir(i)}/{a['filename']})" for i,a in enumerate(DATA['items']) if i in (0,2))
    return f"> **[v0.2.2 · F50I · B201](README.md#f50i)**　{UPDATES[code]}\n>\n> [v0.2.1 · L10 / F10]({link}README.md) · {p} · [L10]({link}reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10]({link}reprint/F10_Follower_Orange_X1C_PETG.3mf)"

def current():
    items,plates=data()
    # Replace the installed part in place. Never mutate the archived manifest lists.
    items['F50I']=items.pop('F50')
    masses=json.loads((ROOT/BASE/'checks/net_g.json').read_bytes())
    del masses['F50']
    updated=json.loads((PACK/'checks/net_g.json').read_bytes())
    assert 'F50I' in updated and 'F50' not in updated
    masses.update(updated)
    projects=json.loads((ROOT/BASE/'checks/projects.json').read_bytes())
    projects['03']=json.loads((PACK/'checks/projects.json').read_bytes())['03']
    for k,v in items.items():
        v['m']=round(masses[k],3)
        if k in ('L10','F10'):
            for ext in ('step','stl'):
                v[ext]=quote(f'{BASE}/cad/{k} - Turret.{ext}')
        elif k=='F50I':
            v.update(step='docs/f50i/cad/F50I_Orange_B201.step',stl='docs/f50i/stl/F50I_Orange_B201.stl')
    for p in plates:
        for field in ('ids','supports'):
            p[field]=['F50I' if k=='F50' else k for k in p[field]]
        p['project']=project_dir(p['i'])+'/'+p['name']
        file=projects[f"{p['i']+1:02d}"]
        r=file['plates'][p['p']-1]
        assert file['file']==p['name'] and r['plate']==p['p'] and sorted(r['codes'])==sorted(p['ids'])
        p.update(grams=round(r['grams'],2),minutes=round(r['seconds']/60))
    return items,plates
def current_checklist(template,items,plates):
    terms={code:dict(t,intro=t['intro']+' '+UPDATES[code].replace('**','')) for code,t in T.items()}
    payload=json.dumps(dict(items=items,plates=plates,lang=LANG,t=terms,base=URL,release=REL),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    path=f'{URL}/raw/refs/heads/main/{ACTIVE}/'
    result=template.replace('@@DATA@@',payload).replace('/blob/v0.2.0/','/blob/main/')
    result=result.replace('D.release+p.name',f'"{URL}/raw/refs/heads/main/"+p.project')
    result=result.replace('let label=t.types[o.t]+','let label=t.types[o.t]+(id==="F50I"?" · B201":"")+')
    # Keep existing progress when importing an earlier checklist. F50I needs a fresh check.
    result=result.replace('q.printed.every(k=>ids.includes(k))','q.printed.every(k=>k==="F50"||ids.includes(k))')
    result=result.replace('q.printed.forEach','q.printed.filter(k=>k!=="F50").forEach')
    result=result.replace('if(isCover(id))',f'if(id==="F50I")side.append(link("F50I 3MF ↗","{URL}/raw/refs/heads/main/docs/f50i/print/F50I_Orange_B201_X1C_PETG.3mf"));\n   if(isCover(id))')
    result=result.replace('link(l,D.release+u)',f'link(l,u.endsWith(".zip")?D.base+"/tree/main/{ACTIVE}":u.endsWith(".txt")?"{path}"+u:D.release+u)')
    result=result.replace('<title>','<title>v0.2.2 · ').replace('document.title=t.web','document.title="v0.2.2 · "+t.web')
    result=result.replace('UH02H  /  J     ·','UH02H  /  J  /  v0.2.2  ·')
    assert 'D.release+p.name' not in result and '@@' not in result
    return result

def name(t,k,o):
    part=t['types'][o['t']]
    if k=='F50I':return part+' · B201'
    return part+(' · '+t['left' if k.endswith('L') else 'right'] if k.endswith(('L','R')) else '')
def groups(code,root='../../'):
    t=T[code]
    return ' · '.join(f'[{t[x]}]({href})' for x,href in [('home','README.md'),('build','BUILD.md'),('web',root+ACTIVE+'/Checklist.html#'+code),('view',root+'workshop/Service.html'),('guide',root+'engineering/Guide_zh-TW.pdf')])
def render(code,items,plates):
    t=T[code]; s=[f"# SO-ARM103 · {t['parts']}",nav(code,'PARTS.md'),groups(code)]
    if code=='ar':s+=['<div dir="rtl">']
    s += [notice(code),t['intro'],'> '+t['axis'],f"![{t['back']}](../../engineering/06_design/colors/J_back.png)"]
    for i,a in enumerate(DATA['items']):
        s.append(f"## 0{i+1} · {t['arm'][i//2]} · {t['color'][i]}")
        s.append(f"[{a['filename']}](../../{project_dir(i)}/{a['filename']})")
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
    current_parts,current_plates=current()
    def emit(f,x):
        p=ROOT/f
        if check:assert p.read_bytes()==x.encode('utf8'),str(p)
        else:
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(x.encode('utf8'))
    for code in LANG:
        t=T[code]
        assert set(t)==set(T['en']) and len(t['types'])==21 and len(t['arm'])==2 and len(t['color'])==4
        emit('docs/'+code+'/PARTS.md',render(code,current_parts,current_plates))
    f=(ROOT/'tools/checklist.template.html').read_text('utf8')
    payload=json.dumps(dict(items=items,plates=plates,lang=LANG,t=T,base=URL,release=REL),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    archived_payload=payload
    for id,path in [('COVER',E/'06_design/colors/J_cover.png'),('REAR',E/'06_design/colors/J_back.png'),('CABLE',ROOT/'workshop/cable-map.png')]:
        f=f.replace('@@'+id+'@@','data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode())
    emit(ACTIVE+'/Checklist.html',current_checklist(f,current_parts,current_plates))
    f=f.replace('@@DATA@@',archived_payload)
    assert '@@' not in f
    assert (ROOT/'workshop/UnseenHand_J_Checklist.html').read_bytes()==f.encode('utf8')
    print(f"{len(T)} locales, {len(items)} parts, {len(plates)} plates, {len(f.encode())} bytes")
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    generate(ap.parse_args().check)
