"""Portable J service copy including a 56-part inventory, preserving the archived project."""
from pathlib import Path
import re,base64,zlib,json,html,hashlib
out=Path(__file__).resolve().parent
f=Path('Service.html').read_text('utf8')
s=Path('src/service_view.js').read_text('utf8')
assert s in f
d=json.loads(zlib.decompress(base64.b64decode(f.split('<script id="binary" type="application/octet-stream">')[1].split('</script>')[0])))['arms']
j=json.loads(Path('05_bambu/colors/index.json').read_text('utf8'))['standard']
labels={'00':'桌面底座','01':'底座支架','02':'控制板座','10':'轉台','11':'肩座','20':'上臂','30':'前臂','31':'腕座','40':'腕部轉接座','L50':'握把根座','F50':'夾爪轉接座','L51':'握把','L60':'扳機','F60':'平行導向框','F61':'18 齒小齒輪','F62':'夾指','F63':'齒條','F64':'齒條固定銷','F65':'軸承壓片'}
platekeys=[];parts={};lids=[]
for a in j['items']:
 for plate in a['plates']:
  batch=a['filename'][:2]
  label=batch+' '+a['chinese']+'　/　第 '+str(plate['index'])+' 盤'
  platekeys.append([label,plate['codes'],round(plate['mass_g'],2),round(plate['seconds']/60),a['hue']])
  for k in plate['codes']:
   assert k in d[k[0]]['parts'] and k not in parts
   lid=k in d[k[0]]['moves']
   if lid:
    lids.append(k)
    desc='相機線蓋'if k[1:] in ['05','13','25','24','35','34','41','52']else '伺服線蓋'
   elif k[-1]in 'LR':desc=('左'if k[-1]=='L'else '右')+labels[k[:-1]]
   elif k in labels:desc=labels[k]
   else:desc=labels[k[1:]]
   parts[k]=[a['hue'],label,desc,lid]
assert len(parts)==56 and len(lids)==24 and len(platekeys)==10
orig=s
def setjs(a,b):
 global s
 assert a in s,a[:80]
 s=s.replace(a,b,1)
setjs('let mode="macro"', 'let mode="whole"')
setjs('if(mode==="whole"&&!write)mode="macro";','refreshJ();')
setjs('tone=path==="LB"?"#8d70cb":path==="FC"?"#47c9a8":"#39b99b"', 'tone=book[part][0]')
setjs('let show=true,color=row.c;', 'let show=true,color=book[id]?.[0]||row.c;')
setjs('if(sel&&!all)color=tone;', 'if(sel&&!all)color=focusJ?"#ffe45e":tone;')
setjs('if(mode==="whole"&&!all&&lid&&!sel)color=arm==="F"?"#a1d8c7":"#baa8d8";','if(mode==="whole"&&focusJ&&!all&&lid&&!sel)color=arm==="F"?"#c8323b":"#28ab78";')
setjs('if(!itemList.includes(k))k="F03";','clearPiece();if(!itemList.includes(k))k="L03";')
setjs('if(write&&location.hash', 'if(write&&location.hash')
setjs("['#624394','#efeafa']:path==='FC'?['#1d6893','#e7f3fb']:['#086856','#ddf3eb']", "['#096449','#dbf4ea']:path==='FC'?['#185a8b','#e4f1fa']:['#a52136','#fce7e8']")
setjs('if(changed){rend.render(scene,cam);','if(changed){rend.render(scene,cam);')
setjs('switchTo(location.hash.slice(1)||\'F03\',false);bind();','startJ();switchTo(location.hash.slice(1)||"L23",false);bind();')
setjs('window.addEventListener("hashchange",()=>switchTo(location.hash.slice(1),false));','window.addEventListener("hashchange",()=>{if($("stock").open)$("stock").close();jumpJ(location.hash.slice(1),false)});')
setjs('function zoom(f){unit=clamp(unit*f,34,830);','function zoom(f){unit=clamp(unit*f,piece?4:34,940);')
setjs('if(e.key===" "){play();','if(piece){if(e.key==="Home")pieceDisplay();return}if(e.key===" "){play();')
setjs('if(!itemList.includes(k))k="L03";','if(!itemList.includes(k))k="L03";')
setjs('if(mode==="whole"){','if(mode==="whole"){')
setjs('cam.left=-span/2;', 'cam.left=-span/2;')
setjs('unit=495;', 'unit=512;')
setjs('text("loadMsg","此檢視需要支援 WebGL 2 的新版瀏覽器。請開啟製作手冊 E 章查看靜態拆裝圖。");const link=document.createElement(\'a\');link.href="Guide_zh-TW.pdf";link.textContent=\' 開啟手冊\';$(\'loadMsg\').appendChild(link)', 'text("loadMsg","請用支援 WebGL 2 的新版瀏覽器開啟，或改看工作卡背面的定位圖。")')
setjs('$("source").href="02_mechanism/"+(special?"lift_"+part:"clear_service_"+arm)+".json";','')
setjs('async function init(){','const book='+json.dumps(parts,ensure_ascii=False)+',sheets='+json.dumps(platekeys,ensure_ascii=False)+';\n'+(out/'field.js').read_text('utf8')+'\nasync function init(){')
setjs('switchTo(location.hash.slice(1)||"L23",false);bind();','jumpJ(location.hash.slice(1)||"L23",false);bind();')
setjs('if(lid&&all)show=false;', 'if(lid&&all)show=false;')
s=s.replace('#e65c1c','#293444')
f=f.replace(orig,s)
f=f.replace('拆蓋與換線｜不可視之手 UH02H','J 版零件與藏線｜不可視之手 UH02H').replace('UH02H　 /　 SERVICE','UH02H　 /　 J').replace('紫色主臂','主動臂 · 綠蓋').replace('薄荷綠從臂','從動臂 · 紅蓋').replace('腕部相機<','相機 · 紅蓋<').replace('#e86c26','#293444').replace('橘線和藍線','深灰線和藍線')
notice='\n\n'.join(q+'\n\n'+Path(q).read_text('utf8') for q in ['NOTICE.md','01_inputs/101/LICENSE','01_inputs/102/NOTICE','01_inputs/102/LICENSING.md','01_inputs/102/HARDWARE-LICENSE.txt','01_inputs/102/DOCS-LICENSE.txt','01_inputs/102/SOFTWARE-LICENSE.txt','src/vendor/THREE-LICENSE.txt'])
f=re.sub(r'<nav>.*?</nav>','<nav><button id="openStock" class="primary">零件清點　<span id="printers">0 / 56</span></button></nav>',f,count=1)
f=re.sub('<a id="source">.*?</details>','</details><details><summary>來源與授權</summary><pre class="sources">'+html.escape(notice)+'</pre></details>',f,count=1)
f=f.replace('</head>','<style>'+(out/'field.css').read_text('utf8')+'</style></head>')
panels=(out/'fieldpanel.html').read_text('utf8').split('<!--gap-->')
for term,panel in zip(['<div id="grid"></div>','<div class="timeline">','<aside class="rail">','</main>'],panels):
 assert term in f
 f=f.replace(term,term+panel if 'timeline' not in term else panel+term,1)
f=f.replace('SO-101 × SO-102　/　24 PARTS','SO-101 × SO-102　/　J · 24 COVERS').replace('先拔除電源和 USB，托穩手臂。選擇線蓋後，拖動下方滑桿查看退出方向。','依件號選蓋，拖曳滑桿查看退出方向。黃標方便定位，可切回實際配色。')
assert not re.findall('<a [^>]*href=',f)
file=out.parent/'UnseenHand_J_Service.html'
file.write_bytes(f.encode('utf8'))
print(file.name,len(parts),len(lids),len(platekeys),file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest())
