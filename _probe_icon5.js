const { chromium } = require('playwright');
const path = require('path');
const fs=require('fs');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const dataUrl = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  load({scenes:names.map(n=>({type:'compose',dur:4,visual:{kind:'icon',name:n},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const cv=document.getElementById('c');
  const i=names.indexOf('fire-extinguisher');
  seek(i*4+1.5);
  const c=document.createElement('canvas');c.width=640;c.height=640;const x=c.getContext('2d');
  x.fillStyle='#FEFEFE';x.fillRect(0,0,640,640);
  x.drawImage(cv,540-320,960-320,640,640,0,0,640,640);
  // stats
  const id=x.getImageData(0,0,640,640).data;const uniq={};
  for(let p=0;p<id.length;p+=64){const k=id[p]+','+id[p+1]+','+id[p+2];uniq[k]=(uniq[k]||0)+1}
  window.__crop=c;
  return {top:Object.entries(uniq).sort((a,b)=>b[1]-a[1]).slice(0,6),png:c.toDataURL('image/png')};
 });
 fs.writeFileSync('/workspace/v4-preuves/_probe-crop-fire-ext.png',Buffer.from(dataUrl.png.split(',')[1],'base64'));
 console.log(JSON.stringify(dataUrl.top));
 await browser.close();
})();
