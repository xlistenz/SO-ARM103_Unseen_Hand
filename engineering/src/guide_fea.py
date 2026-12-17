"""Chapter F. Optimisation, reconstructed solids and second-pass FEM."""
from guidebase import *
NAMES={'F_upper':'F20　從動上臂','F_fore':'F30　從動前臂','L_upper':'L20　主動上臂','L_fore':'L30　主動前臂'}
GOAL={'F':'VV','L':'WV'}
ARM={'F':'從動臂','L':'主動臂'}
colors={'F':sea,'L':vio}
SC={'F':{'straight_100':'全伸 100 g　超額','pickup_100':'下取　R175 Z15','low_100':'低姿彎肘','offset_100':'重心側偏 40 mm','side_stop_100':'側向 1.5 m/s²','roll_disturbance':'附加扭矩 150 N·mm'},'L':{'teach_down':'全伸下壓 8 N　超載','teach_side':'側向推 4 N','raise':'上抬 6 N','trigger':'扳機 5 N + 130 N·mm','roll_disturbance':'附加扭矩 220 N·mm','side_stop':'側移與煞停'}}
def mix(c,d,v):
 return ''.join('%02x'%round(int(c[i:i+2],16)*(1-v)+int(d[i:i+2],16)*v) for i in (0,2,4))
def density(g,name,x,y,w,h):
 f=np.load(A/'simp'/(name+'_E.npz'));mask=f['mask'];r=f['rho'];fixed=mask.copy();fixed[mask]=f['protected']
 m,n=r.shape;dx=min((w-1)/m,(h-1)/n);x+=(w-m*dx)/2;y+=(h-n*dx)/2
 col=colors[name[0]]
 for i,j in zip(*np.where(mask)):
  c=gold if fixed[i,j] else mix('E6ECEF',col,r[i,j])
  g.rect(x+i*dx,y+(n-1-j)*dx,dx+.22,dx+.22,c)
def chart(g,x,y,w,h,xticks,yticks,xt,yt):
 x+=35;w-=49;h-=43;y+=18
 X=lambda v:x+w*(v-xticks[0])/(xticks[-1]-xticks[0])
 Y=lambda v:y+h*(1-(v-yticks[0])/(yticks[-1]-yticks[0]))
 g.text(x-18,y-17,yt,8.8,mut,'JB')
 for a in yticks:
  yy=Y(a);g.text(x-6,yy-4,str(a),8.6,mut,'M','r')
  g.line(x,yy,x+w,yy,edge,.57)
 for a in xticks:
  xx=X(a);g.text(xx,y+h+5,str(a),8.4,mut,'M','c')
  g.line(xx,y,xx,y+h,edge,.42)
 g.text(x+w*.5,y+h+15,xt,8.6,mut,'JB','c')
 return X,Y
def designs(g):
 db={k.stem:read(k) for k in (A/'volume').glob('[LF]_*.json')}
 assert len(db)==16
 g.page('topology','F','把材料留在樹枝匯合的位置','四段臂分別解三維密度場。保留接合端和線槽下的承力帶，讓內外層支枝彼此匯合。圖中顯示重建後的實物幾何。','06_design/Topology.html    /    03_analysis/volume/    /    src/volume_opt.py    /    src/sapwood.py')
 g.fig('H_high',L,113,B,246,faint,6,cover=False)
 g.stats(L,376,B,[('獨立設計域','4 段'),('每段比較','4 案'),('每案載荷','5 組'),('總迭代次數',f"{sum(x['steps'] for x in db.values()):,}")],59)
 g.para(L,452,B,'以 SIMP 法最小化五種載荷的加權相對柔度。變數可沿長度、寬度與厚度獨立變動。密度只引導主枝走向、節點偏移與粗細，實際孔形、圓角與拆裝空間另以曲面重建。',10.5,16.4)
 g.para(L,501,B,'本章分開列出最佳化、重建後的外觀，以及套用 Bambu 擠出路徑後的強度。握把、扳機、夾指和接頭採幾何設計與局部驗算。',10.2,16,sea,True)
 g.page('simp_loads','F','五種方向，分開看載荷與手勢','每段在局部 x = 49.8 mm 端固定，另一端以分布力施加合力和合矩。座標為長向 x、橫向 z、厚度 h。表內是尋找材料路徑的設計工況。','src/simp.py    /    src/volume_opt.py    /    03_analysis/volume/*_C.json')
 labels={'F':['前伸帶物','向下拿取','偏心腕載','橫向煞停','收肘'], 'L':['帶動主臂','左右移動','指部操作','回位','旋轉手腕']}
 for n,a in enumerate('LF'):
  y=115+207*n;g.h(L,y,ARM[a]+'    /    分項比重與局部向量',B,colors[a],12.1)
  def vec(q):return '  '.join('%g'%v for v in q)
  up=list(db[a+'_upper_C']['cases'].values());fore=list(db[a+'_fore_C']['cases'].values())
  rows=[(lab,pct(w,0),vec(q[:3]),vec(q[3:]),vec(u[:3]),vec(u[3:]))for lab,(w,q),(w2,u)in zip(labels[a],up,fore)]
  g.table(L,y+25,[115,62,144,151,136,B-608],['設計工況','比重','上臂 N','上臂 N·mm','前臂 N','前臂 N·mm'],rows,22.4,9.9,'lcrrrr',(1,2,3,4,5),[0])
  g.para(L,y+168,B,['握把的手力與力矩都會穿過腕部，特別看左右移動和旋轉時翼側的材料。','每項以同網格實心模型的柔度歸一。這些數值不能用來設定單顆馬達的電流或夾力。'][n],10.2,15)
 g.page('profile3d','F','從同一段臂的內層看到外層','由左至右是 C 案 15 層中的第 2、5、8、11、14 層。色深表示材料密度高，金色為強制保留區。白色在設計域之外。','06_design/Topology.html    /    03_analysis/volume/*_C.npz    /    src/volume_opt.py')
 cell=(B-105)/5
 for j,(key,title) in enumerate(NAMES.items()):
  y=113+98*j
  f=np.load(A/'volume'/(key+'_C.npz'))
  m=f['mask'];locked=m.copy();locked[m]=f['locked']
  g.h(L,y+23,title[:3],82,colors[key[0]],14.5)
  g.text(L,y+46,title[4:],10.1,mut,'JB')
  dx=3.24
  for n,k in enumerate((1,4,7,10,13)):
   x=L+95+cell*n
   g.rect(x-5,y-1,120.7,94.5,white,3,edge)
   for u,v in zip(*np.where(m[:,:,k])):
    c=gold if locked[u,v,k] else mix('ECF0F2',colors[key[0]],f['rho'][u,v,k])
    g.rect(x+u*dx,y+1+(27-v)*dx,dx+.21,dx+.21,c)
 g.para(L,515,B,'兩端在左右，線槽沿橫向邊緣。這是物理密度網格。列印層高、填充率和牆數請看 B 章。',10.2,15.2,mut)
 g.page('conv','F','十六個解的收斂與核對','A、B 的允許厚度上限為 27.6 mm，C、D 為 35.4 mm。各自保留伺服、線槽和鎖點。相對柔度只能在相同網格、邊界及工況下作直接比較。','03_analysis/volume/*.csv    /    03_analysis/volume/*.json    /    src/volume_opt.py')
 rows=[]
 for part in NAMES:
  for s in 'ABCD':
   r=db[part+'_'+s];rows.append((NAMES[part][:3],s,pct(r['vol']),short(r['filter_mm']),f"{r['hexes']:,}",f"{r['independent']:,}",str(r['steps']),fnum(r['weighted_normalized_J'],3),f"{r['finite_difference']['maxrel']:.2e}"))
 g.table(L,111,[71,61,81,83,91,93,77,104,B-661],['件號','案','體積率','濾徑 mm','六面體','自由密度','迭代','相對柔度','梯度相對誤差'],rows,18.3,9.7,'ccrrrrrrr',range(9),[2,6,10,14])
 g.para(L,442,B,'濾徑取密度濾波半徑。材料 E = 1,300 MPa，泊松比 0.35。懲罰指數從 1.35 增至 3，投影係數逐段升到 5。保留區計入體積。',10.15,15.4)
 g.para(L,484,B,'最近九次相對目標波動小於 0.045%，最大變數改變小於 0.015。右列用有限差分抽驗梯度，不能證明全域最優。C 案提供較深的分層空間，同時保留足夠的主枝截面。',10.2,15.7,sea,True)
 g.page('iteration','F','收斂曲線與重建方法','每條線表示一次完整求解。早期上升包括懲罰指數與投影係數改變，不能把各階段的值當成同一個結構的變形。','03_analysis/volume/*.csv    /    src/grove.py    /    src/sapwood.py    /    src/finish.py')
 colors0=[sea,vio,org,blue]
 w=(B-18)/2
 for j,(part,lab) in enumerate(NAMES.items()):
  x=L+j%2*(w+18);y=113+j//2*160
  q=[csvread(A/'volume'/(part+'_'+k+'.csv'))for k in 'ABCD']
  top=max(4,math.ceil(max(float(t['normalised_J'])for line in q for t in line)))
  X,Y=chart(g,x,y,w,149,[0,55,110,165,220],list(range(1,top+1)),'迭代次數',lab+'    /    相對柔度')
  for color,line in zip(colors0,q):
   g.poly([(X(int(r['iteration'])),Y(float(r['normalised_J'])))for r in line],stroke=color,sw=1.15,close=False)
  for i,c in enumerate(colors0):
   xx=x+w-139+32*i;g.line(xx,y+6,xx+12,y+6,c,1.5);g.text(xx+15,y+1,'ABCD'[i],8.7,c,'MB')
 g.band(L,442,B,89,'從密度到零件','取 C 案局部密度及其鄰近分布，調整分岔控制點與主枝腰部。每支長臂的 96 段枝條經細分曲面重建，再與螺孔、叉耳和連續線槽結合。造型對照頁的 A 與 B 表示外形試作，代號與密度試算各自獨立。','info',10.4)
def form(g):
 g.page('solids','F','從單排孔洞到錯層分枝','以下是外觀選型時的同視角試作，當時使用短線蓋。採用多層交會的方向，再依線路、夾爪、干涉及切片結果調整。裝配請以 E 章延伸蓋為準。','04_cad/comparison/index.html    /    04_cad/comparison/compare.png    /    src/finish.py')
 ww=(B-79)/3
 for j,lab in enumerate(['v01 參照','試作 A    主枝清楚','試作 B    跨面交會']):
  g.text(L+63+ww*(j+.5),113,lab,11,ink,'JB','c')
 for i,id in enumerate(['L20','F30','L51','L60','F62R']):
  y=139+i*78.5
  g.text(L+3,y+28,id,11.1,{'L':vio,'F':sea}[id[0]] if id!='F62R' else rus,'MB')
  for j,comp in enumerate(['01','A','B']):
   g.fig('!04_cad/comparison/'+id+'_'+comp+'_angle.png',L+63+ww*j,y,ww-5,73,'F7F8F8',5,pad=1)
 g.page('pareto','F','開口面積與分岔要一起看','單件欄在固定區域量透空。裝配另放入鄰件、線身及延伸蓋。表中 Y 數是投影骨架上可辨識的分岔群，斜看可能與正面不同。','06_design/projection/summary.csv    /    06_design/projection/    /    src/silhouette.py')
 pr=csvread('06_design/projection/summary.csv')
 def query(id,ver='v02',angle='0',mode='part'):
  return next(z for z in pr if z['part']==id and z['version']==ver and z['projection_deg']==angle and z['mode']==mode)
 def ratio(r):return fnum(r['background_pct'],1)+'%'
 rows=[]
 for id in ['L20','L30','F20','F30','L51','L60','F62L','F62R','F60']:
  p=query(id);old=query(id,'v01')
  tail=['—']*4
  if id[1:] in ['20','30']:
   a,b,c=[query(id,angle=u,mode=v) for u,v in [('0','uncovered'),('0','closed'),('34','closed')]]
   tail=[ratio(a),ratio(b),ratio(c),c['junctions']]
  rows.append([id,ratio(old),ratio(p),p['junctions'],*tail])
 g.table(L,111,[76,97,114,76,111,110,110,B-694],['件號','v01 單件','本版單件','單件 Y','裝線未蓋','裝線蓋後','裝蓋斜 34°','斜面 Y'],rows,21.4,9.7,'crrrrrrr',(0,1,2,3,4,5,6,7),[0,2,5,7])
 for i,(f,cap)in enumerate([('F20_v01_part','v01    單件'),('F20_v02_part','新版    單件'),('F20_v02_closed','新版    裝蓋'),('F20_oblique_v02_closed','新版    斜看')]):
  w=(B-21)*.25;x=L+i*(w+7)
  g.fig('!06_design/projection/'+f+'.png',x,342,w,112,faint,4,pad=3);g.caption(x,460,w,cap)
 g.para(L,489,B,'F20 的淺綠區是穿透背景。新上臂增加交會枝，正面單件可見背景反而減少，斜面仍見不同深度。握把和夾指保留手指接觸面、滑孔與指腹，L60 扣除原本的指環和螺孔。',10.15,15.3)
 g.page('sections3D','F','十二道切面，確認線槽留在外側','彩色面積為臂件實體。長向取四分之一、中央和四分之三。黑色為線蓋，橘色為 BUS，藍色為相機槽內的預留線。','06_design/sections/sections.csv    /    06_design/sections/sections.png    /    03_analysis/throats/')
 w=462;x=L+w+19;rw=R-x
 g.fig('!06_design/sections/sections.png',L,119,w,374,'F8F7F4',4,pad=3)
 rows=[]
 for k in ['L20','L30','F20','F30','L51','F62R','F60','L00','L10']:
  d=read(A/'throats'/(k+'.json'));rows.append((k,fnum(d['minimum_mm'],3),str(d['stations'])))
 g.table(x,117,[65,111,rw-176],['件號','最窄分枝 mm','測站'],rows,22.4,9.65,'crr',(0,1,2),[3,5])
 g.para(x,363,rw,'沿設計主線取法向截面，每站用 96 個方向找邊界。表列採樣中最小有效跨度。左右指為同一實體翻轉。',10.2,15.6)
 g.para(x,435,rw,'扳機另查三個窗口，在 8 個平面取輪廓距離。最小 %.3f mm。此數字不能當作每處表皮厚度。'%read(A/'palm/L60_section.json')['minimum'],10.1,15.6,rus)
 g.para(L,509,B,'00C 的試片保留實際尺寸及擺向。先檢查接縫、懸垂背面、層間和窄頸，再用手檢查是否有尖邊。',10.4,15.8,sea,True)
 g.page('mass','F','蓋件增加重量，總重與肩矩卻往不同方向變化','各自採用 v01 與本版切片淨重。安裝估重含馬達、硬體和 BUS 線。不含相機、試片、桌夾、外接電源、物品或裝配工具。','03_analysis/comparison/editions.json    /    03_analysis/comparison/comparison.csv    /    03_analysis/mass_by_item.csv')
 d=read(A/'comparison/editions.json')
 rows=[]
 for a in 'LF':
  for ver in ['v01','v02H']:
   r=d[ver]['arm'][a];rows.append([ARM[a],ver]+[short(r[z]) for z in ['links','covers','printed','moving_printed','from_J5','total']])
 g.table(L,117,[71,68,102,85,121,121,99,B-667],['組別','版次','連桿 20+30','線蓋','全部 PETG','活動 PETG','J5 起算','安裝估重'],rows,25.5,10.3,'lcrrrrrr',(1,2,3,4,5,6,7),[1,3])
 g.para(L,259,B,'上表單位 g。活動欄扣除固定底座。J5 起算包含旋腕端到末端的五金及線材，與前幾欄有重疊。',10.1,15,mut)
 def change(k):return sum(d['v02H']['arm'][a][k]-d['v01']['arm'][a][k] for a in 'LF')
 delta=d['v02H']['moment_empty_Nm']-d['v01']['moment_empty_Nm']
 g.stats(L,299,B,[('線蓋合計','%+.2f g'%change('covers'),rus),('全部淨重變化','%+.2f g'%change('printed'),sea),('活動件 PETG','%+.2f g'%change('moving_printed'),rus),('從臂全伸肩矩','%+.3f N·m'%delta,rus)],63)
 w=(B-24)/2
 for i,(a,k,title) in enumerate([('L','teach_down','主臂    向下壓 8 N'),('F','pickup_100','從臂    R175 夾取 100 g')]):
  x=L+i*(w+24);g.h(x,389,title,w,colors[a],12.5)
  p,q=[d[v]['link_details'][a][k]for v in ['v01','v02H']]
  g.para(x,418,w,'兩段連桿導致的端點位移由 %.2f 降至 %.2f mm。最大應力處的單元倍數由 %.2f 變為 %.2f。'%(p['tip_mm'],q['tip_mm'],p['min_factor'],q['min_factor']),10.5,16)
 g.band(L,476,B,59,'','降低撓度仍可能增加局部應力。主臂下壓是失敗的超載案例。即使整機變輕，腕端與活動線蓋的重量仍會增加肩矩。','warn',10.1)
def mechanics(g):
 g.page('remesh','F','把切片路徑帶回有限元素模型','下列驗算針對四支完整連桿。近端驅動側以螺孔與座面固定，背盤允許繞軸轉動，遠端馬達殼的孔和耳座以剛體耦合。','src/fea.py    /    src/stiffness.py    /    03_analysis/fea/*_1.15_print.json    /    03_analysis/link_response_*.json')
 rows=[];det={a:read(A/('link_response_'+a+'.json')) for a in 'FL'}
 for p,n in NAMES.items():
  key=p+'_R2'
  r=read(A/'fea'/(key+'_1.15_print.json'))
  rows.append([n,short(r['mass_g']),pct(r['occupied']),f"{r['nodes']:,}",f"{r['elements']:,}",fnum(r['quality01'],3),f"{r['residual']:.1e}"])
 g.table(L,115,[145,88,120,98,108,108,B-667],['細網格 1.15 mm','淨重 g','實填體積比','節點','四面體','SICN 第 1 百分位','相對殘差'],rows,22.2,9.9,'lrrrrrr',(1,2,3,4,5,6))
 g.para(L,243,B,'每段擠出線按體積取樣，以 1.4 mm 高斯核估計局部實填率並校正至切片淨重。列印平面 E = 1,300 MPa，層向 E = 920 MPa，跨層剪切 G = 325 MPa。剛性乘上實填率的 1.6 次方。這組材料參數是設計假設，須以實際料卷試片校準。',10.5,16.8,limit=3)
 for i,a in enumerate('FL'):
  v=det[a];w=(B-20)/2;xx=L+i*(w+20)
  g.h(xx,298,ARM[a]+'　最大端點位移 mm',w,colors[a],12.7)
  rows=[]
  for z in ['3.0','2.0','1.5','1.15']:
   t=v['reference'][z]['peak'];s=v['sliced'][z]['peak']
   rows.append([z,fnum(t,3),fnum(s,3),pct(s/t-1)])
  g.table(xx,324,[91,86,95,w-272],['網格 mm','基準 T / T','v02H','改變'],rows,20.2,9.9,'crrr',(0,1,2,3),[3])
  g.para(xx,439,w,'在 1.5 mm 網格把指數從 1 調到 2，最大位移範圍為 '+short(v['sensitivity']['1.0']['peak'])+' 到 '+short(v['sensitivity']['2.0']['peak'])+' mm。',10,15.3,limit=2)
 g.band(L,485,B,53,'','T 為先前的厚壁基準。細化最後一步使 F、L 位移各增加約 2.8%、3.0%。尚未包含螺孔滑移、舵盤鬆動、齒隙或潛變。','warn',10.4)
 g.page('stress','F','局部受力與端點位移','以製作網格回算層內等效應力、層向正應力與層間剪應力，分別除以假設的 20、8、5.5 MPa，平方和開根號為利用率。','03_analysis/strength.csv    /    src/stress.py    /    src/stiffness.py    /    Engineering.html')
 data=csvread(A/'strength.csv');rows=[]
 for a in 'FL':
  for key,title in SC[a].items():
   records=[r for r in data if r['arm']==a and r['load']==key and r['mesh_mm']=='1.15']
   assert len(records)==2
   n=min(records,key=lambda v:float(v['min_point_factor']))
   rows.append([a,title,short(n['combined_TCP_mm']),short(min(float(r['min_point_factor']) for r in records)),short(min(float(r['local_patch_factor']) for r in records))]+[short(max(float(r[k]) for r in records)) for k in ('max_inplane_MPa','max_build_MPa','max_shear_MPa')])
 g.table(L,114,[36,192,98,85,86,92,92,B-681],['臂','工況','端點 mm','單元倍數','鄰域倍數','層內 MPa','層向 MPa','剪切 MPa'],rows,20.5,9.9,'clrrrrrr',(0,2,3,4,5,6,7),[1,9])
 g.para(L,397,B,'位移為兩段的平移與轉角傳至指尖中點或握把後再做向量合成。各應力欄列兩段最大值，峰值位置可不同。倍數為最大利用率的倒數，低於 1 即超過此設計篩檢值。鄰域以半徑 1.75 mm 按材料體積平均，與單元值並列。',10.4,16.7,limit=3)
 g.band(L,455,B,83,'超標的姿勢要排除','主臂下壓 8 N、側推 4 N 或未扶穩就外拉扳機時，均有局部單元超標。從臂全伸 100 g 上臂的單元倍數約 0.93，肩部扭矩也超額。以上皆為分析工況，不列為實用載重。','error',10.25)
def motioncheck(g):
 g.page('fields','F','逐幀檢查四支連桿的局部應力','表列每條 100 g 動作的最低單元倍數。從臂加入物重，主臂由手掌托住。依每個時間點的姿勢、外力和力矩回推，這裡採逐姿勢靜力分析。','03_analysis/motion_stress/    /    src/duty.py    /    src/response.py')
 keys=['F_upper','F_fore','L_upper','L_fore']
 docs={z:[read(A/'motion_stress'/(key+'_R2_'+z+'.json')) for key in keys]for z in ['1.15','1.5']}
 rows=[]
 for name,r in docs['1.15'][0]['cases'].items():
  vals=[d['cases'][name] for d in docs['1.15']]
  col=[d['cases'][name]['minimum_factor']for d in docs['1.5']]
  rows.append((name,f"{r['count']:,}",*[short(q['minimum_factor'])for q in vals],short(min(col)),fnum(r['max_combined_fine_deflection_mm'],3)))
 g.table(L,112,[126,80,75,75,78,78,128,B-640],['路徑','幀數','F20','F30','L20','L30','1.5 mm 最小倍數','從臂位移 mm'],rows,21.3,9.75,'lrrrrrrr',range(8),[0,1,7])
 g.para(L,368,B,'四欄主結果取 1.15 mm 網格。每秒 100 幀，用各單元的線性應力響應與正交分解上界排除不可能成為峰值的候選，再對其餘單元逐幀求最大值。平桌峰值另用直接應力恢復交叉核對。',10.2,15.9)
 g.band(L,431,B,96,'不要把倍數換算成允許負載','位移為從臂兩段變形傳到指尖的最大合成值。主臂用理想無摩擦定位軸，未額外拉動扳機。表內未計加減速慣性、熱、層間缺陷、裝配間隙、電機限制和物件滑移。馬達動態需求與取放限制另見 G 章。','warn',10.25)
 g.page('handbalance','F','同一個握姿，手掌施力方式會改變結果','固定姿勢為 J1 到 J5 分別 -50°、-16°、25°、54°、-24°，扳機角 42°。下表的整體負載指施加在握把參考點的外力與力矩。','03_analysis/motion_stress/L_upper_R2_1.15.json    /    03_analysis/motion_stress/L_fore_R2_1.15.json')
 def palm(i):return {r['case']:r for r in docs['1.15'][i]['palm'] if r['pose']=='trigger'}
 u,v=palm(2),palm(3)
 def one(k,lab):
  z=u[k];return (lab,short(z['mm']),short(z['minimum_factor']),short(v[k]['minimum_factor']))
 w=323;x=L+w+18;rw=R-x
 g.fig('handle',L,115,w,228,faint,4,pad=4)
 g.caption(L,352,w,'主臂握把支承重量，扳機用手指和掌心相向施力。')
 g.table(x,116,[194,82,75,rw-351],['模型中的額外負荷','合位移 mm','L20 倍數','L30 倍數'],[one(k,lab) for k,lab in [
 ('free','只有自重，未加掌力'),('balance','只施平衡掌力'),('balanced_couple','已托住，另加 130 N·mm'),('balance_plus_1N','已托住，外拉 1 N + 26 N·mm'),('balance_plus_2N','已托住，外拉 2 N + 52 N·mm'),('balance_plus_3N','已托住，外拉 3 N + 78 N·mm'),('balance_plus_4N','已托住，外拉 4 N + 104 N·mm'),('balanced_pull','已托住，外拉 5 N + 130 N·mm'),('unbalanced_force','僅外拉 5 N + 130 N·mm')]],23.8,9.4,'lrrr',(1,2,3),[1,7,8])
 g.para(L,389,B,'平衡掌力由 J1 至 J5 重力矩求最小加權解，採 60 mm 等效力臂。外拉的附加力沿世界 -X，附加力矩繞 +Y。只加力矩一列用來近似手指推、掌心反向抵消的情形。這些數值未量過人的施力。',10.25,15.6)
 g.band(L,462,B,74,'手感發澀就先查摩擦','切勿用握把撐起身體或硬拉卡住的關節。托住重量，縮小動作範圍。確認各軸、扳機與線束沒有阻力、干涉或卡住後再試。','warn',10.4)
def local(g):
 g.page('localhand','F','鏤空握把和扳機的局部驗算','拿出 L51 與 L60 的實際幾何，讀回切片材料分布。握把假設與 L50 面接合，扳機在舵盤接合面附近固定。數字是固定端理想化下的估計。','03_analysis/palm/    /    src/palm_local.py    /    05_bambu/process_by_part.csv')
 rows=[]
 for k,szs in [('L51',['1.35','1.0','0.9']),('L60',['0.92','0.68','0.54'])]:
  dd=[read(A/'palm'/(k+'_'+z+'.json')) for z in szs]
  for rr in zip(*(d['cases']for d in dd)):
   r=rr[-1]
   title={'lift':'向上 6 N','side_load':'側向 4 N','pull':'外拉 5 N','finger_plus':'指環正向 5 N','finger_minus':'指環反向 5 N','out_of_plane':'指環側向 2 N'}[r['load']]
   rows.append((k,title,*[fnum(q['peak_mm'],3)for q in rr],short(1./r['full']['raw_ratio']),short(1./r['full']['patch_ratio']),short(1./r['outside_2mm']['raw_ratio'])))
 g.table(L,116,[62,138,87,87,87,93,95,B-649],['件號','分開的施力','粗位移','中位移','細位移','細單元倍數','鄰域倍數','離固定面 2 mm'],rows,23.9,9.7,'clrrrrrr',(0,2,3,4,5,6,7),[0,3])
 g.para(L,298,B,'位移列各網格最大的位移，單位 mm。L51 三檔為 1.35、1.00、0.90 mm，L60 為 0.92、0.68、0.54 mm。鄰域半徑 1.25 mm。末欄只看距固定節點超過 2 mm 的單元，供辨識端部應力集中。',10.25,15.8)
 w=(B-18)/2
 for i,(label,pic,detail)in enumerate([('L51    接合條件','L51_v02_part','取距 L50 表面樣點 0.27 mm 內的表面節點。局部有細長單元。真實螺絲及滑槽可能比模型更鬆。'),('L60    指環根部','L60_v02_part','局部固定舵盤接面。最緊位置接近剛性約束，單元峰值對網格敏感。先檢查窗邊、座面、層紋和回彈。')]):
  x=L+i*(w+18);g.fig('!06_design/projection/'+pic+'.png',x,374,128,139,faint,5,pad=3)
  g.h(x+139,374,label,w-139,[vio,rus][i],11.7)
  g.para(x+139,402,w-139,detail,10.1,15.6)
 g.page('buckling','F','穩定性、材料與列印方向','線性特徵值估計已知載荷方向下的失穩倍率。未納入接觸滑移、幾何缺陷和材料非線性，因此不能當作實物安全係數。','03_analysis/elastic_stability.csv    /    03_analysis/stability/    /    src/elastic_stability.py')
 vals=csvread(A/'elastic_stability.csv')
 rows=[]
 for k in ['F_upper_R2','F_fore_R2','L_upper_R2','L_fore_R2']:
  group=[r for r in vals if r['model']==k];sel=[]
  for z in [3.,2.,1.5,1.15]:
   arr=[r for r in group if abs(float(r['mesh_mm'])-z)<.0001]
   if arr:
    rec=min(arr,key=lambda r:float(r['linear_multiplier_1']));sel.append(short(rec['linear_multiplier_1']))
   else:sel.append('—')
  lab=SC[k[0]].get(rec['load'],rec['load'])
  rows.append([k,*sel,lab,'%0.1e'%max(float(r['relative_residual'])for r in group)])
 g.table(L,117,[122,73,73,73,73,221,B-635],['連桿','3 mm','2 mm','1.5 mm','1.15 mm','細網格主導工況','最大相對殘差'],rows,26.5,9.8,'lrrrrlr',(0,1,2,3,4,6))
 g.para(L,268,B,'每格列該網格已求解工況中的最小正特徵值。粗網格作趨勢比對，細網格檢查最不利載荷。局部單元超標、齒輪接合與伺服扭矩會更早限制使用。',10.4,16.5)
 g.h(L,337,'試印時，優先找這三種跡象',B,ink,13.1)
 w=(B-34)/3
 for i,(title,s) in enumerate([('層線打開','沿最細分枝和根部逆光查看。跨層裂縫、白化或拆支撐時掉角，先停止，保留試片與當盤設定。'),('卡扣或安裝面失真','清理毛邊，用試座核對。卡扣回彈不完全、孔根裂開或舵盤被螺絲拉歪，應退回試配。'),('長時間下垂','同姿勢在 0、10、60 秒量指端位置。卸載後重測，若殘留變形或回差增加，分開查關節和列印件。')]):
  g.fact(L+i*(w+17),379,w,title,s,10.45,[vio,sea,rus][i])
 g.para(L,510,B,'實物尚未測試。在 Engineering.html 可查看各連桿局部熱點、位移及目前採用的載荷。',10.2,15.3,mut)
def make(g):
 for unit in (designs,form,mechanics,motioncheck,local):unit(g)
