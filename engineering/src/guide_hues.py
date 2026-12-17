"""Split-colour print guide / 05_bambu/colors, plate numbers always local to one 3MF."""
from guidebase import *
root=P/'colors'
idx=read(root/'index.json')
series={s['code']:s for group in idx.values() for s in group['items']}
def overview(g):
 a=idx['standard'];sample=idx['calibration']
 g.page('plates','B','配色 J    四個單色檔組成一套雙臂','從 05_bambu/colors 開啟 01 至 04 四個專案。每個檔案只用一卷 PETG。開啟整個專案，保留擺向、支撐和局部修改器。','Colors.html    /    05_bambu/colors/index.json    /    05_bambu/colors/inventory.csv')
 g.stats(L,111,B,[('十盤正式件含輔助',f"{a['mass_g']:,.2f} g"),('時間估計',duration(a['seconds'])),('另計三盤試片',short(sample['mass_g'])+' g'),('另計兩盤治具','54.96 g',rus)],53)
 g.h(L,180,'正式件    /    依檔名前綴和顏色備料',B,ink,12.7)
 y=208
 for x,name in [(L+12,'顏色'),(L+95,'檔名'),(R-325,'件數'),(R-276,'盤數'),(R-220,'含輔助 g'),(R-135,'多留 10%'),(R-66,'時間')]:
  g.text(x,y,name,9.7,mut,'JB')
 for j,d in enumerate(a['items']):
  y=230+j*39
  g.rect(L,y,B,35,faint,4);g.rect(L,y,6,35,d['hue'].lstrip('#'),2)
  num=d['filename'][:2]
  g.text(L+13,y+9,num+'   '+d['chinese']+'色',11,ink,'JB')
  g.text(L+95,y+9,d['filename'],10.15,ink,'MB')
  for x,text in zip([R-313,R-265,R-202,R-116,R-50],[d['check']['objects'],len(d['plates']),short(d['mass_g']),str(math.ceil(1.1*d['mass_g']))+' g',duration(d['seconds'])]):
   g.text(x,y+9,str(text),10.6,body,'JB','c')
 g.para(L,392,B,'先用 Trials 內的 00 試片檔印 00A、00B、00C。正式件預估包含支撐、外緣與每盤約 0.335 g 的其他擠出。試片、治具、失敗重印與乾燥時間另計。每色加 10% 是備料建議。',10.5,15.7,body,limit=3)
 g.band(L,446,B,68,'請以編號認零件','基準專案的 11 盤用於比對分析與組裝，請勿再印一套。組裝圖中紫、薄荷綠、橘色用來辨識機構。正式印色依這四頁及 Colors.html。J 是本次配色，J016 是備用扣量，兩者可以分開選。','warn',10.1)
 for x,k,t in [(L+195,'beds1','試片和備用件'),(L+440,'beds2','主動臂四盤'),(R,'beds3','從動臂六盤')]:g.see(k,x,525,t)
def beds(g):
 labels={'Q':['孔徑、扣量及夾持','齒輪與傳動','細枝與根部'],
 'JLG':['主動臂備用蓋'],'JFR':['從動臂備用蓋','相機出口單件'],
 'LP':['骨架、腕組與扳機','底座與轉台'],'LG':['鏤空握把','八片伺服線蓋'],
 'FO':['上臂、前臂、腕組','底座與轉台','夾爪框與導座','齒輪及傳動件'],'FR':['雙指與相機出口','其餘十五片線蓋']}
 for i,(codes,title,brief,note) in enumerate([
 ('Q JLG JFR','先試三盤，確認扣量後再選蓋','灰色盤圖代表試片。對應位置請用實際線材重印。標準蓋的單側名義扣量是 0.21 mm。','J016 只在標準扣太緊且 VJ 測試通過後使用。只替換需要的那片，請勿與原蓋疊裝。'),
 ('LP LG','主動臂    紫色 11 件，綠色 9 件','沿著臂側的綠色線蓋與 L51 握把相呼應。L50 根座及 L60 扳機屬於紫色檔第 1 盤。','同一盤號可出現在不同檔案，請以檔名及零件號為準。腕部 L43 與從動臂 F43 不可對調。'),
 ('FO FR','從動臂    橘色 18 件，紅色 18 件','夾爪框和傳動維持橘色。F62L、F62R 兩指和 F52 出口蓋一起放在紅色檔第 1 盤。','紅色護蓋中，八片蓋伺服線，八片蓋預留相機線。即使先不裝相機，也可以把空槽蓋好。')]):
  g.page('beds'+str(i+1),'B',title,brief,'05_bambu/colors/    /    Colors.html    /    Supports.html')
  cards=[(series[k],p)for k in codes.split()for p in series[k]['plates']]
  cols=len(cards)//2;w=(B-(cols-1)*10)/cols
  for j,(d,p) in enumerate(cards):
   y=113+193*(j//cols);x=L+(j%cols)*(w+10)
   g.rect(x,y,w,184,faint,5);g.rect(x,y,w,4,d['hue'][1:],2)
   f=(root/d['project']).parent/'audit'/d['code']/'previews'/('plate_%02d.png'%p['index'])
   left=108 if cols==3 else 166;h=111 if cols==3 else 150
   g.fig('!'+str(f),x+4,y+11,left,h)
   xx=x+left+8
   tag=d['filename'][:2] if i else ['00A','00B','00C','J016','J016','J016'][j]
   name=tag+'  '+(d['chinese'] if d['code']!='Q' else '試片')+'  /  '+str(p['index'])
   g.text(xx,y+14,name,10.5,sea,'JB')
   g.h(xx,y+39,labels[d['code']][p['index']-1],w-left-15,ink,11.3)
   g.text(xx,y+65,str(len(p['codes']))+' 件    '+short(p['mass_g'])+' g',10.2,body,'JB')
   g.text(xx,y+86,duration(p['seconds']),10.1,mut,'J')
   if cols==3:g.para(x+11,y+120,w-22,'   '.join(p['codes']),9.5,14.6,ink,True,4)
   else:g.para(xx,y+110,w-left-17,'   '.join(p['codes']),10.4,15.6,ink,True,4)
  g.para(L,504,B,note,10.4,15.2,body,limit=2)
  g.see('plates',R,526,'四色備料表')
