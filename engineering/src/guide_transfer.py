"""What a frictional load path could and could not explain about the F61 lugs."""
from guidebase import *
def make(g):
 folder=A/'grip/sharing/transfer'
 fine=read(folder/'close_0.27.json');coarse=read(folder/'close_0.34.json')
 g.page('transfer','F','夾持 100 g 時，四根傳動柱能分擔多少','F61 的 4 根傳動柱可能先後接觸。這裡另作假設，讓舵盤端面分擔一部分扭矩，再看柱根結果。我們尚未量到真實的端面分攤。','03_analysis/grip/sharing/transfer/    /    src/transfer.py    /    src/sharing.py    /    03_analysis/flat/report.json')
 w=370;x=L+w+24;rw=R-x
 g.h(L,113,'端面傳力的兩個假想範圍',w,ink,12.4)
 g.h(x,113,'柱根倍率隨接觸順序變動',rw,ink,12.4)
 a=L+82;b=223
 for v,color in [(8.825,'D5E2E5'),(5.5,'76C6B5'),(3.3,sea),(2.1,'D5E2E5'),(1.675,white)]:
  g.dot(a,b,8.5*v,color)
 for j in range(4):
  theta=j*math.pi/2.;xo=math.cos(theta);yo=math.sin(theta)
  g.dot(a+59.5*xo,b+59.5*yo,9.55,vio)
  g.text(a+59.5*xo,b+59.5*yo-5.8,str(j+1),9.8,white,'MB','c')
 xx=L+175
 for j,(col,s,t) in enumerate([(vio,'傳動柱    Ø2.25 mm','柱心半徑 7 mm'),(sea,'小環    R2.1 到 3.3','靠中心的接觸帶'),('49A28D','大環    R2.1 到 5.5','包含深綠與淺綠兩區')]):
  y=153+51.5*j
  g.dot(xx+4,y+6,4.,col)
  g.text(xx+15,y,s,10.35,ink,'JB',maxw=w-190)
  g.text(xx+15,y+17,t,9.95,mut,'J')
 g.para(L,317,w,'P02 平桌閉合，所需扭矩約 %.2f N·mm。指定端面傳力比例後，以環帶切向力平衡部分扭矩，剩餘部分由四個孔的單側接觸求解。'%fine['torque_Nmm'],10.4,16,limit=4)
 g.para(L,392,w,'0.27、0.34 mm 兩套網格共 %s 筆。每套各看兩種環帶、9 個分攤比例、9 個齒位與 199 組間隙。端面分攤為零時，重現原本的四柱解。'%format(fine['rows']+coarse['rows'],','),10.35,16,limit=4)
 def get(z,i,d):return next(q for q in z['cases'][9+i]['by_gap'] if q['gap_um']==d)['factor']
 rows=[]
 for i in range(7):
  v=fine['cases'][9+i]
  rows.append([f"{100*v['fraction']:g}%"]+[f'{get(fine,i,d):.3f}' for d in (0,3,8)]+[f"{v['arbitrary_split']['lug']:.3f}"])
 g.table(x,143,[81,70,70,70,rw-291],['端面分攤','0 µm','3 µm','8 µm','任意分配'],rows,21.4,10.1,'rrrrr',range(5),[0,4])
 g.para(x,332,rw,'表中採大環、0.27 mm 網格，取九個齒位及所有指定接觸順序中的最小倍率。末欄為剩餘扭矩可任意分配給四柱時的保守下界。小於 1 即超過模型的應力篩選值。',10.1,15.3,limit=4)
 g.para(x,400,rw,'以 8 µm 的假設情境為例，即使端面分走一半，柱根倍率也只有 %.3f。此差距表示分攤對接觸先後敏感，並非要求印表機控制到微米。'%get(fine,4,8),10.15,15.6,rus,True,limit=4)
 g.band(L,463,B,76,'這張表不能用來調整中心螺絲','端面摩擦、鎖固預壓、蠕變、牙深及疲勞都沒有實測。不要增加鎖緊力或伺服電流補償。斷電試件 S90 沒有中心螺絲，先用它觀察異常，再依正式件的空載、50 g、100 g 驗收表確認。','warn',10.1)
 g.see('witness',R-12,471,'看斷電試件')
