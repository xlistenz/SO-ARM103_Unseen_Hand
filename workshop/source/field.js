let focusJ=false,piece=null,which="itemOnly",printed=new Set(),fitted=new Set(),dirty=false;
const codes=Object.keys(book);
function setMark(storage,k,on){
 if(on)storage.add(k);else storage.delete(k);
 dirty=true;refreshJ();text("msgJ","紀錄已更新。關閉檔案前請匯出保存。")
}
function refreshJ(){
 text("printers",printed.size+" / 56");text("pResult","清點 "+printed.size+"/56　定位 "+fitted.size+"/24");
 if(part&&book[part]){
  text("pill",book[part][1]+"　·　已定位 "+fitted.size+"/24");
  $("lidDone").checked=fitted.has(part);
  $("lidDone").setAttribute("aria-label",part+" 已核對位置");
  document.querySelectorAll("#grid [data-lid]").forEach(b=>b.classList.toggle("done",fitted.has(b.dataset.lid)));
 }
 if(piece)$("pieceDone").checked=printed.has(piece);
}
function clearPiece(){
 piece=null;document.body.classList.remove("piece");$("view").setAttribute("aria-label","拖曳轉動，捲動縮放。方向鍵調整退蓋行程。");
}
function jumpJ(k,write=true){
 if(!codes.includes(k))k="L23";
 if(itemList.includes(k)){
  if(piece)mode="whole";
  switchTo(k,write);
  return
 }
 stop();setArm(k[0]);piece=k;which="itemOnly";document.body.classList.add("piece");
 if(write&&location.hash!=="#"+k)try{history.replaceState(null,"","#"+k)}catch(e){}
 text("pieceHead",k+"　"+book[k][2]);text("pieceLoc",book[k][1]+"　 /　 PETG");text("part",k);text("smallTitle",book[k][2]);$("color").style.setProperty("--c",book[k][0]);
 $("sampleHue").style.background=book[k][0];$("view").setAttribute("aria-label",k+" 零件模型，拖曳轉動，捲動縮放。");
 document.documentElement.style.setProperty("--accent",k[0]==="F"?"#a52136":"#096449");document.documentElement.style.setProperty("--wash",k[0]==="F"?"#fce7e8":"#dbf4ea");
 for(const [key,obj] of Object.entries(objects)){
  obj.matrix.copy(matrix(D.arms[arm].parts[key].m));obj.matrixWorldNeedsUpdate=true
 }
 refreshJ();pieceDisplay()
}
function pieceDisplay(){
 if(!piece)return;
 const mesh=objects[piece],data=D.arms[arm];mode=which==="itemFull"?"whole":"macro";
 for(const [key,m] of Object.entries(objects)){
  let sel=key===piece;
  m.visible=sel||which!=="itemOnly";
  m.material=sel?mat(book[piece][0]):mat("#748797",true);
 }
 group.updateMatrixWorld(true);
 let bounds=new T.Box3().setFromObject(mesh,true),size=bounds.getSize(v());
 center=bounds.getCenter(v());unit=Math.max(10,size.length()*(which==="itemNear"?2.22:1.35));
 if(which==="itemNear")unit=Math.max(unit,56);
 if(which==="itemFull"){center=v(105,0,155);unit=520}
 alpha=arm==="F"?-1.08:1.08;beta=which==="itemFull"?.28:.51;
 for(const name of ["itemOnly","itemFull","itemNear"])pressed($(name),name===which);
 moveCamera();changed=true
}
function selectPart(k){
 $("stock").close();jumpJ(k);scrollTo(0,0)
}
function inventory(){
 const el=$("shelves"),q=$("filterPart").value.trim().toLowerCase();
 el.replaceChildren();let hits=0;
 for(const [id,parts,m,min,tone]of sheets){
  const keys=parts.filter(k=>(k+book[k][2]+id).toLowerCase().includes(q)&&(!$("toDo").checked||!printed.has(k)));
  if(!keys.length)continue;
  hits+=keys.length;
  const pack=document.createElement("section"),header=document.createElement("div");
  pack.className="stockCard";header.className="between";
  header.style.borderLeft="6px solid "+tone;header.innerHTML="<b>"+id+"</b><span>"+m.toFixed(2)+" g　"+Math.floor(min/60)+"h "+String(min%60).padStart(2,"0")+"m</span>";
  pack.append(header);
  for(const k of keys){
   const cell=document.createElement("div"),c=document.createElement("input"),btn=document.createElement("button");
   cell.className="stockRow";c.type="checkbox";c.dataset.print=k;c.checked=printed.has(k);c.setAttribute("aria-label",k+" 清點完成");
   c.onchange=()=>{setMark(printed,k,c.checked);if($("toDo").checked)inventory()};
   const isCover=itemList.includes(k);
   btn.dataset.key=k;btn.innerHTML="<strong>"+k+"</strong><span>"+book[k][2]+"</span><small>"+(isCover?(fitted.has(k)?"已定位":"線蓋"):"零件")+" ↗</small>";
   btn.onclick=()=>selectPart(k);cell.append(c,btn);pack.append(cell);
  }
  el.append(pack)
 }
 if(!hits)el.textContent="沒有符合條件的零件。請調整搜尋條件。";
 refreshJ()
}
function openStock(){stop();inventory();$("stock").showModal();$("stock").scrollTop=0;$("closeStock").focus()}
function startJ(){
 if(codes.length!==56||itemList.length!==24||codes.some(k=>!D.arms[k[0]].parts[k]||itemList.includes(k)!==book[k][3]))throw Error("J inventory");
 set("openStock",openStock);set("closeStock",()=>$("stock").close());set("returnStock",openStock);
 $("filterPart").oninput=inventory;$("toDo").onchange=inventory;
 $("lidDone").onchange=()=>setMark(fitted,part,$("lidDone").checked);
 $("pieceDone").onchange=()=>setMark(printed,piece,$("pieceDone").checked);
 set("light",()=>{focusJ=!focusJ;pressed($("light"),focusJ);text("light",focusJ?"取消黃標":"顯示黃標");if(all)all=false;display();show(t)});
 for(const q of ["itemOnly","itemNear","itemFull","itemReset"])set(q,()=>{if(q!=="itemReset")which=q;pieceDisplay()});
 set("toHood",()=>selectPart(arm+"03"));
 set("earlier",()=>selectPart(codes[(codes.indexOf(piece)+55)%56]));
 set("later",()=>selectPart(codes[(codes.indexOf(piece)+1)%56]));
 set("exportData",()=>{
  const payload={type:"UH02H-J-1",printed:Array.from(printed).sort(),fitted:Array.from(fitted).sort()};
  const link=document.createElement("a");link.download="UH02H_J_"+new Date().toISOString().replace(/\D/g,"").slice(0,14)+".json";
  link.href=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:"application/json"}));link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),15000);dirty=false;text("msgJ","已要求下載。請確認已保存 JSON，再關閉網頁。")
 });
 set("importData",()=>$("uploadJ").click());
 $("uploadJ").onchange=async e=>{
  const inp=e.currentTarget,file=inp.files[0];if(!file)return;
  try{
   if(file.size>40000)throw Error("size");const r=JSON.parse(await file.text());
   if(!r||r.type!=="UH02H-J-1"||!Array.isArray(r.printed)||!Array.isArray(r.fitted)||!r.printed.every(k=>codes.includes(k))||!r.fitted.every(k=>itemList.includes(k)))throw Error("format");
   r.printed.forEach(k=>printed.add(k));r.fitted.forEach(k=>fitted.add(k));dirty=true;inventory();text("msgJ","已合併，既有勾選仍保留。離開前請匯出最新紀錄。")
  }catch{ text("msgJ","無法辨識這份紀錄。原有清點結果已保留。") }finally{inp.value=""}
 };
 window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue=true}});
}
