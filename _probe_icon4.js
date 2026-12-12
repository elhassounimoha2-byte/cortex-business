const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const out = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  load({scenes:names.map(n=>({type:'compose',dur:4,visual:{kind:'icon',name:n},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const cv=document.getElementById('c');
  const res={};
  for(const nm of ['fire-extinguisher','confetti']){
    const i=names.indexOf(nm);
    seek(i*4+1.5);
    // bounding box des pixels non blancs sur tout le canvas
    const W=cv.width,H=cv.height,id=cv.getContext('2d').getImageData(0,0,W,H).data;
    let x0=1e9,y0=1e9,x1=-1,y1=-1;
    for(let y=0;y<H;y+=4)for(let x=0;x<W;x+=4){const p=(y*W+x)*4;if(id[p]>238&&id[p+1]>238&&id[p+2]>238)continue;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
    res[nm]={i,start:i*4,realTimeUsed:i*4+1.5,bbox:[x0,y0,x1,y1]};
  }
  return res;
 });
 console.log(JSON.stringify(out));
 await browser.close();
})();
