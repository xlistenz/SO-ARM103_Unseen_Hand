const $=id=>document.getElementById(id)
const groups=catalog.groups,plates=groups.flatMap(g=>g.plates.map(p=>({...p,group:g})))
const names=['基準版','工具','試重塊','齒輪試驗','替換件','延伸蓋']
const lookup=Object.fromEntries(plates.map(p=>[p.id,p]))
const byId=id=>lookup[id],current=()=>plates.filter(p=>chosen.has(p.id))
let group=0,chosen=new Set(['00A','00B','00C']),reco=[]
const preset={start:['00A','00B','00C'],build:groups[0].plates.slice(2,10).map(p=>p.id),main:groups[0].plates.map(p=>p.id),none:[]}
const gram=v=>v.toLocaleString('zh-TW',{minimumFractionDigits:1,maximumFractionDigits:1})+' g'
const duration=(s,mini=false)=>{const m=Math.round(s/60),h=Math.floor(m/60);return mini?(h?h+' 時 ':'')+(m%60)+' 分':h+' 小時 '+String(m%60).padStart(2,'0')+' 分'}
const code=arr=>arr.map(id=>'<button data-jump="'+id+'" title="查看 '+id+'">'+id+' ×</button>').join('')
const icons=['基準版','工具','試重塊','齒輪試驗','替換件','延伸蓋']
const pal=['#9274CD','#51C7A6','#FA974F','#80939e'],labels=['紫色','薄荷綠','橘色','另選色']
const colorIndex=p=>p.group.id==='main'?[2,2,0,1,0,1,2,2,0,1,1][p.index-1]:p.group.id==='lids'?p.index-1:3
function inspect(id){
 const p=byId(id)
 $('popTitle').textContent=id+'　'+p.title
 $('popFigure').innerHTML='<img alt="第 '+p.index+' 盤切片預覽" src="'+p.src+'"><div><p>'+p.plate+'</p><b>'+gram(p.g)+'　·　'+duration(p.sec)+'　·　'+p.items.length+' 件</b><p>淨件 '+gram(p.net)+'，其餘 '+gram(p.g-p.net)+'</p><p>'+p.hint+'</p><a href="'+p.group.file+'">開啟這份 3MF ↗</a><p class="psl">'+p.sheets.map(n=>'<a href="Parts_1to1_zh-TW.pdf#page='+n+'">'+'實寸分件 K'+String(n).padStart(2,'0')+' ↗</a>').join('　')+'</p></div>'
 $('popRows').innerHTML=p.items.map(a=>'<tr>'+[...a.slice(0,5),a[5]==='1'?'有':'無',a[6]==='no_brim'?'無':'有'].map(v=>'<td>'+v+'</td>').join('')+'<td><a target="_blank" rel="noopener" href="Supports.html#'+a[0].split(' ')[0]+'">看支撐</a></td></tr>').join('')
 $('pop').showModal()
 $('pop').scrollTop=0
}
$('close').onclick=()=>$('pop').close()
function tab(i){
 group=i
 const g=groups[i],dest=$('panel')
 groups.forEach((q,n)=>{const t=$('tab'+n);t.setAttribute('aria-selected',n===i?'true':'false');t.tabIndex=n===i?0:-1})
 dest.setAttribute('aria-labelledby','tab'+i)
 dest.innerHTML='<div class="head tabdesc"><div><h3>'+g.title+'</h3><p>'+g.note+'</p></div><a class="btn" id="project" href="'+g.file+'">開啟 3MF ↗</a></div>'+
 g.plates.map(p=>'<div class="pt" id="row_'+p.id+'"><input type="checkbox" id="use_'+p.id+'" value="'+p.id+'"><img src="'+p.src+'" alt="'+p.id+' 盤預覽"><label for="use_'+p.id+'"><b>'+p.title+'</b><small><em>'+p.id+'</em>第 '+p.index+' 盤　'+p.items.length+' 件</small></label><span class="qty">'+gram(p.g)+'</span><span class="duration">'+duration(p.sec,true)+'</span><button data-p="'+p.id+'" aria-label="'+p.id+' 明細">明細</button></div>').join('')+
 '<div class="slink"><a href="'+g.process+'">逐件列印參數 CSV ↗</a><small>'+g.file.split('/').at(-1)+'</small></div>'
 dest.querySelectorAll('.pt input').forEach(el=>el.onchange=()=>choose(el.value,el.checked))
 dest.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>inspect(b.dataset.p))
 update()
}
function choose(id,yes){
 const linked=['VG1','VG2','VH1','VH2']
 if(yes){
  for(const family of [['VA','VB','VC'],['VE','VF'],['VI','VJ'],['06L','J-L'],['06F','J-F']])if(family.includes(id))family.forEach(k=>chosen.delete(k))
  chosen.add(id)
 }else chosen.delete(id)
 if(linked.includes(id)){
  linked.forEach(k=>chosen.delete(k))
  if(yes)linked.filter(k=>k.slice(0,2)===id.slice(0,2)).forEach(k=>chosen.add(k))
 }
 update()
}
function plan(){
 const s=current()
 const kg=s.reduce((q,p)=>q+p.g,0),sec=s.reduce((q,p)=>q+p.sec,0),n=s.reduce((q,p)=>q+p.items.length,0)
 const reserve=$('reserve'),stock=$('stock')
 const validR=reserve.value!==''&&reserve.validity.valid
 const target=validR?Math.ceil(kg*(1+reserve.valueAsNumber/100)):null
 return {s,kg,sec,n,target,reserve:reserve.value,stock:stock.value}
}
// Whole-plate assignment. Integer milligrams, estimates rounded up individually,
// spool input rounded down to 0.1 g. Meet in the middle to minimize required B.
function allocation(parts,reserve,a,b){
 const mg=parts.map(q=>Math.ceil(q.g*(1+reserve/100)*1000))
 const cap=Math.floor(a*10+1e-7)*100, bc=b===null?null:Math.floor(b*10+1e-7)*100
 function sums(start,end){
  const list=[[0,0]]
  for(let i=start;i<end;i++){
   const n=list.length
   for(let j=0;j<n;j++){
    const v=list[j][0]+mg[i]
    if(v<=cap)list.push([v,list[j][1]|(1<<i)])
   }
  }
  return list
 }
 const m=parts.length>>1
 const right=sums(m,parts.length).sort((x,y)=>x[0]-y[0]||y[1]-x[1])
 let used=0,mask=0
 for(const [cost,bits] of sums(0,m)){
  let lo=0,hi=right.length
  while(lo<hi){
   const k=(lo+hi)>>1
   if(right[k][0]+cost<=cap)lo=k+1
   else hi=k
  }
  const combined=cost+right[lo-1][0],candidate=bits|right[lo-1][1]
  if(combined>used||(combined===used&&candidate<mask)){used=combined;mask=candidate}
 }
 const left=[],other=[]
 parts.forEach((p,j)=>(mask&(1<<j)?left:other).push(p.id))
 const rest=mg.reduce((x,y)=>x+y,0)-used
 const up=x=>Math.ceil(x/100)/10
 return {left,other,first:up(used),second:up(rest),shortage:bc===null||rest<=bc?0:up(rest-bc)}
}
function spoolPanel(parts,target,reserve){
 const a=$('stock'),b=$('stockB'),box=$('spools')
 const validA=a.value!==''&&a.validity.valid,validB=b.value!==''&&b.validity.valid
 const bad=!a.validity.valid||!b.validity.valid||(validB&&!validA)
 box.hidden=true;box.replaceChildren()
 $('csv').disabled=!parts.length||target===null||bad
 if(bad){$('stockNote').textContent=validB&&a.value===''?'請先填 A 卷淨料。若只有 B 卷，A 填 0。':'請確認兩卷餘料數字。';return}
 if(!validA||!parts.length||target===null)return
 const split=allocation(parts,Number(reserve),a.valueAsNumber,validB?b.valueAsNumber:null)
 if(validB)$('stockNote').textContent=''
 if(!split.other.length&&!validB)return
 const line=(k,amt,ids)=>'<div><strong>'+k+' 卷　'+amt.toFixed(1)+' g</strong><br>'+(ids.length?ids.join('、'):'無需使用')+'</div>'
 const lead=!validB?'整盤分配，B 卷至少需 '+split.second.toFixed(1)+' g':split.shortage?'整盤無法分完，B 卷仍缺 '+split.shortage.toFixed(1)+' g':'可分完，同一盤用單卷'
 box.classList.toggle('problem',split.shortage>0)
 box.innerHTML='<b>'+lead+'</b>'+line('A',split.first,split.left)+line('B',split.second,split.other)+
 '<p>分配目標是減少 B 卷用量。各盤已含餘量，庫存向下取至 0.1 g。實際先印 00A、00B、00C。換卷請再校正，校正與重印另備料。</p>'
 box.hidden=false
 return split
}
function update(){
 const {s,kg,sec,n,target,reserve,stock}=plan()
 $('total').textContent=gram(kg)
 const piles=[0,0,0,0]
 for(const p of s)piles[colorIndex(p)]+=p.g
 $('supplies').innerHTML=piles.map((v,i)=>v>0?'<div><span class="dot" style="--c:'+pal[i]+'">'+labels[i]+'</span><b>'+gram(v)+(target!==null?' → '+Math.ceil(v*(1+Number(reserve)/100))+' g':'')+'</b></div>':'').join('')+(s.length?'<small>各色整盤耗料 → 分別向上取整後的備料量</small>':'')
 $('elapsed').textContent=duration(sec)
 $('need').textContent=target===null?'請填 0–100 的整數百分比':'含餘量建議備料 '+target.toLocaleString('zh-TW')+' g'
 $('stockNote').textContent=target===null||stock===''?'':!$('stock').validity.valid?'請核對庫存重量':+stock<target?'按目前餘量還差 '+Math.ceil(target-stock)+' g':'填入的總重足夠，另查單盤用量。'
 $('amount').textContent=s.length+' 盤　'+n+' 件'
 spoolPanel(s,target,reserve)
 $('chosen').innerHTML=groups.map((g,i)=>{
  const ids=g.plates.map(p=>p.id).filter(k=>chosen.has(k))
  $('tab'+i).textContent=names[i]+(ids.length?' · '+ids.length:'')
  return ids.length?'<b>'+names[i]+'</b>'+code(ids):''
 }).join('')
 $('chosen').querySelectorAll('button').forEach(b=>{b.title='移除 '+b.dataset.jump;b.setAttribute('aria-label',b.title);b.onclick=()=>choose(b.dataset.jump,false)})
 for(const b of document.querySelectorAll('[data-set]')){
  const arr=preset[b.dataset.set];b.setAttribute('aria-pressed',chosen.size===arr.length&&arr.every(a=>chosen.has(a))?'true':'false')
 }
 groups[group].plates.forEach(p=>{
  const selected=chosen.has(p.id)
  $('row_'+p.id).classList.toggle('marked',selected)
  $('use_'+p.id).checked=selected
 })
 let a=[]
 const has=(...k)=>k.some(x=>chosen.has(x))
 if(has('04')&&has('VA','VB','VC','VG1','VH1')||has('05')&&has('VE','VF','VD','VG2','VH2')||has('06L','06F','04')&&has('VI','VJ'))a.push('清單同時有原件盤和替換盤，合計按整盤列印。若在 Studio 取消重複件，需重新切片確認。')
 if(has('VI','VJ'))a.push('VI、VJ 只有短版試扣件。要保留延伸遮罩，請勿直接替換 06L、06F 或 F52。')
 if(has('J-L','J-F','J-C'))a.push('J 蓋僅供標準蓋扣得太緊時選印。每組外形與原蓋一致，同位置只需一個。')
 if(has('04')&&has('J-C'))a.push('J-C 已有 JF52。請在 04 盤取消 F52，再重新切片。整盤用量暫時含兩片。')
 if(has('T90–92','S90'))a.push('齒輪試驗需 T90–92、標準 S90 和合用的舵盤。B1 與 B2 另計，試件不裝機。')
 if(has('S90')&&has('VE','VF'))a.push('標準柱與實物不合時請停用 S90。')
 if(has('VD'))a.push('先排除毛邊與齒形問題。VD 只用於背托過緊。')
 if(!s.length)a.push('請從左側或上方選擇要印的盤。')
 $('alerts').innerHTML=a.join('<br>')
}
document.querySelectorAll('[data-set]').forEach(el=>el.onclick=()=>{chosen=new Set(preset[el.dataset.set]);tab(0)})
$('reserve').oninput=$('stock').oninput=$('stockB').oninput=update
$('csv').onclick=()=>{
 const {s,kg,sec,n,target,reserve,stock}=plan()
 if(!s.length||target===null)return
 const body=[['專案','實體盤','代碼','中文盤名','Studio 名稱','件數','整盤 g','淨件 g','秒','檔案路徑','專案 SHA-256']]
 for(const p of s)body.push([p.group.title,p.index,p.id,p.title,p.plate,p.items.length,p.g.toFixed(3),p.net.toFixed(3),p.sec.toFixed(2),p.group.file,p.group.signature])
 body.push(['本次合計',s.length,'','備料前',duration(sec),n,kg.toFixed(3),'',sec.toFixed(2),'',''],['含餘量',reserve+'%','','建議準備','','',target],['A 卷淨料 g','','','','','',stock])
 const split=spoolPanel(s,target,reserve)
 if(split){
  body[0].push('整盤分卷')
  for(let i=0;i<s.length;i++)body[i+1].push(split.left.includes(s[i].id)?'A':'B')
  body.push(['B 卷淨料 g','','','','','',$('stockB').value],
    ['A 卷需求 g','','','已含餘量','','',split.first],['B 卷需求 g','','','已含餘量','','',split.second],
    ['分卷結果','','',!$('stockB').value?'B 卷餘量待確認':split.shortage?'B 卷仍缺 '+split.shortage+' g':'整盤可分配'])
 }
 for(const row of body)while(row.length<body[0].length)row.push('')
 const text='\ufeff'+body.map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n'
 const url=URL.createObjectURL(new Blob([text],{type:'text/csv;charset=utf-8'})),a=document.createElement('a')
 a.href=url;a.download='UH02H_plates_'+s.length+'.csv';document.body.append(a);a.click();a.remove()
 setTimeout(()=>URL.revokeObjectURL(url),1500)
}
function propose(z){
 if(z?.type!=='UnseenHand-fit'||z?.version!=='UH02H.1'||z.project!==groups[0].signature||!z.values||typeof z.values!=='object')throw Error()
 const m=z.values
 const mapping=[
 ['rod',{'6.0':['VA'],'6.1':['VB'],'6.2':[],'6.3':['VC'],'均不合':'重校滑孔'}],
 ['lip',{'通過':[],'過緊':'重驗軸座','鬆動':'重驗軸座'}],
 ['pilot',{'5.70':['VG1','VG2'],'5.80':[],'5.90':['VH1','VH2'],'均不合':'重校軸承定位'}],
 ['thread',{'中列合用':[],'僅其他列合用':'重做預孔','均不合':'重驗預孔'}],
 ['peg',{'2.25 合用':[],'2.25 過緊':['VE'],'2.25 過鬆':['VF'],'其他問題':'檢查孔圓與偏心'}],
 ['mesh',{'通過':[],'過緊':'釐清是否背托過緊後再手選 VD','過鬆':'檢查齒形'}],
 ['lock',{'通過':[],'過緊':'檢查定位銷','過鬆':'檢查定位銷'}],
 ['hood',{'通過':[],'過緊':['VJ'],'過鬆':['VI']}],
 ['bend',{'通過':[],'不合':'重排線路'}]]
 let out=[],log=[],missing=0
 for(const [key,ref] of mapping){
  if(m[key]===''){missing++;continue}
  if(typeof m[key]!=='string'||!Object.hasOwn(ref,m[key]))throw Error()
  if(Array.isArray(ref[m[key]]))out.push(...ref[m[key]]);else log.push(ref[m[key]])
 }
 return [out,(out.length?'可另試 '+out.join('、')+'。':'沒有直接對應的替換建議。')+(missing?'尚有 '+missing+' 項未判定。':'')+(log.length?log.join('、')+'。':'')+'請對照手冊核實，未觸發列印。']
}
$('load').onclick=()=>$('pick').click()
$('pick').onchange=async e=>{
 const file=e.target.files[0];if(!file)return
 $('apply').hidden=true;reco=[]
 try{
  if(file.size>1500000)throw Error()
  const result=propose(JSON.parse(await file.text()))
  reco=result[0];$('result').textContent=result[1];$('apply').hidden=!reco.length
 }catch{$('result').textContent='無法辨識紀錄。請使用本版本 Fit_Check 匯出的 JSON，原清單已保留。'}
 e.target.value=''
}
$('apply').onclick=()=>{if(!reco.length)return;chosen=new Set(reco);tab(4);$('tabs').scrollIntoView({block:'start'})}
$('tabs').innerHTML=names.map((n,i)=>'<button id="tab'+i+'" role="tab" aria-controls="panel">'+n+'</button>').join('')
groups.forEach((g,i)=>{
 const t=$('tab'+i)
 t.onclick=()=>tab(i)
 t.onkeydown=e=>{
  const d={ArrowLeft:i+groups.length-1,ArrowRight:i+1,Home:0,End:groups.length-1}[e.key]
  if(d==null)return
  e.preventDefault();const j=d%groups.length;tab(j);$('tab'+j).focus()
 }
})
$('ql1').textContent=catalog.guide+' 頁　組裝、藏線與驗收'
$('ql2').textContent=catalog.scale+' 張　A4 實寸定位圖'
$('ql3').textContent=catalog.sorting+' 張　螺絲與分件圖'
tab(0)
