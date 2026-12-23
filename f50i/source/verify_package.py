"""Check a local SO-ARM103 accessory directory or original ZIP with the included
SHA-256 manifest. Requires only standard Python. Never unpacks or modifies files.
"""
from pathlib import Path, PurePosixPath
import zipfile,sys,hashlib
def parse(buf):
 entries={}
 for line in buf.decode('utf8').splitlines():
  if not line.strip():continue
  expected,name=line.split('  ',1)
  if len(expected)!=64 or name in entries or '..' in PurePosixPath(name).parts or name.startswith('/') or '\\' in name or ':' in name:
   raise ValueError('Invalid manifest entry')
  entries[name]=expected
 if not entries:raise ValueError('Empty manifest')
 return entries
def verify(root):
 manifest='SHA256SUMS.txt'
 if root.is_dir():
  data=parse((root/manifest).read_bytes())
  def digest(n):
   p=root/n
   if not p.is_file() or root not in p.resolve().parents:return None
   with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
  bad=[n for n,d in data.items()if digest(n)!=d]
 else:
  with zipfile.ZipFile(root)as z:
   paths=z.namelist()
   if len(set(paths))!=len(paths):raise ValueError('Duplicate entry')
   start=[n for n in paths if PurePosixPath(n).name==manifest]
   if len(start)!=1:raise ValueError('Check manifest')
   prefix=start[0][:-len(manifest)]
   data=parse(z.read(start[0]))
   extra=set(n for n in paths if not n.endswith('/'))-{prefix+n for n in data}-{start[0]}
   if extra:raise ValueError('Unexpected files in ZIP')
   def digest(n):
    if prefix+n not in paths:return None
    with z.open(prefix+n)as f:return hashlib.file_digest(f,'sha256').hexdigest()
   bad=[n for n,d in data.items()if digest(n)!=d]
 if bad:raise RuntimeError('Missing or different files: '+', '.join(bad))
 print('Verified',len(data),'files with SHA-256.')
 return len(data)
if __name__=='__main__':verify(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1])
