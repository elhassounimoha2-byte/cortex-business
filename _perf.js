/* Mesure perf render(t) : 100 frames — script reel + script visuels v4 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const NEW = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 const errs=[];page.on('pageerror',e=>errs.push(String(e)));
 await page.goto('file://'+NEW);
 await page.waitForTimeout(600);
 const sc = JSON.parse(fs.readFileSync('skills-aux/motion-reels-epure/scripts-v2/pub-seo-14.json','utf8'));
 const synth = {scenes:[
  {type:'compose',dur:4,visual:{kind:'checklist',title:'Au programme',items:['Poser les bases','Ecrire sa page','Publier chaque jour','Mesurer']},texts:[{size:'XL',t:'Organise-toi',hl:'Organise'}],voix:'Organise toi simplement.'},
  {type:'compose',dur:4,visual:{kind:'funnel',title:'Le parcours',steps:[{label:'Vues',value:10000},{label:'Clics',value:900},{label:'Prospects',value:220},{label:'Ventes',value:31}]},texts:[{size:'M',t:'Chaque etape compte'}],voix:'Chaque etape compte.'},
  {type:'compose',dur:4,visual:{kind:'kpis',title:'Les chiffres',kpis:[{label:'Vues',value:120000},{label:'Clics',value:3400},{label:'Ventes',value:127}]},texts:[{size:'M',t:'Mesure tout'}],voix:'Mesure tout.'},
  {type:'compose',dur:4,visual:{kind:'radial',title:'Ou tu en es',value:64,label:'de la formation terminee'},texts:[{size:'M',t:'Tu avances'}],voix:'Tu avances vite.'},
  {type:'compose',dur:4,visual:{kind:'heatmap',title:'Les moments forts',rows:[{label:'Lundi',cells:[2,5,8,6,3,1]},{label:'Mercredi',cells:[4,7,9,5,2,2]}]},texts:[{size:'M',t:'Trouve ton rythme'}],voix:'Trouve ton rythme.'}
 ],sound:{mood:'energique',music:false,sfx:true},energy:'dynamique'};
 const run = await page.evaluate((scripts)=>{
  const out={};
  for(const [k,sc] of Object.entries(scripts)){
    load(sc);collectCues();CUES=null;
    const times=[];const base=1.0;
    for(let i=0;i<100;i++){
      const t=base+i/30;
      const t0=performance.now();render(t);times.push(performance.now()-t0);
    }
    times.sort((a,b)=>a-b);
    out[k]={mean:+(times.reduce((a,b)=>a+b,0)/100).toFixed(1),p95:+times[94].toFixed(1),max:+times[99].toFixed(1)};
  }
  return out;
 },{reel:sc,synth});
 console.log('PERF (ms/frame, 100 frames):',JSON.stringify(run));
 console.log('ERRORS:',errs.length?errs:'aucune');
 await browser.close();
})();
