/* Perf comparative : new 3D / new flat (fx3d:false) / new calme / old 3D / old calme */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const NEW = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
const OLD = path.resolve('bak/motion-studio-2.v12.11.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const sc = JSON.parse(fs.readFileSync('skills-aux/motion-reels-epure/scripts-v2/pub-seo-14.json','utf8'));
 async function bench(file,mode){
  const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
  await page.goto('file://'+file);
  await page.waitForTimeout(600);
  const r = await page.evaluate((args)=>{
    const cfg=JSON.parse(JSON.stringify(args.sc));
    if(args.mode==='flat'){cfg.fx3d=false;cfg.energy='dynamique'}
    if(args.mode==='calme'){cfg.energy='calme'}
    load(cfg);collectCues();CUES=null;
    const times=[];
    for(let i=0;i<60;i++){const t=1.0+i/30;const t0=performance.now();render(t);times.push(performance.now()-t0)}
    times.sort((a,b)=>a-b);
    return {mean:+(times.reduce((a,b)=>a+b,0)/60).toFixed(1),p95:+times[56].toFixed(1)};
  },{sc,mode});
  await page.close();
  return r;
 }
 console.log('new 3D    :',JSON.stringify(await bench(NEW,'3d')));
 console.log('new flat  :',JSON.stringify(await bench(NEW,'flat')));
 console.log('new calme :',JSON.stringify(await bench(NEW,'calme')));
 console.log('old 3D    :',JSON.stringify(await bench(OLD,'3d')));
 console.log('old calme :',JSON.stringify(await bench(OLD,'calme')));
 await browser.close();
})();
