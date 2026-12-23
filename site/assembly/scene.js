import * as T from './three.module.min.js';
import {plan,codes,overview} from './motion.js';
const v=(...p)=>new T.Vector3(...p), $=id=>document.getElementById(id);
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const angles={
 prep:[.54,-1,.37],test:[-.3,1,.3],base:[.66,-1,.64],board:[-1,.71,.46],turret:[.39,-1,.5],
 shoulder:[.38,1,.45],busbase:[-.5,1,.1],upper:[.53,-1,.29],fore:[.5,-1,.66],buslinks:[.34,1,.24],
 wrist:[.87,.77,.56],root:[1,-.64,.32],grip:[.62,1,.22],trigger:[.55,1,.24],
 servo6:[-1,-.36,.51],pinion:[1,-.5,.01],plugs:[-1,-.32,.68],join:[.44,-1,.54],
 bearings:[1,.29,-.07],rails:[.47,.55,.9],racks:[-.72,.4,.98],pins:[-1,.42,.73],mesh:[.7,-.62,.79],
 buswrist:[.27,1,.18],basecaps:[-.52,1,-.44],uppercaps:[.42,1,.18],forecaps:[.2,1,.56],
 wristcaps:[.27,1,.24],camera:[.49,-1,.45],camroute:[.38,-1,.3],cambase:[-.55,-1,.3],
 camupper:[.38,-1,.17],camfore:[.16,-1,.51],camwrist:[.55,-1,.12]
};
const wireColor=r=>r.kind==='camera'?'#008dc2':'#00826e';
const fast=id=>/^(L|F)(M\d|6servo13)$/.test(id);
const pin=(r)=>r.id==='F6servo13'?'J6':fast(r.id)?'J'+r.id.slice(-1):r.id;
function geomPart(file,r,size){
 const index=new Uint32Array(file,12*size+r.offset,r.count);
 let a=Infinity,b=0;
 for(const i of index){if(i<a)a=i;if(i>b)b=i}
 if(b>=size)throw Error('Invalid index for '+r.id);
 const result=new T.BufferGeometry();
 result.setAttribute('position',new T.BufferAttribute(new Float32Array(file,a*12,3*(b-a+1)),3));
 result.setIndex(new T.BufferAttribute(index.map(i=>i-a),1));
 result.computeBoundingBox();
 return result;
}
// A tube through actual harness samples. No straight shortcuts across a bend.
function geomLead(r){
 const points=r.points.map(p=>v(...p));
 if(r.kind==='camera')points.reverse();
 const curve=new T.CatmullRomCurve3(points);
 curve.arcLengthDivisions=points.length*2;
 const tube=new T.TubeGeometry(curve,points.length, r.radius,10,false);
 tube.computeBoundingBox();
 return tube;
}
const rgb=color=>new T.Color(color);
const text=(el,t)=>{el.textContent=t;return el};
export class Studio{
 constructor(pick){
  this.pick=pick;
  this.container=$('viewport');this.canvas=$('view');
  this.renderer=new T.WebGLRenderer({canvas:this.canvas,alpha:true,antialias:true});
  this.renderer.setPixelRatio(Math.min(1.8,window.devicePixelRatio));
  this.scene=new T.Scene();
  this.camera=new T.OrthographicCamera(-1,1,1,-1,1,3200);
  this.camera.up.set(0,0,1);
  this.scene.add(new T.HemisphereLight(0xf6f8ff,0xefe8f0,1.35));
  for(const [x,y,z,amount,c]of [[.42,-.53,.9,1.63,0xfff9ed],[-.66,.95,.54,1.42,0xe0edff],[.1,.68,-.57,.66,0xfffaf4]]){
   const light=new T.DirectionalLight(c,amount);light.position.set(x,y,z);this.scene.add(light);
  }
  this.rows=[]; this.center=v();this.scale=400;this.setDirection(angles.prep);
  this.bind();
  new ResizeObserver(()=>this.resize()).observe(this.container);
 }
 load(arm,steps,data,routes,tracks,file){
  for(const r of this.rows){
   this.scene.remove(r.mesh);r.mesh.material.dispose();r.mesh.geometry.dispose();
  }
  this.arm=arm;this.steps=steps;this.routes=routes;
  this.prepare=plan(arm,steps,data[arm],tracks);
  this.rows=[...data[arm],...routes];
  this.map=new Map(this.rows.map(r=>[r.id,r]));
  for(const r of this.rows){
   const wire=!!r.points;
   const geo=wire?geomLead(r):geomPart(file,r,data.vertices[arm]);
   const m=new T.MeshPhongMaterial({color:wire?wireColor(r):r.color,
    shininess:['screw','bearing','rail','post'].includes(r.kind)?45:21,
    specular:['screw','bearing','rail','post'].includes(r.kind)?0x525665:0x161521,flatShading:!wire});
   const mesh=new T.Mesh(geo,m);
   mesh.name=r.id;mesh.visible=false;r.mesh=mesh;
   r.center=geo.boundingBox.getCenter(v());r.box=geo.boundingBox;
   this.scene.add(mesh);
  }
  this.ready=true;
 }
 set(step,mode,noCam,focus,t,view='iso'){
  this.step=step;this.mode=mode;this.focus=focus;this.view=view;this.t=t;
  const full=mode==='entire',xray=mode==='xray',source=full?this.steps[0]:step;
  this.current=this.prepare(source,full,noCam);
  const current=this.current;
  this.targets=[];this.markers=[];this.framed=[];
  const list=codes(step.id),routing=list.length>0,overviewMode=current.all||step.id==='camroute';
  for(const r of this.rows){
   const lead=!!r.points;
   const active=lead?list.includes(r.id):this.prepareActive(step,r);
   const visible=lead?current.wire(r,1)>0:current.visible(r);
   const selected=focus?focus===r.id:active;
   const detail=focus?selected:active||step.focus.includes(r.id);
   const main=overviewMode&&!focus;
   r.mesh.visible=r.inScene=visible;
   if(!visible)continue;
   const material=r.mesh.material;
   const sockets=source.id==='plugs'&&r.id===this.arm+'M5'&&!focus;
   const ghost=(xray&&!selected&&!lead&&!sockets)||focus&& !selected && !lead;
   const subtle=!main&&!detail&&!lead;
   const surface=rgb(lead?wireColor(r):r.color);
   if(source.id==='plugs'&&r.kind==='plug')surface.set('#00ab8b');
   if(ghost)surface.lerp(rgb('#b0bbce'),.65);
   else if(sockets)surface.set('#465366');
   else if(subtle&&!full)surface.lerp(rgb('#bcc6d6'),.34);
   if(lead&&!selected&&routing&&!overviewMode)surface.lerp(rgb('#91a3a8'),.63);
   material.color.copy(surface);
   material.emissive.copy(surface).multiplyScalar(lead ? .17 : 0);
   material.transparent=!!ghost;
   material.opacity=ghost ? .14 : 1;
   material.depthWrite=!ghost;
   r.mesh.renderOrder=ghost?2:lead?1:0;
   if(!lead&&(!ghost||selected))this.targets.push(r.mesh);
   if(main||detail)this.framed.push(r);
   r.tag=pin(r);
   if(!focus&&!full&&step.id==='plugs'&&r.kind==='plug'&&r.id.includes('_J5_')){
    r.tag=r.id.endsWith('N')?'56':'45';
    this.markers.push(r);
   }else if(focus?selected:!current.all&&(step.add.includes(r.id)||r.kind==='jig'||
      (r.id==='B201_pcb'&&step.id==='camera')||(selected&&fast(r.id))||
      (lead&&active&&(!step.add.length||step.id==='camwrist')&&r.id!=='Ctail'))){
    if(r.id==='B201_pcb')r.tag='B201';
    if(focus&&!lead&&['screw','pcb','camera','cameraPlug','plug'].includes(r.kind))r.tag=r.name.split(' · ')[0];
    this.markers.push(r);
   }else if(!full&&!focus&&step.id==='servo6'&&r.id.startsWith('F6casebolt')){
    r.tag=r.id.slice(-2);this.markers.push(r);
   }
  }
  if(!this.framed.length)this.framed=this.rows.filter(r=>r.inScene);
  this.tags();
  this.setView(view);
 }
 prepareActive(step,r){
  return step.id===this.current.id?this.current.selected(r):step.add.includes(r.id)||step.focus.includes(r.id);
 }
 tags(){
  $('taglines').replaceChildren();
  this.labels=this.markers.slice(0,this.container.clientWidth<500?3:5).map(r=>{
   const label=text(document.createElement('span'),r.tag),line=document.createElement('span');
   label.className='label';line.className='leader';
   line.style.setProperty('--t',r.points?wireColor(r):r.color);
   $('taglines').append(line,label);return {r,label,line};
  });
 }
 updateLabels(){
  const {width:w,height:h}=this,used=[];
  const top=Math.max(65,$('cams').offsetTop+$('cams').offsetHeight+17);
  const bottom=h-Math.max(52,$('legend').offsetHeight+21,$('zoom').offsetHeight+21);
  for(const {r,label,line} of this.labels){
   label.hidden=line.hidden=true;
   if(!r.mesh.visible)continue;
   if(!this.focus&&this.step.id==='servo6'&&r.id.startsWith('F6casebolt')){
    const hole=r.id.slice(-2),phase=this.t;
    if(phase>.88||(phase>.61&&hole!=='46')||(phase>.39&&phase<=.61&&hole!=='47'))continue;
   }
   let p=r.center.clone();
   if(r.points){
    const count=r.mesh.geometry.drawRange.count/r.mesh.geometry.index.count;
    if(count<.08)continue;
    const points=r.points,index=Math.floor((points.length-1)*count*.55);
    p=v(...points[r.kind==='camera'?points.length-1-index:index]);
   }
   p.applyMatrix4(r.mesh.matrixWorld).project(this.camera);
   const x=(1+p.x)*w/2,y=(1-p.y)*h/2;
   if(x<4||y<18||x>w-4||y>h-15)continue;
   const dir=x>w/2?1:-1, l=Math.min(w*.105,81),lw=r.tag.length*8+22;
   for(const dy of [-37,38,-73,74,0]){
    const y2=clamp(y+dy,top,bottom-13),x2=clamp(x+l*dir,7+(dir<0?lw:0),w-7-(dir>0?lw:0));
    const left=dir>0?x2:x2-lw;
    if(Math.hypot(x2-x,y2-y)<24||used.some(o=>Math.abs(o.x-left)<lw+9&&Math.abs(o.y-y2)<32))continue;
    used.push({x:left,y:y2});
    line.style.left=x+'px';line.style.top=y+'px';
    line.style.transform='rotate('+Math.atan2(y2-y,x2-x)+'rad)';
    line.style.width=Math.hypot(x2-x,y2-y)+'px';
    label.style.left=left+'px';label.style.top=(y2-14)+'px';
    label.hidden=line.hidden=false;
    break;
   }
  }
 }
 setDirection(dir){
  const u=v(...dir).normalize();
  this.yaw=Math.atan2(u.y,u.x);this.pitch=Math.asin(u.z);
 }
 setView(view){
  this.view=view;
  const step=this.current.id;
  const dir=angles[step];
  const side=dir[1]>0?1:-1;
  const views={iso:dir,side:[0,side,0],back:[-1,0,.04],above:[.0001,side*.005,1]};
  this.setDirection(views[view]);
  this.fit();
 }
 resize(){
  this.width=this.container.clientWidth;this.height=this.container.clientHeight;
  if(!this.width||!this.height)return;
  this.renderer.setSize(this.width,this.height,false);
  if(this.current&&this.ready)this.fit();
 }
 place(){
  const c=this.camera,cs=Math.cos(this.pitch);
  c.position.copy(this.center).addScaledVector(v(cs*Math.cos(this.yaw),cs*Math.sin(this.yaw),Math.sin(this.pitch)),1450);
  c.lookAt(this.center);
  const height=this.scale,width=height*this.width/this.height;
  c.left=-width/2;c.right=width/2;c.bottom=-height/2;c.top=height/2;
  c.updateProjectionMatrix();c.updateMatrixWorld();
 }
 fit(){
  if(!this.width||!this.height)return;
  this.place();
  const box=new T.Box3(),q=this.camera.quaternion.clone().invert(),point=v();
  // Include the entire approach path, even when the slider is initially at the seated end.
  for(const r of this.framed){
   const geo=r.mesh.geometry,pts=geo.attributes.position;
   const samples=(this.current.all||r.points)?[1]:[0,.15,.25,.34,.46,.5,.57,.67,.74,.85,1];
   for(const t of samples){
    if(!r.points){this.current.pose(r.mesh,r,t);if(!r.mesh.visible)continue}
    r.mesh.updateMatrix();
    const stride=Math.max(1,Math.floor(pts.count/420));
    for(let i=0;i<pts.count;i+=stride){
     point.fromBufferAttribute(pts,i).applyMatrix4(r.mesh.matrix).applyQuaternion(q);
     box.expandByPoint(point);
    }
   }
  }
  if(box.isEmpty())return;
  box.getCenter(this.center).applyQuaternion(this.camera.quaternion);
  const size=box.getSize(v());
  this.scale=clamp(Math.max(size.y*this.height/Math.max(this.height-120,100),size.x/this.width*this.height*1.15)*1.06,35,1050);
  this.draw(this.t);
 }
 draw(t=this.t){
  this.t=t;
  if(!this.current||!this.ready)return;
  for(const r of this.rows){
   if(!r.inScene)continue;
   if(r.points){
    const f=this.current.wire(r,t),g=r.mesh.geometry;
    g.setDrawRange(0,Math.round(g.index.count*f/60)*60);
    r.mesh.visible=f>0;
   }else this.current.pose(r.mesh,r,t);
  }
  this.place();this.renderer.render(this.scene,this.camera);this.updateLabels();
 }
 zoom(factor){this.scale=clamp(this.scale*factor,14,1500);this.draw()}
 orbit(delta){this.yaw+=delta;this.draw()}
 hit(x,y){
  const rect=this.canvas.getBoundingClientRect();
  const ray=new T.Raycaster();
  ray.setFromCamera(new T.Vector2((x-rect.left)/rect.width*2-1,1-(y-rect.top)/rect.height*2),this.camera);
  const hits=ray.intersectObjects(this.targets.filter(m=>m.visible),false);
  if(hits.length)this.pick(hits[0].object.name);
 }
 bind(){
  const c=this.canvas,touches=new Map();
  const dist=()=>{const [a,b]=[...touches.values()];return Math.hypot(a.x-b.x,a.y-b.y)};
  let travel=0;
  c.onpointerdown=e=>{
   if(!this.current)return;
   c.setPointerCapture(e.pointerId);
   touches.set(e.pointerId,{x:e.clientX,y:e.clientY});
   travel=touches.size>1?100:0;
  };
  c.onpointermove=e=>{
   const p=touches.get(e.pointerId);if(!p)return;
   const d=touches.size===2?dist():0;
   const dx=e.clientX-p.x,dy=e.clientY-p.y;
   p.x=e.clientX;p.y=e.clientY;travel+=Math.abs(dx)+Math.abs(dy);
   if(d){this.zoom(clamp(d/Math.max(1,dist()),.6,1.6));return}
   if(e.shiftKey||e.buttons===2){
    this.center.add(v(-dx,dy,0).multiplyScalar(this.scale/this.height).applyQuaternion(this.camera.quaternion));
   }else{
    this.yaw-=dx*.009;this.pitch=clamp(this.pitch+dy*.009,-1.565,1.565);
   }
   this.draw();
  };
  c.onpointerup=e=>{
   if(touches.has(e.pointerId)&&travel<5&&e.button===0)this.hit(e.clientX,e.clientY);
   touches.delete(e.pointerId);
  };
  c.onlostpointercapture=c.onpointercancel=e=>touches.delete(e.pointerId);
  c.oncontextmenu=e=>e.preventDefault();
  c.onwheel=e=>{e.preventDefault();this.zoom(Math.exp(clamp(e.deltaY*.0014,-.32,.32)))};
  c.ondblclick=()=>this.pick(null);
 }
}
