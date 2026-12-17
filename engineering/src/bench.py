"""Apply identical X1C process settings to the original, functional baseline and all printed link candidates."""
from links import *
from studio import *
def build_bench(keys='ABCDE',folder=None,run=True,armset='FL'):
 if folder is None:folder=TMP/'bench'
 folder.mkdir(exist_ok=True)
 plates=[]
 for a in armset:
  for key in keys:
   group='load' if a=='F' else 'leader'
   pieces=[]
   for j,p in enumerate(['upper','fore']):
    s=getlink(p,a,key) if key!='A' else stock(p)
    tri=mesh(s)
    ori=R('x',90)@inv(norm(p))
    m=tri.apply_transform(ori)
    name=a+PRINTED[p]+'_'+key
    pieces.append(dict(name=name,mesh=m,xy=(128,72+110*j),settings=profile(group,True),source=ori))
    print(name,round(m.volume),m.is_volume,flush=True)
   plates.append((a+' '+key,pieces))
 poses=pack(folder/'bench.3mf',plates)
 save_json(folder/'centers.json',poses)
 if run:studio(folder,'bench.3mf','results.3mf',0,timeout=3600)
if __name__=='__main__':
 build_bench(sys.argv[1] if len(sys.argv)>1 else 'ABCDE',TMP/(sys.argv[2] if len(sys.argv)>2 else 'bench'),True,sys.argv[3] if len(sys.argv)>3 else 'FL')
