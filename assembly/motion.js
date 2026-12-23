// All dimensions in mm. Coordinates follow the SHOW pose in the workshop viewer.
import * as T from './three.module.min.js';
const vec=(...p)=>new T.Vector3(...p);
const axis=degrees=>vec(Math.cos(degrees*Math.PI/180),0,-Math.sin(degrees*Math.PI/180));
const H=axis(31), Y=vec(0,1,0), Z=vec(0,0,1), V=axis(-59), O=vec(264.5795182,-.1778,174.3843331);
const W=vec(211.606579,-.1778,206.2136861);
const clip=n=>Math.max(0,Math.min(1,n));
const ease=n=>n*n*(3-2*n);
const pct=(t,a,b)=>ease(clip((t-a)/(b-a)));
const swing=(mesh,pivot,direction,degrees)=>{
 const q=new T.Quaternion().setFromAxisAngle(direction,degrees*Math.PI/180);
 mesh.position.sub(pivot).applyQuaternion(q).add(pivot);
 mesh.quaternion.premultiply(q);
};
function follow(mesh,row,t){
 const frames=row.moves, knots=row.knots||frames.map((_,i)=>i/(frames.length-1));
 let i=0;
 while(i<frames.length-2 && t>knots[i+1])i++;
 const u=(t-knots[i])/(knots[i+1]-knots[i]);
 const [x,y,z,a]=frames[i].map((v,j)=>v+(frames[i+1][j]-v)*u);
 if(a)swing(mesh,vec(...row.pivot),vec(...row.axis),a);
 mesh.position.add(vec(x,y,z));
}
const operations={
 base:['M1','retainer'],board:['plate','board'],turret:['pan'],shoulder:['lift-seat','M2'],
 upper:['upper','M3'],fore:['fore','wrist-seat','M4'],wrist:['M5','horn'],root:['cuff'],
 grip:['handle','M6'],trigger:['drive','trigger'],servo6:['M6'],pinion:['drive','pinion'],
 plugs:['M5connector-1','M5connector1'],join:['wrist']
};
const distances={M1:61,retainer:38,plate:51,board:31,pan:70,'lift-seat':42,M2:54,
 upper:61,M3:52,fore:49,'wrist-seat':39,M4:48,M5:59,horn:19,cuff:39,handle:32,M6:47,
 drive:25,pinion:28,trigger:40,'M5connector-1':26,M5connector1:26,wrist:54};
const wireSteps={busbase:['01','12'],buslinks:['23','34'],plugs:['56','45'],join:['45','56'],
 buswrist:['45','56'],basecaps:['01','12'],uppercaps:['23'],forecaps:['34'],wristcaps:['45','56'],
 camroute:['Ctail','C56','C45','C34','C23','C12'],cambase:['C12'],camupper:['C23'],camfore:['C34'],camwrist:['C45','C56','Ctail']};
const gripper=['bearings','rails','racks','pins','mesh'];
const offArm=['wrist','root','grip','trigger','servo6','pinion','plugs'];
export const codes=id=>wireSteps[id]||[];
export const overview=id=>id==='test'||id==='prep';
const frame=/^(F60|F6[2-5][LR]|rail[12]|bearing.*|T74|T82)$/;
const camera=/^(B201_|post[12]|top[12]|back[12])/;
export function plan(arm,steps,rows,tracks){
 const idAt=Object.fromEntries(steps.map((s,i)=>[s.id,i]));
 const origin=new Map(), events=new Map();
 const register=(ids,step)=>ids.forEach(key=>origin.set(key,step));
 for(const step of steps)register(step.add,step.id);
 for(const [name,ids] of Object.entries(operations)){
  if(!(name in idAt))continue;
  ids.forEach((stage,i)=>{
   const move=tracks.find(e=>e.id===stage);
   if(name!=='join')register(move.moving,name);
   register(move.screws,name);
   const dist=distances[stage]*(move.axis.startsWith('-')?-1:1);
   const angle=['upper','M3'].includes(stage)?-17:['fore','M4','wrist-seat'].includes(stage)?1:
     ['wrist','M5','horn','cuff','handle','M6','drive','pinion','trigger','M5connector-1','M5connector1'].includes(stage)?31:0;
   const dir={X:axis(angle),Y:Y.clone(),Z:axis(angle-90)}[move.axis.slice(-1)].multiplyScalar(dist);
   const moves=events.get(name)||new Map();
   move.moving.forEach(key=>moves.set(key,{dir,i,n:ids.length,fast:move.screws.length>0}));
   move.screws.forEach(key=>moves.set(key,{bolt:true,i,n:ids.length}));
   events.set(name,moves);
  });
 }
 register(['rail1','rail2'],'rails');
 register(['bearing1','bearing2','bearing_bolt-18','bearing_bolt18'],'bearings');
 register(['F6casebolt42','F6casebolt49','F6casebolt50'],'mesh');
 for(const r of rows){
  if(camera.test(r.id))register([r.id],r.kind==='cameraPlug'?'camroute':'camera');
  if(r.kind==='plug'&&!origin.has(r.id)){
   const joint=+r.id.split('_J')[1][0];
   register([r.id],joint<3?'busbase':joint===3||r.id.endsWith('J4_5264_ref_N')?'buslinks':'join');
  }
  if(r.kind!=='jig'&&!(origin.get(r.id) in idAt))throw Error('Missing assembly step '+r.id);
 }
 function at(step,whole=false,noCam=false){
  const {id}=step, idx=idAt[id], all=overview(id), active=events.get(id)||new Map();
  function visible(r){
   const s=origin.get(r.id);
   if(r.kind==='jig')return r.id==='T74'?['racks','pins'].includes(id):id==='mesh';
   if(noCam && (s==='camera'||s?.startsWith('cam')))return false;
   if(all)return true;
   if(idAt[s]>idx)return false;
   if(offArm.includes(id))return offArm.includes(s);
   if(gripper.includes(id)&&id!=='mesh'){
    if(id==='rails'||id==='racks')return ['rails','racks'].includes(s);
    return gripper.includes(s);
   }
   return true;
  }
  function selected(r){
   return !all&&(origin.get(r.id)===id||active.has(r.id)||r.kind==='jig'||(id==='mesh'&&frame.test(r.id)));
  }
  function pose(mesh,r,t){
   const k=r.id,move=active.get(k);
   mesh.position.set(0,0,0);mesh.quaternion.identity();mesh.visible=true;
   if(id==='join'&&origin.get(k)==='join'&&r.kind==='plug')mesh.visible=t>=.85;
   if(move){
    const u=move.n*t-move.i;
    if(move.bolt){
     if(u<.6)mesh.visible=false;
     else follow(mesh,r,1-pct(u,.6,1));
    }else{
     if(u<0)mesh.visible=false;
     mesh.position.addScaledVector(move.dir,1-pct(u,0,move.fast ? .59 : 1));
    }
   }
   if(r.kind==='cover'&&step.add.includes(k)){
    const u=step.add.length*t-step.add.indexOf(k);
    mesh.visible=u>=0;
    follow(mesh,r,1-pct(u,0,1));
   }
   if(id==='servo6' && (origin.get(k)==='root'||origin.get(k)==='servo6'||k==='FM5H'||k==='FJ5Z')){
    const angle=-38.989*pct(t,.39,.49)-102*pct(t,.61,.74)+140.989*pct(t,.88,1);
    mesh.visible=true;mesh.position.set(0,0,0);
    if(k.startsWith('F6servo'))mesh.position.addScaledVector(H,47*(1-pct(t,0,.23)));
    if(k.startsWith('F6casebolt')){
     const n=k.slice(-2), [a,b,d]=n==='47'?[.49,.61,66]:n==='46'?[.74,.87,66]:[.23,.38,16];
     mesh.visible=t>=a;mesh.position.addScaledVector(H,-d*(1-pct(t,a,b)));
    }
    swing(mesh,W,H,-angle);
   }
   if(id==='camroute'&&r.kind==='cameraPlug')follow(mesh,r,1-pct(t,0,.07));
   if(id==='camera'&&camera.test(k)){
    const away=1-pct(t,.18,.67);
    const n=axis(68), along=axis(-22);
    const behind=k.startsWith('back');
    if(behind){mesh.visible=t>=.76;follow(mesh,r,1-pct(t,.76,1))}
    else{
     mesh.position.addScaledVector(along,55*away).addScaledVector(n,2*(1-pct(t,.67,.76)));
     if(k.startsWith('post'))mesh.position.addScaledVector(n,-10*(1-pct(t,0,.09)));
     if(k.startsWith('top'))mesh.position.addScaledVector(n,10*(1-pct(t,.09,.18)));
    }
   }
   if(!gripper.includes(id))return;
   // Once the gauge has cleared the tips, show the synchronized return to
   // the 40 mm inspection pose. This is not a servo command.
   const opening=id==='mesh'?74+8*pct(t,0,.15)-42*pct(t,.92,1):74;
   if(/^F6[234][LR]$/.test(k))mesh.position.addScaledVector(Y,(k.endsWith('R')?1:-1)*(opening-40)/2);
   if(id==='bearings'){
    if(r.kind==='bearing')mesh.position.addScaledVector(H,14*(1-pct(t,0,.35)));
    if(k.startsWith('F65')){mesh.visible=t>=.35;mesh.position.addScaledVector(H,19*(1-pct(t,.35,.66)))}
    if(k.startsWith('bearing_bolt')){mesh.visible=t>=.66;follow(mesh,r,1-pct(t,.66,1))}
   }
   if(id==='rails'&&r.kind==='rail')follow(mesh,r,1-pct(t,0,1));
   if(id==='racks'||id==='pins'){
    const prep=id==='racks';
    const drift=prep?1:1-pct(t,.53,.67);
    if(k.startsWith('F63')){
     if(prep){mesh.visible=t>=.45;mesh.position.addScaledVector(H,-10*(1-pct(t,.45,1)))}
     mesh.position.addScaledVector(V,(k.endsWith('R') ? .84 : -.84)*drift);
    }
    if(k==='T74'){
     mesh.visible=prep||t<.53;
     mesh.position.addScaledVector(H,prep?81*(1-pct(t,0,.45)):82*pct(t,.28,.53));
    }
    if(!prep&&/^(rail|F62|F63|T74)/.test(k))mesh.position.addScaledVector(H,19*(1-pct(t,0,.28)));
    if(k.startsWith('F64')){mesh.visible=t>=.67;mesh.position.addScaledVector(H,-30*(1-pct(t,.67,1)))}
   }
   if(id==='mesh'){
    if(['F61','F6horn','F6screw'].includes(k))swing(mesh,O,H,(opening-40)*10/2.512);
    if(k==='T82'){
     mesh.visible=t>=.15&&t<.92;
     mesh.position.addScaledVector(H,25*(1-pct(t,.15,.33))+32*pct(t,.82,.92));
    }
    if(frame.test(k))mesh.position.addScaledVector(H,16*(1-pct(t,.33,.63)));
    if(origin.get(k)==='mesh'){mesh.visible=t>=.63;follow(mesh,r,1-pct(t,.63,.82))}
   }
  }
  function wire(r,t){
   const order=codes(id),i=order.indexOf(r.id);
   const cam=r.kind==='camera';
   if(noCam&&cam)return 0;
   if(all)return 1;
   if(offArm.includes(id)||gripper.includes(id)&&id!=='mesh')return 0;
   if(i!==-1&&['busbase','buslinks','buswrist','camroute'].includes(id)){
    const progress=id==='camroute'?clip((t-.07)/.93):t;
    return clip(progress*order.length-i);
   }
   if(cam)return idx>idAt.camroute?1:0;
   if(['45','56'].includes(r.id))return id==='join'?pct(t,.85,1):idx>=idAt.join?1:0;
   return idx>=idAt[+r.id<=12?'busbase':'buslinks']?1:0;
  }
  return {visible,pose,wire,selected,origin,all,id,whole,active};
 }
 return at;
}
