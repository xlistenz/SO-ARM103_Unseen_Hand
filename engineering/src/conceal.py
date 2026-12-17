from pathlib import Path
import json
def main():
 d=Path('06_design/conceal')
 src=Path(__file__).with_suffix('.html').read_text('utf8')
 s=json.loads((d/'surface.json').read_text('utf8'))['results']
 tags={'01':'控制板到基座','12':'肩部轉台','23':'上臂','34':'前臂','45':'腕部俯仰','56':'旋腕到末端','CAM':'預留相機線'}
 rows=[]
 for key,text in tags.items():
  v=s['orbit'][key]
  rows.append(f"<tr><td>{text}</td><td>{v['short']:.1f}</td><td>{v['extended']:.1f}</td><td>{v['reduction_percent']:.1f}%</td></tr>")
 for key,p,k in [('PRODUCT','product','both'),('BUS','orbit','both'),('ALL','orbit','all')]:
  src=src.replace('@@'+key+'@@',f"{s[p][k]['reduction_percent']:.1f}")
 src=src.replace('@@ROWS@@',''.join(rows))
 assert '@@' not in src
 (d/'index.html').write_text(src,encoding='utf8',newline='\n')
if __name__=='__main__':main()
