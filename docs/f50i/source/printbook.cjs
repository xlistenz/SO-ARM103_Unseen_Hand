const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{chromium}=require('playwright');
const root=process.env.CAM_OUT||path.resolve(__dirname,'..'),stage=path.resolve(__dirname,'work','book'),src=__dirname;fs.mkdirSync(stage,{recursive:true});
require('./manual.cjs');
const file=path.join(root,'source','Guide_zh-Hant.html');
(async()=>{
const b=await chromium.launch({headless:true,executablePath:path.join(process.env.ProgramFiles,'Google','Chrome','Application','chrome.exe')});
try{
 const p=await b.newPage({viewport:{width:1000,height:1220}});
 p.on('pageerror',e=>console.log('error',e.message.slice(0,120)));
 await p.emulateMedia({media:'print'});await p.goto(pathToFileURL(file).href,{waitUntil:'load',timeout:120000});await p.evaluate(()=>document.fonts.ready);
 let qc=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(page=>{
  const elems=Array.from(page.children);const f=page.querySelector('footer').getBoundingClientRect();
  const badPics=[...page.querySelectorAll('img')].filter(v=>!v.complete||!v.naturalWidth).map(v=>v.getAttribute('src'));
  const last=elems[elems.length-2].getBoundingClientRect();
  const spill=[...page.querySelectorAll('p,div,th,td,h1,h2,h3,h4')].filter(v=>v.scrollWidth>v.clientWidth+2&&v.clientWidth).map(t=>t.innerText.slice(0,29));
  const gauge=page.querySelector('.gauge');let rect=gauge?gauge.getBoundingClientRect():null;
  return {page:page.id,mm_above_footer:+((f.y-last.bottom)*25.4/96).toFixed(2),badPics,spill,gauge:rect?[rect.width*25.4/96,rect.height*25.4/96]:null}
 }));
 console.log('space',qc.map(v=>v.mm_above_footer).join(', '));console.log('issues',JSON.stringify(qc.filter(t=>t.mm_above_footer<2.3||t.spill.length||t.badPics.length)));
 fs.writeFileSync(path.join(stage,'checks.json'),JSON.stringify(qc,null,2));
 if(qc.some(t=>t.badPics.length))throw new Error('Missing images');
 const fn=path.join(stage,'manual.pdf');
 await p.pdf({path:fn,preferCSSPageSize:true,printBackground:true,tagged:true,outline:true,timeout:120000});
 if(!qc.some(t=>t.mm_above_footer<2.3||t.spill.length)){
  fs.copyFileSync(fn,path.join(root,'F50_B201_Guide_zh-Hant.pdf'));
  await p.pdf({path:path.join(root,'F50I_Fit_1to1.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true,pageRanges:'2',timeout:60000});
 }
}finally{await b.close()}
})().catch(e=>{console.error(String(e).slice(0,360));process.exitCode=1})
