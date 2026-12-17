"""Re-run the 16 volumetric SIMP studies without the delivered answer as a start.
CPU mode. Local SHA comparison and explicit numerical errors for every array.
The result is stored in the independent directory, never in the input fields."""
from pathlib import Path
import os,sys,json,csv,time,gc,numpy as np,hashlib
from threadpoolctl import threadpool_limits
import volume_opt as vol
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(encoding='utf8') as inp:
  return [{k:v for k,v in row.items() if k!='elapsed_s'} for row in csv.DictReader(inp)]
def compare(inp,dst,name):
 def file(path,ext):return path/(name+'.'+ext)
 before,after=[json.loads(file(p,'json').read_text('utf8')) for p in (inp,dst)]
 A,B=[rows(file(q,'csv')) for q in (inp,dst)]
 with np.load(file(inp,'npz')) as a,np.load(file(dst,'npz')) as b:
  assert sorted(a)==sorted(b)
  checks={k:bool(np.array_equal(a[k],b[k])) for k in a if k not in ('x','rho')}
  dx=float(np.max(abs(a['x']-b['x'])))
  dy=float(np.max(abs(a['rho']-b['rho'])))
 r=dict(original_iterations=len(A),repeat_iterations=len(B),max_abs_density_error=dy,max_abs_design_error=dx,
        original=file(inp,'npz').name,original_sha=sha(file(inp,'npz')),new_sha=sha(file(dst,'npz')),
        identical_input_arrays=checks,history_except_walltime_identical=A==B,original_objective=before['weighted_normalized_J'],
        repeated_objective=after['weighted_normalized_J'],finite_difference_relative=after['finite_difference']['maxrel'],
        energy_relative_error=after['energy_relative_error'],final_reason=after['end_reason'])
 r['equal']=all(checks.values()) and A==B and dx==dy==0.
 print('COMPARE',name,r['equal'],len(A),len(B),dx,dy,flush=True)
 return r
def main(dst,arm=None):
 inp=vol.folder.resolve()
 dst=dst.resolve()
 if dst==inp or dst.is_relative_to(inp):raise ValueError('Use a separate scratch directory')
 dst.mkdir(exist_ok=True,parents=True);vol.folder=dst
 fields={}
 names=sorted(f.stem for f in inp.glob('*.npz'))
 assert len(names)==16
 assert arm in (None,'F','L')
 if arm:names=[s for s in names if s[0]==arm]
 with threadpool_limits(limits=1):
  for name in sorted(names,key=lambda k:('CABD'.index(k[-1]),k)):
   check=dst/(name+'.json');p=json.loads(check.read_text('utf8')) if check.is_file() else {}
   if not str(p.get('end_reason','')).startswith('9-'):
    vol.Problem(*name.split('_')).run(245)
    gc.collect()
   fields[name]=compare(inp,dst,name)
   result=dict(fields=fields,seed_note='Uniform initial densities. 3D Q1. Five load combinations. Single BLAS thread.',
       max_relative_sensitivity_error=max(f['finite_difference_relative'] for f in fields.values()),
       total_iterations=sum(f['repeat_iterations'] for f in fields.values()),passed=len(fields)==len(names) and all(f['equal'] for f in fields.values()))
   (dst/('repeatability'+('_'+arm if arm else '')+'.json')).write_text(json.dumps(result,indent=1),encoding='utf8')
 assert result['passed']
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
