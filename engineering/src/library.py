"""Reproducible retrieval of the browser viewer's three.js module.
Use only the MIT license and the prebuilt ES module. No package scripts are executed."""
from pathlib import Path
import urllib.request,base64,json,tarfile,hashlib,io
path=Path('src')/'vendor'
path.mkdir(exist_ok=True)
release='0.169.0'
meta='https://registry.npmjs.org/three/'+release
def acquire():
 manifest=json.loads(urllib.request.urlopen(meta,timeout=45).read())
 dist=manifest['dist']
 url=dist['tarball']
 assert url=='https://registry.npmjs.org/three/-/three-'+release+'.tgz'
 s=urllib.request.urlopen(url,timeout=90).read()
 chk='sha512-'+base64.b64encode(hashlib.sha512(s).digest()).decode()
 assert chk==dist['integrity']
 with tarfile.open(fileobj=io.BytesIO(s),mode='r:gz') as f:
  for key,out in [('package/build/three.module.min.js','three.module.min.js'),('package/LICENSE','THREE-LICENSE.txt')]:
   raw=f.extractfile(key).read()
   (path/out).write_bytes(raw)
   print(out,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
 (path/'provenance.json').write_text(json.dumps(dict(package='three',version=release,license=manifest['license'],source=meta,archive=url,integrity=chk),indent=2),encoding='utf-8')
if __name__=='__main__':acquire()
