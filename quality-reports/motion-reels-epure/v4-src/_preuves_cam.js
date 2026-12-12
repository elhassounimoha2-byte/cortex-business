/* Etape 7 : preuves camera 0 / 0.6 / 1  +  regression pixel old vs new en calme */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const NEW = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
const OLD = path.resolve('bak/motion-studio-2.v12.11.html');
const DIR = '/workspace/v4-preuves';
const OUT = 'quality-reports/motion-reels-epure/preuves-v4';
const loadJ = f => JSON.parse(fs.readFileSync(f,'utf8'));
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const errors=[];
 /* ---------- 1) camera ---------- */
 {
  const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
  page.on('pageerror',e=>errors.push('cam: '+String(e)));
  await page.goto('file://'+NEW);
  await page.waitForTimeout(600);
  const script = loadJ('skills-aux/motion-reels-epure/scripts-v2/pub-seo-14.json');
  const res = await page.evaluate((sc)=>{
    const out={};
    const cap=()=>{const cv=document.getElementById('c');return cv.toDataURL('image/png')};
    for(const cam of [null,0,1]){
      const cfg=JSON.parse(JSON.stringify(sc));
      cfg.energy='dynamique';
      if(cam!==null)cfg.camera=cam;
      load(cfg);collectCues();CUES=null;
      seek(2.5);out['t2.5_cam'+(cam===null?'def':cam)]=cap();
      seek(8.3);out['t8.3_cam'+(cam===null?'def':cam)]=cap();
    }
    return out;
  },script);
  for(const [k,v] of Object.entries(res)) fs.writeFileSync(DIR+'/cam-'+k+'.png',Buffer.from(v.split(',')[1],'base64'));
  // diff quantifiee entre variantes (t=2.5)
  const diffs = await page.evaluate((sc)=>{
    const cv=document.getElementById('c'),x=cv.getContext('2d');
    const grab=(cam,t)=>{const cfg=JSON.parse(JSON.stringify(sc));cfg.energy='dynamique';if(cam!==null)cfg.camera=cam;load(cfg);collectCues();CUES=null;seek(t);
      return x.getImageData(0,0,cv.width,cv.height).data};
    const cmp=(a,b)=>{let mad=0,mx=0,n=0;for(let i=0;i<a.length;i+=16){const d=Math.abs(a[i]-b[i]);mad+=d;if(d>mx)mx=d;n++}return {mad:+(mad/n).toFixed(2),max:mx}};
    const A=grab(null,2.5),Z=grab(0,2.5),U=grab(1,2.5);
    return {def_vs_0:cmp(A,Z),def_vs_1:cmp(A,U),zero_vs_1:cmp(Z,U)};
  },script);
  console.log('CAMERA diffs t=2.5:',JSON.stringify(diffs));
  await page.close();
 }
 /* ---------- 2) regression old vs new en calme ---------- */
 {
  const pNew = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
  const pOld = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
  pNew.on('pageerror',e=>errors.push('new: '+String(e)));
  pOld.on('pageerror',e=>errors.push('old: '+String(e)));
  await pNew.goto('file://'+NEW);await pOld.goto('file://'+OLD);
  await pNew.waitForTimeout(600);await pOld.waitForTimeout(600);
  for(const name of ['pub-seo-1','pub-biz-4','pub-excel-8']){
    const sc = loadJ('skills-aux/motion-reels-epure/scripts-v2/'+name+'.json');
    const cfg = JSON.parse(JSON.stringify(sc)); cfg.energy='calme';
    const shots = {};
    const grabNew = await pNew.evaluate((c)=>{
      load(c);collectCues();CUES=null;
      const cv=document.getElementById('c');
      const o={};
      for(const t of [2.5,7.7,12.4]){seek(t);o['t'+t]=cv.toDataURL('image/png')}
      return o;
    },cfg);
    const grabOld = await pOld.evaluate((c)=>{
      load(c);
      const cv=document.getElementById('c');
      const o={};
      for(const t of [2.5,7.7,12.4]){seek(t);o['t'+t]=cv.toDataURL('image/png')}
      return o;
    },cfg);
    for(const t of ['t2.5','t7.7','t12.4']){
      fs.writeFileSync(DIR+'/reg-'+name+'-new-'+t+'.png',Buffer.from(grabNew[t].split(',')[1],'base64'));
      fs.writeFileSync(DIR+'/reg-'+name+'-old-'+t+'.png',Buffer.from(grabOld[t].split(',')[1],'base64'));
    }
    console.log('regression',name,'captured');
  }
  await pNew.close();await pOld.close();
 }
 console.log('ERRORS:',errors.length?errors.slice(0,10):'aucune');
 await browser.close();
})();
