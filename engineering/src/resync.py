"""Selective rebuild of the cached derived solids during development. Full regeneration uses packet.py."""
from packet import *
import finish
def refresh(k):
 loc=cachepath(k[0],'final')
 table=text_json(loc/'manifest.json')
 s=finish.ready(k)
 m=finish.mesh(s,*((.016,.12) if k[1:]=='40' else ()))
 assert m.is_volume and m.body_count==1
 assert not len(finish.colliding(m))
 np.savez(loc/(k+'.npz'),V=m.vertices,F=m.faces)
 s.exportBrep(str(loc/(k+'.brep')))
 table[k].update(box=m.bounds,volume=m.volume,triangles=len(m.faces))
 save_json(loc/'manifest.json',table)
 print(k,m.volume,len(m.faces),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:refresh(k)
