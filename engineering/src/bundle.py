"""Build a checked, portable UH02 archive. Run in the release copy only.
python src/bundle.py ../UnseenHand_UH02_v02.zip [--originals PATH]
The ZIP and its SHA-256 sidecar must not exist and must be outside v02.
"""
import argparse
from pathlib import Path
import os, json, tempfile
from zipfile import ZipFile,ZIP_DEFLATED
import verify as v

def manifest():
    files=list(v.files())
    names=[p.relative_to(v.BASE).as_posix() for p in files]
    assert len({k.casefold() for k in names})==len(names)
    assert all(no and not set(no)&set('\t\n\r\\:*?"<>|') and '..' not in no.split('/') for no in names)
    lines=[v.sha(p)+'  '+rel+'\n' for p,rel in zip(files,names,strict=True)]
    (v.BASE/v.MANIFEST).write_text(''.join(lines),encoding='utf8',newline='\n')
    return files

def build(dest,originals):
    dest=dest.resolve()
    sidecar=Path(str(dest)+'.sha256')
    if dest.is_relative_to(v.BASE) or dest.suffix.lower()!='.zip' or not dest.parent.is_dir():
        raise SystemExit('Choose a .zip in an existing directory outside the source tree.')
    for p in (dest,sidecar):
        if p.exists() or p.is_symlink():raise FileExistsError(p)
    if not (v.BASE/v.MANIFEST).is_file():manifest()
    report=v.check(originals)
    report.update(release='UH02H_J',scope='CAD, numerical calculations, recorded slicer roundtrip and offline file integrity. No operation of hardware.',
                  physical_print=False,physical_assembly=False,physical_payload_verified=False)
    (v.BASE/'QA.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8',newline='\n')
    files=manifest()+[v.BASE/v.MANIFEST]
    print('Checks passed.',report['totals'],flush=True)
    print('ZIP input',len(files),'files,',sum(p.stat().st_size for p in files),'bytes',flush=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent,suffix='.zip.partial',delete=False) as part:
        tmp=Path(part.name)
    try:
        with ZipFile(tmp,'w',compression=ZIP_DEFLATED,compresslevel=6,strict_timestamps=False) as archive:
            for path in files:
                archive.write(path,'v02/'+path.relative_to(v.BASE).as_posix())
        v.compare_manifest(tmp)
        digest=v.sha(tmp)
        if dest.exists() or sidecar.exists():raise FileExistsError(dest)
        tmp.rename(dest)
        with sidecar.open('x',encoding='utf8',newline='\n') as stream:stream.write(digest+'  '+dest.name+'\n')
        print(dest.name,dest.stat().st_size,'bytes',flush=True)
    finally:
        if tmp.is_file():tmp.unlink()

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O. Checks use Python assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--originals',type=Path,default=os.environ.get('UH_REFERENCE_ROOT'))
    args=parser.parse_args()
    build(args.dest,args.originals)
