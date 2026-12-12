const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const out = await page.evaluate(()=>{
  const name='share-network';
  load({scenes:[{type:'compose',dur:4,visual:{kind:'icon',name},title:'',voix:'Test.'}],sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const cv=document.getElementById('c'),sc=cv.width/1080;
  seek(1.5);
  const x=cv.getContext('2d');
  // echantillonne une ligne horizontale au centre de l'icone reelle (540,1250)
  const cy=Math.round(1250*sc),cxs=Math.round(540*sc);
  const samples=[];
  for(const dy of [-260*sc,0,260*sc]){
    const id=x.getImageData(cxs-300*sc,Math.round(cy+dy),600*sc,1).data;
    const uniq={};for(let p=0;p<id.length;p+=40){const k=id[p]+','+id[p+1]+','+id[p+2];uniq[k]=(uniq[k]||0)+1}
    samples.push(uniq);
  }
  return {cvw:cv.width,sc,samples};
 });
 console.log(JSON.stringify(out,null,1));
 await browser.close();
})();
