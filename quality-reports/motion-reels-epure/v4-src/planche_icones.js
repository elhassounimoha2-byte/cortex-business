/* Etape 2 — contact sheet des 400 icones stylees : 2 instants x 2 fonds + rapport pixels */
const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('skills-aux/motion-reels-epure/motion-studio-2.html');
const OUT = '/workspace/v4-preuves';
(async()=>{
 const browser = await chromium.launch({executablePath:'/home/appuser/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome'});
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('console',m=>{if(m.type()==='error')errors.push('console: '+m.text())});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(700);
 const rep = await page.evaluate(()=>{
  const BRIGHT=['teal','coral','sun','leaf','sky'];
  const names=Object.keys(ICONS_STYLE);
  const CELL=180,GRID=20,HALF=320;
  const mk=bg=>{const c=document.createElement('canvas');c.width=CELL*GRID;c.height=CELL*GRID;const x=c.getContext('2d');x.fillStyle=bg;x.fillRect(0,0,c.width,c.height);x.font='11px InterE, Inter, sans-serif';x.textAlign='center';return [c,x]};
  const [L1,xL1]=mk('#FEFEFE'),[N1,xN1]=mk('#0B121F'),[L2,xL2]=mk('#FEFEFE'),[N2,xN2]=mk('#0B121F');
  const tmp=document.createElement('canvas');tmp.width=CELL;tmp.height=CELL;const xt=tmp.getContext('2d',{willReadFrequently:true});
  load({scenes:names.map(n=>({type:'compose',dur:4,visual:{kind:'icon',name:n},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});
  collectCues();CUES=null;
  const cv=document.getElementById('c'),sc=cv.width/1080,cx=540*sc,cy=960*sc,half=HALF*sc;
  const dist=(r,g,b,R,G,B)=>Math.abs(r-R)+Math.abs(g-G)+Math.abs(b-B);
  const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
  const cr=(a,b)=>{const l1=lum(a),l2=lum(b);return (Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05)};
  const missing=[...MISSING];
  /* ---- passe 1 : feuilles (2 instants x 2 fonds) ---- */
  names.forEach((name,i)=>{
    [1.5,0.25].forEach((lt,ti)=>{
      seek(i*4+lt);
      const sheets=ti===0?[xL1,xN1]:[xL2,xN2];
      xt.clearRect(0,0,CELL,CELL);xt.fillStyle='#FEFEFE';xt.fillRect(0,0,CELL,CELL);
      xt.drawImage(cv,cx-half,cy-half,2*half,2*half,0,0,CELL,CELL);
      sheets[0].drawImage(tmp,Math.floor(i%GRID)*CELL,Math.floor(i/GRID)*CELL);
      const id=xt.getImageData(0,0,CELL,CELL);
      for(let p=0;p<id.data.length;p+=4){const r=id.data[p],g=id.data[p+1],b=id.data[p+2];if(r>242&&g>242&&b>242)id.data[p+3]=0}
      xt.putImageData(id,0,0);
      sheets[1].drawImage(tmp,Math.floor(i%GRID)*CELL,Math.floor(i/GRID)*CELL);
    });
  });
  /* ---- passe 2 : mesure pixels (t=1.5) ---- */
  const rep2=names.map((name,i)=>{
    seek(i*4+1.5);
    xt.clearRect(0,0,CELL,CELL);xt.fillStyle='#FEFEFE';xt.fillRect(0,0,CELL,CELL);
    xt.drawImage(cv,cx-half,cy-half,2*half,2*half,0,0,CELL,CELL);
    const id=xt.getImageData(0,0,CELL,CELL).data;
    const st=ICONS_STYLE[name];
    /* encre : mode des pixels sombres (quantises /8) — robuste a l'anti-aliasing */
    const hist={};let inkN=0,duoInk=0;const tintCount={};
    for(let p=0;p<id.length;p+=4){
      const r=id[p],g=id[p+1],b=id[p+2];
      if(r>238&&g>238&&b>238)continue;
      const mx=Math.max(r,g,b),mn=Math.min(r,g,b);
      if(mx<=100){inkN++;const k=(r>>3)+','+(g>>3)+','+(b>>3);hist[k]=(hist[k]||0)+1;
        if(st.duo){const c2=TONE_RGB[st.duo[1]].map(v=>v*.26);if(dist(r,g,b,c2[0],c2[1],c2[2])<40)duoInk++}}
      else if(mx>150&&mx-mn>35){let best=null,bd=1e9;for(const k of BRIGHT){const d=dist(r,g,b,TONE_RGB[k][0],TONE_RGB[k][1],TONE_RGB[k][2]);if(d<bd){bd=d;best=k}}if(bd<95)tintCount[best]=(tintCount[best]||0)+1}
    }
    let tintDet=null,tn=0;for(const k in tintCount)if(tintCount[k]>tn){tn=tintCount[k];tintDet=k}
    if(tn<25)tintDet=null;
    let mode=[0,0,0],mc=0;for(const k in hist){const [r,g,b]=k.split(',').map(v=>(+v)*8+4);if(hist[k]>mc){mc=hist[k];mode=[r,g,b]}}
    /* encre attendue = teinte * 0.26 (shade) ; acceptee si dist < 60 ou teinte saturee detectee */
    const expInk=TONE_RGB[st.tint].map(v=>Math.round(v*.26));
    const inkOk=mc>0&&(dist(mode[0],mode[1],mode[2],expInk[0],expInk[1],expInk[2])<60||dist(mode[0],mode[1],mode[2],TONE_RGB[st.tint][0],TONE_RGB[st.tint][1],TONE_RGB[st.tint][2])<60);
    const ok=inkOk||tintDet===st.tint;
    return {name,tint:st.tint,anim:st.anim||'',inkMode:mode.join(','),inkExp:expInk.join(','),inkPx:mc,inkOk,
            tintDet:tintDet||null,ok,cW:+cr(mode,[254,254,254]).toFixed(2),cN:+cr(mode,[11,18,31]).toFixed(2),
            duo:st.duo||null,duoOk:st.duo?duoInk>=15:null};
  });
  names.forEach((name,i)=>{[xL1,xL2].forEach(x=>{x.fillStyle='#0B121F';x.fillText(name,Math.floor(i%GRID)*CELL+CELL/2,Math.floor(i/GRID)*CELL+CELL-6)});
                           [xN1,xN2].forEach(x=>{x.fillStyle='#FEFEFE';x.fillText(name,Math.floor(i%GRID)*CELL+CELL/2,Math.floor(i/GRID)*CELL+CELL-6)})});
  [L1,N1,L2,N2].forEach((c,i)=>{c.id='sheet'+i;c.style.cssText='width:'+c.width+'px;height:'+c.height+'px;max-width:none;background:#888;position:fixed;top:0;left:'+(i*3800)+'px;';document.body.appendChild(c)});
  return {n:names.length,missing,rep:rep2,dbg:window.__dbg||[]};
 });
 await page.waitForTimeout(300);
 await page.locator('#sheet0').screenshot({path:OUT+'/icones-clair-1.5s.png'});
 await page.locator('#sheet1').screenshot({path:OUT+'/icones-navy-1.5s.png'});
 await page.locator('#sheet2').screenshot({path:OUT+'/icones-clair-0.25s.png'});
 await page.locator('#sheet3').screenshot({path:OUT+'/icones-navy-0.25s.png'});
 require('fs').writeFileSync('/tmp/v4/rapport_icones.json',JSON.stringify(rep,null,1));
 console.log('icones:',rep.n,'missing:',JSON.stringify(rep.missing));console.log('DBG:',JSON.stringify(rep.dbg));
 console.log('ERRORS:',errors.length?errors.slice(0,10):'aucune');
 await browser.close();
})();
