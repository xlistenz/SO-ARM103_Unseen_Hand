"""Supplementary wire, flexure mesh and support checks."""
from guidebase import *
snap=A/'snap_fitted'
wires=M/'routes/independent'
def fit(g):
 g.page('tabstudy','E','扣舌反力隨網格尺寸變化','以相同延伸蓋形狀、放置方向及開扣方式，配對比較 0.21 和 0.16 mm 兩種側向位移。這頁的 H 與 J 是扣量代號。','03_analysis/snap_fitted/    /    src/snap_all.py    /    src/extended_qa.py')
 allk=[q['key']for q in read(snap/'covers.json')['rows']]
 chosen=['F04','F22','F43','F52']
 runs=[]
 for h in [.62,.44,.32,.24]:
  pairs=[]
  for key in (chosen if h==.24 else allk):
   a,b=[read(snap/(x+key+'_'+str(h)+'.json'))for x in 'HJ']
   pairs.append((key,a,b,100*(1-b['mean_tab_N']/a['mean_tab_N'])))
  runs.append((h,pairs))
 vals=[]
 for h,rows in runs:
  r=[i[3]for i in rows]
  vals.append([short(h),str(len(rows)),short(np.mean([i[1]['mean_tab_N']for i in rows])),short(np.mean([i[2]['mean_tab_N']for i in rows])),fn(np.mean(r))+'%',fn(min(r))+' - '+fn(max(r))+'%',short(max(max(a['peak_patch_util'],b['peak_patch_util'])for k,a,b,d in rows)),short(max(max(a['peak_unaveraged'],b['peak_unaveraged'])for k,a,b,d in rows))])
 g.h(L,116,'76 組配對，152 次位移載入',B,ink,13)
 g.table(L,144,[84,65,99,99,95,118,107,B-667],['網格 mm','配對數','H 每舌 N','J 每舌 N','平均降幅','降幅範圍','區域最高','單元最高'],vals,22.5,10,'cccccccc',range(8))
 g.para(L,267,B,'每舌反力先按各蓋的扣舌數取平均，再對蓋件等權平均。降幅先在同一蓋內計算。區域值採半徑 0.55 mm，單元值未平均。兩者皆以 1 為篩選界線。',10.1,15,mut,limit=2)
 w=374;x=L+w+24
 g.h(L,314,'只比較四片有最細網格的蓋',w,ink,12.4)
 data=[]
 for n in chosen:
  ds=[]
  for h,r in runs:
   pair=next(t for t in r if t[0]==n);ds.append(fn(pair[3])+'%')
  data.append([n]+ds)
 g.table(L,341,[60,76,76,78,w-290],['件號','0.62','0.44','0.32','0.24'],data,22,10.5,'ccccc',range(5))
 g.para(L,462,w,'網格越細，扣舌及角落的局部應力分布越敏感。請勿把某一組的百分比當成實際按壓減力保證。',10.25,15.8,body,limit=4)
 g.fact(x,313,R-x,'一致的趨勢與仍有的風險','所有配對中，較淺扣量的平均每舌反力都較低。單元尖峰仍可能超過篩選值，局部平均值較小。線彈性分析未加入黏滑、白化或反覆拆裝疲勞。',10.35,sea)
 g.fact(x,414,R-x,'用實物選扣量','分別用綠色及紅色料試扣，先試標準蓋。過緊才試 VJ 短樣，通過後再試同編號 J016。鬆脫或出現裂痕時，停用並重校。',10.35,rus)
 g.see('latchforce',R,524,'各蓋的反力與應力')
def wire_envelope(g):
 g.page('independent','E','逐一檢查通過初篩的 11,366 個姿態','同一組線路用另一種幾何演算法複查。這裡的線體間隙含名義線徑，並另扣除弦線近似誤差。','02_mechanism/routes/independent/    /    src/clear_bank.py    /    02_mechanism/lift_F43.csv')
 a,b=[read(wires/(k+'.json'))for k in 'LF']
 g.stats(L,113,B,[('主動臂取樣',f"{a['poses']:,}"),('從動臂取樣',f"{b['poses']:,}"),('交叉驗算',str(a['FCL_count']+b['FCL_count'])+' 組'),('最近的線段','45b',rus)],54)
 left=375;x=L+left+24
 g.fig('!06_design/colors/J_L1.png',L,183,left,270,rad=6,cover=True)
 g.caption(L,459,left,'主動臂背側的綠色護蓋。腕彎處保留可滑動的線弧。')
 g.h(x,183,'接近馬達的 45b 段，兩臂都要看',R-x,ink,12.6)
 rows=[]
 for v in [a,b]:
  q=v['closest']
  rows.append([v['arm'],str(q[2]),q[3],fnum(q[1],4),f"{v['segment_count']:,}"])
 g.table(x,213,[34,58,65,88,R-x-245],['臂','線段','鄰件','間隙 mm','線段總數'],rows,23.7,10.4,'ccccr',range(5))
 g.fact(x,303,R-x,'怎麼讀這兩個數字','從通過初篩的姿勢逐段求線體到實體三角面的最近距離。避開相鄰連接段和共用插座出口。兩個最小值都接近半毫米，列印、裝配與線材的偏差都可能吃掉這個餘量。',10.2,sea)
 g.fact(x,415,R-x,'先確認實際線束','握住接頭本體，不拉導線。斷電後緩慢通過腕部兩端，觀察外皮有無壓痕、弧線拉直或頂蓋。接觸、跳蓋或繃緊時先重排。',10.2,rus)
 g.see('wristcap',L+left,514,'腕蓋的退蓋方向')
def series(g):
 g.page('wiretime','E','取放途中，線束離實體還有多遠','兩臂同步重播。每條路徑每秒取樣 100 次，逐格檢查線與非相鄰線段、連桿及延伸蓋。從動臂另查物件與對應的環境模型。','02_mechanism/routes/independent/paths/    /    src/clear_series.py    /    src/extra_checks.py')
 F,Ld=[read(wires/'paths'/(a+'.json'))for a in 'FL']
 rows=[]
 for k,x in F['cases'].items():
  y=Ld['cases'][k]
  rows.append((k,f"{x['frames']:,}",fnum(y['all']['body'][0],4),fnum(x['all']['body'][0],4),fnum(y['loaded']['body'][0],4),fnum(x['loaded']['body'][0],4),x['all']['body'][1],x['all']['body'][2]))
 g.table(L,112,[143,70,94,94,93,93,89,B-676],['路徑代碼','影格／臂','主臂 mm','從臂 mm','主臂同步','從臂帶載','從臂線段','從臂鄰件'],rows,18.7,10.3,'lrrrrrcc',range(8),[0,1])
 g.para(L,401,B,'共 42,734 對同步影格，兩臂合計 85,468 次取樣。中間兩個同步與帶載欄只看夾住物件的時段。主臂依示教路徑跟隨，未在主臂加掛物件。最小值出現在平桌近距情境。',10.2,15.2,body,limit=3)
 g.band(L,456,B,78,'不要把取樣結果當作連續運動許可','折線段上的距離連續求解，時間則每 0.01 秒離散取樣。報告上限為線與實體 0.9 mm、非相鄰線對 3 mm、從臂外物 6 mm。線對與外物均達報告上限。仍須驗證線長、彎曲半徑、裝配公差與兩次取樣之間的動作。','warn',10.1)
def support(g):
 g.page('supportview','E','清理線槽和鏤空枝條背面的支撐','開啟分色、試片、備用蓋及四個配套專案的實際切片。共 143 件，其中 90 件有支撐。標記指出建議先檢查的地方。','Supports.html    /    05_bambu/colors/support/release.csv    /    05_bambu/support/extra_0.28.json    /    src/j_support.py')
 data=read(P/'colors/support/release.json');fine=read(P/'support/extra_0.28.json')
 w=390;x=L+w+22;rw=R-x
 g.h(L,117,'以可轉彎探針靠近支撐中心線',w,ink,12.5)
 rows=[]
 for k in ['L02','F02','F20','F30','L50','L51']:
  a,b=[m[k]['profile']for m in (data,fine)]
  def p(d,key):return pct(d[key]['clear_fraction'],2)
  rows.append((k,p(a,'axis_1.68'),p(a,'flex_1.68'),p(b,'flex_1.68'),p(b,'flex_3.0')))
 g.table(L,149,[53,82,86,85,w-306],['件號','直線','轉彎','細格轉彎','細格 Ø3'],rows,22.3,9.65,'ccccc',range(5),[0,1])
 g.para(L,316,w,'以支撐路徑長度加權。除最後一欄外，探針直徑為 1.68 mm。分色檔採 0.42 mm 格距，對照用的基準盤細格為 0.28 mm。直線僅測六個軸向，轉彎採連通空間。',10.3,15.6,body,limit=4)
 g.fact(L,391,w,'在 Supports.html 中檢視','選擇件號後切至俯視，向下拖動剖切高度。粉紅點是狹窄處，青色點表示需要轉彎。先看 L02、F02 控制板座，再看雙臂大窗內側及線槽入口。',10.3,sea)
 g.h(x,117,'分色檔的支撐要看當次預覽',rw,ink,12.5)
 g.fig('!06_design/colors/J_F1.png',x,147,rw,215,rad=6,cover=False)
 g.para(x,377,rw,'支撐路徑取樣約 468 萬點。以不計直徑的路徑測試時，所有取樣點均與外部相通。這無法表示工具柄可以通過，也未計支撐材料本身、黏著或折斷風險。',10.25,15.5,body,limit=5)
 g.para(x,459,rw,'初次拆除請先試 Q19 至 Q21，支撐分小段去除。檢查卡舌、接觸面和過線處，再放入真線。',10.35,15.4,rus,True,limit=4)
 g.see('process',R,523,'回到 PETG 設定')
def make(g):
 fit(g);wire_envelope(g);series(g);support(g)
