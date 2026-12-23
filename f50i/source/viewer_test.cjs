const fs=require("fs"),path=require("path"),{pathToFileURL}=require("url"),{chromium}=require("playwright"),assert=require("assert");
const root=process.env.CAM_OUT||path.resolve(__dirname,'..'),out=path.join(__dirname,"work","web");fs.mkdirSync(out,{recursive:true});
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:path.join(process.env.ProgramFiles,"Google","Chrome","Application","chrome.exe"),args:['--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage']});
try{
let result={screens:[],errors:[],network:[]};
for(let [label,width,height] of [['desk',1300,840],['mobile',390,840]]){
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});
 page.on('pageerror',err=>result.errors.push(err.message.slice(0,160)));
 page.on('console',msg=>{if(msg.type()==='error')result.errors.push(msg.text().slice(0,160))});
 page.on('request',r=>{if(/^https?:/.test(r.url()))result.network.push(r.url().slice(0,84))});
 await page.goto(pathToFileURL(path.join(root,'F50_B201_3D.html')).href+'#assembly',{waitUntil:'domcontentloaded',timeout:120000});
 await page.waitForSelector('#space[data-ready="yes"]',{timeout:120000});
 for(const key of ['assembly','part','hardware','service','lead','lens','wrist']){
  if(label==='mobile'&&!['assembly','hardware','lens'].includes(key))continue;
  const i=['assembly','part','hardware','service','lead','lens','wrist'].indexOf(key);
  await page.locator('#modes button').nth(i).click({timeout:45000});
  if(key==='service')await page.evaluate(()=>{const r=document.getElementById('range');r.value=75;r.dispatchEvent(new Event('input'))});
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
  const qa=await page.evaluate(()=>{
   const v=document.querySelector('#space canvas'),r=document.querySelector('#range');
   return {mode:location.hash.slice(1),width:document.documentElement.clientWidth,docWidth:document.documentElement.scrollWidth,canvas:[v.width,v.height],shown:document.getElementById('t').innerText,val:document.getElementById('val').textContent,active:document.querySelectorAll('#modes [aria-pressed=true]').length}
  });
  assert(qa.width===qa.docWidth&&qa.mode===key&&qa.active===1&&qa.canvas[0]>200&&qa.canvas[1]>150);
  result.screens.push(qa);console.log(label,key,qa.canvas,qa.val);
  await page.screenshot({path:path.join(out,label+'_'+key+'.png'),fullPage:true,timeout:60000});
 }
 if(label==='desk'){
  await page.locator('#modes button').first().click();await page.locator('#rear').click();await page.locator('#plus').click();
  await page.locator('#range').press('End');assert((await page.textContent('#val')).includes('84'));
  await page.locator('#home').click();assert((await page.textContent('#val')).includes('46'));
  result.reset=true;
 }
 await page.close()
}
console.log('errors',result.errors,'network',result.network);fs.writeFileSync(path.join(out,'viewer_test.json'),JSON.stringify(result,null,2));
assert(!result.errors.length&&!result.network.length);
}finally{await browser.close()}
})().catch(e=>{console.error(String(e).slice(0,440));process.exitCode=1})
