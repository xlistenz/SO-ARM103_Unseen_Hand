"""Regenerate all twelve topology snapshots and central-difference the FE sensitivity."""
import os,sys,json
from pathlib import Path
import numpy as np
import simp

def gradient(c):
    x=np.linspace(.37,.81,len(c.protect))
    x[c.protect]=1
    p=2.85
    load,dc=c.solve(x,p)
    checks=[]
    for n in range(3):
        direction=.65+.35*np.cos(np.arange(len(x))*.037*(n+1)+n)
        direction[c.protect]=0.
        guess=direction@dc
        h=2.e-5
        left=c.solve(x-direction*h,p)[0]
        right=c.solve(x+direction*h,p)[0]
        estimate=(right-left)/(2*h)
        checks.append(dict(analytical=guess.tolist(),finite_difference=estimate.tolist(),
                           max_relative_error=float(np.max(np.abs(estimate/guess-1.)))))
    return dict(cases=len(load),step=h,penalty=p,directions=checks)

def check(key,base,copy):
    old=json.loads((base/(key+'.json')).read_bytes())
    new=json.loads((copy/(key+'.json')).read_bytes())
    b=np.load(base/(key+'.npz'))
    a=np.load(copy/(key+'.npz'))
    rho=a['rho'][a['mask']];rho0=b['rho'][b['mask']]
    fixtures={k:np.array_equal(a[k],b[k]) for k in sorted(b.files) if k not in ('rho','x')}
    evaluation=np.genfromtxt(copy/(key+'.csv'),delimiter=',',skip_header=1)
    original=np.genfromtxt(base/(key+'.csv'),delimiter=',',skip_header=1)
    fields=['iterations','stop','mat','mesh_mm','filter_mm','loads','nhex','dofs']
    return dict(same_parameters_and_stopping_criteria=all(old[k]==new[k] for k in fields),
        original_iterations=old['iterations'],repeat_iterations=new['iterations'],
        original_volume_fraction=old['vol'],repeat_volume_fraction=new['vol'],
        identical_input_arrays=fixtures,columns=len(rho),
        max_abs_design_error=float(np.max(abs(a['x']-b['x']))),
        max_abs_density_error=float(np.max(abs(rho-rho0))),
        max_relative_compliance_error=float(np.max(abs(np.array(new['j'])/np.array(old['j'])-1))),
        history_except_walltime_identical=bool(original.shape==evaluation.shape and np.array_equal(np.delete(original,7,1),np.delete(evaluation,7,1))),
        max_changes_through_thresholds=max(int(np.count_nonzero((rho>t)!=(rho0>t))) for t in (.49,.5,.55,.67,.7,.72,.74,.76,.78,.8,.82)))
def main():
    source=simp.FOLDER.resolve()
    root=Path(sys.argv[1]).resolve()
    if root==source or root in source.parents or source in root.parents:raise SystemExit('Use a separate scratch folder')
    root.mkdir(parents=True,exist_ok=True);simp.FOLDER=root
    result={'scope':'Same Python solver, fresh uniform starts. Analytic FE sensitivities checked against central differences before filtering and projection. No new physical tests.','fields':{},'sensitivity':{}}
    with simp.threadpool_limits(limits=1):
        for arm,part in [('F','upper'),('L','upper'),('F','fore'),('L','fore')]:
            name=arm+'_'+part
            grad=gradient(simp.Design(arm,part,1.5,3,28.,4.5))
            result['sensitivity'][name]=grad
            c=simp.Design(arm,part,1.5,3,28.,4.5)
            for scheme,fraction in [('C',.55),('D',.67),('E',.49)]:
                key=name+'_'+scheme
                if '--read-existing' not in sys.argv or not (root/(key+'.json')).is_file():
                    c.opt(scheme,fraction,190)
                row=check(key,source,root);result['fields'][key]=row
                print(key,row['max_abs_density_error'],row['max_relative_compliance_error'],flush=True)
                (root/'repeatability.json').write_text(json.dumps(result,indent=2))
    worst=max(q['max_relative_error'] for g in result['sensitivity'].values() for q in g['directions'])
    complete=all(d['same_parameters_and_stopping_criteria'] and all(d['identical_input_arrays'].values()) and
        d['max_abs_density_error']<1.e-5 and d['max_relative_compliance_error']<1.e-6 and d['max_changes_through_thresholds']==0
        for d in result['fields'].values())
    result['max_relative_sensitivity_error']=worst
    result['passed']=bool(complete and worst<2.e-5)
    (root/'repeatability.json').write_text(json.dumps(result,indent=2))
    print('sensitivity error',worst,'pass',result['passed'])
    if not result['passed']:sys.exit(1)
if __name__=='__main__':main()
