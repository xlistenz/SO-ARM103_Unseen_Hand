"""Rebuild F50I STEP and STL in a fresh work directory. No original project is edited."""
from pathlib import Path
import os,sys,subprocess,hashlib
D=Path(__file__).resolve().parent
def main():
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--work',type=Path,default=D/'work',help='destination for scratch files, including CAD and verification meshes')
 p.add_argument('--optimize',action='store_true',help='rerun SIMP instead of using the shipped density')
 p.add_argument('--check',action='store_true',help='load the donor and contours only')
 opts=p.parse_args()
 target=opts.work.resolve()
 if target in (D,D.parent,D.parent/'print',D.parent/'stl',D.parent/'cad',D.parent/'reference'):raise ValueError('Use a scratch directory')
 target.mkdir(parents=True,exist_ok=True)
 os.environ['CAM_TMP']=str(target)
 os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
 if opts.optimize:subprocess.run([sys.executable,'-B',str(D/'carrier_opt.py'),'H1:0.86:3:1.75:0.68:135'],check=True,env=os.environ)
 from carrier import old,window,DEFAULT,build,carrier
 s=old()
 w=window(DEFAULT)
 print('Parent',s.isValid(),len(s.Solids()),round(s.Volume(),3),'mm^3, cutouts',len(w),flush=True)
 assert s.isValid() and len(s.Solids())==1 and len(w)==10
 if opts.check:return
 if (target/'F50I.step').exists():raise FileExistsError('Select an unused --work path')
 build(DEFAULT)
 from seam import run as split_periodic_rim
 split_periodic_rim('F50I')
 import numpy as np, trimesh as tm
 from design import R,ANGLE
 m=tm.load_mesh(str(target/'combined.stl')).apply_transform(R('x',-ANGLE))
 m.apply_translation(np.r_[-m.bounds.mean(axis=0)[:2],-m.bounds[0,2]])
 assert m.is_volume and m.body_count==1
 m.export(str(target/'F50I_Orange_B201.stl'))
 print(target/'F50I_seam.step',target/'F50I_Orange_B201.stl',flush=True)
if __name__=='__main__':main()
