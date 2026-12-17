"""Arm assembly tracks, using the same indexed part codes and straight entries as arrival.py.
Translations are for display. The screws are seated after the carriers, not in a single operation.
"""
from pathlib import Path
import json, numpy as np
from frames import fk
from tones import SHOW
ROOT=Path('02_mechanism')
def arm_steps(a,parts,fasteners):
 f=a=='F'
 book=json.loads((ROOT/('insertion_'+a+'.json')).read_text(encoding='utf8'))
 common=book['pose']
 msgs={
 'M1':('裝迴轉馬達',f'先校好 J1，裝好輸出盤、中心螺絲及背盤。由 +X 把整組滑入 {a}00，再裝四顆外殼螺絲。','+X 指向前方，+Z 向上。裝底面螺絲前先把底座翻起，完成後才夾上桌。',[.57,-1,.63],61),
 'retainer':('封上迴轉座',f'從上方蓋入 {a}01。核對馬達插座朝向和線槽後，用兩顆 PA2 × 6 固定。','確認輸出盤與背盤同心，轉動時不可擦到蓋板。',[.78,-1,.58],38),
 'plate':('滑入板座',f'由 +Y 沿槽推入 {a}02。支柱面朝後，先確認滑槽無支撐殘料。','XIAO 板將裝在機背。確認 USB 及電源插頭可拔插。',[-1,.63,.46],51),
 'board':('固定 XIAO',f'主板由 −X 對準 {a}02 上的四支柱。先對孔，再分次交叉旋入四顆 PA2 × 6。','先核對板型、孔距和實物電源標籤。' + ('從動臂使用 C018 時對應 12 V。' if f else '主動臂依實際伺服及供應商指定電源，切勿接上從臂 12 V。'),[-1,-.69,.39],31),
 'pan':('推入轉座',f'由 +X 將 {a}10 對上 J1 兩面圓盤。保持平行推入，兩側分別鎖四顆 M3 × 6。','先兩面對孔再交叉鎖。翻起底座，確認背面四個鎖點。',[.37,-1,.56],70),
 'lift-seat':('預放肩壓座',f'把 {a}11 從上方裝進 {a}10 頂部。保持肩部插入口暢通，先不鎖。','如肩座相接線不服貼，查凸邊或象腳，不用螺絲硬拉。',[.63,-1,.52],42),
 'M2':('裝肩馬達',f'確認 J2 正反盤與中心螺絲已裝好。由上方放入 {a}10、{a}11 組合座，才鎖四顆 PA2 × 6。','主、從臂的肩馬達需分開核對電壓及減速比。',[.32,1,.53],54),
 'upper':('裝上臂',f'由 +Z 讓 {a}20 的雙叉沿著兩面圓盤下滑。落到底後正反面各鎖四顆 M3 × 6。','留意兩面槽深不同。先以 T20 試插，遇阻停下檢查，不掰開叉耳。',[.78,-1,.3],61),
 'M3':('裝肘馬達',f'先裝 J3 兩面圓盤與中心螺絲，再由 +X 滑入 {a}20，鎖四顆 PA2 × 6。','核對插座窗口。先清掉內部支撐，確認兩端固定耳沒有翹起。',[.24,1,.52],52),
 'fore':('裝前臂',f'把 {a}30 由 +X 滑進 J3 周圍，讓輸出盤及背盤凸緣一同入槽，兩面各鎖四顆 M3 × 6。','轉動時插頭側要留空，確認沒有擠壓。',[.67,-1,.54],49),
 'wrist-seat':('放腕部壓座',f'從 +X 將 {a}31 放在 {a}30 末端，先確認平面和插座開口方向。','此時先不鎖，下一步與 J4 馬達共同定位。',[.47,1,.63],39),
 'M4':('裝俯仰馬達',f'把裝好正反盤與中心螺絲的 J4 由 +X 放入 {a}30 及 {a}31，鎖四顆 PA2 × 6。','下幾步先在桌上完成獨立腕組，暫時保留 J4 兩面圓盤外露。',[.51,-1,.58],48),
 'M5':('另組旋腕座',f'取下未安裝的 {a}40。將不帶舵盤的 J5 由 +Y 放入，再鎖兩顆 PA2 × 6。','先以 T40 試插前端叉口。不要先把腕座裝到 J4。',[.8,.59,.48],59),
 'horn':('裝旋腕舵盤','對正 J5 中位，從 +X 套上輸出盤。中心使用 M3 × 6。','保留舵盤外圈四個螺孔給轉接座。',[1,.83,.45],19),
 'cuff':('固定轉接座',f'把 {a}50 沿 −X 對準 J5 輸出盤。利用前側的孔，把四顆 M3 × 6 分次鎖緊。',('先鎖此四顆，裝好 J6 後螺絲起子將不易進入。' if f else 'L51 會擋住 L50H2 及 L50H3 的工具路徑。先裝完四顆再裝握把。'),[1,-.67,.43],39),
 'handle':('推入握把','從下向上把 L51 推入 L50 的接合面，接縫密合後鎖一顆 PA2 × 6。','先目視檢查相接面和通孔，握把不能靠單顆螺絲硬拉就位。',[.5,.97,.32],32),
 'M6':('送入夾爪馬達','從 +X 把 J6 滑入 F50。將 J5 暫放在接近 0°，由背面先鎖外側 41、48。','這一組有四顆 PA2 × 6。另兩顆要靠轉腕對準維修孔。此時保持腕組獨立、斷電且未接線。',[-.51,-1,.41],47) if f else ('裝扳機馬達','先不裝舵盤。把 J6 由 +Z 滑入 L50，固定四顆 PA2 × 6。','若角落有干涉，檢查馬達外殼和列印尺寸，勿刮傷線材。',[.39,1,.34],54),
 'drive':('裝夾爪舵盤','讓 J5 回到基準姿態。確認 J6 的中心與單圈範圍後再套上舵盤。','中心螺孔先留給 F61。不要在這一步鎖中心螺絲。',[1,-.67,.41],25) if f else ('裝扳機舵盤','由 +Y 把舵盤套上 J6，對正示教角度。中心鎖一顆 M3 × 6。','手動確認扳機的開合方向，再決定舵盤相位。',[.55,1,.32],29),
 'pinion':('裝小齒輪','將 F61 的四根傳動柱對準輸出盤螺孔，用 M3 × 6 鎖中心。裝前務必先試 Q08。','最終對齒須在 82 mm 執行。組合順序見「平行夾爪」，已裝好的 F61 無須再裝一次。',[.95,-.72,.38],28),
 'trigger':('裝扳機','由 +Y 套上 L60，對準舵盤後鎖四顆 M3 × 6。','手動測試 3° 到 84° 的模型範圍，不可擠手。角度需用實機零位換算。',[.46,1,.28],40),
 'M5connector-1':('預接腕部出線','把 J5 到 J6 的線從 −X 插入 J5 的出線座。先辨認極性，再壓插頭本體。',f'後續蓋 {a}43。圖中只顯示插頭包絡，另一端留在外面，預留轉腕的活動長度。',[-.63,-.83,.29],26),
 'M5connector1':('預接腕部入線','把來自 J4 的線從 −X 接到 J5 的另一座。待接合腕組後再接回 J4。',f'後續蓋 {a}42。若插頭卡扣寬度不符，先停止試裝。',[-.71,-.81,-.31],26),
 'wrist':('合上腕組',f'接頭先裝好，將腕組從 +X 滑上 J4 前後盤，確認線束沒有夾在 {a}40 的叉耳下，再於兩面各鎖四顆 M3 × 6。',('接著按「平行夾爪」完成框架。全部量規移除後才放線及蓋線槽。' if f else '接回各段伺服線後才蓋線槽。鬆開握把前務必支撐手臂。'),[.48,-1,.43],54)
 }
 def remap(k):
  if k.startswith(a+'plug'):return a+'_J5_5264_ref_'+('N' if '-' in k else 'P')
  return k
 out=[]
 def append(key,q,desc,fixed,move,fast,view,disp=0.,direction=None,showlead=False,start=None):
  ns=fk(q)
  def head(k):
   rec=fasteners[k]
   v=ns[parts[k]['n']][:3,:3]@np.array([float(rec['axis_'+j]) for j in 'XYZ'])
   return np.round(v*({'port':88.,'cuff':35. if f else 13.}.get(key,12.)),6)
  def delta(k):
   if key=='port':return head('F6casebolt'+k[-2:])
   if direction is None:
    p=parts[k];return np.round(ns[p['n']][:3,:3]@p['mat'].reshape(4,4)[:3,2]*disp,6)
   return np.round(direction*disp,6)
  assert len(set(fixed+move+fast))==len(fixed+move+fast)
  for k in fixed+move+fast:assert k in parts,k
  seq={k:delta(k) for k in move}
  bolts={k:head(k) for k in fast}
  out.append(dict(step=key,pose=q,w=40,lead=showlead,desc=[*desc,view,start if start is not None else .08],fixed=fixed,shift=seq,fast=bolts))
 for ev in book['steps']:
  key=ev['stage'].split('/')[1]
  name,line,note,view,travel=msgs[key]
  mv=list(map(remap,ev['insert']));seq=list(map(remap,ev['receiver']));ff=ev['then_fasten']
  axis=ev['from_axis'];ori=np.eye(3)['XYZ'.index(axis[-1])]*(-1 if axis[0]=='-' else 1)
  # Show the nearby structure. Leave distant, already installed modules outside details.
  i=int(ev['stage'][:2])
  if 5<=i<=8:seq=[k for k in seq if not k.startswith((a+'PCB',a+'02'))]
  if 6<=i<=8:seq=[k for k in seq if k[1:].startswith(('1','M2','J2'))]
  if 9<=i<=10:seq=[k for k in seq if k[1:].startswith(('2','M3','J3'))]
  if i in [11,12,21]:seq=[k for k in seq if k[1:].startswith(('3','M4','J4'))]
  if key.startswith('M5connector'):seq=[k for k in seq if k[1:].startswith(('4','M5','J5','_J5'))]
  if key=='M6' and f:ff=[k for k in ff if k.endswith(('41','48'))]
  append(key,common,[name,line,note],seq,mv,ff,view,travel,ori)
  if key=='M6' and f:
   receiver=seq+mv+ff
   for n,yaw in [('47',-36.2),('46',-138.2)]:
    qq=list(common);qq[4]=yaw
    k='F6casebolt'+n
    append('port',qq,['維修孔 '+n,f'保持斷電且未接線。將獨立腕組的 J5 緩慢轉到約 {yaw}°，從 F40 背側 Ø5.2 mm 維修孔送入 PA2 × 6，鎖到 F50。','黃色起子直桿外徑 3.4 mm。這是模型裝配角，以孔位同心為準，不能通電執行。若遇硬止點立即停止。'],receiver,[k,'bit'+n],[],[-.51,-1,-.14],start=.12)
    receiver=receiver+[k]
 # Wire routing overview, from the CAD inspection posture. No attempt to model hand motions.
 active=[k for k,p in parts.items() if p['arm']==a and p['layer']!='jig']
 base=[k for k in active if parts[k]['layer']!='cover']
 bus=[a+id for id in ['03','04','22','23','32','33','42','43']]
 cam=[a+id for id in ['05','13','24','25','34','35','41','52']] if f else []
 assert set(active)==set(base+bus+cam)
 append('bus',SHOW,['側放伺服線','接完主板至 J6 的六段線。先在各關節留活動彎，再由線槽側面放入線材，沿槽口逐片壓入三條短紋的蓋子。','此處為整臂完成姿態。線從側面壓入，插頭無須穿過線槽。各蓋分開裝，勿把活動彎拉直。'],base,bus,[],[.1,1,.23],17.,showlead=True,start=.016)
 if f:
  append('camera',SHOW,['收腕部相機線','另留 Ø4 mm 示意線與有圓環的八片蓋。由 F05、F13 順著上臂及前臂，經 F41 至 F52 出口。','可先留空，圖中只表示預留路徑。F13 保留滑移，不能以固定束帶鎖死。加相機後重算扭矩。'],base+bus,cam,[],[.12,-1,.24],17.,showlead=True,start=.016)
 return out
