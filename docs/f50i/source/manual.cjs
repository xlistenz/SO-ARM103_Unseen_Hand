const fs=require('fs'), path=require('path');
const root=process.env.CAM_OUT||path.resolve(__dirname,'..');
const source=path.join(root,'source'),styles=fs.readFileSync(path.join(__dirname,'manual.css'),'utf8');
const figs='../images/';
const pages=[];
const data=JSON.parse(fs.readFileSync(path.join(root,'verification','flexibility.json'),'utf8'));
function field(key,def){return data[key]||def}
const m=field('mast:0.68',data['mast:0.94']),b=field('blank:0.68',data['blank:0.94']);
const N=c=>c.cases['2_N'].mean_1N_displacement_mm;
const case68=N(m).toFixed(3),case94=N(data['mast:0.94']).toFixed(3);
function page(id,category,title,sub,body,css=''){
 let i=pages.length+1,z=String(i).padStart(2,'0');
 pages.push('<section class="page '+css+'" id="'+id+'"><header><span>UNSEEN HAND　 /　 SO-ARM103</span><em>'+category+'</em></header><h1>'+title+'</h1><p class="sub">'+sub+'</p>'+body+'<footer><span>F50I　•　B201　 /　從動臂相機一體座　　v01</span><strong>'+z+'　/　08</strong></footer></section>')
}
function image(k,cap='',style=''){
 return '<figure><img src="'+figs+k+'" alt="'+cap.replace(/<[^>]+>/g,'')+'" style="'+style+'">'+(cap?'<figcaption>'+cap+'</figcaption>':'')+'</figure>'
}
function pair(a,b,w='1fr 1fr',cls=''){return '<div class="pair '+cls+'" style="grid-template-columns:'+w+'">'+a+b+'</div>'}
function steps(rows,first=1){return '<div class="steps">'+rows.map(([x,y],i)=>'<div class="item"><span class="no">'+(i+first)+'</span><div><b>'+x+'</b><p>'+y+'</p></div></div>').join('')+'</div>'}
function call(t,s,good=false){return '<div class="callout '+(good?'ok':'')+'"><b>'+t+'</b>'+s+'</div>'}
function table(labels,rows,widths,cl=''){
 return '<table class="'+cl+'"><colgroup>'+widths.map(n=>'<col style="width:'+n+'%">').join('')+'</colgroup><thead><tr>'+labels.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
}
function summary(rows){return '<div class="summary">'+rows.map(([n,t])=>'<div><strong>'+n+'</strong><span>'+t+'</span></div>').join('')+'</div>'}
function box(t,b){return '<div class="box"><h3>'+t+'</h3><p>'+b+'</p></div>'}
function list(rows){return '<ul class="list">'+rows.map(s=>'<li>'+s+'</li>').join('')+'</ul>'}
page('intro','01　 /　 組裝手冊','<span>F50I</span>　腕部相機一體座','用一件橘色 PETG 零件換下原 F50。先裝回夾爪框，最後再裝相機。',
 '<img class="topimage" alt="B201 安裝在 F50I 上緣，朝向平行夾爪" src="'+figs+'hero_1800.png">'+
 summary([['1 件','替換原 F50'],['37°','固定俯角'],['38 × 38 mm','保留外框的相機板']])+
 pair(box('先核對實物','用第 2 頁的 1:1 圖卡量內孔，確認兩支雙母銅柱、螺絲和背面插頭均適用。'),box('只印一件','開啟 print 資料夾內的橘色 3MF。原 F52 線蓋和 F60 夾爪框沿用，不加裝 F70、F71 或 F72。'))+
 '<div class="callout ok"><b>新舊件如何分辨</b>拿掉相機後，斜面和馬達座仍是完整一件。四個背面凹座只選對角兩個使用，另一對可保持空白。</div><p class="bottom small"><strong>閱讀順序</strong>　02 尺寸　／　03 列印　／　04 銅柱　／　05 換件　／　06 走線與拆裝　／　07 結構　／　08 驗收</p>'+
 '<p class="small top3">本冊採用設計模型渲染圖。相機元件與接頭為外形示意，尚未以實機試裝。完整互動預覽請開啟同資料夾內的 <code>F50_B201_3D.html</code>。</p>','cover');
page('check','02　 /　 列印前檢查','先量內孔，再列印','A4 按實際大小 100% 輸出本頁。量過下方 50 mm 校正尺及 20 mm 方框後，才用它比對零件。',
 '<img class="gauge" src="'+figs+'01_Check_1to1.svg" alt="相機外框、孔距、槽形和銅柱實物尺寸">'+
 '<h2>看鏡頭正面，選左上和右下的內孔</h2>'+
 table(['量測位置','設計條件','實物核對方法'],[
  ['外框與板厚','38 × 38 × 1.5 mm','保留外框，避開最外側的小缺口與易折邊。'],
  ['內孔中心距','X、Y 各 27.8–29.2 mm','按正方形等距孔列設計。圖 A 以 28 mm 示範。'],
  ['螺絲通孔','M2.5 可自由通過','同徑兩孔可量外緣總距再減一個孔徑。'],
  ['銅柱與鏡頭','雙母柱 9 mm，鏡筒 Ø16','鏡筒由板正面向前 25 mm。檢查柱底沒有壓住元件。']
 ],[21,33,46],'table-tight')+
 call('孔距來自照片估計，仍要量實物','可先印 optional_fit 內的試裝片，約 4.2 g、53 分鐘。試裝片只供核對孔位、銅柱及插頭。若螺絲要硬推或柱腳碰到元件，請停下核對，勿擴鑽電路板。')+
 '<div class="box top4">實測記錄　　水平孔距 ______ mm　　垂直孔距 ______ mm　　板孔直徑 ______ mm</div><p class="micro top3">銅柱參考 <a href="https://docs.waveshare.com/UPS-HAT-E/Resources-And-Documents">Waveshare UPS HAT (E) 官方組立模型</a>。電源板外形與 Ø3 安裝孔不能決定 B201 孔距或銅柱螺紋。</p>');
page('print','03　 /　 BAMBU STUDIO','背面貼板，整件列印','開啟 <code>F50I_Orange_B201_X1C_PETG.3mf</code> 並保留擺向。下圖依專案重新切片後的路徑繪製，橘色為本體，綠色為支撐。',
 image('04_Paths.png','<em>221 層</em>　／　相機固定面朝上，螺絲頭的四處凹座朝熱床。斜起的腕部由支撐托住。')+
 '<h2>已儲存的單色設定</h2>'+
 table(['項目','本專案設定','用途或注意事項'],[
 ['設備','X1 Carbon · 0.4 mm','紋理 PEI 板，橘色 Generic PETG。'],
 ['溫度','噴嘴 255 °C，熱床 70 °C','按實際線材與已校正的流量設定核對。'],
 ['層與外牆','首層 0.20，其餘 0.16 mm','5 道牆，頂面和底面各 7 層。'],
 ['內部與速度','30% Gyroid，外牆 34 mm/s','內牆 55，橋接 17 mm/s。'],
 ['一般支撐','自動貼合，閾值 38°','頂部間距 0.24，側距 0.40 mm。'],
 ['接觸面','頂部介面 3 層，外圈裙邊 4 mm','保留小面積懸空區的支撐。'],
 ['切片估計','約 3 小時 37 分，整盤 20.8 g','本體約 16.4 g。實際用時依機況而異。']
 ],[19,39,42])+
 call('冷卻後清除四個凹座及腕部支撐','由外向內移除，避免扳動細肋。清理四個凹座、長槽與 F52 導槽。先單獨試穿腕部四孔 M3、F6 四孔 PA2，尤其注意螺絲頭底面有無殘料。勿靠鎖緊硬拉入座。')+
 '<div class="box top4">切片比較　　38° 一般支撐的 399 個區域均有承托。31° 一般支撐較省料，但有 4 處小面積懸空，故專案採用 38°。</div><p class="micro top3">3MF 內含一件模型及可編輯設定。請重新切片核對實際機器與線材，沒有送印。STL 已轉到相同擺向，未包含切片設定。</p>','print');
page('screws','04　 /　 相機固定','兩支銅柱，四顆螺絲','準備兩支 <strong>M2.5 × 9 mm 雙母銅柱</strong> 和四顆 <strong>M2.5 × 5 mm 螺絲</strong>。選兩端都是內牙的銅柱。螺絲頭外徑按 Ø5 mm、高 2 mm 以內檢查。',
 image('standoffs_1600.png','由左至右為正面螺絲、B201、兩支銅柱、F50I 和背面螺絲。圖中拉開的距離只方便辨認。','height:95.5mm;object-fit:cover')+
 '<div class="top3">'+image('02_Fastener_stack.svg','單支銅柱的軸向剖面。後座名義厚度 1.80 mm，本次切片約 1.76 mm。','height:64mm')+'</div>'+
 steps([['工作台上先鎖兩支銅柱，暫時放下相機','從鏡頭正面左上和右下內孔各穿入一顆螺絲。兩支柱保持平行，先手旋到定位，避免螺紋頂到底。'],
 ['等 F60 裝妥，再由上方滑入相機','先完成第 5 頁。將相機連同銅柱由上往下滑到定位，從背面凹座鎖入螺絲。兩側交替輕鎖，確認沒有壓到焊點。']])+
 '<p class="micro top3">若手上的銅柱一端有外牙（9＋4 mm 型），先分開放置。本冊的四螺絲組法使用雙母型，不適用外牙端。其餘兩槽保留即可。</p>');
page('fit','05　 /　 腕部換件','用 F50I 換下原 F50','先斷電並托住腕組，記錄走線，拔除 J5、F6 接線。先讓腕組與 J4 分離，放到工作台。背面四顆 PA2 全部鎖好，再依原手冊接回腕組。',
 pair(image('orange_1600.png','<em>A</em>　新 F50I 的馬達開口與相機座。','height:91mm'),image('access_1600.png','<em>B</em>　背面完成示意。初裝請先留空。','height:91mm'))+
 '<div class="top4">'+steps([
 ['取出舊座，保留 F52 與 F6','移除 F52 線蓋，依原機構順序卸下夾爪框和驅動零件。鬆開 F6 背面四顆 PA2 × 6，從開口側滑出馬達，再取下原 F50。'],
 ['安裝新座，沿用腕部四顆 M3','保持相機座空著。對準腕部舵盤與下端四孔，沿用原 M3 螺絲交叉固定。接合面要貼平，確認中央與周圍孔位暢通。'],
 ['從 +X 側滑入 F6，鎖回背面四孔','面對鏡頭位置，從右側滑入馬達。先鎖外側 41、48，再對準 F40 維修孔，依序鎖 47、46。此時保持腕組獨立、未接線。'],
 ['先復原夾爪，再裝相機與線蓋','先裝 F61，用 T82 將兩指對稱開至 82 mm。從正面推入 F60，兩側一起入齒。鎖上三顆 PA2 × 6 後取出量規。依下一頁裝相機，接線後扣回 F52。']
 ])+'</div>'+call('F60 就位之前，鏡頭要留在外面','若先裝相機，F60 正面推入途中會與鏡筒重疊約 0.7 mm。F60 也會擋住下方相機正面螺絲的起子。先在桌上鎖好柱子，再從背面固定整組。'));
page('service','06　 /　 走線與維護','讓線留在鏡頭後方','沿用 F52 的相機線槽，在相機斜面背後留一小段彎道。角落的銅柱承重，中央的圓角窗口方便插拔。',
 pair(image('wire_1600.png','<em>A</em>　紅色 F52 出線，繞到中央窗口。','height:87mm'),image('lift_1600.png','<em>B</em>　分離示意，板子和銅柱一起取出。','height:87mm'))+
 '<h2>插頭與線材要先實配</h2>'+
 '<p>中央窗口約 21.9 × 19.1 mm，四角有圓角。檢查模型用 11.5 × 8.4 mm 的插頭截面、Ø4 mm 線材。F52 出口至插頭約 40.3 mm，最小彎曲半徑約 16.1 mm。請保留腕部活動餘長，不要照此數字剪線。</p>'+
 '<h2>從斜面上方裝入，也能反向拆出</h2>'+
 steps([
 ['初裝時，柱腳與斜面保持約 2 mm 的距離','F60 就位後，從斜面上方約 55 mm 處沿斜面平行滑下。兩個柱腳對準槽位後，向後貼合，從背面鎖緊兩顆螺絲，最後才接線。'],
 ['拆卸時，先斷電、拔線並托住相機','取下背面兩顆螺絲。連同銅柱沿鏡頭正前方離座約 2 mm，保持板面與支架平行，順斜面向上滑出約 55 mm。']
 ])+call('避免沿鏡頭方向直接拔到底','模型中直拔約 12 mm 時板上元件會碰到馬達。改走兩段路徑，119 個位置的連續間隙下界約 3.66 mm。檢查不含手指、外接插頭及線材。',true)+
 '<div class="box top4">請確認插頭能先拔除，且板背固定插座不會伸出柱腳超過 2 mm。若無法移除或碰到支架，先核對接頭位置與高度，切勿硬推。</div><p class="micro top3">互動檔提供「拆裝」及「走線」頁籤。確認實物插頭方向後再扣線蓋，若拉扯、摩擦或被夾住，請先調整餘長與出口位置。</p>');
page('topology','07　 /　 結構設計','樹枝狀的肋從哪裡來','固定原 F50、四個銅柱座、邊框與插頭窗口，只讓新增的相機支架參與拓樸最佳化。圖中深綠色為保留區，淺色區域允許減少材料。',
 image('03_Density.png','以 SIMP 密度法計算，再將低密度區轉成平滑開口。圖示為相機斜面，底端接回 F50 上緣。')+
 summary([['14 組','載荷與操作情境'],['135 次','所選方案的迭代'],['24.3%','新增支架的減材比例']])+
 '<h2>減重後的剛性變化</h2>'+
 '<p class="small">以相同外形、孔槽及出線口的未鏤空支架為基準。另用四面體網格固定根部，沿兩個對角柱座平均施加合計 1 N 的板面法向力，比較柱座平均位移。</p>'+
 '<div class="top3">'+table(['新增部分','體積','法向平均位移'],[['未鏤空對照','5,128 mm³',N(b).toFixed(3)+' mm'],['鏤空定稿','3,883 mm³',case68+' mm']],[35,33,32])+'</div>'+
 '<p class="small top3">此比例只比較新增部分。鏤空後更輕，同樣受力下也較容易彎曲。原 F50 保留，接合重疊約 133 mm³，整件淨增加約 3,750 mm³。</p>'+
 call('計算條件與限制','層內彈性模數假設 1,300 MPa，層間法向 920 MPa，層間剪切 325 MPa。網格尺寸 0.94 和 0.68 mm 的定稿法向位移分別為 '+case94+' 和 '+case68+' mm。這是線彈性比較，未量測材料、預緊力、疲勞或實際承重。',true));
page('inspect','08　 /　 試裝驗收','先手動檢查，再看畫面','將腕部維持斷電並托住，依序檢查機械間隙、線材和相機。確認無干涉後再依原操作程序低速試動。',
 image('wide_side_1600.png','<em>側視圖</em>　鏡頭固定俯角 37°。理想光軸落在夾持中心線、距指尖後方約 14.2 mm。','height:93.3mm;object-fit:contain')+
 '<h2>模型裡的名義間隙</h2>'+
 table(['檢查位置','最小間隙','現場確認'],[
  ['新增支架與 F6','約 0.83 mm','馬達能滑入，頂面沒有受壓。'],
  ['新增支架與 F52','約 2.77 mm','線蓋能扣合，出口沒有磨線。'],
  ['鏡筒與 F60','約 3.91 mm','鏡筒、鎖環和調焦處沒有碰撞。'],
  ['插頭與支架','範例約 1.05 mm','以實物外殼和出線方向為準。']
 ],[33,25,42],'table-tight')+
 '<h2>完成後逐項勾選</h2>'+
 list(['兩支柱腳貼平，板框無翹曲，螺絲未壓到零件或露銅。','兩指能平順開合，腕部轉動時線材不繃緊，鏡頭、插頭都不摩擦。','使用實際的影像比例和工作距離，確認兩指尖與夾取區都在畫面內。'])+
 call('視野仍需實拍','模型以 2–84 mm 之間的 8 種開度，對夾取區做了 22,800 條視線檢查，未見機構遮擋。互動預覽假設 120° 為對角視角。實際視角定義、畸變、裁切及對焦距離仍需確認。'));
const doc=body=>'<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>F50I 腕部相機一體座｜SO-ARM103</title><style>'+styles+'</style></head><body>'+body.replace(/(\d) (mm|g|MPa|°C|N)(?=[^a-z]|$)/g,'$1&nbsp;$2')+'</body></html>';
fs.mkdirSync(source,{recursive:true});
fs.writeFileSync(path.join(source,'Guide_zh-Hant.html'),doc(pages.join('\n')));
