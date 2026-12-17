const $=id=>document.getElementById(id), text=(k,s)=>{$(k).textContent=s};
const clamp=(n,l,u)=>Math.min(Math.max(n,l),u), DEG=Math.PI/180;
const pressed=(el,on)=>el.setAttribute("aria-pressed",on?"true":"false");
const paths={LB:["03","04","23","22","33","32","42","43"],FB:["03","04","23","22","33","32","42","43"],FC:["05","13","25","24","35","34","41","52"]};
const names={
 "03":["板端","控制板回彎","先鬆開兩側卡舌。讓回彎端稍微仰起，座面往下移約 2 mm，再沿機背方向退出。直接垂直下拉會勾到接頭側的線彎。","01"],
 "04":["底座","迴轉座出線","從蓋座側邊釋放卡舌，再向外移。讓 12 線在迴轉軸旁留彎。勿把它推進轉座底部的夾縫。","12"],
 "23":["上臂近肩","肩部出線","上臂兩片分開取下。靠近肩部的 12b 需要沿蓋緣滑動。確認兩側出線口能自由轉動，再扣回線蓋。","23"],
 "22":["上臂近肘","上臂末段","要拔出肘部的 J3 插頭，還要先卸 33。保持插頭直向退出，不可借力拉動線皮。","23"],
 "33":["前臂近肘","肘部出線","若在換 J3 線，先拆 22 和本件。鬆開彎段，再從開放側取出線身。不要從蓋內抽拉整個插頭。","34"],
 "32":["前臂近腕","前臂末段","J4 入線插頭須先卸本件才能直退。回裝時讓 45a 自然繞過線蓋外緣，確認俯仰時不會擦到。","34"],
 "42":["腕下","J5 入線","這片蓋下是 J4 到 J5 的線。拆掉 42、43 後，J5 仍受到 J4 馬達阻擋。拔接頭前先托住並卸下獨立腕組。","45"],
 "43":["腕上","J5 出線","從蓋座抬起約 2.5 mm 後，向肘部斜退。每向外 10 mm，同時往肘部退 7 mm。直拔到 8.5 mm 會碰到 56b。","56"],
 "05":["入口","相機線入口","從底座機背側向放線。模型保留底座外 32 mm 的直段。回裝時確認端線能沿槽自由移動。","CAM"],
 "13":["肩部","相機線滑移段","這裡的相機線需前後滑移最多約 7.3 mm。請勿黏住線皮，讓兩端都能補足彎曲需要的線長。","CAM"],
 "25":["上臂近肩","肩側相機槽","拆卸相機線可以保留另一面的 BUS 蓋。從中段鬆開線身，讓線彎待在肩軸外側。","CAM"],
 "24":["上臂近肘","上臂相機槽","與 25 共用同一段直槽。沿槽口側放 Ø4 mm 假設包絡，裝蓋後檢查曲面是否壓到線材。","CAM"],
 "35":["前臂近肘","肘側相機槽","先鬆開肘彎，讓線遠離兩面舵盤。冷卻後的支撐接觸面不得留下會磨破線皮的毛刺。","CAM"],
 "34":["前臂近腕","前臂相機槽","槽內不穿插頭。拆蓋後把相機線往側面抬出。未安裝相機時可維持空槽。","CAM"],
 "41":["腕部","相機腕彎","拆相機線時從 52 往 41 的方向操作。請保留腕部兩端的線彎，讓相機線能隨腕俯仰和旋轉。","CAM"],
 "52":["出口","相機預留出口","先拆本蓋，再取下 41。出口預留 15 mm 直線，未含相機本體與外接需要的全部線長。量過真實接頭才安裝。","CAM"]
};
const ord=["03","04","23","22","33","32","42","43","05","13","25","24","35","34","41","52"];
const itemList=["LB","FB","FC"].flatMap(k=>paths[k].map(id=>k[0]+id));
let T,D,scene,cam,rend,geo,group,objects={},materials=new Map(),arm,path,code,part,rec,home;
let mode="macro",t=0,knots=[],alpha=0,beta=0,unit=120,center,up,ghost=false,all=false,playing=false,t0=0,changed=true,frame=0;
const v=(...q)=>new T.Vector3(...q), matrix=q=>new T.Matrix4().set(...q);
const set=(name,action)=>$(name).addEventListener('click',action);
function mat(c,x=false){
 const key=c+Number(x);
 if(!materials.has(key))materials.set(key,new T.MeshStandardMaterial({color:c,roughness:.62,metalness:.035,side:T.DoubleSide,transparent:x,opacity:x?.23:1,depthWrite:!x}));
 return materials.get(key)
}
function setArm(a){
 if(a===arm)return;
 arm=a;group.clear();objects={};
 Object.entries(D.arms[arm].parts).forEach(([id,r])=>{
  let mesh=new T.Mesh(geo[r.mesh],mat(r.c));mesh.matrixAutoUpdate=false;mesh.matrix.copy(matrix(r.m));mesh.matrixWorldNeedsUpdate=true;mesh.name=id;
  objects[id]=mesh;group.add(mesh)
 })
}
function display(){
 const focus=names[code][3],data=D.arms[arm],tone=path==="LB"?"#8d70cb":path==="FC"?"#47c9a8":"#39b99b";
 Object.entries(objects).forEach(([id,m])=>{
  const row=data.parts[id],lid=data.moves[id],sel=id===part;
  let show=true,color=row.c;
  if(mode==="solo"&&!sel&&row.wire!==focus)show=false;
  if(lid&&all)show=false;
  if(row.wire)color=row.wire==="CAM"?"#0059b9":"#e65c1c";
  if(sel&&!all)color=tone;
  if(mode==="whole"&&!all&&lid&&!sel)color=arm==="F"?"#a1d8c7":"#baa8d8";
  m.material=mat(color,sel&&ghost&&!all);m.visible=show
 });
 ["whole","macro","solo"].forEach(k=>pressed($(k),k===mode));pressed($("all"),all);pressed($("ghost"),ghost);
 text("ghost",ghost?"恢復實色":"透視此蓋");text("all",all?"全部裝回":"整臂拆蓋");
 $("camTag").hidden=arm==="L";$("color").style.setProperty("--c",tone);
 changed=true
}
function switchTo(k,write=true){
 if(!itemList.includes(k))k="F03";
 stop();setArm(k[0]);part=k;code=k.slice(1);path=k[0]+(paths.FC.includes(code)?"C":"B");rec=D.arms[arm].moves[k];
 home=matrix(D.arms[arm].parts[k].m);
 Object.entries(objects).forEach(([id,obj])=>{obj.matrix.copy(matrix(D.arms[arm].parts[id].m));obj.matrixWorldNeedsUpdate=true});
 ghost=all=false;const [short,long,hint,route]=names[code];
 if(write&&location.hash!=='#'+part)try{history.replaceState(null,"","#"+part)}catch(e){}
 document.querySelectorAll("[data-path]").forEach(b=>pressed(b,b.dataset.path===path));
 let color=path==='LB'?['#624394','#efeafa']:path==='FC'?['#1d6893','#e7f3fb']:['#086856','#ddf3eb'];
 document.documentElement.style.setProperty("--accent",color[0]);document.documentElement.style.setProperty("--wash",color[1]);
 $('grid').replaceChildren();
 paths[path].forEach((key,j)=>{
  let b=document.createElement("button");b.dataset.lid=arm+key;b.innerHTML="<b>"+arm+key+"</b><span>"+names[key][0]+"</span>";pressed(b,key===code);b.onclick=()=>switchTo(arm+key);$("grid").appendChild(b)
 });
 text("counter","0"+(paths[path].indexOf(code)+1)+" / 08");text("part",part);text("smallTitle",long);text("code",part);text("title",long);
 text("hint",part==="L43"?"主臂腕蓋與從臂形狀不同。在此姿勢可以沿座面法向抬出。保留進入扳機軸的餘線。要拔 J5 插頭時先卸腕組。":hint);
 text("wire",(rec.lead>=1.5?"≥ ":"")+rec.lead.toFixed(3));text("body",rec.body.toFixed(3));text("count",rec.checks);
 const special=code==="03"||part==="F43";
 text("scope","裝在 "+rec.guide+"。"+(route==="CAM"?"相機預留線。":"伺服線 "+route+" 段。")+"間隙取整段最小值，線距查至 1.5 mm。前 "+(special?"2.05":"2.25")+" mm 不計已鬆扣的卡座。");
 $("source").href="02_mechanism/"+(special?"lift_"+part:"clear_service_"+arm)+".json";
 knots=rec.steps.length===8?[0,.2,.32,.45,.61,.73,.87,1]:rec.steps.length===5?[0,.19,.54,.8,1]:[0,1];
 if(mode==="whole"&&!write)mode="macro";
 display();look();show(0)
}
function look(){
 const tr=home,ori=q=>v(...q).transformDirection(tr),loc=q=>v(...q).applyMatrix4(tr);
 let z;
 if(mode==="whole"){
  center=v(105,0,155);unit=495;z=v(.26,path==='FB'||path==='LB'?1:-1,.21)
 }else if(code==="03"){
  z=v(-.32,-1,-.18);center=v(-109,3,39);unit=133
 }else if(part==="F43"){
  z=ori([.1,1,.3]);center=loc([0,0,29]);unit=148
 }else{
  center=loc(rec.center).addScaledVector(ori([0,0,1]),9);
  z=ori([-.22,-.83,.71]);
  if(["04","05","13","41","42","43","52"].includes(code))z=ori([.19,-.5,1]);
  if(code==="42")z=ori([-.4,-.54,1]);
  unit=code==="04"||code==="13"||code==="41"?91:113
 }
 z.normalize();alpha=Math.atan2(z.y,z.x);beta=Math.asin(z.z);
 moveCamera()
}
function moveCamera(){
 const w=$("stage").clientWidth,h=$("stage").clientHeight;if(!w||!h)return;
 const aspect=w/h;const span=unit*Math.max(1,aspect/(mode==='whole'?1.06:code==="03"?1.44:1.18));
 cam.left=-span/2;cam.right=span/2;cam.top=.5*span/aspect;cam.bottom=-cam.top;
 cam.up.set(0,0,1);
 const dir=v(Math.cos(alpha)*Math.cos(beta),Math.sin(alpha)*Math.cos(beta),Math.sin(beta));
 cam.position.copy(center).addScaledVector(dir,950);cam.lookAt(center);cam.updateProjectionMatrix();
 changed=true
}
function show(p){
 t=clamp(p,0,1);
 let i=0;while(i<knots.length-2&&t>knots[i+1])i++;
 let a=rec.steps[i],b=rec.steps[i+1],u=(t-knots[i])/(knots[i+1]-knots[i]);
 const [x,z,angle]=a.map((w,j)=>w+(b[j]-w)*u);
 const obj=objects[part];
 obj.matrix.copy(home).multiply(new T.Matrix4().makeTranslation(-x,0,z)).multiply(new T.Matrix4().makeRotationY(-DEG*angle));obj.matrixWorldNeedsUpdate=true;
 $('travel').value=Math.round(t*1000);text('pct',Math.round(t*100)+'%');
 const tf=code==="03",fw=part==="F43";
 text("phase",all?"全臂線路檢視":t<.002?"先托住零件，釋放卡舌":t>.998?"退蓋完成":tf?(t<=.2?"先仰起彎端":t<.74?"向後斜退":"退出並回正"):fw?(t<.19?"先離開卡座":"朝肘部斜退"):"沿座面法向取出");
 text("where",all?"只顯示拆蓋後的配線，操作滑桿可恢復。":tf?"向後 "+x.toFixed(1)+" mm　下移 "+z.toFixed(1)+" mm　仰角 "+angle.toFixed(1)+"°":fw?"抬升 "+z.toFixed(1)+" mm　向肘 "+x.toFixed(1)+" mm":"由 "+rec.guide+" 向外 "+z.toFixed(1)+" mm");
 changed=true
}
function stop(){
 playing=false;$('playIcon').setAttribute("href","#ico-play");$('play').setAttribute('aria-label','播放拆蓋')
}
function go(v){
 if(all){all=false;display()}stop();show(v)
}
function play(){
 if(playing){stop();return}
 if(all||t>.999)go(0);
 playing=true;t0=performance.now()-t*duration();
 $('playIcon').setAttribute("href","#ico-pause");$('play').setAttribute('aria-label','暫停')
}
function duration(){return code==="03"?7100:part==="F43"?5300:2900}
function tick(now){
 if(playing&&now-frame>=33){show((now-t0)/duration());frame=now;if(t>=1)stop()}
 if(changed){rend.render(scene,cam);changed=false}
 requestAnimationFrame(tick)
}
function zoom(f){unit=clamp(unit*f,34,830);moveCamera()}
function bind(){
 document.querySelectorAll("[data-path]").forEach(b=>b.onclick=()=>{let dest=b.dataset.path;switchTo(dest[0]+paths[dest][paths[path].indexOf(code)])});
 for(let name of ["whole","macro","solo"])set(name,()=>{mode=name;if(mode==='solo')all=false;display();look();show(t)});
 set("reset",()=>{mode="macro";ghost=all=false;display();look();go(0)});
 set("all",()=>{stop();all=!all;ghost=false;mode=all?"whole":"macro";display();look();show(0)});
 set("ghost",()=>{if(all){all=false;mode="macro";look()}ghost=!ghost;display();show(t)});
 set("previous",()=>switchTo(arm+paths[path][(paths[path].indexOf(code)+7)%8]));
 set("following",()=>switchTo(arm+paths[path][(paths[path].indexOf(code)+1)%8]));
 function nudge(d){let arr=knots.length===2?[0,.25,.5,.75,1]:knots;
  go(d>0?arr.find(x=>x>t+.001)??1:arr.slice().reverse().find(x=>x<t-.001)??0)}
 set('prev',()=>nudge(-1));set('next',()=>nudge(1));set('play',play);
 set('bigger',()=>zoom(.81));set('smaller',()=>zoom(1.24));
 $('travel').oninput=e=>go(+e.currentTarget.value*.001);
 let pointers=new Map();let canvas=$("view");const distance=()=>{let a=Array.from(pointers.values());return Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1])};
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY])};
 canvas.onpointermove=e=>{
  if(!pointers.has(e.pointerId))return;
  const p=pointers.get(e.pointerId),before=pointers.size===2?distance():0;
  pointers.set(e.pointerId,[e.clientX,e.clientY]);let dx=e.clientX-p[0],dy=e.clientY-p[1];
  if(before>.0001&&distance()>.01){zoom(before/distance());return}
  if(e.shiftKey||e.buttons===2){
   center.addScaledVector(v(1,0,0).applyQuaternion(cam.quaternion),-dx*2*cam.right/canvas.clientWidth);
   center.addScaledVector(v(0,1,0).applyQuaternion(cam.quaternion),dy*2*cam.top/canvas.clientHeight)
  }else{alpha-=dx*.009;beta=clamp(beta+dy*.009,-1.545,1.545)}
  moveCamera()
 };
 canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=e=>pointers.delete(e.pointerId);
 canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY*.001,-.32,.32)))};canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onkeydown=e=>{if(e.key===" "){play();e.preventDefault()}if(e.key==='ArrowRight'||e.key==='ArrowLeft'){nudge(e.key==='ArrowRight'?1:-1);e.preventDefault()}if(e.key==='Home')look()};
 window.addEventListener("hashchange",()=>switchTo(location.hash.slice(1),false));
 new ResizeObserver(()=>{rend.setSize($("stage").clientWidth,$("stage").clientHeight,false);moveCamera()}).observe($("stage"))
}
async function init(){
 const bin=new Blob([bytes($("binary").textContent)]).stream().pipeThrough(new DecompressionStream("deflate"));
 [D,T]=await Promise.all([new Response(bin).json(),import("data:text/javascript;base64,"+$("module").textContent)]);
 $("module").remove();$("binary").remove();
 text("loadMsg","正在建立可旋轉的裝配圖…");await new Promise(q=>requestAnimationFrame(q));
 geo=D.meshes.map(decode);scene=new T.Scene();group=new T.Group();scene.add(group);cam=new T.OrthographicCamera(-1,1,1,-1,1,2600);
 rend=new T.WebGLRenderer({canvas:$("view"),antialias:true,alpha:true,powerPreference:"high-performance"});rend.setPixelRatio(Math.min(1.75,devicePixelRatio));rend.setSize($("stage").clientWidth,$("stage").clientHeight,false);
 scene.add(new T.HemisphereLight(0xebf5ff,0xddd7dd,1.55));
 for(const [x,y,z,p,c] of [[.6,.5,.9,1.88,0xfff6e9],[-.3,-.8,.41,1.12,0xe3edff],[0,-.1,-.7,.66,0xffffff]]){
  const l=new T.DirectionalLight(c,p);l.position.set(x,y,z);scene.add(l)
 }
 switchTo(location.hash.slice(1)||'F03',false);bind();rend.render(scene,cam);$("splash").hidden=true;document.body.dataset.ready="yes";tick(0)
}
init().catch(e=>{console.error(e);document.body.dataset.ready="error";$("spin").hidden=true;text("loadMsg","此檢視需要支援 WebGL 2 的新版瀏覽器。請開啟製作手冊 E 章查看靜態拆裝圖。");const link=document.createElement('a');link.href="Guide_zh-TW.pdf";link.textContent=' 開啟手冊';$('loadMsg').appendChild(link)});
