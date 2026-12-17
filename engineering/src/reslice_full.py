"""Independent, optional verification of all six editable projects using Bambu Studio CLI.
Writes only to a new scratch directory outside the deliverable. Never sends a print job.
Example: py -3.12 src/reslice_full.py PATH_TO_NEW_SCRATCH [--bambu PATH_TO_EXE]
"""
from pathlib import Path
import os,shutil,subprocess,zipfile,json,argparse,re,hashlib,csv
from verify import BASE,P,data,sha,rows
CLI=Path(os.environ.get('BAMBU_CLI',r'C:\Program Files\Bambu Studio\bambu-studio.exe'))
expected={
 'curr_bed_type':'Textured PEI Plate','filament_type':'PETG','filament_settings_id':'"Generic PETG"',
 'filament_flow_ratio':'0.95','filament_max_volumetric_speed':'10','nozzle_diameter':'0.4',
 'nozzle_temperature':'255','printer_settings_id':'Bambu Lab X1 Carbon 0.4 nozzle','textured_plate_temp':'70'}
def inspect(folder):
 file,=folder.glob('UnseenHand*.3mf')
 result=data(folder/'result.json')
 assert result['return_code']==0 and result['plate_index']==0
 src=P/(folder.name if folder.name!='main' else '')
 original=src/file.name
 assert sha(file)==sha(original)==data(src/'roundtrip.json')['project_sha256']
 plate_info=data(src/'mass_time.json')['plates']
 ps=rows(src/'parts.csv')
 out=[]
 with zipfile.ZipFile(folder/'cache.3mf') as z:
  assert z.testzip() is None
  assert len([x for x in z.namelist() if x.endswith('.gcode')])==len(result['sliced_plates'])==len(plate_info)
  for r in result['sliced_plates']:
   pid=str(r['id'])
   info=plate_info[pid]
   assert len(r['objects'])==info['objects']
   assert {p['name'] for p in ps if p['index']==pid}=={o['name'] for o in r['objects']}
   assert not r['warning_message'] and r['obj_cached_cnt']==r['filament_change_times']==0 and len(r['filaments'])==1
   raw=z.read('Metadata/plate_'+pid+'.gcode')
   head=raw[:90000].decode('utf8',errors='ignore')
   fields=dict(re.findall(r'^; ([a-z0-9_]+) = (.*?)\r?$',head,re.M))
   for k,v in expected.items():
    if folder.name in ['main','lids']:
     if k in ['filament_settings_id','filament_type']:v=';'.join([v]*3)
     if k in ['filament_flow_ratio','filament_max_volumetric_speed','nozzle_temperature','textured_plate_temp']:v=','.join([v]*3)
    assert fields.get(k)==v,(k,v,fields.get(k),pid)
   if folder.name in ['main','lids']:
    assert fields['filament_colour']=='#9274CD;#51C7A6;#FA974F'
    assert r['filaments'][0]['id']==([3,3,1,2,1,2,3,3,1,2,2] if folder.name=='main' else [1,2,3])[int(pid)-1]
   version=re.search(r'^; BambuStudio ([.0-9]+)',head,re.M)[1]
   layers=int(re.search(r'; total layer number: (\d+)',head)[1])
   assert layers==raw.count(b'; CHANGE_LAYER')==raw.count(b'; Z_HEIGHT:') and layers>0,pid
   # This counts plate-wide height changes, including support and different
   # object layer schedules. An individual object uses a subset of the heights.
   part_layers=max(int(q['layer_count']) for q in ps if q['index']==pid)
   assert layers>=part_layers
   z_values=list(map(float,re.findall(rb'; Z_HEIGHT: ([0-9.]+)',raw)))
   assert len(z_values)==layers and abs(z_values[0]-.20)<.0001 and min(z_values)>0
   assert all(y>=x for x,y in zip(z_values,z_values[1:]))
   mass_g=r['filaments'][0]['total_used_g']
   assert abs(mass_g-float(re.search(r'; total filament weight \[g\] : ([0-9.]+)',head)[1]))<.0051
   out.append(dict(plate=pid,name=info['name'],objects=len(r['objects']),cached_objects=r['obj_cached_cnt'],version=version,
                   layers=layers,max_object_layers=part_layers,max_z_mm=z_values[-1],filament_changes=r['filament_change_times'],warnings=r['warning_message'],mass_g=mass_g,
                   delta_g=mass_g-info['plate_g'],delta_seconds=r['total_predication']-info['time_s'],
                   script_sha256=hashlib.sha256(raw).hexdigest(),settings_reconfirmed=True))
   del raw
 assert len({q['plate'] for q in out})==len(plate_info)
 print('Inspected',folder.name,'plates',len(out),sum(q['layers'] for q in out),'layers',flush=True)
 return dict(group=folder.name,source_sha256=sha(original),plates=out)
def run(scratch,bambu,recheck,extend=False):
 root=scratch.resolve()
 assert not root.is_relative_to(BASE) and not root.is_symlink()
 if not recheck and not extend:root.mkdir(parents=True,exist_ok=False)
 records=[]
 for key in ['tools','main','options','blocks','bench','lids']:
  folder=root/key
  if not recheck and (not extend or key=='lids'):
   src=P/(key if key!='main' else '')
   from edition import current
   file=current(src)
   assert sha(file)==data(src/'roundtrip.json')['project_sha256']
   folder.mkdir()
   shutil.copyfile(file,folder/file.name)
   cmd=[str(bambu.resolve()),'--arrange','0','--debug','2','--slice','0','--export-3mf','cache.3mf',file.name]
   print('Bambu Studio',file.name,flush=True)
   for attempt in range(3):
    log=folder/('process'+('_retry%d'%attempt if attempt else '')+'.log')
    with log.open('xb') as stream:
     p=subprocess.run(cmd,cwd=folder,stdout=stream,stderr=subprocess.STDOUT,check=False,
                      creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=3300)
    if not p.returncode:break
    if p.returncode not in [3221225477,-1073741819] or attempt>=2:p.check_returncode()
    for target in ['result.json','cache.3mf']:
     if (folder/target).exists():(folder/target).rename(folder/(str(attempt)+'_'+target))
  records.append(inspect(folder))
 all_plates=sum([r['plates'] for r in records],[])
 assert sum(q['objects'] for q in all_plates)==143 and len(all_plates)==32
 summary=dict(scope='Separate local folders, no original mesh files, no cached objects. Slice and export only. Compare actual temporary output headers to expected settings. Executable paths and printer files are excluded.',
  settings=expected,projects=records,plates=len(all_plates),objects=143,layers=sum(q['layers'] for q in all_plates),
  max_delta_g=max(abs(q['delta_g']) for q in all_plates),max_delta_seconds=max(abs(q['delta_seconds']) for q in all_plates),
  physical_print=False,non_ascii_path=not str(root).isascii(),spaces_in_path=' ' in str(root))
 (root/'reslice_check.json').write_text(json.dumps(summary,indent=1),'utf8')
 print({k:v for k,v in summary.items() if k not in ('projects','settings','scope')})
if __name__=='__main__':
 if not __debug__:raise SystemExit('Use an unoptimized interpreter for verification.')
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('directory',type=Path)
 parser.add_argument('--bambu',type=Path,default=CLI)
 parser.add_argument('--recheck',action='store_true',help='Only read the six existing scratch results')
 parser.add_argument('--add-lids',action='store_true',help='In the five-project scratch run check all existing folders and slice the new J project only')
 a=parser.parse_args()
 run(a.directory,a.bambu,a.recheck,a.add_lids)
