"""Rebuild CAD and Studio projects into a new empty directory. No hardware I/O.
Requires this release's Python dependencies and, unless using --through model,
an installed Bambu Studio. Start beside the release or use an absolute script path.
"""
from pathlib import Path
import argparse,os,shutil,sys,json,hashlib,time,subprocess
root=Path(__file__).resolve().parent.parent
def validate(parent):
 def read(k):return json.loads((parent/k).read_text('utf-8'))
 for r in read('01_inputs/upstream.json'):
  data=(parent/r['filename']).read_bytes()
  if hashlib.sha256(data).hexdigest()!=r['sha256']:raise ValueError(r['filename'])
 if len(list((parent/'cache/cables').glob('*d5.npz')))!=30:raise ValueError('cable interpolants')
 if len(list((parent/'03_analysis/volume').glob('*.npz')))!=16:raise ValueError('SIMP fields')
def prepare(dest):
 # Refuse to merge into an existing project. Keep generated files separate.
 if dest==root or dest.is_relative_to(root):raise ValueError('Choose a new directory outside the release')
 if dest.exists() and any(dest.iterdir()):raise FileExistsError(dest)
 dest.mkdir(parents=True,exist_ok=True)
 shutil.copytree(root/'src',dest/'src',ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.pyo'))
 for folder in ('01_inputs','03_analysis/volume'):
  shutil.copytree(root/folder,dest/folder)
 shutil.copytree(root/'02_mechanism/routes/bank',dest/'cache/cables')
 for d in ('02_mechanism/routes','04_cad','05_bambu'):(dest/d).mkdir(parents=True,exist_ok=True)
 validate(dest)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('directory',type=Path)
 p.add_argument('--through',choices=('model','main','all'),default='all')
 p.add_argument('--bambu',default=os.environ.get('BAMBU_CLI',r'C:\Program Files\Bambu Studio\bambu-studio.exe'))
 p.add_argument('--resume-at',metavar='JOB',help='Only use on a dedicated directory made by this script. Repeats job and all later jobs.')
 args=p.parse_args()
 dest=args.directory.resolve()
 if sys.flags.optimize:raise RuntimeError('Run without -O. Checks use Python assertions.')
 if args.through!='model' and not Path(args.bambu).is_file():raise FileNotFoundError(args.bambu)
 if not args.resume_at:prepare(dest)
 else:
  if not (dest/'cache/reproduction.json').is_file() or root==dest:raise FileNotFoundError('No independent reproduction at this path')
  validate(dest)
 log=dest/'cache/reproduction.json'
 tasks=[
  ('inputs','cache_step.py'),('datumF','packet.py F T'),('datumL','packet.py L T'),('sculpt','finish.py --keep'),
  ('F','packet.py F'),('L','packet.py L'),('kit','installation.py'),('fit','coupons.py'),
  ('model','build.py stage final_studio')]
 if args.through!='model':
  tasks.extend([('primary','build.py all final_studio'),('main','inspect_studio.py final_studio export')])
 if args.through=='all':
  tasks.extend([('tools','jig.py'),('blocks','blocks.py'),('witness','proof_fixture.py'),('options','variants.py'),('lids','soft_lids.py'),('settings','project_settings.py'),
       ('parts','deliver.py parts'),('leader','deliver.py L'),('follower','deliver.py F'),('readback','deliver.py check'),
       ('loom','loom.py'),('layers','islands.py final_studio'),('alt_layers','islands.py fit_studio')])
 env=dict(os.environ,UH_TEMP=str(dest/'cache'),PYTHONIOENCODING='utf8',BAMBU_CLI=str(Path(args.bambu).resolve()),
          OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='4',PYTHONDONTWRITEBYTECODE='1')
 env.pop('PYTHONOPTIMIZE',None)
 env.update(UH_ACTIVE_STUDIO='final_studio');env.pop('UH_OVERLAY',None);env.pop('UH_FLEX_REV',None)
 if args.resume_at:
  tasks=tasks[[key for key,_ in tasks].index(args.resume_at):]
 records=json.loads(log.read_text('utf8')) if args.resume_at else []
 for job,cmd in tasks:
  print(job,cmd,flush=True)
  argv=cmd.split()
  start=time.monotonic();file=dest/'cache'/(job+'.log')
  with file.open('wb') as f:
   status=subprocess.run([sys.executable,'-u',str(dest/'src'/argv[0]),*argv[1:]],cwd=dest,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
  records.append(dict(job=job,cmd=cmd,exit=status,seconds=round(time.monotonic()-start,3)))
  log.write_text(json.dumps(records,indent=1),encoding='utf8')
  print('  return',status,records[-1]['seconds'],'seconds',flush=True)
  if status:
   print(file.read_bytes()[-1900:].decode('utf8','replace'))
   raise SystemExit('Check '+str(file))
 print('Completed in',dest,flush=True)
if __name__=='__main__':main()
