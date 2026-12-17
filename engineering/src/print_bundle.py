"""Create an offline print-only package. Standard library only. Four production projects in its root.
Auxiliary files are deliberately partitioned into subdirectories so a second build is not selected by accident."""
import re,sys,hashlib,zipfile,json
from pathlib import Path
from verify import BASE as base, P, data,sha
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
def mapping():
 folder=P/'colors'
 index=data(folder/'index.json')
 files={}
 def add(arc,src):
  assert arc not in files and not arc.startswith('/') and '..' not in arc.split('/'),arc
  files[arc]=src if isinstance(src,bytes)else (base/src).read_bytes()
 first={}
 for cat,g in index.items():
  for p in g['items']:
   original=folder/p['project']
   name=p['project']
   assert sha(original)==p['sha256']
   add(name,original)
   if cat=='standard':first[name]=p['sha256']
   for plate in p['plates']:
    f=original.parent/'audit'/p['code']/'previews'/('plate_%02d.png'%plate['index'])
    add(f.relative_to(folder).as_posix(),f)
 for s in ('tools','options','bench','blocks'):
  proj,=(P/s).glob('*.3mf')
  add('Extra/'+s+'/'+proj.name,proj)
 for n in ['index.json','inventory.csv','reslice_colors.json','support/release.csv']:
  add(n,folder/n)
 for n in ['BOM.csv','Fasteners.csv','BUS_lengths.csv']:
  add('Hardware/'+n,'01_inputs/'+n)
 for n in ['Guide_zh-TW.pdf','Parts_1to1_zh-TW.pdf','Templates_1to1_zh-TW.pdf']:add(n,n)
 for n in ['cover','high','back','duo7','G1','J2','F1','L1','J1']:
  rel='06_design/colors/J_'+n+'.png';add(rel,rel)
 for f in ['torque.csv','print_mass.csv']:add('Reports/'+f,'03_analysis/colours/'+f)
 for f in ['01_inputs/upstream.json','01_inputs/101/LICENSE','01_inputs/102/NOTICE','01_inputs/102/LICENSING.md',
           '01_inputs/102/DOCS-LICENSE.txt','01_inputs/102/HARDWARE-LICENSE.txt','01_inputs/102/SOFTWARE-LICENSE.txt','01_inputs/102/CERN-OHL-P-2.0.txt','src/vendor/THREE-LICENSE.txt','src/vendor/provenance.json']:
  add(f,f)
 notice=(base/'NOTICE.md').read_text('utf8')
 def relink(m):
  path=m[2]
  if path in files or path.startswith('https://'):return m[0]
  return m[1]+'（完整包 '+path+'）'
 note='這是 J 配色列印分包。下文說明完整工程包的內容與改動。列印包只收錄製造與核對所需的部分，根目錄四個 3MF 是唯一的正式套件。\n\n'
 add('NOTICE.md',(note+re.sub(r'\[([^\]]+)\]\(([^)]+)\)',relink,notice)).encode('utf8'))
 h=(base/'Colors.html').read_text('utf8')
 for a,b in [
 ('<a href="START.html">總覽</a>','<a href="READ_FIRST.txt">使用順序</a>'),
 ('<a href="UnseenHand.html">3D 裝配</a>','<a href="Parts_1to1_zh-TW.pdf">分件清單</a>'),
 ('<a href="Supports.html">拆支撐</a>','<a href="Templates_1to1_zh-TW.pdf">定位紙</a>'),
 ('<a href="Service.html">逐蓋拆裝 ↗</a>','<a href="Guide_zh-TW.pdf#page=45">走線與拆蓋 ↗</a>'),
 ('<a href="06_design/conceal/paths.html">露線投影 ↗</a>','<a href="Guide_zh-TW.pdf#page=62">露線比較 ↗</a>'),
 ('05_bambu/options/','Extra/options/'),
 ('05_bambu/colors/',''),
 ('點選「剖面」查看此色檔第一次重開切片的支撐路徑。','點選「支撐」查看清理原則。此為列印分包，互動剖切與模型在完整版。'),
 ('<a href="Supports.html#'+"'+key+'"+'">剖面 ↗</a>','<a href="Guide_zh-TW.pdf#page=67">支撐 ↗</a>'),
 ('<title>J　雙色分盤','<title>J　雙色列印分包')]:
  assert a in h,a
  h=h.replace(a,b)
 add('START.html',h.encode('utf8'))
 notes="""不可視之手    /    UH02H    /    J 版列印分包

請先完整解壓縮，再以 Chrome 或 Edge 開啟 START.html。表內的數字按 Bambu Studio 重開切片結果列出。
本包只有列印所需檔案。若要 3D 互動、完整 CAD、支撐剖面、運動學、分析及試裝紀錄，請使用完整工程包。

1. 先看 Guide_zh-TW.pdf 第 3 至 10 頁並依 Hardware/BOM.csv 清點。手冊內的檔案路徑是完整版位置。
   主臂馬達銘牌與套件 5 V 供應器需先請供應商核對。不要把從臂的 12 V 接到主臂。
2. 在 Trials 開啟 00 試片工程。使用實際料卷依次檢查 00A、00B、00C。軸承法蘭、軸孔與線束需量測。
3. 只印根目錄 01 紫、02 綠、03 橘、04 紅四檔裝成一對。合計 56 件、10 盤，約 1044.10 g、112 小時 10 分。
   依序以 Bambu Studio 開啟整份工程。X1 Carbon、0.4 mm 噴嘴、紋理 PEI、Generic PETG。
   每份工程只用一種線材。確認實體機器、料卷、支撐及逐盤預覽。無需 AMS。
4. 標準線蓋 H 的單側扣量 0.21 mm。冷卻清理後若仍過緊，先測 Extra/options 中的 VJ 短樣。
   VJ 通過才改用 J016 內同件號的綠色或紅色蓋。請勿印兩套。
5. Extra/tools 是組裝治具，Extra/bench 是斷電試驗，Extra/blocks 為試重用，Extra/options 為試配後的替換與試片。
   物件和盤號見 inventory.csv。A4 檢查紙請用實際尺寸列印，先核對校正尺。
6. 100 g 為驗收目標。全伸空載已超過肩部額定參考。F61 四柱接觸不均、扣舌白化與線束卡滯需先排除。
   無實機載重證明。先無相機、斷電確認，再按手冊進行近距離與漸進測試。

雙臂色帶對應側開護蓋。請沿槽收好固定線，活動彎保留自然餘量。參見手冊第 45 至 67 頁。
完整工程依據及來源見 NOTICE.md。未附任何可直接送印的機器碼。
"""
 add('READ_FIRST.txt',b'\xef\xbb\xbf'+notes.replace('\n','\r\n').encode())
 checks=''.join(hashlib.sha256(b).hexdigest()+'  '+a+'\n' for a,b in sorted(files.items()))
 add('SHA256SUMS.txt',checks.encode())
 return files,first
class Check(HTMLParser):
 def __init__(self,names):
  super().__init__();self.names=names
 def handle_starttag(self,t,attrs):
  for k,url in attrs:
   if k not in ('href','src') or not url:continue
   u=urlparse(url)
   if not u.path:continue
   assert not u.scheme and unquote(u.path) in self.names,url
def main(path):
 root='J_Print/'
 out=path.resolve()
 assert not out.is_relative_to(base) and out.suffix=='.zip'
 files,first=mapping()
 assert set(n for n in files if n.endswith('.3mf') and '/' not in n)==set(first) and len(first)==4
 parser=Check(set(files));parser.feed(files['START.html'].decode());parser.close()
 with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=4)as z:
  for name,blob in files.items():z.writestr(root+name,blob)
 with zipfile.ZipFile(out)as z:
  assert z.testzip() is None and len(z.namelist())==len(files)
  for name,blob in files.items():
   assert z.read(root+name)==blob,name
   if name in first:assert hashlib.sha256(blob).hexdigest()==first[name]
 side=Path(str(out)+'.sha256')
 with side.open('x',encoding='utf8')as f:f.write(sha(out)+'  '+out.name+'\n')
 print(out,len(files),out.stat().st_size,'verified',flush=True)
if __name__=='__main__':
 if not __debug__:raise SystemExit('No -O')
 main(Path(sys.argv[1]))
