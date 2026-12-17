"""Offline cross sections of the 16 solved design domains, with a check against the source histories."""
import numpy as np,json,re
from pathlib import Path
def cases():
 info={}
 for f in sorted(Path('03_analysis/volume').glob('[FL]_*_[ABCD].json')):
  d=json.loads(f.read_bytes())
  with np.load(f.with_suffix('.npz')) as x:
   r=x['rho'];mask=x['mask'];frozen=np.zeros_like(mask)
   frozen[mask]=x['locked']
   assert mask.sum()==d['hexes'] and frozen.sum()==d['protected']
   assert np.allclose(r[frozen],1.) and abs(r[mask].mean()-d['vol'])<1.e-8
   r=np.rint(r*250).astype('uint8');r[~mask]=255;r[frozen]=253
   hist=np.genfromtxt(f.with_suffix('.csv'),delimiter=',',skip_header=1)
   assert len(hist)==d['steps'] and abs(hist[-1,3]-d['weighted_normalized_J'])<1.e-8
   info[f.stem]=dict(meta=d,grid=r.transpose(2,1,0)[:,::-1,:].tolist(),history=hist[:,:7].round(7).tolist())
 assert len(info)==16
 return info
def main():
 info=cases();base=Path('src')
 page=(base/'engineering.html').read_text(encoding='utf8').split('<section id="elastic"')[0]
 page=page.replace('拓樸與負載','十六組立體拓樸').replace('ENGINEERING','3D SIMP')
 page=re.sub(r'<nav aria-label="分析分類">.*?</nav>','<div>四支連桿　/　十六組密度場</div>',page)
 page=page.replace('href="UnseenHand.html">雙臂檢視器','href="conceal/index.html">比較藏線')
 page=page.replace('<button data-goto="1">看重建後的連桿 →</button>','<a href="sections/sections.png">實體截面 ↗</a>')
 page=page.replace('id="heading"></h2>','id="heading">沿厚度看分枝</h2>')
 page=page.replace('id="loading"','id="loading" hidden')
 js=(base/'engineering.js').read_text('utf8').split('const ramp=')[0].replace('03_analysis/volume/','../03_analysis/volume/')
 js+='\nD='+json.dumps(dict(simp=info),ensure_ascii=False,separators=(',',':'))+'\n'
 js+="""
function refresh(){
 document.documentElement.style.setProperty('--accent',colors[a]);mark('link',link);drawSimp()
}
$('arm').onchange=e=>{a=e.target.value;refresh()}
button('link',v=>{link=Number(v);refresh()});button('rho',v=>{scheme=v;refresh()})
addEventListener('resize',refresh);refresh();document.body.dataset.ready='yes'
"""
 out=Path('06_design/Topology.html')
 out.write_text(page+'</main><footer>UH02H　／　SIMP 數值設計域　·　座標與濾波半徑的單位為毫米，顏色表示材料密度。</footer><script>'+js+'</script></body></html>',encoding='utf8')
 print(out,len(info),sum(v['meta']['steps'] for v in info.values()))
if __name__=='__main__':main()
