"""Validate docs, local links with case, release inventory and offline catalogue."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from hashlib import file_digest
from collections import Counter
import posixpath,re,json,sys
from catalogue import LANG,T,ROOT,E,REL,DATA,TRIAL,B,generate
if not __debug__: raise SystemExit("Run without -O")
def digest(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()
def main():
    generate(True)
    import catalogue as cat
    active=cat.PACK
    for folder in (ROOT/cat.BASE, active):
        for line in (folder/'SHA256SUMS.txt').read_text('utf8').splitlines():
            checksum,key=line.split('  ',1)
            dest=(folder/key).resolve()
            assert dest.is_relative_to(folder.resolve()) and digest(dest)==checksum,key
    parts,plates=cat.current()
    for part in ('L10','F10'):
        assert parts[part]['step'].startswith(cat.BASE+'/cad/')
    assert len(parts)==56 and 'F50' not in parts and 'F50I' in parts
    assert parts['F50I']['step'].startswith('docs/f50i/cad/')
    assert parts['F50I']['stl'].startswith('docs/f50i/stl/')
    assert [(p['i'],p['p']) for p in plates if 'F50I' in p['ids']]==[(2,3)]
    for i,a in enumerate(DATA['items']):
        folder=active if i==2 else ROOT/cat.BASE
        report=json.loads((folder/'checks/projects.json').read_bytes())[f'{i+1:02d}']
        assert digest(folder/a['filename'])==report['sha256']
        assert all(p['project']==folder.relative_to(ROOT).as_posix()+'/'+a['filename']
                   for p in plates if p['i']==i)
    for code in LANG:
        for doc in ('README','PARTS','BUILD'):
            body=(ROOT/'docs'/code/(doc+'.md')).read_text('utf8')
            assert cat.notice(code) in body
            assert cat.BASE+'/03_' not in body and cat.BASE+'/Checklist.html' not in body
            assert 'engineering/05_bambu/colors/01_' not in body and 'engineering/05_bambu/colors/03_' not in body
    assets={}
    for line in (ROOT/'docs/SHA256SUMS.txt').read_text('utf8').splitlines():
        h,k=line.split('  ',1)
        assert re.fullmatch('[a-f0-9]{64}',h) and k not in assets and Path(k).name==k
        assets[k]=h
    assert len(assets)==10
    raw=[ROOT/'workshop/UnseenHand_J_Checklist.html',ROOT/'workshop/FieldCard_zh-TW.pdf',E/'Guide_zh-TW.pdf',B/'Trials'/TRIAL]
    raw.extend(B/a['filename'] for a in DATA['items'])
    for p in raw:assert digest(p)==assets[p.name],p
    assert set(k for k in assets if k.endswith('.zip'))=={'UnseenHand_J_Workshop.zip','UnseenHand_UH02H_J_Full.zip'}
    paths=set()
    for p in ROOT.iterdir():
        if p.name.startswith('.'):continue
        paths.add(p.name)
        if p.is_dir():
            for f in p.rglob('*'):paths.add(f.relative_to(ROOT).as_posix())
    files=[p for folder in (ROOT/'docs',ROOT/'tools',ROOT/'workshop',active)for p in folder.rglob('*.md')]+list(ROOT.glob('*.md'))
    links=Counter();errors=[]
    for page in files:
        s=page.read_text('utf8')
        assert not any(k in s for k in ['@@','@ROOT@','�']),page
        rel=page.relative_to(ROOT).as_posix()
        for path in re.findall(r'\]\(([^)\n]+)\)|<img\s+src="([^"]+)"',s):
            url=path[0] or path[1]
            u=urlsplit(url)
            if url.startswith(REL):
                links['release']+=1
                if posixpath.basename(u.path) not in set(assets)|{'SHA256SUMS.txt'}:errors.append((rel,url))
            elif u.scheme:
                links['external']+=1
                if u.scheme!='https':errors.append((rel,url))
            elif u.path:
                links['local']+=1
                target=posixpath.normpath(posixpath.join(posixpath.dirname(rel),unquote(u.path)))
                if target not in paths:errors.append((rel,target))
    for c in LANG:
        base=ROOT/'docs'/c
        assert len(T[c]['types'])==21
        for page in ['README.md','BUILD.md','PARTS.md']:
            s=(base/page).read_text('utf8')
            assert all(f'../{language}/{page}' in s for language in LANG if language!=c), (c,page)
            if page=='PARTS.md':
                assert Counter(re.findall(r'^\| `([LF]\d\d[LR]?|F50I)` \|',s,re.M))==Counter(list(parts)),c
                assert s.count('[STEP](')==s.count('[STL](')==56,c
            elif page=='BUILD.md':
                assert all(k in s for k in ('MF106','F61','T74','T82','F43','F52','C001','C018','100')),c
            else:
                assert all(a['filename'] in s for a in DATA['items']),c
    print(len(files),'Markdown documents',dict(links),'links checked by path or URL structure')
    if errors:raise AssertionError(errors[:20])
    print('OK. Run python -B engineering/src/verify.py for the independent engineering checks.')
if __name__=='__main__':main()
