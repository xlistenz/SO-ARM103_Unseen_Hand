import {Studio} from './scene.js';
import {overview,codes} from './motion.js';
const $=id=>document.getElementById(id), tr=UHLocale.text;
let lang,ui,source,arrow;
function translate(){
 lang=UHLocale.lang;
 ui=UHControls[lang];
 arrow=lang==='ar'?' ←':' →';
 source='https://github.com/xlistenz/SO-ARM103_Unseen_Hand/blob/main/docs/'+lang+'/BUILD.md';
 document.querySelectorAll('[data-i]').forEach(el=>el.textContent=tr(ui[el.dataset.i]));
 document.querySelector('nav').ariaLabel=ui.arm;
 for(const [id,key] of Object.entries({open:'index',view:'view',time:'progress',lang:'language',
     minus:'zoomOut',plus:'zoomIn',close:'close'}))$(id).ariaLabel=ui[key];
 $('home').href='../?lang='+lang;
 $('parts').href='../Checklist.html#'+lang;
 $('fallback').href=source;
 $('fallback').textContent=ui.guide+' ↗';
 $('load').textContent=ui.loading;
 if(!step)document.title=$('title').textContent=ui.lessons;
}
const two=i=>String(i).padStart(2,'0');
const make=(tag,text,container,click)=>{
 const el=document.createElement(tag); el.textContent=text;
 if(click)el.onclick=click;container.append(el);return el;
};
function dot(el,color){
 const i=document.createElement('i'); i.style.setProperty('--dot',color);el.prepend(i);
}
const pressed=(el,b)=>el.setAttribute('aria-pressed',String(b));
const repoKey='so103-j-022-assembly';
const loadState=()=>{try{return JSON.parse(localStorage.getItem(repoKey))||{}}catch{return {}}};
let state=loadState(),persistent=true;
function save(){
 try{localStorage.setItem(repoKey,JSON.stringify(state))}catch{persistent=false}
}
const fetchOk=async path=>{
 const response=await fetch('assets/'+path);
 if(!response.ok)throw Error(path+' '+response.status);
 return response;
};
async function file(name){
 const req=await fetchOk(name+'.bin');
 const length=Number(req.headers.get('content-length'));
 if(!req.body||!length)return req.arrayBuffer();
 const reader=req.body.getReader(), chunks=[];
 let received=0;
 while(true){
  const {done,value}=await reader.read();
  if(done)break;
  chunks.push(value);received+=value.length;
  $('loading').value=received/length;
 }
 return new Blob(chunks).arrayBuffer();
}
let book,model,cables,tracks,studio,arm,steps,step,idx,mode,view,focus,t=0,request=0;
let playing=false,sign=1,speed=1,start=0,offset=0,frame=0,routePick='';
let noCam=false;
const pref=()=>state[arm]||(state[arm]={done:[]});
const isDone=s=>pref().done.includes(s.id);
const target=(a,id)=>'#'+a+'/'+id;
function buttons(step){
 $('prev').disabled=idx===0;
 $('next').textContent=idx===steps.length-1?ui.index:ui.next+arrow;
 const done=isDone(step);
 $('done').textContent=done?'✓ '+ui.done:ui.mark;
 pressed($('done'),done);
 $('count').textContent=pref().done.length+'/'+steps.length;
 $('dots').replaceChildren();
 steps.forEach((s,i)=>make('span','',$('dots')).className=i===idx?'now':isDone(s)?'marked':i<idx?'past':'');
}
function go(a,id){
 const nextHash=target(a,id);
 if(location.hash===nextHash)navigate();else location.hash=nextHash;
}
function advance(delta){
 if(idx+delta===steps.length){directory();return}
 const s=steps[idx+delta];
 if(s)go(arm,s.id);
}
function directory(){
 stop();
 $('entries').replaceChildren();$('shortcuts').replaceChildren();
 const jump=(id)=>{$('toc').close();go(arm,id)};
 function shortcut(id,title){make('button',title,$('shortcuts'),()=>jump(id))}
 shortcut('prep',ui.start);
 shortcut('busbase',ui.leads);
 shortcut('basecaps',ui.covers);
 if(arm==='F'){
  shortcut('bearings',ui.jaws);
  shortcut('camroute',ui.camLead);
 }
 const next=steps.find(s=>!isDone(s));
 if(next)shortcut(next.id,ui.unfinished);
 let group='';
 steps.forEach((s,i)=>{
  if(s.chapter!==group){group=s.chapter;make('h3',group,$('entries'))}
  const row=make('a','',$('entries'));row.href=target(arm,s.id);
  make('b',two(i+1),row);make('span',s.title,row);
  if(isDone(s))make('small','✓',row);
  if(s.id===step.id)row.setAttribute('aria-current','step');
  row.onclick=e=>{e.preventDefault();jump(s.id)};
 });
 $('saved').textContent=$('count').textContent+' · '+(persistent?ui.saved:ui.unsaved);
 $('toc').showModal();
 $('entries').querySelector('[aria-current]').scrollIntoView({block:'center'});
}
function addRef(txt,url,cb){
 const el=make('a',tr(txt),$('refs'));el.href=url;if(cb)el.onclick=cb;
 return el;
}
function renderText(){
 const label=arm==='L'?ui.leader:ui.follower;
 document.title=step.title+' · '+label+' · SO-ARM103';
 $('number').textContent=two(idx+1)+' / '+two(steps.length);
 $('chapter').textContent=step.chapter;
 $('title').textContent=step.title;
 $('bill').textContent=step.parts;
 $('actions').replaceChildren();
 for(const line of step.actions)make('li',line,$('actions'));
 $('check').textContent=step.check;
 $('tags').replaceChildren();$('refs').replaceChildren();
 const tags=step.add.length?step.add:step.focus;
 for(const code of tags){
  const row=studio.map.get(code);
  if(!row)throw Error('Unknown part '+code);
  const el=make('button',code,$('tags'),()=>select(code));dot(el,row.color);
  el.dataset.key=code;el.title=tr(row.name);
 }
 if(overview(step.id)){
  addRef(ui.routing+arrow,target(arm,'busbase'));
  addRef(ui.fitCovers+arrow,target(arm,'basecaps'));
  if(arm==='F')addRef(ui.camRouting+arrow,target(arm,'camroute'));
 }
 if(step.id==='camera'){
  addRef(ui.skip+arrow,target('F','test'),()=>{noCam=true});
 }
 if(['camera','camroute','camwrist','root'].includes(step.id)&&arm==='F')
  addRef(ui.f50+' ↗','../f50i/F50_B201_3D.html?lang='+lang+'#'+(step.id.startsWith('cam')&&step.id!=='camera'?'lead':'service'));
 if(step.add.some(id=>studio.map.get(id).kind==='cover')){
  step.add.forEach((key,i)=>make('button',tr(ui.cover+' · '+key),$('refs'),()=>{
   stop();mode='detail';focus=key;routePick='';
   t=(i+1)/step.add.length;renderRoutes();setup();startPlay(-1,i/step.add.length);
  }));
 }
 if(['rails','mesh','racks','pins'].includes(step.id))addRef(ui.gauge+' ↗','https://github.com/xlistenz/SO-ARM103_Unseen_Hand/tree/main/engineering/05_bambu/tools');
 addRef(ui.guide+' ↗',source);
 buttons(step);renderRoutes();
 $('scroll').scrollTop=0;
}
function renderRoutes(){
 const el=$('routes'),wires=codes(step.id);
 el.replaceChildren();el.hidden=wires.length===0;
 if(!wires.length)return;
 const p=make('div','',el);
 for(const id of wires){
  const r=studio.map.get(id);
  const btn=make('button',tr(id+' · '+r.label),p,()=>{
   routePick=routePick===id?'':id;
   stop();t=1;mode=routePick?'xray':'detail';
   focus=routePick&&step.id!=='plugs'?routePick:null;
   renderRoutes();setup();
  });
  pressed(btn,id===routePick);
 }
 if(routePick)make('p',tr(studio.map.get(routePick).check),el);
}
function select(id){
 if(!studio?.current)return;
 stop();
 if(id===focus||!id){focus=null;mode='detail'}
 else{focus=id;if(studio.map.get(id)?.kind!=='jig')t=1}
 routePick='';renderRoutes();setup();
}
function setup(){
 if(!studio?.ready)return;
 for(const name of ['detail','entire','xray'])pressed($(name),mode===name);
 for(const name of ['iso','side','back','above'])pressed($(name),view===name);
 for(const el of $('tags').children)pressed(el,el.dataset.key===focus);
 studio.set(step,mode,noCam,focus,t,view);
 const key=$('legend');key.replaceChildren();
 const item=(name,c)=>dot(make('span',tr(name),key),c);
 if(focus){
  const row=studio.map.get(focus);
  item(row.points?row.label:row.name,row.color||'#209475');
  make('span',ui.tap,key);
 }else if(overview(step.id)||mode==='entire'){
  item(arm==='L'?ui.leader:ui.follower,arm==='L'?'#8452d2':'#f47b20');
  item(arm==='L'?ui.grip:ui.fingers,arm==='L'?'#21af89':'#d93842');
 }else if(step.wires.length){
  item(step.wires[0]==='camera'?ui.camera:ui.servo,step.wires[0]==='camera'?'#008dc2':'#00826e');
  if(step.add.length)item(ui.covers,arm==='L'?'#21af89':'#d93842');
 }else if(['mesh','racks','pins'].includes(step.id))item(step.id==='mesh'?'T82':'T74','#dcae23');
 else item(step.chapter,arm==='L'?'#8452d2':'#f47b20');
 update();
}
const phases={
 base:['J1 → 00','01 → 00'],board:['02','XIAO → 02'],shoulder:['11 → 10','J2 → 11'],
 upper:['20 → J2','J3 → 20'],fore:['30 → J3','31 → 30','J4 → 31'],
 wrist:['J5 → 40','J5 · M3'],grip:['L51 → L50','J6 → L50'],pinion:['F6','F61 → F6'],
 trigger:['J6 · M3','L60 → J6'],plugs:['56 → J5','45 → J5'],busbase:['01 · XIAO → J1','12 · J1 → J2'],
 buslinks:['23 · J2 → J3','34 · J3 → J4'],buswrist:['45 · J4 → J5','56 · J5 → J6'],
 camroute:['B201','F52','F41','F34 · F35','F24 · F25','F13 · F05']
};
function caption(){
 if(mode==='entire'||overview(step.id))return ui.orbit;
 const s=step.id;
 if(s==='servo6')return t<.23?'F6 → F50I':t<.39?'PA2 · 41 / 48':t<.61?'PA2 · 47':t<.88?'PA2 · 46':ui.center;
 if(s==='bearings')return t<.35?'MF106 → F60':t<.66?'F65L / F65R':'M3 × 2';
 if(s==='mesh')return t<.15?'74 → 82 mm':t<.33?'T82':t<.63?'F60 → F61':t<.82?'PA2 · 42 / 49 / 50':t<.92?ui.remove82:ui.pose;
 if(s==='racks')return t<.45?'T74':'F63L / F63R';
 if(s==='pins')return t<.28?'Ø6 × 125 → F60':t<.53?ui.remove74:t<.67?ui.seat:'F64L / F64R';
 if(s==='camera')return t<.18?ui.posts:t<.67?ui.slide:t<.76?ui.flush:'M2.5 × 5 mm';
 const seq=phases[s]||(step.add.length===2?step.add:null);
 const progress=s==='camroute'?Math.max(0,(t-.07)/.93):t;
 return seq?seq[Math.min(seq.length-1,Math.floor(progress*seq.length))]:step.title;
}
function update(){
 const label=caption();
 $('phase').textContent=label===step.title?label:tr(label);
 $('time').value=Math.round(1000*t);$('pct').textContent=Math.round(100*t)+'%';
 $('time').setAttribute('aria-valuetext',$('phase').textContent+' '+$('pct').textContent);
}
function seek(n){
 const last=t;t=Math.max(0,Math.min(1,n));
 if(studio.current.all)studio.orbit((t-last)*Math.PI*2);else studio.draw(t);
 update();
}
function stop(){
 playing=false;cancelAnimationFrame(frame);
 $('playicon').setAttribute('d','M5 3L17 10 5 17Z');
 $('play').ariaLabel=$('play').title=ui.play;
 $('reverse').textContent=ui.reverse;
}
function startPlay(dir,until=0){
 if(!studio?.current)return;
 if(playing&&dir===sign){stop();return}
 stop();sign=dir;
 if(dir===1&&t>.998)seek(0);
 if(dir===-1&&t<.002)seek(1);
 playing=true;start=performance.now();offset=t;
 $('playicon').setAttribute('d','M5 3H8V17H5Z M12 3H15V17H12Z');
 $('play').ariaLabel=$('play').title=ui.pause;
 if(sign<0)$('reverse').textContent=ui.pause;
 const duration=studio.current.all?11500:step.id==='camroute'?9500:['pins','servo6','mesh','fore','camera'].includes(step.id)?8200:5300;
 function tick(now){
  seek(Math.max(until,offset+sign*(now-start)*speed/duration));
  if(sign===1?t>=1:t<=until)stop();else frame=requestAnimationFrame(tick);
 }
 frame=requestAnimationFrame(tick);
}
function bind(){
 $('play').onclick=()=>playing?stop():startPlay(1);
 $('reverse').onclick=()=>startPlay(-1);
 $('speed').onclick=()=>{
  const resume=playing;stop();speed=speed===1 ? .5 : speed===.5 ? 2 : 1;
  $('speed').textContent=speed+'×';if(resume)startPlay(sign);
 };
 $('time').oninput=()=>{stop();if(studio?.current)seek(+$('time').value/1000)};
 $('prev').onclick=()=>advance(-1);$('next').onclick=()=>advance(1);
 $('done').onclick=()=>{const s=pref();s.done=isDone(step)?s.done.filter(k=>k!==step.id):s.done.concat(step.id);save();buttons(step)};
 $('open').onclick=directory;$('close').onclick=()=>$('toc').close();
 for(const name of ['detail','entire','xray','reset']){
  $(name).onclick=()=>{
   stop();focus=null;routePick='';renderRoutes();
   mode=name==='reset'?'detail':name;view='iso';if(name==='reset')t=initial();setup();
  };
 }
 for(const name of ['iso','side','back','above'])$(name).onclick=()=>{view=name;setup()};
 $('plus').onclick=()=>studio.zoom(.8);$('minus').onclick=()=>studio.zoom(1.25);
 window.addEventListener('keydown',e=>{
  if(!step||$('toc').open||e.target.matches('input,select')||e.ctrlKey||e.metaKey||e.altKey)return;
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();advance(e.key==='ArrowLeft'?-1:1)}
  if(e.key===' '&&!e.target.matches('a,button')){e.preventDefault();$('play').click()}
  if(e.key==='Escape'&&focus)select(null);
 });
 window.addEventListener('hashchange',navigate);
}
function initial(){
 if(overview(step.id))return 0;
 if(['camroute','buslinks','busbase','buswrist'].includes(step.id))return 1;
 return ['fore','pins','mesh','camera','servo6'].includes(step.id) ? .44 : .29;
}
function fail(err){
 console.error(err);
 $('splash').hidden=false;$('loading').hidden=true;
 $('load').textContent=ui.error;
 document.body.dataset.ready='error';
}
async function navigate(){
 try{
  stop();
  const seq=++request;
  const [code,id]=location.hash.slice(1).split('/');
  const a=code==='F'?'F':'L';
  document.body.dataset.ready='loading';
  $('toc').close();
  if(studio.arm!==a){
   $('load').textContent=ui.loading;
   $('splash').hidden=false;$('loading').hidden=false;$('loading').removeAttribute('value');
   const buffer=await file(a);
   if(seq!==request)return;
   studio.load(a,book[a],model,cables[a],tracks[a],buffer);
  }
  arm=a;document.body.dataset.arm=a;
  steps=book[arm];idx=Math.max(0,steps.findIndex(s=>s.id===(id||pref().last)));
  step=steps[idx];pref().last=step.id;save();
  for(const side of ['L','F']){
   $(side).href=target(side,state[side]?.last||'prep');
   if(side===arm)$(side).setAttribute('aria-current','page');else $(side).removeAttribute('aria-current');
  }
  if(step.id!=='test')noCam=false;
  if(location.hash!==target(arm,step.id))history.replaceState(null,'',target(arm,step.id));
  mode=step.id==='plugs'?'xray':'detail';view='iso';focus=null;routePick='';t=initial();
  renderText();setup();
  $('splash').hidden=true;document.body.dataset.ready='yes';
  window.scrollTo(0,0);
 }catch(e){if(request)fail(e)}
}
const books=new Map();
function lessons(code){
 if(!books.has(code)){
  const file=(code==='zh-TW'?'lessons':code)+'.json';
  books.set(code,fetchOk(file).then(r=>r.json()).catch(e=>{books.delete(code);throw e}));
 }
 return books.get(code);
}
function partName(r){
 const part=UHParts[lang][r.id];
 if(part)return r.id+' · '+part;
 if(['motor','drive','idler'].includes(r.kind))return r.originalName.split(' ')[0]+' · '+ui[r.kind];
 if(r.kind==='pcb')return 'XIAO · '+ui.pcb;
 if(r.kind==='plug')return r.originalName+' · '+ui.plug;
 if(r.kind==='camera')return 'B201 · '+ui.camera;
 if(r.kind==='cameraPlug')return 'B201 USB · '+ui.plug;
 if(r.kind==='jig')return r.id+' · '+ui.jig;
 return r.originalName;
}
// Keep the objects used by the motion planner. Only replace the translated fields.
let originals;
function applyLessons(localeBook){
 for(const a of ['L','F']){
  for(const r of model[a]){
   r.originalName??=r.name;
   r.name=partName(r);
  }
  for(const r of cables[a])Object.assign(r,(localeBook.routes||originals)[a][r.id]);
  for(const [i,lesson] of localeBook[a].entries()){
   const dest=book[a][i];
   if(dest.id!==lesson.id)throw Error('Lesson mismatch');
   for(const key of ['title','parts','check','chapter'])dest[key]=tr(lesson[key]);
   dest.actions=lesson.actions.map(tr);
  }
 }
}
async function switchLanguage(code){
 try{
  const localized=await lessons(code);
  if(UHLocale.lang!==code)return;
  translate();stop();applyLessons(localized);
  if(document.body.dataset.ready==='yes'){
   if($('toc').open)directory();
   const y=$('scroll').scrollTop;
   renderText();setup();
   $('scroll').scrollTop=y;
  }
 }catch(e){if(UHLocale.lang===code){translate();fail(e)}}
}
async function init(){
 const resources=['models','cables','tracks'];
 const [first,...data]=await Promise.all([lessons(lang),...resources.map(async id=>(await fetchOk(id+'.json')).json())]);
 [model,cables,tracks]=data;
 originals=Object.fromEntries(['L','F'].map(a=>[a,Object.fromEntries(cables[a].map(({id,label,check})=>[id,{label,check}]))]));
 book={L:first.L.map(s=>({...s})),F:first.F.map(s=>({...s}))};
 applyLessons(first);
 studio=new Studio(select);studio.resize();bind();await navigate();
}
translate();
const ready=init();
UHLocale.mount($('lang'),code=>ready.then(()=>switchLanguage(code)).catch(fail));
ready.catch(fail);
