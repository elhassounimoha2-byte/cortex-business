const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const res = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  load({scenes:names.map(n=>({type:'compose',dur:4,visual:{kind:'icon',name:n},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const cv=document.getElementById('c');
  const tmp=document.createElement('canvas');tmp.width=180;tmp.height=180;const xt=tmp.getContext('2d',{willReadFrequently:true});
  const measure=()=>{
    const i=names.indexOf('fire-extinguisher');seek(i*4+1.5);
    xt.clearRect(0,0,180,180);xt.fillStyle='#FEFEFE';xt.fillRect(0,0,180,180);
    xt.drawImage(cv,220,640,640,640,0,0,180,180);
    const id=xt.getImageData(0,0,180,180).data;let dark=0,bright=0;
    for(let p=0;p<id.length;p+=4){const mx=Math.max(id[p],id[p+1],id[p+2]);if(mx<=100)dark++;else if(mx>150)bright++}
    return {dark,bright};
  };
  const out={};
  out.initial=measure();
  // variante A : 2x400 seeks avec drawImage cv->tmp
  names.forEach((n,i)=>{[1.5,0.25].forEach(lt=>{seek(i*4+lt);xt.clearRect(0,0,180,180);xt.fillStyle='#FEFEFE';xt.fillRect(0,0,180,180);xt.drawImage(cv,220,640,640,640,0,0,180,180)})});
  out.apresDrawImage=measure();
  // variante B : + getImageData/putImageData
  names.forEach((n,i)=>{[1.5,0.25].forEach(lt=>{seek(i*4+lt);xt.clearRect(0,0,180,180);xt.fillStyle='#FEFEFE';xt.fillRect(0,0,180,180);xt.drawImage(cv,220,640,640,640,0,0,180,180);const id2=xt.getImageData(0,0,180,180);for(let p=0;p<id2.data.length;p+=4){const r=id2.data[p],g=id2.data[p+1],b=id2.data[p+2];if(r>242&&g>242&&b>242)id2.data[p+3]=0}xt.putImageData(id2,0,0)})});
  out.apresPutData=measure();
  return out;
 });
 console.log(JSON.stringify(res));
 await browser.close();
})();
