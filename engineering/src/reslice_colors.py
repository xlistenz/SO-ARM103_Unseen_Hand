"""Reslice the shipped single-colour files in a new empty location using Bambu Studio.
Usage: py -3.12 src/reslice_colors.py FRESH_DIRECTORY [--bambu PATH] [--recheck]
The process never sends a job. Verification archives are kept only outside this release.
"""
from reslice_full import CLI,expected
from verify import P,BASE,sha,data
from pathlib import Path
import argparse,json,sys,re,subprocess,shutil,zipfile,hashlib
def body_heights(raw,z):
 from xml.etree import ElementTree as ET
 from collections import defaultdict
 doc=ET.fromstring(z.read("Metadata/model_settings.config"))
 def fields(o):return {c.get('key'):c.get('value')for c in o.findall('metadata')}
 ids={c.get('id'):fields(c)['name'].split()[0]for c in doc.findall('object')}
 index={fields(o)['identify_id']:ids[fields(o)['object_id']]for o in doc.findall('plate/model_instance')}
 stack=defaultdict(set)
 current=None;kind='';zs=None
 for match in re.finditer(rb'(?m)^; (Z_HEIGHT|OBJECT_ID|FEATURE): (.*)',raw):
  k,m=match[1],match[2].strip()
  if k==b'Z_HEIGHT':zs=float(m)
  elif k==b'OBJECT_ID':current=index.get(m.decode())
  elif current and zs and not any(t in m.lower() for t in (b'support',b'skirt',b'brim',b'custom',b'prime tower',b'wipe tower')):
   stack[current].add(zs)
 return {k:sorted(s)for k,s in stack.items()}
def run(tmp,exe,repeat,resume):
 folder=P/'colors'
 groups=data(folder/'index.json')
 tmp=tmp.resolve()
 assert not tmp.is_relative_to(BASE)
 if not repeat:tmp.mkdir(exist_ok=resume,parents=True)
 verification={}
 for section in groups.values():
  for e in section['items']:
   loc=tmp/e['code'];source=folder/e['project'];filename=e['filename']
   assert source.name==filename and sha(source)==e['sha256']
   if not repeat and not (resume and (loc/'verify.3mf').is_file() and (loc/'result.json').is_file()):
    loc.mkdir()
    shutil.copyfile(source,loc/filename)
    print('Bambu Studio',filename,flush=True)
    cmd=[str(exe.resolve()),'--arrange','0','--debug','2','--slice','0','--export-3mf','verify.3mf',filename]
    for i in range(4):
     with (loc/('local%d.log'%i)).open('xb') as out:
      res=subprocess.run(cmd,cwd=loc,stdout=out,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=3600)
     if res.returncode==0:break
     if i==3 or res.returncode not in [3221225477,-1073741819]:res.check_returncode()
     for f in ['result.json','verify.3mf']:
      if (loc/f).exists():(loc/f).rename(loc/(str(i)+'_'+f))
   assert sha(loc/filename)==e['sha256']
   info=data(loc/'result.json')
   assert info['return_code']==0 and info['plate_index']==0
   plates={p['id']:p for p in info['sliced_plates']}
   assert len(plates)==len(e['plates'])
   records=[]
   with zipfile.ZipFile(loc/'verify.3mf') as z:
    assert z.testzip() is None
    for ref in e['plates']:
     i=ref['index'];p=plates[i]
     assert sorted(m['name'].split()[0] for m in p['objects'])==ref['codes']
     assert p['obj_cached_cnt']==p['filament_change_times']==0 and not p['warning_message'] and len(p['filaments'])==1
     raw=z.read('Metadata/plate_%d.gcode'%i)
     head=raw[:90000].decode('utf8',errors='ignore')
     fields=dict(re.findall(r'^; ([a-z0-9_]+) = (.*?)\r?$',head,re.M))
     for k,value in dict(expected,filament_colour=e['hue']).items():assert fields.get(k)==value,(k,value)
     layers=int(re.search(r'; total layer number: (\d+)',head)[1])
     assert layers==raw.count(b'; CHANGE_LAYER')==raw.count(b'; Z_HEIGHT:')
     heights=body_heights(raw,z)
     assert sorted(heights)==ref['codes'],(i,sorted(heights),ref['codes'])
     assert abs(max(map(float,re.findall(rb'; Z_HEIGHT: ([0-9.]+)',raw)))-ref['max_z'])<.0001
     assert not re.findall(rb'^T\d+',raw[raw.index(b'; CHANGE_LAYER'):raw.rindex(b'; filament end')],re.M)
     settings=fields['printer_settings_id']
     grams=p['filaments'][0]['total_used_g'];seconds=p['total_predication']
     dg=grams-ref['mass_g'];dt=seconds-ref['seconds']
     assert abs(dg)<.5 and abs(dt)<60,(e['code'],i,dg,dt)
     records.append(dict(plate=i,items=ref['codes'],layers=layers,first_pass_layers=ref['layers'],height_counts={k:len(a)for k,a in heights.items()},height_digests={k:hashlib.sha256(json.dumps(a).encode()).hexdigest()for k,a in heights.items()},printer=settings,hue=fields['filament_colour'],mass_g=grams,seconds=seconds,
         delta_g=dg,delta_s=dt,changes=p['filament_change_times'],cached=p['obj_cached_cnt'],warnings=p['warning_message'],script_sha256=hashlib.sha256(raw).hexdigest()))
     del raw
   verification[e['code']]=dict(file=e['filename'],sha256=e['sha256'],plates=records)
   print(e['code'],[(p['layers'],round(p['delta_g'],3),round(p['delta_s'],3)) for p in records],flush=True)
   (tmp/'progress.json').write_text(json.dumps(verification,indent=1),'utf8')
 pats=[p for r in verification.values()for p in r['plates']]
 summary=dict(files=len(verification),plates=len(pats),objects=sum(len(p['items'])for p in pats),layers=sum(p['layers']for p in pats),
  worst_delta_g=max(abs(p['delta_g']) for p in pats),worst_delta_s=max(abs(p['delta_s']) for p in pats),physical_print=False,
  non_ascii_path=not str(tmp).isascii(),spaces=' ' in str(tmp))
 print(summary,flush=True)
 (tmp/'reslice_colors.json').write_text(json.dumps(dict(summary=summary,projects=verification),indent=1),'utf8')
if __name__=='__main__':
 if not __debug__:raise SystemExit('Verification requires assertions')
 args=argparse.ArgumentParser()
 args.add_argument('folder',type=Path);args.add_argument('--bambu',type=Path,default=CLI);args.add_argument('--recheck',action='store_true')
 args.add_argument('--resume',action='store_true')
 a=args.parse_args();run(a.folder,a.bambu,a.recheck,a.resume)
