/* Cas limites : 0 element, max elements, valeur enorme, valeur 0 */
const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome',args:['--no-sandbox','--disable-gpu']});
 const p=await b.newPage({viewport:{width:540,height:960}});
 const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('file://'+process.cwd()+'/skills-aux/motion-reels-epure/motion-studio-2.html');
 await p.waitForTimeout(800);
 const CASES=[
  ['vide-table2',{kind:'table2',rows:[]}],
  ['vide-checklist',{kind:'checklist',items:[]}],
  ['vide-pie',{kind:'pie',slices:[]}],
  ['vide-line',{kind:'line',data:[]}],
  ['vide-funnel',{kind:'funnel',steps:[]}],
  ['vide-radar',{kind:'radar',axes:[]}],
  ['max-table2',{kind:'table2',cols:['A','B'],rows:[['Ligne un',true,false],['Ligne deux',false,true],['Ligne trois',true,true],['Ligne quatre',false,false],['Ligne cinq',true,false]]}],
  ['max-bars_h',{kind:'bars_h',items:[{label:'A',value:9},{label:'B',value:8},{label:'C',value:7},{label:'D',value:6},{label:'E',value:5}]}],
  ['max-checklist',{kind:'checklist',items:['Un','Deux','Trois','Quatre','Cinq']}],
  ['max-kanban2',{kind:'kanban2',cols:[{title:'C1',cards:['a','b','c']},{title:'C2',cards:['a','b','c']},{title:'C3',cards:['a','b','c']}]}],
  ['max-radar',{kind:'radar',axes:[{label:'A',value:90},{label:'B',value:80},{label:'C',value:70},{label:'D',value:60},{label:'E',value:50},{label:'F',value:40}]}],
  ['max-funnel',{kind:'funnel',steps:[{label:'1',value:5000},{label:'2',value:3000},{label:'3',value:1000},{label:'4',value:100}]}],
  ['enorme-kpis',{kind:'kpis',kpis:[{label:'CA',value:9876543},{label:'Vues',value:12345678},{label:'X',value:999999999},{label:'Y',value:1}]}],
  ['enorme-bars_h',{kind:'bars_h',items:[{label:'A',value:987654321},{label:'B',value:1}]}],
  ['zero-gauge',{kind:'gauge',value:0,title:'Zero'}],
  ['zero-radial',{kind:'radial',value:0,title:'Zero'}],
  ['zero-counter',{kind:'sparkline_kpi',value:0,data:[0,0,0]}],
  ['neg-waterfall',{kind:'waterfall',items:[{label:'A',value:100},{label:'B',value:-150},{label:'C',value:60},{label:'D',value:-40},{label:'E',value:-30}]}],
 ];
 const r=await p.evaluate((cases)=>{
   load({scenes:cases.map(([n,v])=>({type:'compose',dur:4,visual:v,title:n,voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
   return 'ok';
 },CASES);
 console.log('load:',r);
 for(let i=0;i<CASES.length;i++){
   await p.evaluate(t=>{render(t)},i*4+2.6);
   await p.waitForTimeout(20);
   await p.screenshot({path:'/workspace/v4-preuves/edge-'+CASES[i][0]+'.png'});
 }
 console.log('ERRORS:',errors.length?errors.join(' | '):'aucune');
 await b.close();
})();
