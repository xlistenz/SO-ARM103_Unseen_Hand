"""Prototype comparison cache for original and extended hoods, independent of the release recipe.
For production use reproduce.py instead. This module always leaves the input folder alone."""
from packet import *
from pathlib import Path
from studio import save_json
import shutil
def install():
 for a in 'FL':
  source=TMP/'packet'/(a+'_final')
  alt=TMP/'lace'/a;meta=text_json(source/'manifest.json');fields=text_json(alt/'manifest.json')
  target=TMP/'packet'/(a+'_H')
  target.mkdir(exist_ok=True,parents=True)
  for k,v in meta.items():
   p=source
   if v['label'] in ['BUS','BUS_S','CAM','CAM_S']:
    p=alt
    m=np.load(p/(k+'.npz'))
    body=tm.Trimesh(m['V'],m['F'],process=False)
    assert body.is_volume
    assert np.allclose(v['tr'],fields[k]['tr']) and abs(body.volume-fields[k]['volume'])<.00001
    v.update(volume=body.volume,triangles=len(body.faces),box=body.bounds)
   for ext in ('.npz','.brep'):
    f=p/(k+ext);g=target/f.name
    if f.is_file() and (not g.exists() or g.stat().st_mtime_ns!=f.stat().st_mtime_ns):shutil.copy2(f,g)
  save_json(target/'manifest.json',meta)
  print(a,len(meta),len(list(alt.glob('*.brep'))))
if __name__=='__main__':install()
