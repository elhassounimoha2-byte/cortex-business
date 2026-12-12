const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const out = await page.evaluate(()=>{
  load({scenes:[{type:'compose',dur:4,visual:{kind:'icon',name:'fire-extinguisher'},title:'',voix:'T.'},{type:'compose',dur:4,visual:{kind:'icon',name:'confetti'},title:'',voix:'T.'}],sound:{mood:'energique',music:false,sfx:true}});
  const res={};
  ['fire-extinguisher','confetti'].forEach((name,i)=>{
    collectCues();CUES=null;seek(i*4+1.5);
    const off=document.createElement('canvas');off.width=560;off.height=560;const keep=g;g=off.getContext('2d');
    g.setTransform(1.3,0,0,1.3,280,280);g.clearRect(-280,-280,560,560);
    const st=ICONS_STYLE[phName(name)];
    try{phosphor(name,1)}catch(e){res[name+'_err']=String(e)}
    g=keep;
    const id=off.getContext('2d').getImageData(0,0,560,560).data;
    const uniq={};for(let p=0;p<id.length;p+=16){const k=id[p]+','+id[p+1]+','+id[p+2];uniq[k]=(uniq[k]||0)+1}
    res[name]={style:st,top:Object.entries(uniq).sort((a,b)=>b[1]-a[1]).slice(0,6),
      ph:!!PH[phName(name)],phName:phName(name),
      phBg:(PH[phName(name)]||[null])[0]?('oui ('+String(PH[phName(name)][0]).slice(0,40)+')'):'null',
      phFg:(PH[phName(name)]||[null,null])[1]?('oui ('+String(PH[phName(name)][1]).slice(0,40)+')'):'null'};
  });
  return res;
 });
 console.log(JSON.stringify(out,null,1));
 await browser.close();
})();
