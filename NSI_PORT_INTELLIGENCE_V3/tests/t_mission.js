const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const out=process.argv[2];
for(const [name,vp] of [['desk',{width:1366,height:900}],['mob',{width:390,height:844}]]){
 const p=await b.newPage({viewport:vp});const errs=[];p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});p.on('pageerror',e=>errs.push(String(e)));
 await p.goto('http://localhost:8765/mission.html?data=/mission_data.json');await p.waitForTimeout(800);
 await p.screenshot({path:out+'/mission_'+name+'.png',fullPage:true});
 const sw=await p.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);
 // interactions
 await p.fill('#q','MWG');await p.waitForTimeout(200);const n1=await p.$$eval('.wcard',x=>x.length);
 await p.fill('#q','');await p.selectOption('#fNhom','ngan_hang');const n2=await p.$$eval('.wcard',x=>x.length);await p.selectOption('#fNhom','');
 await p.click('[data-pick="CTG"]');await p.click('[data-pick="HPG"]');await p.click('#cmpBtn');const cmp=await p.$eval('#cmp',e=>e.innerText.slice(0,60));
 await p.click('[data-ev="MWG"]');await p.waitForTimeout(300);const dr=await p.$eval('#drawer',e=>e.classList.contains('open'));
 if(name==='desk')await p.screenshot({path:out+'/mission_drawer.png'});
 await p.keyboard.press('Escape');const dr2=await p.$eval('#drawer',e=>e.classList.contains('open'));
 await p.click('#kyBtns button:nth-child(2)');const ic=await p.$eval('#icNote',e=>e.innerText.slice(0,80));
 await p.click('#wfBtns button:nth-child(1)');
 console.log(name,JSON.stringify({errs,hscroll:sw,searchMWG:n1,banks:n2,cmp,drawerOpen:dr,drawerClosed:!dr2,ic}));
}
await b.close()})();
