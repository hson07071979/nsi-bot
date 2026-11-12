const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const out=process.argv[2];
for(const [name,vp] of [['desk',{width:1366,height:900}],['mob',{width:390,height:844}]]){
 const p=await b.newPage({viewport:vp});const errs=[];p.on('pageerror',e=>errs.push(String(e)));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('http://localhost:8765/ht.html?data=/mission_data.json#MWG');await p.waitForTimeout(700);
 await p.screenshot({path:out+'/ht_'+name+'_30s.png',fullPage:true});
 await p.click('[data-t="t3"]');await p.waitForTimeout(300);await p.screenshot({path:out+'/ht_'+name+'_3m.png',fullPage:true});
 const svgs=await p.$$eval('.chart svg',x=>x.length);await p.click('[data-ky="4"]');const bars=await p.$$eval('#cRev rect.hit',x=>x.length);
 await p.click('[data-src="roe"]');const d=await p.$eval('#drawer',e=>e.classList.contains('open'));await p.keyboard.press('Escape');
 await p.click('[data-t="t30m"]');await p.waitForTimeout(200);if(name==='desk')await p.screenshot({path:out+'/ht_desk_30m.png',fullPage:true});
 await p.fill('#q','VC');const chips=await p.$$eval('#chips button',x=>x.map(e=>e.textContent));await p.click('#chips button');const t=await p.title();
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);
 await p.reload();await p.waitForTimeout(500);const persist=await p.$eval('#tiers .on',e=>e.dataset.t);
 console.log(name,JSON.stringify({errs,svgs,bars4:bars,drawer:d,chips,t,hscroll:sw,persistTier:persist}))}
await b.close()})();
