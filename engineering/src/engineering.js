/* UH02H • self-contained viewer of solved fields, no remote calls or hardware access. */
const $=id=>document.getElementById(id), all=(s,fn)=>document.querySelectorAll(s).forEach(fn);
const set=(id,s)=>$(id).textContent=s, html=(id,s)=>$(id).innerHTML=s, hide=(id,b=true)=>$(id).hidden=b;
const fmt=(x,n=2)=>Number(x).toFixed(n), pct=(x,n=1)=>fmt(100*x,n)+'%', limit=(x,a,b)=>Math.max(a,Math.min(x,b));
const signed=(x,n=2)=>(x>0?'+':'')+fmt(x,n), mm=(x,n=1)=>fmt(x,n)+' mm';
const part=()=>a+(link?'30':'20'), mkey=()=>a+'_'+(link?'fore':'upper')+'_'+scheme;
const colors={F:'#006e68',L:'#7655b6'}, shade='#526b7d', ink='#18374e', pale='#dbe6e9', source='#eaa254';
const loads={reach100:'水平伸展',pickup:'垂直取放',wrist_offset:'腕部偏載',yaw_stop:'偏航煞停',elbow_in:'屈肘回縮',teach:'向下教導',move_side:'側推',trigger:'扳機',return:'回收',tool_roll:'翻腕'};
const caseNames={straight_100:'水平全伸 · 100 g',pickup_100:'垂直取放 · 100 g',low_100:'低姿態 · 100 g',offset_100:'偏心 40 mm',side_stop_100:'側向煞停',roll_disturbance:'腕部擾動',teach_down:'全伸下壓 8 N',teach_side:'全伸側推 4 N',raise:'向上提 6 N',trigger:'扳機與側力',side_stop:'側向煞停'};
const stats=arr=>arr.map(([s,v,u])=>'<div><small>'+s+'</small><b>'+v+(u?' <em>'+u+'</em>':'')+'</b></div>').join('');
const row=(s,v)=>'<div class="row" style="margin:7px 0"><span class="note">'+s+'</span><b class="data">'+v+'</b></div>';
const mark=(k,n)=>all('[data-'+k+']',b=>b.setAttribute('aria-pressed',String(b.dataset[k]===String(n))));
const button=(k,f)=>all('[data-'+k+']',b=>b.onclick=()=>f(b.dataset[k]));
const fileBytes=s=>{const x=atob(s),u=new Uint8Array(x.length);for(let i=0;i<x.length;i++)u[i]=x.charCodeAt(i);return u};
let D,T,view=0,a='F',link=0,scheme='C',design='sliced',field='stress',weight=2,scale=2,at=[180,15],lookup,cloudAxes;
function box(id){
 const cv=$(id),w=cv.clientWidth,h=cv.clientHeight,r=Math.min(2.5,window.devicePixelRatio||1);
 if(!w||!h)return;
 cv.width=Math.round(w*r);cv.height=Math.round(h*r);
 const c=cv.getContext('2d');c.scale(r,r);
 const fs=w<420?11:12.5;
 function text(x,y,s,align='center',color=shade,font=fs+'px Consolas, "Microsoft JhengHei", sans-serif'){
  c.fillStyle=color;c.font=font;c.textAlign=align;c.textBaseline='middle';c.fillText(s,x,y);
 }
 function line(x1,y1,x2,y2,col=pale,th=1){
  c.strokeStyle=col;c.lineWidth=th;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();
 }
 return {c,w,h,fs,text,line};
}
function drawSimp(){
 let s=D.simp[mkey()],m=s.meta,j=s.history,v=j.at(-1);
 set('sourceName',part()+'　'+(a==='F'?'從動臂':'主動臂')+(link?'前臂':'上臂'));
 set('densityLabel',part()+'　設計域材料分布');
 $('densitykey').style.background=colors[a];
 mark('rho',scheme);
 html('simpvals',stats([['體積分率',pct(m.vol,1)],['歸一化柔度',fmt(v[3],3)],['六面體',m.hexes,'個'],['迭代',m.steps,'步']]));
 const hit=!m.end_reason.startsWith('9-');
 $('status').classList.toggle('alert',hit);
 set('status',hit?'到達迭代上限，尚未收斂。':'最近 9 步的柔度變動幅度小於 0.045%，末步最大更新量 '+fmt(v[5],4)+'。');
 set('summaryVol',s.grid.length+' 層六面體，濾波半徑 '+mm(m.filter_mm,2)+'。');
  html('loadTags',Object.entries(m.cases).map(([k,v])=>'<div><span>'+loads[k]+'</span><progress max="0.4" value="'+v[0]+'"></progress><b>'+pct(v[0],0)+'</b></div>').join(''));
 set('progress','全實心 = 1.00　·　'+m.steps+' 步');$('historyLink').href='03_analysis/volume/'+mkey()+'.csv';
 const depth=$('depth'),slice=()=>{
  const i=Math.min(s.grid.length-1, Math.floor(+depth.value*s.grid.length/1000))
  set('depthNow',(i+1)+' / '+s.grid.length+'  ·  '+mm((i+.5)*m.mm[2]))
  plotDensity(s.grid[i])
 };depth.oninput=slice;slice();historyPlot(j);
}
function plotDensity(g){
 const X=75.3,Z=link?60.4:63.4;
 const {c,w,h,text,line}=box('rho'),s=Math.min((w-54)/X,(h-39)/Z),ox=(w-X*s)/2+8,oy=(h-Z*s)/2-3;
 const x=n=>ox+(n+25.5)*s,y=n=>oy+(Z/2-n)*s,dx=X*s/g[0].length,dy=Z*s/g.length;
 const full=a==='F'?[0,110,104]:[118,85,182];
 const palette=Array.from({length:251},(_,i)=>'rgb('+full.map((v,j)=>Math.round(v*i/250+[232,238,239][j]*(1-i/250))).join(',')+')');
 for(const z of [-30,-15,0,15,30]){
  line(ox,y(z),ox+s*X,y(z),'#eff3f5');text(ox-7,y(z),z,'right');
 }
 for(const t of [-25,-10,5,20,35,49]){
  line(x(t),oy,x(t),oy+Z*s,'#eff3f5');text(x(t),oy+Z*s+14,t);
 }
 g.forEach((r,j)=>r.forEach((v,i)=>{
  if(v===255)return;
  c.fillStyle=v===253?'#f3b560':palette[v];c.fillRect(ox+dx*i,oy+dy*j,dx+.37,dy+.37);
 }));
 line(ox-1,oy-1,ox-1,oy+Z*s+1);line(ox-1,oy+Z*s+1,ox+s*X+1,oy+Z*s+1);
}
function historyPlot(hist){
 const {c,w,h,text,line}=box('history'),x0=36,right=w-16,y0=h-25,top=17;
 const high=Math.ceil(Math.max(...hist.map(t=>t[3]))*2)/2,low=Math.floor(Math.min(...hist.map(t=>t[3]))*2)/2;
 const X=i=>x0+(right-x0)*i/(hist.length-1),Y=v=>y0-(v-low)/(high-low)*(y0-top);
 for(let i=0;i<=4;i++){
  let n=low+(high-low)*i/4;line(x0,Y(n),right,Y(n));text(x0-6,Y(n),fmt(n,2),'right');
 }
 const freq=w>440?20:40;
 for(let i=0;i<hist.length-10;i+=freq)text(X(i),y0+15,i+1);
 text(right,y0+15,hist.length);
 c.setLineDash([4,5]);for(let i=1;i<hist.length;i++)if(hist[i][2]!==hist[i-1][2])line(X(i),top,X(i),y0,source,1.3);c.setLineDash([]);
 const points=()=>{c.beginPath();hist.forEach((p,i)=>{if(!i)c.moveTo(X(i),Y(p[3]));else c.lineTo(X(i),Y(p[3]))})};
 points();c.lineTo(right,y0);c.lineTo(x0,y0);c.closePath();c.fillStyle=colors[a]+'11';c.fill();
 points();c.strokeStyle=colors[a];c.lineWidth=2.15;c.lineJoin='round';c.stroke();c.fillStyle=colors[a];c.beginPath();c.arc(right,Y(hist.at(-1)[3]),3.5,0,7);c.fill();
}
const ramp=['#203769','#246b9f','#209397','#5cb798','#add684','#f0d660','#ec8b42','#c33335'];
const dep=['#eff3f7','#9abbd8','#4f8db6','#205484','#15284d'];
let renderer,scene,camera,mesh,cast,geoCache,glError=false;
let yaw=-1.23,elev=.34,zoom=1,hold={},pivot,magMax,selFace=-1,focus=false,savedScale=2;
function init3D(){
 if(renderer||glError)return;
 const area=$('viewport');
 try{
  renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
 }catch(err){
  glError=true;hide('glhint',false);set('glhint','瀏覽器未提供 WebGL 2。仍可切換載況閱讀下方表格，或在支援硬體加速的 Chrome 或 Edge 開啟。');hide('spot');return;
 }
 const cv=renderer.domElement;area.prepend(cv);
 renderer.setPixelRatio(Math.min(2,devicePixelRatio||1));renderer.setClearColor(0xffffff,0);
 scene=new T.Scene();camera=new T.OrthographicCamera(-1,1,1,-1,.1,2600);camera.up.set(0,0,1);
 cast=new T.Raycaster();scene.add(new T.HemisphereLight(0xffffff,0xc5d7ea,2.42));
 const sun=new T.DirectionalLight(0xffffff,1.54);sun.position.set(140,-280,360);scene.add(sun);
 const fill=new T.DirectionalLight(0xfff4ee,.76);fill.position.set(-120,260,160);scene.add(fill);
 const count=()=>Object.keys(hold).length,span=()=>{let v=Object.values(hold);return v.length===2?Math.hypot(v[0].x-v[1].x,v[0].y-v[1].y):0};
 cv.onpointerdown=e=>{if(e.button!==0)return;cv.setPointerCapture(e.pointerId);hold[e.pointerId]={x:e.clientX,y:e.clientY,d:0}};
 cv.onpointermove=e=>{
  const h=hold[e.pointerId];if(!h)return;
  let r=span(),dx=e.clientX-h.x,dy=e.clientY-h.y;h.x=e.clientX;h.y=e.clientY;h.d+=Math.hypot(dx,dy);
  if(r>0){zoom=limit(zoom*span()/r,.42,7);Object.values(hold).forEach(o=>o.d+=8)}
  else if(count()===1){yaw-=dx*.009;elev=limit(elev+dy*.009,-1.545,1.545)}
  render();
 };
 cv.onpointerup=e=>{
  let h=hold[e.pointerId];delete hold[e.pointerId];if(!h||h.d>5||count())return;
  let r=cv.getBoundingClientRect();
  cast.setFromCamera(new T.Vector2((e.clientX-r.left)*2/r.width-1,1-(e.clientY-r.top)*2/r.height),camera);
  const hit=cast.intersectObject(mesh,false)[0];selFace=hit?hit.faceIndex:-1;showFace();
 };
 cv.onpointercancel=e=>delete hold[e.pointerId];
 cv.addEventListener('wheel',e=>{e.preventDefault();zoom=limit(zoom*Math.exp(-.0014*e.deltaY),.42,7);render()},{passive:false});
}
function resetCamera(side='iso'){
 clearFocus();
 const sign=link?-1:1;
 yaw=sign*(side==='back'?-Math.PI/2:side==='front'?Math.PI/2:1.22);elev=side==='iso'?.38:0;zoom=1;
 if(mesh)render();
}
function render(){
 if(view!==1||!mesh||glError)return;
 let r=$('viewport'),w=r.clientWidth,h=r.clientHeight;
 if(!w||!h)return;
 const pr=renderer.getPixelRatio();
 if(renderer.domElement.width!==Math.floor(w*pr)||renderer.domElement.height!==Math.floor(h*pr))renderer.setSize(w,h,false);
 const u=Math.max(210/w,112/h)*.5/zoom;
 Object.assign(camera,{left:-u*w,right:u*w,bottom:-u*h,top:u*h});
 camera.position.set(550*Math.cos(yaw)*Math.cos(elev),550*Math.sin(yaw)*Math.cos(elev),550*Math.sin(elev)).add(pivot);
 camera.lookAt(pivot);camera.updateProjectionMatrix();renderer.render(scene,camera);
}
function showFace(){
 const id=selFace;
 if(focus&&id<0){set('spot','十字為單元峰值投影，可能在表面下。原始位置 ('+geoCache.peak.map(t=>fmt(t,1)).join(', ')+') mm');return}
 if(id<0||!geoCache){set('spot','拖曳旋轉 · 滾輪縮放 · 點選表面讀值');return}
 const g=geoCache;
 let pt=[0,0,0];for(let i=0;i<3;i++)for(let j=0;j<3;j++)pt[j]+=g.xyz[g.face[id*3+i]*3+j]/480;
 let v=g.vals[id],v1=field==='stress'?'利用率 '+pct(v):field==='rho'?'密度 '+pct(v):field==='delta'?'位移 '+mm(v,4):'相對振幅 '+pct(v);
 set('spot',v1+'　·　局部中心 ('+pt.map(t=>fmt(t,1)).join(', ')+') mm');
}
function clearFocus(){
 if(!focus)return;
 focus=false;zoom=1;hide('marker');set('hot','定位峰值');
 scale=savedScale;$('mag').value=scale;$('mag').disabled=false;
 pivot=new T.Vector3(...geoCache.origin);
}
function aim(){
 if(!geoCache||glError)return;
 if(focus){resetCamera();deform();showFace();return}
 focus=true;savedScale=scale;scale=0;$('mag').value=0;$('mag').disabled=true;
 selFace=-1;hide('marker',false);set('hot','顯示全件');
 pivot=new T.Vector3(...geoCache.peak);
 yaw=link?-1.42:1.42;elev=geoCache.peak[2]<0?-.96:.96;zoom=3.35;
 deform();showFace();
}
function drawStress(){
 clearFocus();
 let k=$('load').value,data=D.arms[a],l=data[design]['1.15'],key=l.parts[link],body=D.fields[key],cas=body.cases[k],p=cas.link.screen;
 const material=field==='rho';
 if(!cas.shape&&field==='shape')field='stress';
 hide('hot',field!=='stress'||!p);
 $('buck').disabled=!cas.shape;$('buck').title=cas.shape?'第一屈曲模態':'此載況未計算屈曲。請選水平全伸、垂直取放、全伸下壓或扳機。';
 mark('field',field);mark('design',design);hide('rangeInfo',false);
 set('feaName',part()+'　'+(design==='sliced'?'正式件':'同功能基準')+(link?'前臂':'上臂'));
 const b=data.reference['1.15'],r=data.sliced['1.15'];
 html('feaVals',stats([['兩連桿重量',fmt(l.grams,1),'g'],['兩連桿撓度',fmt(l.cases[k].mm,2),'mm'],['所選桿最大位移',fmt(cas.peakDisp,3),'mm'],['所選桿四面體',fmt(body.elements*.0001,1),'萬']]));
 $('feaStatus').classList.toggle('alert',cas.peak>=1||['straight_100','teach_down'].includes(k));
 const remark=k==='straight_100'?'全伸 100 g 已超出肩軸額定，僅供比較。':k==='teach_down'?'全伸下壓屬過載情境，請避免。':'';
 set('feaStatus',remark+(cas.peak>=1?'原始單元有局部超過材料篩選值。':'此載況的單元未超過材料篩選值。')+'連桿較基準減重 '+pct(1-r.grams/b.grams,2)+'。');
 let report=row('最大利用率',pct(cas.peak))+row('最小倍率 · 單元',fmt(1/cas.peak,2)+' ×');
 if(p){
  let [m,n,s]=p.stressMaxPlaneNormalShearMPa;
  report+=row('最小倍率 · 1.75 mm 平均',fmt(p.patchFactor,2)+' ×')+
    row('層內等效應力',fmt(m)+' MPa')+row('層間正應力',fmt(n)+' MPa')+row('層間剪應力',fmt(s)+' MPa');
 }
 if(cas.shape)report+=row('第一屈曲載荷倍率',fmt(cas.buckling,1)+' ×');
 html('stressVals',report);
 const [q,mass,ecc,acc,f,t]=data.loading[k];
 let str='J1 至 J5 依序為 '+q.slice(0,5).map(n=>fmt(n,1)+'°').join('、')+'。';
 if(mass)str+='指尖淨載 '+mass+' g。';
 for(const [key,n,u] of [['偏心',ecc,'mm'],['加速度',acc,'m/s²'],['施力',f,'N'],['施加力矩',t,'N·mm']])if(n)str+=key+' ('+n.join(', ')+') '+u+'。';
 set('caseNote',str);
 html('meshRows',Object.keys(data.reference).map(h=>{
  let x=data.reference[h].cases[k].mm,y=data.sliced[h].cases[k].mm;
  return '<tr'+(h==='1.15'?' class="chosen"':'')+'><td>'+h+'</td><td>'+fmt(x,3)+'</td><td>'+fmt(y,3)+'</td><td>'+signed(100*(y/x-1),1)+'%</td></tr>';
 }).join(''));
 const directions={stress:'以層內 20、層間正向 8、層間剪切 5.5 MPa 作工程篩選。三項應力分別除以篩選值，平方加總後開根號。為看清低值區，色帶用平方根刻度，100% 飽和。',delta:'色帶表示連桿各節點的實際計算位移量。最大值取自此載況的整體網格。位移方向由三維變形呈現。',rho:'由 Bambu Studio 擠出路徑估算局部沉積量，經空間平滑與質量校正。表面多為實壁，內部填充看不到。',shape:'線彈性屈曲第一模態，將最大振幅歸一化。倍率是理想結構的載荷比，無法代表實際破壞或疲勞壽命。'};
 set('fieldNote',directions[field]);
 const list=material?dep:ramp;
 $('gradient').style.background='linear-gradient(to right,'+list.join(',')+')';
 html('graduation',[0,.25,.5,.75,1].map(t=>'<span>'+(field==='delta'?fmt(cas.peakDisp*t,cas.peakDisp<1?3:2)+(t===1?' mm':''):field==='stress'?pct(t*t,t===.25||t===.75?2:0):pct(t,0))+'</span>').join(''));
 hide('rangeInfo',material);set('scaleName',field==='shape'?'模態振幅':'變形倍率');
 set('scale',scale+(field==='shape'?' mm':' ×'));
 init3D();
 if(glError)return;
 if(mesh){scene.remove(mesh);mesh.geometry.dispose();mesh.material.dispose()}
 const xyz=new Int16Array(fileBytes(body.xyz).buffer),face=new Uint16Array(fileBytes(body.tri).buffer);
 const dis=cas[field==='shape'?'shape':'delta'],vec=new Int16Array(fileBytes(dis.data).buffer),peak=cas.peakDisp;
 const mag=new Float32Array(body.ne);magMax=0;
 for(let j=0;j<body.ne;j++){mag[j]=Math.hypot(vec[j*3],vec[j*3+1],vec[j*3+2])*dis.scale;magMax=Math.max(magMax,mag[j])}
 const cells=material?fileBytes(body.rho):fileBytes(cas.stress),vals=new Float32Array(body.outer);
 const col=new Float32Array(face.length*3),pos=new Float32Array(face.length*3);
 const palette=list.map(c=>new T.Color(c)),paint=new T.Color();
 const span=field==='delta'?peak:1;
 for(let i=0;i<body.outer;i++){
  let v=cells[i]/255;
  if(field==='stress')v=2.25*v*v;
  if(field==='delta'||field==='shape'){
   v=(mag[face[i*3]]+mag[face[i*3+1]]+mag[face[i*3+2]])/3;
   if(field==='shape')v/=magMax;
  }
  vals[i]=v;const f=limit(field==='stress'?Math.sqrt(v):v/span,0,1)*(palette.length-1),idx=Math.min(list.length-2,Math.floor(f));
  paint.copy(palette[idx]).lerp(palette[idx+1],f-idx);
  for(let j=0;j<3;j++)paint.toArray(col,9*i+3*j);
 }
 geoCache={face,xyz,vec,coef:dis.scale,vals,origin:body.origin,peak:p?.maxPoint};selFace=-1;showFace();
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('color',new T.BufferAttribute(col,3));
 pivot=new T.Vector3(...body.origin);
 mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.88,metalness:0}));
 scene.add(mesh);deform();
}
function deform(){
 set('scale',scale+(field==='shape'?' mm':' ×'));
 if(!mesh||glError)return;
 const {face,xyz,vec,coef}=geoCache,g=mesh.geometry,pos=g.attributes.position;
 let size=field==='rho'?0:field==='shape'?scale*coef/magMax:scale*coef;
 for(let i=0;i<face.length;i++){
  const n=face[i]*3;
  for(let d=0;d<3;d++)pos.array[i*3+d]=xyz[n+d]/160+vec[n+d]*size;
 }
 pos.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();render();
}
function caseList(){
 const keys=Object.keys(D.arms[a].loading);
 html('load',keys.map(k=>'<option value="'+k+'">'+caseNames[k]+'</option>').join(''));
 $('load').value=a==='F'?'pickup_100':'trigger';
}
const GRAM=[0,50,100,125,100],TH=.980665;
const demand=v=>$('reserve').checked?v*1.1+.04+.00014709975*GRAM[weight]:v;
const mapColor=t=>t<.8?'#17646e':t<=1?'#50b799':'#ec9d50';
function drawCloud(){
 mark('weight',weight);
 const {c,w,h,text,line,fs}=box('cloud');
 const q=Math.min((w-52)/490,(h-58)/580),x0=(w-490*q)/2+12,y0=(h+580*q)/2-6;
 const X=n=>x0+q*n,Y=n=>y0-q*n;
 cloudAxes={x0,y0,q};
 const off=4+5*weight;
 c.fillStyle='#dbe4e6';c.fillRect(x0,Y(580),490*q,580*q);
 const step=q<.6?100:50;
 for(let x=0;x<=480;x+=step)text(X(x),y0+14,x);
 for(let z=0;z<=570;z+=step)text(x0-8,Y(z),z,'right');
 text(x0,Y(580)-13,'桌面上方高度 Z (mm)','left',ink);
 text(X(245),y0+29,'水平半徑 R (mm)','center',ink);
 let count=0,mx=0;
 for(let v of D.reach){
  let ratio=demand(v[off])/TH;
  c.fillStyle=mapColor(ratio);c.fillRect(X(v[0]-2.50),Y(v[1]+2.50),5*q+.43,5*q+.43);
  if(ratio<=1){count++;mx=Math.max(mx,v[0])}
 }
 for(let i=0;i<=480;i+=step)line(X(i),Y(0),X(i),Y(580),'#ffffff4a',.82);
 for(let i=0;i<=570;i+=step)line(x0,Y(i),X(490),Y(i),'#ffffff4a',.82);
 const x=X(at[0]),y=Y(at[1]),d=lookup.get(at.join(','));
 c.setLineDash([4,4]);line(x0,y,X(490),y,'#112b4299',1.15);line(x,Y(0),x,Y(580),'#112b4299',1.15);c.setLineDash([]);
 c.lineWidth=2.1;c.strokeStyle='#fff';c.fillStyle='#182d45';c.beginPath();c.arc(x,y,5.8,0,7);c.fill();c.stroke();
 const bubble=at[0]+' / '+at[1],bw=c.measureText(bubble).width+18;
 let bx=limit(x+10,x0,X(490)-bw),by=y>Y(520)?y-31:y+12;
 c.fillStyle=ink;c.fillRect(bx,by,bw,24);text(bx+bw/2,by+12,bubble,'center','#ffffff');
 set('where','R '+at[0]+'　·　Z '+at[1]+' mm');
 let data=[['格點最遠半徑',mx,'mm'],['額定內格數',count,'格']];
 let note='此點沒有通過的姿態。請換一個位置。',joints='';
 if(d){
  const v=demand(d[off]),ratio=v/TH;
  data.push(['扭矩需求',fmt(v,3),'N·m'],['占額定',pct(ratio)]);
  note=(v<=TH?'低於或等於':'超過')+'額定 0.981 N·m，'+(v<=TH?'剩餘 ':'超出 ')+fmt(Math.abs(TH-v),3)+' N·m。'+(v>TH?'請縮小半徑或改變高度。':'請再核對夾取方向與整條路徑。');
  joints='<h3>此格的最低扭矩姿勢</h3>'+row('指尖向下俯角',fmt(d[off+1],0)+'°')+
    [2,3,4].map((j,i)=>row('J'+j+'　'+['肩','肘','腕'][i],fmt(d[off+j],1)+'°')).join('')+row('重力矩峰值',fmt(d[off],3)+' N·m');
 }
 html('mapstats',stats(data));html('jointdata',joints);set('selection',note);$('selection').classList.toggle('alert',!d||demand(d[off])>TH);
 let note2='本圖有 '+D.reach.length.toLocaleString('en-US')+' 個幾何格點。';
 if(weight===4)note2+='假設另加相機 30 g 和線材 15 g，只計入重量。';
 if($('reserve').checked)note2+='靜矩放大 10%，再加 0.040 N·m 阻力與淨載偏心 15 mm。';
 else note2+='目前只計算重力。';
 const k=[['empty','empty_with_margin'],[],['100g','100g_with_margin'],[],[null,'100g_camera_margin']][weight][Number($('reserve').checked)];
 if(k&&D.bounds.all[k])note2+='連續搜尋得最大半徑約 '+mm(D.bounds.all[k].radius)+'。';
 note2+='格點及連續搜尋均無實測保證。';
 set('mapNote',note2);
}
function bindCloud(){
 let down=false,pick=e=>{
  if(!cloudAxes)return;
  let r=$('cloud').getBoundingClientRect(),{x0,y0,q}=cloudAxes;
  at=[limit(5*Math.round((e.clientX-r.left-x0)/(q*5)),5,485),limit(5*Math.round((y0-e.clientY+r.top)/(q*5)),5,575)];
  drawCloud();
 };
 let cv=$('cloud');
 cv.onpointerdown=e=>{down=true;cv.setPointerCapture(e.pointerId);pick(e)};
 cv.onpointermove=e=>{if(down)pick(e)};cv.onpointerup=cv.onpointercancel=()=>down=false;
 cv.onkeydown=e=>{
  const step={ArrowRight:[5,0],ArrowLeft:[-5,0],ArrowUp:[0,5],ArrowDown:[0,-5]}[e.key];if(!step)return;
  e.preventDefault();at=at.map((x,i)=>limit(x+step[i],5,i?575:485));drawCloud();
 };
}
function draw(){
 document.documentElement.style.setProperty('--accent',colors[view===2?'F':a]);mark('view',view);mark('link',link);
 hide('common',view===2);hide('payload',view!==2);
 ['topology','elastic','workspace'].forEach((id,n)=>hide(id,n!==view));
 set('heading',['材料放在哪裡','連桿受力與變形','能把物品送到哪裡'][view]);
 [drawSimp,drawStress,drawCloud][view]();
}
function go(n){view=Number(n);draw();window.scrollTo(0,0)}
function bind(){
 $('arm').onchange=e=>{a=e.target.value;caseList();draw()};
 button('link',n=>{link=Number(n);resetCamera();draw()});button('view',go);button('goto',go);
 button('rho',n=>{scheme=n;drawSimp()});button('weight',n=>{weight=Number(n);drawCloud()});
 button('design',n=>{design=n;drawStress()});button('field',n=>{field=n;drawStress()});
 for(let k of ['iso','front','back'])$(k).onclick=()=>{resetCamera(k);deform();showFace()};
 $('hot').onclick=aim;
 $('mag').oninput=e=>{scale=+e.target.value;deform()};$('load').onchange=drawStress;
 $('reserve').onchange=drawCloud;
 bindCloud();caseList();resetCamera();
 let raf;const fit=()=>{cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>[drawSimp,render,drawCloud][view]())};
 window.addEventListener('resize',fit);window.addEventListener('beforeprint',draw);window.addEventListener('afterprint',fit);
 new ResizeObserver(fit).observe(document.querySelector('main'));
}
async function boot(){
 const raw=new Blob([fileBytes($('blob').textContent)]).stream().pipeThrough(new DecompressionStream('deflate'));
 [D,T]=await Promise.all([new Response(raw).json(),import('data:text/javascript;base64,'+$('lib').textContent)]);
 $('lib').remove();$('blob').remove();D.extra=JSON.parse($('extra').textContent);
 lookup=new Map(D.reach.map(t=>[t[0]+','+t[1],t]));bind();
 const id=['#simp','#fea','#reach'].indexOf(location.hash);if(id>0)view=id;
 draw();hide('loading');document.body.dataset.ready='yes';
}
boot().catch(err=>{console.error(err);set('loading','開啟失敗。請解壓縮到同一資料夾，改用近期版本的 Edge 或 Chrome。 '+err.message);document.body.dataset.ready='error'});
