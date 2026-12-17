/* The display scene is separate from the engineering and manufacturing meshes.
   Millimetres, world Z up, right handed. No fetch, tracking, local storage or hardware API. */
const $=id=>document.getElementById(id), each=(s,f)=>document.querySelectorAll(s).forEach(f);
const val=(id,x)=>$(id).textContent=x,hide=(id,off=true)=>$(id).hidden=off,checked=id=>$(id).checked;
const xyz=n=>n.toFixed(1),fac=(n,d=2)=>Number(n).toFixed(d),rad=Math.PI/180,clip=(x,a,b)=>Math.max(a,Math.min(b,x));
const pad=x=>('0'+x).slice(-2);
const paletteJ=/*HUES*/{};
const plateNames=['00A　尺寸','00B　傳動','01　主動臂','02　從動臂','03L　主臂底座','03F　從臂底座','04　夾爪','05　齒輪傳動','06L　主臂護蓋','06F　從臂護蓋','00C　分岔試片'];
$('filesBtn').onclick=()=>$('files').showModal(); $('closeFiles').onclick=()=>$('files').close();
function bytes(s){const t=atob(s),p=new Uint8Array(t.length);for(let i=0;i<t.length;i++)p[i]=t.charCodeAt(i);return p}
function decode(g){const a=bytes(g.data),geo=new T.BufferGeometry(),n=g.N*3,q=new Uint16Array(a.buffer,0,n),xyz=new Float32Array(n);
 for(let k=0;k<n;k++)xyz[k]=q[k]*g.step[k%3]+g.a[k%3];
 geo.setAttribute('position',new T.BufferAttribute(xyz,3));geo.setAttribute('normal',new T.BufferAttribute(new Int8Array(a.buffer,2*n,n),3,true));
 const Index=g.N>65535?Uint32Array:Uint16Array;
 geo.setIndex(new T.BufferAttribute(new Index(a.buffer,(n*3+3)&~3,3*g.F),1));geo.computeBoundingBox();geo.computeBoundingSphere();delete g.data;return geo}
function openMatchedView(){
 const hit=/^#lead-(\d)-([0-6])-(\d{1,2})-([LF])-([01])-([012])$/.exec(location.hash);
 if(!hit||+hit[3]>=12)return;
 const [,i,j,k,side,cam,caps]=hit;
 const s=(/*POSES*/[])[+i]?.[+j];if(!s)return;
 playing=spin=false;clearSel();mode='pose';pose='manual';q=s.angles[side].slice();arm=side;
 $('width').value=s.width;$('apart').value=0;$('payload').value=(s.load && side==='F'?100:0);
 for(const key of ['desk','xray','accent','weightCam'])$(key).checked=false;
 $('cam').checked=cam==='1';$('wire').checked=$('bolt').checked=true;
 $('cap').checked=caps!=='0';$('short').checked=caps==='1';
 place();refresh();az=+k*30*rad;alt=16*rad;camLock=false;syncView();fitAll();
 $('panel').scrollTop=0;
}
async function boot(){
 if(!window.DecompressionStream)throw new Error('瀏覽器版本過舊，請用新版 Chrome 或 Edge。');
 const packed=new Blob([bytes($('packedScene').textContent)]).stream().pipeThrough(new DecompressionStream('deflate'));
 [D,T]=await Promise.all([new Response(packed).json(),import('data:text/javascript;base64,'+$('module').textContent)]);
 $('packedScene').remove();$('module').remove();
 D.plates.forEach((p,i)=>{const row=$('plateTable').insertRow();[plateNames[i],p.parts,fac(p.total_g),p.studio_time].forEach(s=>{row.insertCell().textContent=s})});
 if(!D.trial.length)document.querySelector('[data-mode=trial]').hidden=true;
 if(!D.trial.length)each('[data-att]:not([data-att=show])',b=>b.hidden=true);
 if(D.trial.length<18)caseNo=0;
 val('loading','正在建立零件和線束…');
 await new Promise(resolve=>requestAnimationFrame(resolve));
 geo=D.meshes.map(decode);J=D.J.map(M);G=M(D.G);Ginv=G.clone().invert();
 init3D();makeScene();initUI();setMode('pose');openMatchedView();window.addEventListener('hashchange',openMatchedView);draw();hide('start');animate();
 document.body.dataset.ready='yes';
}
let T,D,J,G,Ginv,geo,world,camera,renderer,stage,shade,grid,light,sun,target,rear,rig,items=[],wires=[],fixed=[],props=[],runitem,clock=0,axis,materials={},center,unit=1,az,alt,sw,sh,hover=false,doRender=true;
let mode='pose',arm='both',pose='show',caseNo=15,ct=0,stepNo=0,part=0,playing=false,spin=false,selected=null,solo=false,setView=true,camLock=false;
let q=[],width=40,ap=0,row=null,rigMin=99,handMin=99,metric,frame,timer=0;
let stepNames=[],stepSet=[],leaderQ,leaderRig;
const intro=[51,-12,12,26,2.789,41.475],tr=()=>D.trial[caseNo],gs=()=>stepSet[stepNo];
const M=x=>new T.Matrix4().set(...x),V=(...x)=>new T.Vector3(...x),move=(x=0,y=0,z=0)=>new T.Matrix4().makeTranslation(x,y,z),rot=a=>new T.Matrix4().makeRotationZ(a*rad);
const pos=(m,x=[0,0,0])=>V(...x).applyMatrix4(m);
const mm=(...m)=>m.reduce((a,t)=>a.multiply(t),new T.Matrix4());
function fk(q){let n=[J[0]];for(let i=1;i<=6;i++)n[i]=mm(n[i-1],J[i],rot(q[i-1]));return n}
function shifted(k){if(/^F6[234]/.test(k))return move((width-40)*(k.endsWith('R')?.5:-.5));
 if(['F61','F6horn','F6screw'].includes(k))return rot((width-40)*10/2.512);return null}
function setMatrix(m,tm){m.matrix.copy(tm);m.matrixWorldNeedsUpdate=true}
function init3D(){
 world=new T.Scene(); camera=new T.OrthographicCamera(-1,1,1,-1,.5,7600);camera.up.set(0,0,1);
 renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
 renderer.setPixelRatio(Math.min(2,devicePixelRatio||1));renderer.setClearColor(0xffffff,0);
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 $('scene').appendChild(renderer.domElement);renderer.domElement.setAttribute('aria-label','可旋轉的雙臂總成');renderer.domElement.tabIndex=0;
 renderer.domElement.addEventListener('webglcontextlost',()=>{hide('start',false);val('loading','3D 顯示已中斷，請重新整理頁面。')});
 center=V(96,0,160);orient([-1.09,-1,.51]);
 const sky=new T.HemisphereLight(0xf5fbff,0xd1ddf2,1.74);sky.position.set(0,0,1);world.add(sky);
 target=new T.Object3D();world.add(target);
 light=new T.DirectionalLight(0xfff6e8,2.15);light.castShadow=true;world.add(light);light.target=target;
 light.shadow.mapSize.set(1536,1536);light.shadow.bias=-.00045;light.shadow.normalBias=.21;light.shadow.radius=2;
 sun=new T.DirectionalLight(0xe6f4ff,.84);world.add(sun);sun.target=target;
 rear=new T.DirectionalLight(0xfffaf5,1.26);world.add(rear);rear.target=target;
 shade=new T.Mesh(new T.PlaneGeometry(3000,3000),new T.ShadowMaterial({color:0x354f61,transparent:true,opacity:.115,depthWrite:false}));
 shade.receiveShadow=true;shade.position.z=-.12;world.add(shade);
 axis=$('axis').getContext('2d');renderSize();
 new ResizeObserver(()=>{renderSize();if(!camLock)fitAll();doRender=true}).observe($('scene'));
}
function renderSize(){
 const r=$('scene').getBoundingClientRect();sw=Math.max(1,r.width);sh=Math.max(1,r.height);
 renderer.setSize(sw,sh,false);syncView();
}
function orient(v){az=Math.atan2(v[1],v[0]);alt=Math.atan2(v[2],Math.hypot(v[0],v[1]))}
function syncView(){
 let direction=V(Math.cos(az)*Math.cos(alt),Math.sin(az)*Math.cos(alt),Math.sin(alt));
 camera.position.copy(center).addScaledVector(direction,2380);camera.lookAt(center);
 camera.left=-sw*unit/2;camera.right=sw*unit/2;camera.top=sh*unit/2;camera.bottom=-sh*unit/2;
 camera.updateProjectionMatrix();camera.updateMatrixWorld();
 const right=V().setFromMatrixColumn(camera.matrixWorld,0),up=V().setFromMatrixColumn(camera.matrixWorld,1);
 const size=clip(Math.max(sw,sh)*unit*.66,36,1180);
 target.position.copy(center);
 light.position.copy(center).addScaledVector(direction,600).addScaledVector(right,-700).addScaledVector(up,560);light.position.z+=900;
 sun.position.copy(center).addScaledVector(right,700).addScaledVector(direction,350);
 rear.position.copy(center).addScaledVector(direction,-850).addScaledVector(up,500);rear.position.z+=500;
 let b=light.shadow.camera;b.left=b.bottom=-size;b.right=b.top=size;b.near=2;b.far=4000;b.updateProjectionMatrix();
 doRender=true;
}
function paint(key) {
 if(!materials[key]){
  const metal=['power','screw','idler','metal','steel','M3','PA2'].includes(key);
  materials[key]=new T.MeshStandardMaterial({color:D.pal[key]||key,roughness:metal?.43:.58,metalness:metal?.27:.02});
 }
 return materials[key];
}
function where(a){return arm==='both'?(a==='L'?250:-250):0}
function displayed(a){return arm==='both'||arm===a||(arm==='tool'&&a==='F')}
function object(g,c,sh=true){let m=new T.Mesh(g,paint(c));m.matrixAutoUpdate=false;m.castShadow=sh;m.receiveShadow=sh;world.add(m);return m}
function makeScene(){
 for(let d of D.parts){
  const o=object(geo[d.mesh],d.color);
  d.hull=new Float32Array(d.hull);o.userData={d,local:M(d.mat)};items.push(o);
 }
 for(let a of ['F','L']){
  for(let [k,j] of Object.entries(D.fixtures)){
   let o=object(geo[j],k.startsWith('C')?'#5f7686':'#698fa1');o.userData={a,k};fixed.push(o)
  }
  for(let p of Object.values(D.cables[a])){
   p.raw=new Int16Array(bytes(p.raw).buffer);
  }
  for(let k of (a==='L'?['01','12','23','34','45','56']:['01','12','23','34','45','56','CAM'])){
   const cam=k==='CAM',r=cam?2:1.6,h=cam?187:(a==='F'&&k==='56'?75:74);
   const o=object(cord(h,10),cam?'cam':'bus',false);
   const title=cam?'腕部相機預留線':(k[0]==='0'?'主板':'J'+k[0])+' → J'+k[1]+' 伺服線';
   o.userData={a,k,r,h,d:{k:a+'_'+k,arm:a,who:title,layer:'cord',color:cam?'cam':'bus'}};wires.push(o)
  }
 }
 for(let i=0;i<2;i++){let o=object(new T.BoxGeometry(1,1,1),'#a7bbca',true);props.push(o)}
 runitem=object(new T.BoxGeometry(1,1,1),'#e7ad38');runitem.userData.box=runitem.geometry;
}
function cord(n,r){
 const g=new T.BufferGeometry(),p=new Float32Array(n*r*3),f=[];
 for(let j=0;j<n-1;j++)for(let i=0;i<r;i++){let a=j*r+i,b=j*r+((i+1)%r);f.push(a,b,b+r,a,b+r,a+r)}
 g.setAttribute('position',new T.BufferAttribute(p,3).setUsage(T.DynamicDrawUsage));
 g.setAttribute('normal',new T.BufferAttribute(p.slice(),3).setUsage(T.DynamicDrawUsage));g.setIndex(f);return g
}
function span(a,k,out){
 const src=D.cables[a][k],{angles:t,angle:j,raw:x,parent:n,shape}=src;
 const tf=(a==='L'?leaderRig:rig)[n].elements,ang=j?(a==='L'?leaderQ:q)[j-1]:0,count=shape[1],stride=count*3;
 let l=0,h=t.length-1;
 while(h>l+1){let m=(l+h)>>1;if(t[m]<=ang)l=m;else h=m}
 const blend=l===h?0:clip((ang-t[l])/(t[h]-t[l]),0,1);
 const extra=k==='C12'?D.cables.F.C12s.raw:null,f=extra?1-Math.cos(q[1]*rad):0;
 function get(ix){
  let a=l*stride+ix,b=h*stride+ix;
  const z=x[a]*(1-blend)+x[b]*blend;
  return (extra?z+(extra[a]*(1-blend)+extra[b]*blend-z)*f:z)*.02
 }
 for(let i=0;i<stride;i+=3){
  let e=get(i),u=get(i+1),v=get(i+2);
  out.push(V(tf[0]*e+tf[4]*u+tf[8]*v+tf[12],tf[1]*e+tf[5]*u+tf[9]*v+tf[13],tf[2]*e+tf[6]*u+tf[10]*v+tf[14]));
 }
}
function weave(o){
 const {a,k,r,h}=o.userData,pts=[],y=where(a),g=o.geometry;
 if(k==='CAM'){
  for(let key of ['CG05','C12','C23','C34','C45','C56','CG52']){
   if(key==='C12'||key==='CG52')pts.pop();span(a,key,pts);
  }
 }else{
  span(a,k+'a',pts);span(a,k+'b',pts);
  if(k==='56'&&a==='F')pts.push(pos(mm(rig[5],G),[4.95,14,-45]));
 }
 // rotation-minimising frames. Short transitions along straight raceways use the guide endpoints.
 const p=g.attributes.position,n=g.attributes.normal,u=V(),v=V(),dir=V();
 const N=pts.length;let ix=0;
 for(let i=0;i<N;i++){
  let cur=pts[i];dir.subVectors(pts[Math.min(i+1,N-1)],pts[Math.max(i-1,0)]).normalize();
  if(i===0){u.set(0,0,1);if(Math.abs(dir.z)>.95)u.set(1,0,0)}
  v.crossVectors(dir,u).normalize();u.crossVectors(v,dir).normalize();
  for(let m=0;m<10;m++){
   let c=Math.cos(m*.2*Math.PI),s=Math.sin(m*.2*Math.PI);
   let X=u.x*c+v.x*s,Y=u.y*c+v.y*s,Z=u.z*c+v.z*s;
   n.setXYZ(ix,X,Y,Z);p.setXYZ(ix++,cur.x+X*r,cur.y+Y*r,cur.z+Z*r)
  }
 }
 if(N!==h)throw Error('線束節點數 '+a+k+' '+N+'/'+h);
 n.needsUpdate=p.needsUpdate=true;g.computeBoundingSphere();g.computeBoundingBox();setMatrix(o,move(0,y,0));
}


const tool=()=>arm==='tool',step=()=>mode==='steps',trial=()=>mode==='trial';
const currentWidth=()=>parseFloat($('width').value);
function floorCheck(h,mat,lo){
 const m=mat.elements,x=m[2],y=m[6],z=m[10],offset=m[14];
 for(let i=0;i<h.length;i+=3){const zz=x*h[i]+y*h[i+1]+z*h[i+2]+offset;if(zz<lo)lo=zz}
 return lo;
}
function selectedColor(o,c){
 let mat=paint(c);
 if(o===selected){
  if(!o.userData.glow){o.userData.glow=mat.clone();o.userData.glow.emissive.set(0x096875);o.userData.glow.emissiveIntensity=.61}
  mat=o.userData.glow
 }
 if(!step()&&o.userData.d?.layer==='cover'&&checked('xray')&&o!==selected){
  if(!o.userData.translucent){const film=mat.clone();film.transparent=true;film.opacity=.22;film.depthWrite=false;o.userData.translucent=film}
  mat=o.userData.translucent
 }
 if(mat!==o.material)o.material=mat
}
function place(){
 if(trial()){
  row=tr().rows[ct];q=row.slice(0,6);width=row[6];
 }else if(step()){width=gs().w;q=(gs().pose||D.preset.sample).slice()}
 else{width=currentWidth();q[5]=3+(width-2)*81/80}
 rig=fk(q);const all=arm==='both',hand=tool(),instr=step();
 leaderQ=trial()?q.map((v,i)=>v+tr().offset[i]):q;leaderRig=leaderQ===q?rig:fk(leaderQ);
 ap=mode==='pose'?+$('apart').value:0;
 const lid=checked('cap'),bus=checked('wire'),bolts=checked('bolt'),mark=checked('accent'),hcam=checked('cam'),fixture=checked('desk');
 let minF=999,minL=999;
 for(let o of items){
  const {d,local}=o.userData,k=d.k,isScrew=d.layer==='screw';
  if(d.layer==='cover')o.geometry=geo[!instr&&!hand&&checked('short')&&lid?d.referenceMesh:d.mesh];
  const adjustment=shifted(k);
  let mt=hand?Ginv:(d.arm==='L'?leaderRig:rig)[d.n];
  if(adjustment)mt=mm(mt,G,adjustment,Ginv);
  mt=mm(mt,local);
  if(!hand&&mode==='pose'&&d.hull.length){
   if(d.arm==='L')minL=floorCheck(d.hull,mt,minL);
   else minF=floorCheck(d.hull,mt,minF);
  }
  if(instr&&!hand){
   const t=gs(),from=t.shift[k],bolt=t.fast[k],b=Object.keys(t.fast).length>0;
   o.visible=!!(from||bolt||t.fixed.includes(k));
   if(!o.visible)continue;
   const dt=from?1-clip(part/(b?.64:1),0,1):bolt?1-clip((part-.64)/.36,0,1):0;
   if(from||bolt){
    const delta=from||bolt;
    mt=mm(move(...delta.map(x=>x*dt)),mt);
    if(bolt&&part<.64)o.visible=false
   }
  }else if(instr){
   const from=gs().begin[k],to=gs().end[k],tight=gs().step==='tight';
   o.visible=!!(from||(tight&&part>=.53&&to));
   if((k==='T74'&&gs().step==='release'||k==='T82'&&tight)&&part>=.999)o.visible=false;
   if(!o.visible)continue;
   const u=tight?Math.min(1,part/.53):part;
   const delta=to.map((x,i)=>from?from[i]*(1-u)+x*u:x);
   if(tight&&!from)delta[2]+=85*(1-clip((part-.53)/.31,0,1));
   if(tight&&k==='T82')delta[2]+=25*clip((part-.84)/.16,0,1);
   mt=mm(move(...delta),mt)
  }else{
   o.visible=(hand?(d.arm==='F'&&d.n===5):displayed(d.arm))&&d.layer!=='jig'&&(!isScrew||bolts)&&(d.layer!=='cover'||lid)&&(d.layer!=='plug'||(!hand&&bus&&ap===0));
   if(!o.visible)continue;
   const delta=(hand?d.extra:d.explode).map(x=>x*ap);
   delta[1]+=where(d.arm);mt=mm(move(...delta),mt)
  }
  setMatrix(o,mt);if(solo)o.visible=o===selected;
  let c=isScrew&&(mark||instr)?(d.fast==='M3'?'M3':'PA2'):d.color;
  if(checked('twoTone')&&d.plate&&paletteJ[d.k])c=paletteJ[d.k].hue;
  if(instr&&k.startsWith('F64'))c='guide';if(instr&&k.startsWith('F63'))c='rack';
  selectedColor(o,c)
 }
 rigMin=minF;handMin=minL;
 for(let o of wires){
  const {k,a}=o.userData;
  o.visible=!hand&&ap===0&&displayed(a)&&(instr?(gs().lead&&(k!=='CAM'||gs().step==='camera')):(k==='CAM'?hcam:bus))&&(!solo||selected===o);
  if(o.visible){weave(o);selectedColor(o,k==='CAM'?'cam':(lid&&!checked('xray')?'bus':'#ED6D39'))}
 }
 for(let o of fixed){
  o.visible=!hand&&!instr&&fixture&&displayed(o.userData.a)&&!solo;
  if(o.visible)setMatrix(o,move(0,where(o.userData.a),0))
 }
 shade.visible=!hand&&!instr&&!solo&&!ap;
 runitem.visible=trial()&&arm!=='L'&&!solo;
 for(let [i,o] of props.entries())o.visible=runitem.visible&&!tr().flat&&(!tr().lip||!i);
 if(runitem.visible){
  let b=move(0,where('F'),0),sample=tr(),sz=sample.object;
  runitem.geometry=sample.block?geo[sample.mesh]:runitem.userData.box;
  runitem.material=paint(sample.block==='B1'?'#739dc9':'#e7ad38');
  setMatrix(runitem,mm(b,M(row.slice(9,25)),sample.block?new T.Matrix4():new T.Matrix4().makeScale(...sz)));
  if(sample.lip)setMatrix(props[0],mm(b,move((107+sample.lip)/2,0,13),new T.Matrix4().makeScale(sample.lip-107,18,26)));
  else if(!sample.flat)for(let i=0;i<2;i++)setMatrix(props[i],mm(b,M(i===0?sample.start:sample.end),move(0,-(sz[1]+sample.p)/2,0),new T.Matrix4().makeScale(53,sample.p,32)));
 }
 if(selected&&!selected.visible){selected=null;solo=false;hide('selection');$('lookup').value=''}
 world.updateMatrixWorld(true);
 if(!hand&&!instr)metrics();updatePanel();doRender=true;
}
function metrics(){
 let tip=pos(mm(rig[5],G),[0,0,78.5]);
 if(trial()){
  const tau=row.slice(25,30),peak=Math.max(...tau);
  metric={p:tip,need:peak,j:tau.indexOf(peak)+1,raw:0};return;
 }
 const payload=+$('payload').value,mass=D.mass[checked('weightCam')?'C':'F'];
 let moment=tip.clone().multiplyScalar(payload),m=payload,torque=[];
 for(let i=5;i>0;i--){
  const [g,x]=mass[i];moment.addScaledVector(pos(rig[i],x),g);m+=g;
  const r=moment.clone().addScaledVector(pos(rig[i]),-m),a=V().setFromMatrixColumn(rig[i],2);
  torque[i-1]=Math.abs((r.y*a.x-r.x*a.y)*9.80665e-6)
 }
 const peak=Math.max(...torque);
 metric={p:tip,raw:peak,need:peak*1.1+.04+payload*9.80665*.000015,j:torque.indexOf(peak)+1};
}
function visible(list){return list.filter(m=>m.visible)}
function fitAll(single=false){
 if(!items.length)return;
 syncView();
 const Vcs=camera.matrixWorldInverse;
 const bbox=new T.Box3(),c=new T.Box3(),mat=new T.Matrix4();
 for(let o of single&&selected?[selected]:[...items,...wires,...fixed,...props,runitem]){
  const guide=step()&&!tool()&&o.userData.d&&!single&&!solo?gs():null;
  const name=o.userData.d?.k;
  if(!o.visible&&!guide?.fast[name])continue;
  const g=o.geometry;if(!g.boundingBox)g.computeBoundingBox();
  mat.multiplyMatrices(Vcs,o.matrix);
  c.copy(g.boundingBox).applyMatrix4(mat);bbox.union(c)
  const ext=guide&&(guide.shift[name]||guide.fast[name]);
  if(ext){
   const offset=V(...ext).applyMatrix3(new T.Matrix3().setFromMatrix4(Vcs));
   const dt=guide.shift[name]?1-clip(part/(Object.keys(guide.fast).length?.64:1),0,1):1-clip((part-.64)/.36,0,1);
   c.translate(offset.clone().multiplyScalar(-dt));bbox.union(c);
   c.translate(offset);bbox.union(c)
  }
 }
 if(bbox.isEmpty())return;
 const size=bbox.getSize(V()),middle=bbox.getCenter(V()).applyMatrix4(camera.matrixWorld);
 const marginX=sw>600?54:25,marginY=sh>470?90:60;
 unit=Math.max(size.x/Math.max(80,sw-marginX*2),size.y/Math.max(95,sh-marginY*2),.009);
 if(single)unit*=1.18;
 else if(trial())unit*=1.14;
 else if(step())unit*=1.04;
 center.copy(middle).addScaledVector(V().setFromMatrixColumn(camera.matrixWorld,1),unit*(single?-(sh<440?31:43):sh>470?1:17));
 camLock=!!single;syncView();
}
function readAxes(){
 const ctx=axis,n=190,c=95;
 ctx.clearRect(0,0,n,n);
 let m=camera.matrixWorldInverse.elements;
 let labels=tool()?['X','Y','Z']:['X','Y','Z'],color=['#a95020','#067969','#336592'];
 for(let i of [0,1,2].sort((a,b)=>m[4*a+2]-m[4*b+2])){
  let dx=m[i*4],dy=-m[i*4+1],x=c+dx*56,y=c+dy*56;
  ctx.strokeStyle=ctx.fillStyle=color[i];ctx.lineWidth=4;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(c,c);ctx.lineTo(x,y);ctx.stroke();ctx.beginPath();ctx.arc(x,y,5,0,Math.PI*2);ctx.fill();
  if(Math.abs(dx)+Math.abs(dy)>.22){ctx.font='bold 24px Consolas, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(labels[i],c+dx*78,c+dy*78)}
 }
}
function draw(){if(!doRender)return;renderer.render(world,camera);readAxes();doRender=false}
const phases={ready:'預備',approach:'接近',descend:'下降',grip:'合爪',hold:'接重',lift:'離台',raise:'抬升',transfer:'轉運',lower:'下降',land:'就位',settle:'放下',release:'鬆爪',retract:'抬離',clear:'退出',exit:'避開物品',return:'回程',home:'復位'};
const toolNames=[
 ['裝入軸承','把兩個 MF106 套入 F60。法蘭朝墊片，F65 凸柱伸入內圈，最後裝 M3 × 6。','轉動外圈確認沒有被夾緊。兩顆軸承負責支撐齒條背面。',[.98,-.64,.51],.10],
 ['穿入雙軸','將兩支完整的 Ø6 × 125 mm 光軸依序穿過 F62R 與 F62L。調整到 74 mm 開口。','框架的高耳朝 +Y。從指尖看向框架，F62R 位於 +X 側。',[.46,-1.26,.79],.71],
 ['放入 T74','從兩指之間放入 74 量規。帶有凹字及導槽的一面朝向齒條，平面朝指尖。','光軸間距 32 mm。量規左右各留約 0.14 mm。',[.27,-1,.41],.51],
 ['置入齒條','由背面把 F63R、F63L 放入夾指的開放槽。讓齒面朝夾爪中央，沿 T74 兩側導槽各向內偏 0.84 mm。','背面看時左右相反。暫時不要插 F64。此時先保留齒條的橫向行程。',[.26,-.49,-1.15],.14],
 ['壓入框架','托住兩支光軸和兩條齒條，整組對準 F60，再平均壓入四個軸槽。','先用 Q05 試卡。若碰到軸承法蘭或 PETG 泛白就停止，重新校正。',[.3,-1,.51],.04],
 ['抽出 T74','扶穩夾指，沿 +Z 朝指尖方向抽走黃色裝配梳。兩個滑座仍維持 74 mm。','用手托住齒條直到側向卡肩就位。',[.32,-1,.40],.55],
 ['扣住卡肩','各把 F63 向外推 0.84 mm。R 側往 −Y，L 側往 +Y，讓齒條背面靠近軸承。','移動量很小。從框架背窗查看齒條方孔及止退肩是否對齊。',[.04,-.19,-1.4],0],
 ['由背面插銷','保持 74 mm 開口，F64 窄端先入，分別穿過 F60 左右背窗，推入滑座及齒條。','82 mm 時插銷路徑會受阻。兩枚定位銷完全裝妥後再滑動。',[-.32,-.50,-1.04],.33],
 ['裝小齒輪','在已鎖好轉接座的 J6 上，先核對零位與單圈餘量。讓 F61 四根傳動柱插入舵盤孔，裝中心 M3 × 6。','此圖只展示驅動側。實際中心螺絲的咬合長度及舵盤孔徑需先量測。',[.91,-.54,.67],.12],
 ['校正至 82 mm','兩個滑座對稱滑開。用 T82 對準內側平面，把夾持面間距定到 82 mm。','確認量規列印後的實測尺寸。齒條左右錯一齒都會讓中心偏移。',[-.44,-1,.69],.40],
 ['合攏並鎖定','斷電對齒，整組沿 −Z 合入驅動座。由指尖方向鎖入三顆 PA2 × 6，最後抽走 T82。','指尖方向看時，42、49 位於上排，50 靠近中線右側。移除所有量規再檢查 2–82 mm 行程。',[.37,-1,.36],.04]
];
const judgeNames=['桌面直取 · 160 mm','桌面直取 · 180 mm','桌面直取 · 190 mm','平移側取 · 300 mm','仰腕側取 · 300 mm','邊界側取 · 314 mm','75 mm 方盒 · 232 mm','肩角偏移 · 斜取 285 mm','肩角偏移 · 方盒 292 mm'];
function chart(){
 let ctx=$('graph').getContext('2d'),x=$('graph').width,y=$('graph').height,g=tr().rows;
 ctx.clearRect(0,0,x,y);
 const X=i=>12+i/(g.length-1)*(x-24),Y=v=>y-13-(v/1.12)*(y-26);
 ctx.strokeStyle='#bfcfd7';ctx.lineWidth=2;
 ctx.beginPath();ctx.moveTo(12,Y(0));ctx.lineTo(x-12,Y(0));ctx.stroke();
 ctx.strokeStyle='#b26942';ctx.setLineDash([8,6]);ctx.beginPath();ctx.moveTo(12,Y(.980665));ctx.lineTo(x-12,Y(.980665));ctx.stroke();ctx.setLineDash([]);
 ctx.font='20px Consolas,monospace';ctx.fillStyle='#a34b23';ctx.fillText('0.981',14,Y(.980665)-8);
 ctx.beginPath();g.forEach((r,i)=>{const v=Y(Math.max(...r.slice(25,30)));if(i===0)ctx.moveTo(X(i),v);else ctx.lineTo(X(i),v)});
 ctx.strokeStyle='#087566';ctx.lineWidth=4;ctx.lineJoin='round';ctx.stroke();
 ctx.lineTo(x-12,Y(0));ctx.lineTo(12,Y(0));ctx.closePath();ctx.fillStyle='#0a8c7016';ctx.fill();
 const u=X(ct),v=Y(metric.need);
 ctx.strokeStyle='#20374c';ctx.lineWidth=2.4;ctx.beginPath();ctx.moveTo(u,12);ctx.lineTo(u,y-12);ctx.stroke();
 ctx.fillStyle='#20374c';ctx.beginPath();ctx.arc(u,v,7,0,Math.PI*2);ctx.fill();
}


function updatePanel(){
 const s=step(),t=trial(),hand=tool();
 if(s){$('portion').value=part*1000;val('stepIndex',pad(stepNo+1)+' / '+stepSet.length);val('stageTitle',pad(stepNo+1)+'　'+stepNames[stepNo][0]);return}
 if(t){
  let phase=tr().phases[row[7]];
  val('phase',phases[phase]+(row[8]?' · 持物':' · 空載'));val('timer',fac(ct/25,2)+' / '+fac((tr().rows.length-1)/25,1)+' s');
  $('time').value=ct;chart();
  val('trialRow','開口 '+xyz(width)+' mm　指尖高 '+xyz(metric.p.z)+' mm　'+(tr().block?('每指峰值約 '+fac(tr().contactN,2)+' N'):('連桿下撓 '+xyz(-row[32])+' mm')));
 }else{
  for(let i=0;i<5;i++){val('outJ'+i,xyz(q[i])+'°');$('J'+i).value=q[i]}
  val('outApart',Math.round(100*ap)+'%');val('outWidth',xyz(width)+' mm');val('outPayload',$('payload').value+' g');
  val('jawInfo','兩指各走 '+xyz((width-2)/2)+' mm。從 2 mm 起算，F61 轉過 '+xyz((width-2)*10/2.512)+'°。實體極限 0–84 mm。');
  val('handInfo','扳機角度 '+xyz(q[5])+'°，線性對應到從臂 '+xyz(width)+' mm。主動臂由手支撐，顯示角度為模型座標。');
 }
 if(hand||arm==='L')return;
 const over=metric.need>.980665+.000001;
 $('metricBlock').classList.toggle('over',over);
 val('metricName',t?'動靜態較大值':'含餘量的靜力矩');
 $('tau').innerHTML=fac(metric.need,3)+' <small>N·m</small>';
 $('gaugeBar').style.width=clip(metric.need/.980665*100,0,100)+'%';
 val('driving','J'+metric.j+'　'+(over?'超過額定':fac(metric.need/.980665*100,1)+'%'));
 const x=metric.p;
 if(t){
  val('infoLine','全程峰值 '+fac(tr().peak,3)+' N·m。另加相機與線材為 '+fac(tr().cam,3)+' N·m'+(tr().cam>.980665?'，會超額定。':'。'));
  $('sweepNote').classList.toggle('attn',caseNo===5);
  val('sweepNote',caseNo===5?'邊界評估。314 mm 為指尖半徑，物品中心約 300 mm。先在近距離完成負載試驗。':'25 Hz 幾何取樣，100 Hz 統計峰值。方塊重 100 g，藍灰色為測試台面或隔板。');
  if(tr().block)val('sweepNote',tr().block+' 預估淨重 '+fac(tr().grams,2)+' g。凹槽朝上，按 P'+pad(8+caseNo%3)+' 定位。摩擦假設 0.45／0.12，試載前先秤重，檢查滑移與傳動柱。')
  if(tr().flat)val('sweepNote','僅限平整空桌。持物轉移離桌 12 mm，含臂段下撓和各軸 ±0.5° 組合後，估計最小約 '+fac(tr().margin,1)+' mm。空手抬高再回程。');
 }else{
  const low=Math.min(rigMin,arm==='both'?handMin:999);
  val('infoLine','指尖半徑 '+xyz(Math.hypot(x.x,x.y))+' mm　高度 '+xyz(x.z)+' mm。未加餘量 '+fac(metric.raw,3)+' N·m。');
  const msg=low<-.01?'已穿入桌面，請調整姿態。':low<4?'桌面淨距不足 4 mm。':over?'超出額定力矩，請縮短水平距離或降低負載。':metric.need>.965?'接近額定上限，請保留更多餘量。':'';
  hide('sweepNote',!msg);val('sweepNote',msg);$('sweepNote').classList.toggle('attn',true)
 }
}
function badges(){
 const view=arm==='both',hand=tool();
 const group=step()?(hand?[['tool','夾爪'],['rack','齒條'],['sample','量規'],['M3','M3'],['PA2','PA2']]:
  [arm==='L'?['leader','主動臂']:['follower','從動臂'],...(gs().lead?[['bus','伺服線'],...(gs().step==='camera'?[['cam','相機預留']]:[])]:[]),['M3','M3'],['PA2','PA2']]):
    [...(view||arm==='L'?[['leader','主動臂']]:[]),...(view||arm==='F'?[['follower','從動臂']]:[]),...(arm!=='L'?[['tool','夾爪']]:[]),
    ...(!hand&&checked('cam')&&arm!=='L'&&ap===0?[['cam','相機預留']]:[]),
    ...(!hand&&(!checked('cap')||checked('xray'))&&checked('wire')&&ap===0?[['#ED6D39','伺服線']]:[]),
    ...(checked('accent')&&checked('bolt')?[['M3','M3'],['PA2','PA2']]:[])];
 const show=checked('twoTone')?[...(view||arm==='L'?[['#8664CC','主動'],['#49BF8E','握把與蓋']]:[]),...(view||arm==='F'?[['#FC913A','從動'],['#DC3942','夾指與蓋']]:[]),...group.filter(([k,v])=>!['tool','leader','follower'].includes(k))]:group;
 $('labels').innerHTML=show.map(([k,v])=>'<span><i class="color" style="background:'+(D.pal[k]||k)+'"></i>'+v+'</span>').join('')
}
function refresh(){
 const s=step(),t=trial(),hand=tool(),isL=arm==='L';
 hide('manual',s||t);hide('trial',!t);hide('steps',!s);hide('visual',s);hide('views',s);hide('stageTitle',!s);
 hide('metricBlock',hand||isL||s);hide('testWeight',hand||isL||s);hide('sweepNote',hand||isL||!t);
 hide('joints',hand);hide('presets',hand);hide('jawInfo',!hand);hide('handInfo',!isL);
 val('titleMode',({both:'雙臂連動',F:'從動臂',L:'主動臂',tool:'平行夾爪'})[arm]);
 val('count',hand?'18T':isL?'20 件 PETG':arm==='F'?'36 件 PETG':'56 件 PETG');
 each('[data-mode]',b=>b.setAttribute('aria-pressed',b.dataset.mode===mode));
 each('[data-arm]',b=>{b.setAttribute('aria-pressed',b.dataset.arm===arm);b.hidden=t&&(b.dataset.arm==='tool'||b.dataset.arm==='L')});
 each('[data-att]',b=>b.setAttribute('aria-pressed',b.dataset.att===pose));
 for(const k of ['cam','desk','wire','cap'])$(k).disabled=(hand&&k!=='cap')||(isL&&k==='cam')||(ap>0&&!t&&['cam','wire'].includes(k));
 $('harness').hidden=hand;
 $('short').disabled=hand;
 hide('coverAlert',s||hand||!checked('short')||!checked('cap'));
 const shrouds=items.filter(o=>o.userData.d.layer==='cover');
 $('coverAlert').dataset.models=['mesh','referenceMesh'].map(k=>shrouds.filter(o=>o.geometry===geo[o.userData.d[k]]).length).join(',');
 let info=ap>0&&!t?'分解偏移只用來辨識零件。電纜與插頭暫時隱藏。':t?'回放依理想運動學計算。實際抓持、齒隙與馬達溫升仍須量測。':hand?'座標為夾爪局部軸。點選裝配頁，逐步查看量規與鎖點。':isL?'主臂關節由手支撐。滑桿不檢查自碰或線材拉扯。':'手動姿態只檢查剛體對桌面與力矩，未檢查自碰。相機線顯示與負載分開設定。';
 val('warning',info);
 const opts=$('lookup');opts.replaceChildren(new Option('依件號尋找…',''));
 for(let o of [...items,...wires].filter(o=>o.visible).sort((a,b)=>a.userData.d.k.localeCompare(b.userData.d.k,'en',{numeric:true}))){
  const d=o.userData.d;opts.appendChild(new Option(d.k+' · '+d.who,d.k));
 }
 if(selected)opts.value=selected.userData.d.k;
 badges()
}
function setPose(k,update=true){
 pose=k;const data=k==='show'?intro:k==='work'?D.trial[1].rows.find(r=>r[8]===1):D.preset[k];
 q=data.slice(0,6);$('width').value=40;$('apart').value=0;
 $('payload').value=k==='show'?0:100;
 if(update){clearSel();place();refresh();defaultCamera()}
}
function configureCase(){
 ct=0;playing=false;const a=tr();
 val('caseTitle',a.block?a.block+' 試重塊推演':'100 g 取放推演');
 $('time').max=a.rows.length-1;$('case').value=caseNo;
 val('scenario','取物時指尖半徑 '+a.x+' mm，'+(a.lip?'桌面俯角 '+a.pitch+'°。':'台高 '+a.p+' mm。')+'物件 '+a.object.join(' × ')+' mm。中心距基座軸約 '+xyz(Math.hypot(a.start[3],a.start[7]))+' mm。'+(a.offset[1]?'此例另設主臂 J2 = 從臂 J2 − 24°，避免握把碰桌。':''));
 if(a.flat)val('scenario','空桌直取 · 指尖半徑 160 mm，俯角 90°。'+(a.block?'P08　'+a.block+' 凹槽朝上，先秤重。':'P02　標準方件。')+'尺寸 '+a.object.join(' × ')+' mm。');
 const paired=a.flat||[0,9,12].includes(caseNo);
 hide('compareArc',!paired);
 if(paired)val('compareArc',a.flat?'同一物件，改看越障':'同一物件，改看空桌低位');
 val('play','播放');
}
function configureTrack(k){
 arm=k;stepSet=tool()?D.steps:D.tracks[arm];
 stepNames=tool()?toolNames:stepSet.map(t=>t.desc);
 $('stepList').replaceChildren();
 for(let i=0;i<stepNames.length;i++){
  let b=document.createElement('button');b.dataset.step=i;
  b.innerHTML='<b>'+pad(i+1)+'</b>'+stepNames[i][0];
  b.onclick=()=>selectStep(i);$('stepList').appendChild(b)
 }
 each('[data-look]',b=>{
  const choices=tool()?{top:'由指尖看',back:'看背窗',side:'側面',reset:'立體'}:{top:'上方',back:'底部',side:'側面',reset:'立體'};
  b.textContent=choices[b.dataset.look]
 })
}
function configureStep(no){
 stepNo=clip(no,0,stepSet.length-1);part=stepNames[stepNo][4];const desc=stepNames[stepNo];playing=false;
 val('stepHead',desc[0]);val('stepBody',desc[1]);val('stepNote',desc[2]);
 $('prev').disabled=stepNo===0;$('next').disabled=stepNo===stepSet.length-1;val('animateStep','演示');
 each('[data-step]',b=>b.setAttribute('aria-pressed',+b.dataset.step===stepNo));
}
function defaultCamera(){
 if(step())orient(stepNames[stepNo][3]);
 else if(tool())orient([.45,-1.28,.78]);
 else if(trial())orient(arm==='both'?[1.32,.97,.71]:[.64,-1.20,.65]);
 else if(arm==='both')orient(pose==='show'?[-1.09,-1.,.53]:[1.01,1,.45]);
 else orient(arm==='F'?(pose==='show'?[-.37,-1,.47]:[.51,-1,.42]):(pose==='show'?[.91,.18,.45]:[.58,1,.35]));
 camLock=false;syncView();fitAll();
 if(trial()){
  center.copy(V(tr().x*.42,0,arm==='both'&&tr().offset[1]?175:148));
  if(arm==='both')unit=Math.max(unit,940/(sw*.9),605/(sh*.8));else unit=Math.max(unit,570/(sw*.91),530/(sh*.85));
  syncView()
 }
 if(step()&&tool()&&stepNo===1){unit*=1.37;center.copy(V(56,0,34));syncView()}
}
function setMode(change){
 const old=arm;
 playing=false;spin=false;$('spinView').classList.remove('solid');clearSel();mode=change;
 arm=step()?'tool':trial()?(old==='both'?'both':'F'):(old==='tool'?'both':old);
 if(step()){configureTrack($('track').value);configureStep(0)}
 else if(trial()){configureCase();$('cap').checked=$('wire').checked=$('bolt').checked=true;}
 else setPose('show',false);
 place();refresh();defaultCamera();$('panel').scrollTop=0
}
function selectStep(i){
 playing=false;clearSel();configureStep(i);place();refresh();defaultCamera();$('panel').scrollTop=0
}
function clearSel(){
 const old=selected;selected=null;solo=false;hide('selection');$('lookup').value='';val('isolate','只看此件');
 if(old)doRender=true;
}
function choose(o,zoom=false){
 if(!o){clearSel();place();refresh();return}
 solo=false;selected=o;place();
 const d=o.userData.d;
 val('selTitle',d.k+' · '+d.who);
 let body='';
 if(d.layer==='cover'&&checked('short')&&!step()&&!tool())body='此為外露面積比較用的短蓋。取消對照後可看同號延伸蓋。';
 else if(d.plate)body=(checked('twoTone')&&paletteJ[d.k]?paletteJ[d.k].title+'　':'')+'基準 '+plateNames[d.plate-1]+'　淨料 '+fac(d.m)+' g';
 else if(d.fast)body='穿過 '+d.part+'，螺絲長 6 mm。組裝方向詳見鎖點表。';
 else if(d.layer==='jig')body=d.k.startsWith('bit')?'代表直徑 3.4 mm 的起子桿，沒有模擬手柄及手指。':'暫用 PETG 量規，完成後取下。';
 else if(d.layer==='cord')body=d.color==='cam'?'Ø4 mm 路徑，預留約 684 mm，實際長度依端接件調整。':'外徑 3.2 mm 的名義路徑，先核對接頭間的有效長度。';
 else if(d.layer==='plug')body='接頭尺寸包絡，按實物核對卡扣位置與寬度。';
 else if(d.k.startsWith('rail'))body='追加光軸 2 支，不裁切。兩軸中心距 32 mm。';
 else if(d.k.startsWith('bearing'))body='追加法蘭軸承 2 顆。需另量法蘭外徑和厚度。';
 else body='套件參考件　'+(d.arm==='L'?'主動臂':'從動臂')+'　'+(d.n===0?'固定側':'隨 J'+d.n+' 移動');
 val('selBody',body);hide('selection',false);val('isolate','只看此件');$('lookup').value=d.k;
 if(zoom)fitAll(true)
}
function playPause(){
 if(trial()){
  if(ct>=tr().rows.length-1)ct=0;clock=ct/25;playing=!playing;val('play',playing?'暫停':'播放')
 }else if(step()){
  if(!playing&&(part>.998||$('animateStep').textContent==='演示'))part=0;
  playing=!playing;clock=part;val('animateStep',playing?'暫停':'繼續');
 }
 timer=performance.now()
}
function animate(now){
 const d=timer?clip((now-timer)*.001,0,.25):0;timer=now;
 if(playing&&!document.hidden){
  if(step()){clock+=d*.38;part=Math.min(1,clock);if(part===1){playing=false;val('animateStep','重播')}place()}
  else if(trial()){
   clock+=d*+$('speed').value;let j=Math.min(tr().rows.length-1,Math.floor(clock*25+.001));
   if(j!==ct){ct=j;place()}
   if(ct>=tr().rows.length-1){playing=false;val('play','重播')}
  }
 }
 if(spin&&!document.hidden){az+=d*.27;syncView()}
 draw();requestAnimationFrame(animate)
}


function controls(){
 const c=renderer.domElement,active=new Map(),ray=new T.Raycaster();let gesture=null;
 c.oncontextmenu=e=>e.preventDefault();
 function zoom(f,x,y){
  const old=unit;unit=clip(unit*f,.005,12);
  center.addScaledVector(V().setFromMatrixColumn(camera.matrixWorld,0),x*(old-unit));
  center.addScaledVector(V().setFromMatrixColumn(camera.matrixWorld,1),y*(old-unit));camLock=true;syncView()
 }
 function pan(dx,dy){center.addScaledVector(V().setFromMatrixColumn(camera.matrixWorld,0),-dx*unit).addScaledVector(V().setFromMatrixColumn(camera.matrixWorld,1),dy*unit)}
 function pair(){
  let [a,b]=[...active.values()];return {mx:(a.x+b.x)/2,my:(a.y+b.y)/2,d:Math.max(1,Math.hypot(b.x-a.x,b.y-a.y))}
 }
 c.addEventListener('wheel',e=>{e.preventDefault();let r=c.getBoundingClientRect();zoom(Math.exp(clip(e.deltaY*(e.deltaMode?16:1),-220,220)*.0014),e.clientX-r.left-sw/2,r.top+sh/2-e.clientY)},{passive:false});
 c.onpointerdown=e=>{
  spin=false;$('spinView').classList.remove('solid');c.setPointerCapture(e.pointerId);
  active.set(e.pointerId,{x:e.clientX,y:e.clientY,sx:e.clientX,sy:e.clientY,pan:e.button!==0||e.shiftKey,moved:false});
  if(active.size>1){for(let p of active.values())p.moved=true;gesture=pair()}
 };
 c.onpointermove=e=>{
  let a=active.get(e.pointerId);if(!a)return;
  let dx=e.clientX-a.x,dy=e.clientY-a.y;a.x=e.clientX;a.y=e.clientY;
  if(Math.abs(a.x-a.sx)+Math.abs(a.y-a.sy)>3)a.moved=true;
  if(!a.moved)return;camLock=true;
  if(active.size>=2){let p=pair(),r=c.getBoundingClientRect();if(gesture){pan(p.mx-gesture.mx,p.my-gesture.my);zoom(gesture.d/p.d,p.mx-r.left-sw/2,r.top+sh/2-p.my)}gesture=p;return}
  if(a.pan)pan(dx,dy);else{az-=dx*.007;alt=clip(alt+dy*.007,-1.568,1.568)}
  syncView()
 };
 c.onpointerup=e=>{
  let p=active.get(e.pointerId);active.delete(e.pointerId);gesture=null;
  if(!p||p.moved||p.pan)return;
  const r=c.getBoundingClientRect(),pt=new T.Vector2(2*(e.clientX-r.left)/sw-1,1-2*(e.clientY-r.top)/sh);
  ray.setFromCamera(pt,camera);
  let hits=ray.intersectObjects(visible([...items,...wires]),false);
  choose(hits[0]?.object,e.detail===2)
 };
 c.onpointercancel=e=>{active.delete(e.pointerId);gesture=null};
 c.ondblclick=()=>{if(selected)fitAll(true)};
 window.addEventListener('keydown',e=>{
  if($('files').open||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='Escape'){choose(null);return}
  if(['INPUT','SELECT','BUTTON'].includes(e.target.tagName))return;
  if(e.key.toLowerCase()==='f'){fitAll(!!selected);e.preventDefault()}
  if(e.key.toLowerCase()==='r')$('reset').click();
  if(e.key===' '&&mode!=='pose'){playPause();e.preventDefault()}
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
   const a=e.key==='ArrowRight'?1:-1;
   if(step())selectStep(stepNo+a);else{az+=.18*a;syncView()}e.preventDefault()
  }
 })
}
function initUI(){
 const names=['迴轉','肩部','手肘','俯仰','旋腕'];
 for(let i=0;i<5;i++){
  let r=document.createElement('div');r.className='field';
  r.innerHTML='<label for="J'+i+'"><small>0'+(i+1)+'</small> '+names[i]+'</label><input id="J'+i+'" type="range" step=".1" min="'+D.limits[i][0]+'" max="'+D.limits[i][1]+'"><output id="outJ'+i+'"></output>';
  $('joints').appendChild(r);$('J'+i).oninput=e=>{q[i]=+e.target.value;pose='manual';place();each('[data-att]',b=>b.setAttribute('aria-pressed','false'))}
 }
 for(let k of ['width','apart','payload','weightCam']){
  $(k).oninput=()=>{if(k==='apart'){clearSel();place();refresh();if(!camLock)fitAll();return}place()}
 }
 each('[data-mode]',b=>b.onclick=()=>setMode(b.dataset.mode));
 each('[data-arm]',b=>b.onclick=()=>{clearSel();arm=b.dataset.arm;place();refresh();defaultCamera()});
 each('[data-att]',b=>b.onclick=()=>setPose(b.dataset.att));
 for(let k of ['xray','cap','wire','cam','bolt','desk','accent','short','twoTone'])$(k).onchange=()=>{if(k==='short'&&checked('short')){$('cap').checked=true;$('wire').checked=true;$('xray').checked=false}if(k==='xray'&&checked('xray'))$('cap').checked=true;if(k==='cap'&&!checked('cap')){$('xray').checked=false;$('short').checked=false}clearSel();place();refresh();if(k==='desk'&&!camLock)fitAll()};
 $('harness').onclick=()=>{
  if(!trial()&&arm==='both')arm='F';
  if(!trial())setPose('show',false);
  clearSel();$('wire').checked=$('cam').checked=true;$('cap').checked=false;$('xray').checked=false;$('short').checked=false;
  if(!trial()){q=D.preset.sample.slice();pose='manual'}
  place();refresh();
  orient(arm==='L'?[.12,1,.2]:[.09,-1,.18]);syncView();fitAll()
 };
 $('fit').onclick=()=>{clearSel();place();refresh();fitAll()};
 $('reset').onclick=()=>{
  spin=false;playing=false;clearSel();$('spinView').classList.remove('solid');
  for(const k of ['cap','wire','cam','bolt'])$(k).checked=true;
  for(const k of ['desk','accent','weightCam','xray','short'])$(k).checked=false;
  $('payload').value=100;
  if(step())configureStep(stepNo);else if(trial())configureCase();else setPose('show',false);
  place();refresh();defaultCamera()
 };
 $('spinView').onclick=()=>{spin=!spin;$('spinView').classList.toggle('solid',spin)};
 $('lookup').onchange=e=>choose([...items,...wires].find(o=>o.userData.d.k===e.target.value),true);
 $('deselect').onclick=()=>choose(null);$('zoomPart').onclick=()=>fitAll(true);
 $('cancelFocus').onclick=()=>{choose(null);fitAll()};
 $('isolate').onclick=()=>{if(!selected)return;solo=!solo;val('isolate',solo?'顯示全組':'只看此件');place();fitAll(solo)};
 for(const [title,ids] of [['空桌低位 · 160 mm',[15,16,17]],['標準物件 · 100 g',[0,1,2,3,4,5,6,7,8]],['試重塊 · 越障比較',[9,10,11,12,13,14]]]){
  const group=document.createElement('optgroup');group.label=title;
  for(let i of ids){
   if(i>=D.trial.length)continue;
   const d=D.trial[i],label=d.flat?'空桌 160 · '+(d.block||'方件')+' · '+fac(d.grams,d.block?1:0)+' g':d.block?d.block+' · '+fac(d.grams,1)+' g · 越障 '+d.x+' mm':judgeNames[i];
   group.appendChild(new Option(label,i))
  }
  if(group.children.length)$('case').appendChild(group)
 }
 $('compareArc').onclick=()=>{
  const ix={0:15,9:16,12:17,15:0,16:9,17:12}[caseNo];
  if(ix===undefined)return;
  const n=ct;caseNo=ix;clearSel();configureCase();ct=n;place();refresh();
 };
 $('case').onchange=e=>{caseNo=+e.target.value;clearSel();configureCase();place();refresh();defaultCamera()};
 $('time').oninput=e=>{playing=false;val('play','播放');ct=+e.target.value;place()};
 $('play').onclick=playPause;$('rewind').onclick=()=>{configureCase();place()};
 $('track').onchange=e=>{configureTrack(e.target.value);selectStep(0)};
 $('prev').onclick=()=>selectStep(stepNo-1);$('next').onclick=()=>selectStep(stepNo+1);
 each('[data-look]',b=>b.onclick=()=>{
  const k=b.dataset.look;
  if(k==='reset'){defaultCamera();return}
  orient(({back:[0,.0001,-1],top:[0,-.0001,1],side:[0,-1,0]})[k]);syncView();fitAll();
 });
 $('animateStep').onclick=playPause;
 $('portion').oninput=e=>{playing=false;part=+e.target.value/1000;val('animateStep','繼續');place()};
 controls();
}
boot().catch(e=>{
 val('loading','無法啟動 3D。請以支援 WebGL 2 的新版 Chrome 或 Edge 開啟本機檔案。可從右上角開啟手冊。\n'+e.message.slice(0,135));
 document.body.dataset.ready='failed';console.error(e)
});
