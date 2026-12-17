"""Refresh the URDF appearances, regroup meshes per link and check the entire motion set.
Build in a separate scratch tree and publish only after independent replay."""
import shutil
import urdf_model as u
from step_color import paint
import check_urdf as replay
from studio import TMP,text_json
u.paint_id=paint
target=u.out
work=TMP/'urdf_J'
work.mkdir(exist_ok=True)
u.out=work;replay.out=work
for arm in 'LF':u.create(arm)
replay.main()
d=text_json(work/'verification.json')
assert d['total_pose_pairs']==31690
for a in 'LF':
 index=text_json(work/(a+'_map.json'))
 original=text_json(target/(a+'_map.json'))
 assert index['parts'].keys()==original['parts'].keys()
 for key,x in index['parts'].items():
  assert x['part_to_link_mm']==original['parts'][key]['part_to_link_mm']
  assert x['link']==original['parts'][key]['link']
print({a:d['models'][a]['visual_files']for a in 'FL'})
old=TMP/'urdf_assembly_key';old.mkdir(exist_ok=True)
for file in (target/'meshes').glob('*.obj'):
 if (work/'meshes'/file.name).exists():continue
 assert file.name.startswith(('F_','L_')) and file.is_relative_to(target/'meshes')
 if not (old/file.name).exists():shutil.move(str(file),str(old/file.name))
shutil.copytree(work,target,dirs_exist_ok=True)
