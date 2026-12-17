"""From v02, attach verified field aids to an independent reproducible J print archive."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_STORED,ZIP_DEFLATED
import json,re
out=Path('../..').resolve();orig=out/'UnseenHand_J_Print.zip';dest=out/'UnseenHand_J_Workshop.zip'
assert sha256(orig.read_bytes()).hexdigest()==orig.with_name(orig.name+'.sha256').read_text().split()[0]
with ZipFile(orig)as z:
 items={n.split('/',1)[1]:z.read(n) for n in z.namelist()}
old=dict((p,h)for s in items.pop('SHA256SUMS.txt').decode().splitlines() for h,p in [s.split('  ',1)])
assert set(items)==set(old)and all(sha256(v).hexdigest()==old[k]for k,v in items.items())
card=out.parent/'pdf'/'UnseenHand_UH02H_J_FieldCard_zh-TW.pdf'
service=out/'UnseenHand_J_Service.html'
items['Service.html']=service.read_bytes()
items['FieldCard_zh-TW.pdf']=card.read_bytes()
assert service.stat().st_size>38000000 and card.stat().st_size>5300000
key='<div class="note">先用實際線材試印'
block='''<div class="aids" aria-label="桌邊工具"><a href="Service.html" target="_blank" rel="noopener"><strong>3D 零件清點與拆蓋 ↗</strong><span>找件號、查盤號、看 24 片線蓋退出方向。關閉前先匯出紀錄。</span></a><a href="FieldCard_zh-TW.pdf" target="_blank" rel="noopener"><strong>A4 雙面工作卡 ↗</strong><span>正面清點 56 件，背面核對藏線位置。列印請選長邊翻頁。</span></a></div>'''
css='''<style>.aids{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:5px 0 19px}.aids a{display:block;border-radius:11px;padding:15px 19px;color:#19333b;border:1px solid #cddbdc;background:#fff;text-decoration:none}.aids a:hover,.aids a:focus{background:#f0faf7;border-color:#20806c}.aids strong{display:block;font-size:16px;color:#126454}.aids span{display:block;margin-top:5px;color:#485e67;line-height:1.6;font-size:13px}@media(max-width:705px){.aids{grid-template-columns:1fr;gap:9px}.aids a{padding:12px 14px}}</style>'''
s=items['START.html'].decode('utf-8')
assert s.count(key)==1
items['START.html']=s.replace(key,block+key).replace('</head>',css+'</head>').encode('utf-8')
msg=items['READ_FIRST.txt'].decode('utf-8-sig')
intro="""工作包附兩項桌邊工具
  Service.html 依件號找 56 件的盤號、安裝位置與線蓋退出方向。使用支援 WebGL 2 的新版瀏覽器。
  選「零件清點」可匯出 JSON。下次開啟時按「合併」保留已勾選的項目。紀錄不會自動寫回檔案。
  FieldCard_zh-TW.pdf 用於雙面清點，列印採 A4 長邊翻頁。電子表單請另存。PDF 與網頁的勾選紀錄各自獨立。
  工作包與精簡列印包的 3MF 完全相同。只需選其中一包使用。

"""
items['READ_FIRST.txt']=(intro+msg).encode('utf-8-sig')
assert {k for k in old if sha256(items[k]).hexdigest()!=old[k]}=={'READ_FIRST.txt','START.html'}
assert len(items)==63
items['SHA256SUMS.txt']=''.join(f'{sha256(items[n]).hexdigest()}  {n}\n'for n in sorted(items)).encode()
with ZipFile(dest,'w')as z:
 for k,v in items.items():
  info=ZipInfo('J_Print/'+k,(2026,12,16,15,47,40))
  method=ZIP_STORED if k.endswith(('.pdf','.3mf','.png')) else ZIP_DEFLATED
  z.writestr(info,v,compress_type=method,compresslevel=4 if method else None)
with ZipFile(dest)as z:
 assert len(z.namelist())==len(items)==64
 assert all(z.read('J_Print/'+k)==v for k,v in items.items())
digest=sha256(dest.read_bytes()).hexdigest()
dest.with_name(dest.name+'.sha256').write_bytes((digest+'  '+dest.name+'\n').encode())
print('Checked bytes, 11 same Studio projects, 64 files',dest.name,dest.stat().st_size,digest)
