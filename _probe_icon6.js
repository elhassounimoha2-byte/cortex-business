const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 // experience 1 : sans passe prealable
 let r1 = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  load({scenes:names.map(n=>({type:'compose',dur:4,visual:{kind:'icon',name:n},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const i=names.indexOf('fire-extinguisher');seek(i*4+1.5);
  const cv=document.getElementById('c');
  const c=document.createElement('canvas');c.width=180;c.height=180;const x=c.getContext('2d');
  x.fillStyle='#FEFEFE';x.fillRect(0,0,180,180);x.drawImage(cv,220,640,640,640,0,0,180,180);
  const id=x.getImageData(0,0,180,180).data;let dark=0,bright=0;
  for(let p=0;p<id.length;p+=4){const mx=Math.max(id[p],id[p+1],id[p+2]);if(mx<=100)dark++;else if(mx>150)bright++}
  return {dark,bright};
 });
 console.log('sans passe 1:',JSON.stringify(r1));
 // experience 2 : apres 800 seeks + 4 grands canvas
 let r2 = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  const mk=bg=>{const c=document.createElement('canvas');c.width=3600;c.height=3600;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,3600,3600);return c};
  const sheets=[mk('#FEFEFE'),mk('#0B121F'),mk('#FEFEFE'),mk('#0B121F')];
  names.forEach((n,i)=>{[1.5,0.25].forEach(lt=>seek(i*4+lt))});
  const i=names.indexOf('fire-extinguisher');seek(i*4+1.5);
  const cv=document.getElementById('c');
  const c=document.createElement('canvas');c.width=180;c.height=180;const x=c.getContext('2d');
  x.fillStyle='#FEFEFE';x.fillRect(0,0,180,180);x.drawImage(cv,220,640,640,640,0,0,180,180);
  const id=x.getImageData(0,0,180,180).data;let dark=0,bright=0;
  for(let p=0;p<id.length;p+=4){const mx=Math.max(id[p],id[p+1],id[p+2]);if(mx<=100)dark++;else if(mx>150)bright++}
  // sans les grands canvas en memoire ? on les jette
  return {dark,bright};
 });
 console.log('apres 800 seeks + 4 canvas 3600²:',JSON.stringify(r2));
 // experience 3 : 800 seeks SANS grands canvas
 let r3 = await page.evaluate(()=>{
  const names=Object.keys(ICONS_STYLE);
  names.forEach((n,i)=>{[1.5,0.25].forEach(lt=>seek(i*4+lt))});
  const i=names.indexOf('fire-extinguisher');seek(i*4+1.5);
  const cv=document.getElementById('c');
  const c=document.createElement('canvas');c.width=180;c.height=180;const x=c.getContext('2d');
  x.fillStyle='#FEFEFE';x.fillRect(0,0,180,180);x.drawImage(cv,220,640,640,640,0,0,180,180);
  const id=x.getImageData(0,0,180,180).data;let dark=0,bright=0;
  for(let p=0;p<id.length;p+=4){const mx=Math.max(id[p],id[p+1],id[p+2]);if(mx<=100)dark++;else if(mx>150)bright++}
  return {dark,bright};
 });
 console.log('apres 800 seeks sans grands canvas:',JSON.stringify(r3));
 await browser.close();
})();
