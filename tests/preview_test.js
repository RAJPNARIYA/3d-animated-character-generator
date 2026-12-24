// Clicks through every control of a preview.html in a real browser.
// npm i playwright-core three@0.169.0   then   CHROME=/usr/bin/google-chrome THREE=./node_modules/three node preview_test.js /full/path/preview.html
const path=require('path'),THREE_DIR=path.resolve(process.env.THREE||'node_modules/three')+'/';
const {chromium}=require('playwright-core');(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:900,height:560}});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.route('https://cdn.jsdelivr.net/npm/three@0.169.0/**',r=>r.fulfill({path:THREE_DIR+r.request().url().split('three@0.169.0/')[1],contentType:'text/javascript'}));
await p.goto('file://'+process.argv[2]);await p.waitForSelector('body[data-ready]',{timeout:90000});await p.waitForTimeout(1500);
const seek=()=>p.evaluate(()=>+document.getElementById('seek').value),W=ms=>p.waitForTimeout(ms),ck=(n,v)=>console.log(v?'PASS':'FAIL',n);
const shotpx=async()=>(await p.screenshot({type:'png'})).toString('base64');
let a=await seek();await W(700);let c=await seek();ck('plays',a!==c);
await p.click('#play');await W(300);a=await seek();await W(700);ck('pause',a===await seek());
await p.click('#play');await W(600);ck('resume',a!==await seek());
const n=await p.evaluate(()=>[...document.getElementById('clip').options].map(o=>o.value));let ok=true;for(const x of n){await p.selectOption('#clip',x);await W(120);ok=ok&&(await p.evaluate(()=>document.getElementById('now').textContent)).length>0}ck('all '+n.length+' animations selectable',ok&&!errs.length);
const once=n.find(x=>/Wave|Sit$|Bark|Jump/.test(x))||n[1];await p.selectOption('#clip',once);
await p.evaluate(()=>{const l=document.getElementById('loop');if(l.getAttribute('aria-pressed')==='true')l.click()});await p.evaluate(()=>{const s=document.getElementById('speed');s.value=2;s.dispatchEvent(new Event('input'))});await p.click('#restart');await W(6500);a=await seek();await W(500);ck('loop off: stops at the end',a===await seek()&&a>0);
await p.click('#restart');let mn=1;for(let i=0;i<12;i++){await W(80);mn=Math.min(mn,await seek())}ck('restart',mn<.6);
await p.evaluate(()=>{const l=document.getElementById('loop');if(l.getAttribute('aria-pressed')!=='true')l.click()});await W(4000);a=await seek();await W(400);ck('loop on: keeps going',a!==await seek());
await p.click('#play');let last=await shotpx();for(const v of await p.evaluate(()=>[...document.querySelectorAll('[data-v]')].map(e=>e.dataset.v))){await p.click(`[data-v=${v}]`);await W(1100);const s=await shotpx();ck('view '+v,s!==last);last=s}
for(const id of ['bones','wire']){await p.click('#'+id);await W(400);const s=await shotpx();ck(id,s!==last);last=s;await p.click('#'+id);await W(300);last=await shotpx()}
for(const [id,v] of [['li',.4],['la',120],['lh',20],['lw',1]]){await p.evaluate(([id,v])=>{const s=document.getElementById(id);s.value=v;s.dispatchEvent(new Event('input'));s.dispatchEvent(new Event('change'))},[id,v]);await W(400);const s=await shotpx();ck('light '+id,s!==last);last=s}
const ev=await p.evaluate(()=>{const e=document.getElementById('env');return [...e.options].map(o=>o.value).filter(v=>v!==e.value).concat(e.value)});for(const v of ev){await p.selectOption('#env',v);await W(600);const s=await shotpx();ck('environment '+v,s!==last);last=s}
await p.click('[data-v=face]').catch(()=>0);await W(1000);last=await shotpx();const xs=await p.evaluate(()=>[...document.getElementById('expr').options].map(o=>o.value));let d=0;for(const v of xs){await p.selectOption('#expr',v);await W(350);const s=await shotpx();if(s!==last)d++;last=s}ck('expressions change the face '+d+'/'+xs.length,d>=xs.length-2);
const bx=await p.locator('canvas').boundingBox();await p.mouse.move(bx.x+200,bx.y+200);await p.mouse.down();await p.mouse.move(bx.x+330,bx.y+200,{steps:4});await p.mouse.up();await W(500);let s=await shotpx();ck('drag to rotate',s!==last);last=s;await p.mouse.wheel(0,400);await W(600);s=await shotpx();ck('zoom',s!==last);
await p.click('#spin');await W(500);last=await shotpx();await W(500);ck('turntable',last!==await shotpx());
await p.click('#full');await W(500);ck('fullscreen',await p.evaluate(()=>!!document.fullscreenElement));console.log('console errors',errs.length,errs.slice(0,3).join('|'));await b.close()})().catch(e=>{console.log('CRASH',e.message);process.exit(1)});
