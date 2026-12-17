"""Independent checks for the single-spool J edition."""
from guidebase import *
def make(g):
 z=read(P/'colors/reslice_colors.json')
 d=read(P/'colors/index.json')
 a=z['summary'];h=z['height_check']
 g.page('huesaudit','I','兩次重切，逐件比對分色檔','用 Bambu Studio 另存可編輯的 3MF，再從不含原網格的目錄重開切片。第二次把檔案搬到含中文與空白的獨立路徑，重新執行切片。','05_bambu/colors/reslice_colors.json    /    src/reslice_colors.py    /    src/compare_heights.py')
 g.stats(L,112,B,[('分色檔與試片','7 檔    16 盤'),('相同本體高度序列',str(h['identical_object_schedules'])+' 件'),('每盤最大料差',fnum(a['worst_delta_g'],4)+' g'),('每盤最大時差',short(a['worst_delta_s'])+' s')],54)
 tab=[]
 for r in [e for v in d.values()for e in v['items']]:
  c=r['check'];p=z['projects'][r['code']]['plates']
  tab.append([r['code'],c['objects'],c['plates'],c['process_overrides_checked'],c['modifier_volumes'],f"{r['components']:,}",f"{sum(q['layers']for q in p):,}",r['sha256'][:16]])
 g.table(L,182,[67,66,66,98,81,107,104,B-589],['檔案','件數','盤數','覆寫值','修改器','層內區域','重切變層','SHA-256 前 16 碼'],tab,20.5,10.1,'cccccrrc',range(8),range(4))
 g.para(L,359,B,'LP 紫、LG 綠、FO 橘、FR 紅。Q 為試片，JLG 與 JFR 為備用扣蓋。七檔均核對 580 項來源設定。正式 56 件有 974 項逐件覆寫和 9 個局部修改器。31,545 個層內區域均有接觸，未發現懸空起印。',10.1,15.3,limit=3)
 w=(B-23)/2
 g.fact(L,421,w,'為什麼兩次盤面高度數不同','紫底座盤含支撐的變層數從 1,185 變為 1,187，橘底座從 1,188 變為 1,189。排除支撐、外緣與設備動作，108 件本體的特徵高度序列全部一致。擠出路徑仍可能不同。',10.15,sea)
 g.fact(L+w+23,421,w,'檔案可以驗證的範圍','兩次切片均無警告、換料或快取物件。模型高度、盤位、顏色與名稱已核對。列印前仍需確認當地軟體的印表機、料卷及預覽，尤其是支撐接觸面與薄枝。',10.15,rus)
 g.see('plates',R,528,'回到四色完整清單')
 loads(g)
def loads(g):
 g.page('colourloads','I','換成四色分盤後，再以切片質量檢查力矩','將零件的用料、重心與轉動慣量換回各自關節座標。以相同的硬體與運動重算，扣除支撐及外緣。各欄均為含預留量的最大關節力矩，單位 N·m。','03_analysis/colours/reconciliation.json    /    03_analysis/colours/torque.csv    /    src/hue_loads.py')
 src=A/'colours';a=read(src/'reconciliation.json');rows=csvread(src/'torque.csv')
 g.stats(L,110,B,[('主臂裝機塑膠估重',short(a['arms']['L']['standard']['net_plastic_g'])+' g'),('從臂裝機塑膠估重',short(a['arms']['F']['standard']['net_plastic_g'])+' g'),('標準力矩通過','18 / 18'),('加相機情境通過','8 / 18',rus)],50)
 x=L+495
 def value(s):
  z=float(s);return '%.4f'%z+(' *' if z>a['rated_Nm'] else '')
 records=[]
 for p in rows:
  records.append([p['case'],p['item'],value(p['standard']),value(p['plus_5pct_plastic']),value(p['camera'])])
 g.table(L,177,[123,65,87,93,101],['路徑','試物','標準','塑膠 +5%','加相機'],records,17.85,9.9,'lcrrr',range(5),[0,10,11])
 g.h(x,178,'只改一個條件再重算',R-x,ink,12.7)
 g.para(x,206,R-x,'星號表示超過 C018 約 0.981 N·m 的額定參考。B1、B2 的切片估重為 49.52、104.34 g，實際測試前要再秤重。',10.4,15.7,limit=5)
 g.para(x,285,R-x,'塑膠加重欄僅把塑膠件的質量及慣量增加 5%，其中兩例超限。相機欄另從標準件加 30 g 相機和 15 g 線，十例超限。預留空槽不計入相機本體重量。',10.4,15.7,limit=6)
 g.para(x,385,R-x,'標準分色版與基準版的 18 例峰值差均小於 0.0001 N·m。這是在相同材料參數下的切片估算。顏料、濕度與實際出料都會影響重量。',10.4,15.7,limit=6)
 g.para(x,473,R-x,'先做平桌 160 mm、無相機的近距測試。力矩通過仍需確認柱件、夾持與溫升。',10.3,15.7,rus,True,limit=4)
 g.see('testing',R,528,'依序測試')
