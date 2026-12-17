"""Lighting, focus and camera recipes for detailed shots of the real covered assembly."""
from photo import *
from pathlib import Path
# arm, focus set, viewing direction, up vector, field width as multiple of focus
Z=(0,0,1);X=(1,0,0)
recipes={
 'Lupper':('L','L20',(.46,-1,.25),(-1,0,.32),1.13),
 'Lfore':('L','L30',(.18,-1,.48),Z,1.13),
 'Lgrip':('L','L51 L60',(.33,-1,.32),Z,1.15),
 'Ltrigger':('L','L60',(-.22,1.,.42),Z,1.32),
 'Lspine':('L','L20 L30',(-.25,.92,.58),Z,1.1),
 'Lbase':('L','L00 L10 L11',(.63,-1,.4),Z,1.20),
 'Fupper':('F','F20',(.38,1,.4),(1,0,.25),1.13),
 'Ffore':('F','F30',(-.14,-1.,.53),Z,1.15),
 'Fbridge':('F','F40 F50',(.44,1.,.27),Z,1.17),
 'Fclaws':('F','F60 F62R F62L',(.39,-1.,.54),Z,1.16),
 'Fjaw':('F','F62R',(.52,1.,.27),Z,1.14),
 'Fracks':('F','F60 F62L F62R',(-.68,.52,.75),Z,1.15),
 'Fbase':('F','F00 F10 F11',(-.45,1.,.52),Z,1.20)}
def produce(choices,scale,spp):
 dest=TMP/'macro' if scale<1. else Path('06_design/details')
 dest.mkdir(exist_ok=True,parents=True)
 for a in 'LF':
  keep=[k for k in choices if k[0]==a]
  if not keep:continue
  q=SHOW.copy();p=arm(a,q,40.,cam=False)
  for k in keep:
   _,keys,eye,up,bleed=recipes[k]
   target={u:p[u] for u in keys.split()}
   info,uv=view(target,1.6,eye,up,bleed)
   path=dest/(k+'.png')
   print(k,info['mid'],info['unit'],flush=True)
   ray(p,path,eye=eye,up=up,origin=info['mid'],span=info['unit'],size=(1920*scale,1200*scale),spp=spp,energy=1.07)
  del p
  gc.collect()
if __name__=='__main__':
 produce(sys.argv[3:] or list(recipes),float(sys.argv[1]),int(sys.argv[2]))
