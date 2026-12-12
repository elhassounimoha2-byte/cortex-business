const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const out = await page.evaluate(()=>{
  load({scenes:[{type:'compose',dur:4,visual:{kind:'icon',name:'share-network'},title:'',voix:'Test.'}],sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;seek(1.5);
  const state={DYN,CUES:CUES===null?'null':'set',fxOn:fxOn(),colored:iconColored(),CFGcolorIcons:CFG.colorIcons};
  // rendu isole de phosphor sur canvas hors ecran
  const off=document.createElement('canvas');off.width=560;off.height=560;const keep=g;g=off.getContext('2d');
  g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,560,560);g.fillStyle='#fff';g.fillRect(0,0,560,560);
  g.setTransform(1.3,0,0,1.3,280,280);
  try{phosphor('share-network',1)}catch(e){state.err=String(e)}
  g=keep;
  const id=off.getContext('2d').getImageData(0,0,560,560).data;
  const uniq={};for(let p=0;p<id.length;p+=16){const k=id[p]+','+id[p+1]+','+id[p+2];uniq[k]=(uniq[k]||0)+1}
  const top=Object.entries(uniq).sort((a,b)=>b[1]-a[1]).slice(0,8);
  return {state,top};
 });
 console.log(JSON.stringify(out,null,1));
 await browser.close();
})();
