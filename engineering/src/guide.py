"""Build a searchable, hyperlinked Traditional Chinese PDF, in two passes."""
from guidebase import *
import importlib
modules=['guide_start','guide_print','guide_build','guide_grip','guide_witness','guide_cable','guide_lids','guide_optics','guide_more','guide_fea','guide_transfer','guide_motion','guide_test','guide_blocks','guide_quality','guide_index']
def run():
 out=D/'Guide_zh-TW.pdf'
 pages=None
 take=[m for m in modules if Path('src',m+'.py').exists()]
 if '--only' in sys.argv:
  i=sys.argv.index('--only');take=['guide_'+s for s in sys.argv[i+1].split(',')]
 for _ in range(2):
  g=Guide(out,pages)
  for name in take:importlib.import_module(name).make(g)
  pages=g.finish()
 if '--preview' not in sys.argv:
  ok=read(D/'guidecheck.json')
  assert not ok['errors'] and not ok['glyphs']
  assert len(take)==len(modules)
  Path('04_cad/sections/guide_pages.json').write_text(json.dumps(ok['pages'],ensure_ascii=False,indent=1),'utf8')
  shutil.copyfile(out,'Guide_zh-TW.pdf')
  publish_pdf(out,'UnseenHand_UH02H_Production_Guide_zh-TW.pdf')
if __name__=='__main__':run()
