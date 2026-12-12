/* ================= V4 : visuels supplementaires (tableaux et graphiques) =================
   Regles de couleur : positif teal, negatif coral, mise en avant sun, neutre navy/gris.
   Donnees fournies par le script ; aucune valeur inventee. Repli statique si !DYN. */
const V4K=(l,at,dur)=>DYN?clamp((l-at)/dur):1;
const fmt1=n=>{const r=Math.round(n*10)/10;return Number.isInteger(r)?String(r):String(r).replace('.',',')};
const C4={pos:GREEN,neg:RED,hi:GOLD,neu:'#223458',mut:'#8a93a6'};
function v4card(x,y,w,h,r,col,k,alpha=1){g.save();g.globalAlpha*=alpha;
  g.shadowColor=rgbaS(col,.30*k);g.shadowBlur=34*k;g.shadowOffsetY=14*k;rr(x,y,w,h,r);g.fillStyle='#fff';g.fill();shadow(false);
  rr(x,y,w,h,r);g.strokeStyle=rgbaS(col,.35);g.lineWidth=3;g.stroke();g.restore()}
function v4mark(x,y,ok,k,col){const r=22*outB(k,2.2);if(r<=0)return;g.save();g.translate(x,y);
  g.fillStyle=ok?C4.pos:C4.neg;circ(0,0,r);g.fill();g.strokeStyle='#fff';g.lineWidth=4.5;g.lineCap='round';g.globalAlpha=clamp((k-.3)/.4);
  if(ok){g.beginPath();g.moveTo(-9,1);g.lineTo(-2,9);g.lineTo(10,-8);g.stroke()}else{g.beginPath();g.moveTo(-8,-8);g.lineTo(8,8);g.moveTo(8,-8);g.lineTo(-8,8);g.stroke()}
  g.restore()}
function v4title(t,y,col=BLUE){g.fillStyle=col;g.font=`800 44px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(t,0,y)}
/* ---- table2 : comparaison 2 colonnes avec ✓/✗ ---- */
VIS.table2=(l,v)=>{const cols=v.cols||['Avant','Après'],rows=(v.rows||[]).slice(0,5),n=rows.length,y0=-40-(n*120)/2;
  v4title(v.title||'Comparaison',y0-90);
  g.font=`800 40px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
  g.fillStyle=C4.mut;g.fillText(cols[0],-180,y0-14);g.fillStyle=C4.pos;g.fillText(cols[1],180,y0-14);
  rows.forEach((r,i)=>{const k=V4K(l,.15+i*.22,.5),y=y0+i*120;if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.6);const dx=(1-outC(k))*((i%2)?300:-300);g.translate(dx,0);
    v4card(-420,y-52,840,104,26,C4.neu,k);
    g.fillStyle='#0B121F';g.font=`600 38px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
    g.save();rr(-420,y-52,560,104,26);g.clip();g.fillText(r[0],-390,y);g.restore();
    v4mark(-180,y,r[1]!==false&&r[1]!==0,k);v4mark(180,y,r[2]!==false&&r[2]!==0,k);g.restore()});
};
/* ---- pricing : 3 offres, une mise en avant ---- */
VIS.pricing=(l,v)=>{const ps=(v.plans||[]).slice(0,3),n=ps.length;v4title(v.title||'Nos offres',-620);
  ps.forEach((p,i)=>{const star=!!p.star,k=V4K(l,.15+i*.2,.55);if(k<=0)return;const y=-40,x=(i-(n-1)/2)*300;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate(x,y+(1-outC(k))*120);
    const col=star?C4.hi:C4.pos;v4card(-140,-230,280,520,34,col,k);
    if(star){g.save();g.fillStyle=C4.hi;g.beginPath();g.roundRect(-90,-268,180,52,26);g.fill();g.fillStyle='#0B121F';g.font=`800 30px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText('Populaire',0,-241);g.restore()}
    g.fillStyle=star?'#B67A00':'#0B121F';g.font=`800 44px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(p.name||'',0,-160);
    const pv=(p.price==null?'':p.price),num=parseFloat(String(pv).replace(/[^\d.,]/g,'').replace(',','.'))||0;
    g.font=`800 74px InterE, Inter, sans-serif`;g.fillStyle=star?C4.hi:C4.pos;
    g.fillText(typeof pv==='string'&&isNaN(num)?pv:fmt(num),0,-60);
    const pgs=(p.feat||[]).slice(0,3);pgs.forEach((f,j)=>{const fk=clamp((k-.35-j*.14)/.4);
      g.fillStyle='#5a6474';g.font=`500 30px InterE, Inter, sans-serif`;g.textAlign='left';g.fillText(f,-108,10+j*54);
      v4mark(-134,10+j*54,true,fk)});g.restore()});
};
/* ---- matrix : fonctionnalites x offres ---- */
VIS.matrix=(l,v)=>{const cols=(v.cols||[]).slice(0,3),rows=(v.rows||[]).slice(0,4),cw=250,rh=120,y0=-100-(rows.length*rh)/2;
  v4title(v.title||'Ce qui est inclus',y0-90);
  cols.forEach((c,j)=>{const k=V4K(l,.1+j*.12,.4);g.save();g.globalAlpha=k;g.fillStyle=j===cols.length-1?C4.hi:C4.mut;
    g.font=`800 34px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(c,-120+j*cw,y0-50);g.restore()});
  rows.forEach((r,i)=>{const k=V4K(l,.2+i*.18,.5),y=y0+i*rh;if(k<=0)return;g.save();g.globalAlpha=Math.min(1,k*1.5);
    v4card(-430,y-46,860,92,22,C4.neu,k*.8);
    g.fillStyle='#0B121F';g.font=`600 34px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';g.fillText(r.label||'',-400,y);
    (r.cells||[]).slice(0,3).forEach((c,j)=>{v4mark(-120+j*cw,y,c!==false&&c!==0,clamp((k-.25-j*.12)/.4))});g.restore()});
};
/* ---- checklist : taches cochees une a une ---- */
VIS.checklist=(l,v)=>{const it=(v.items||[]).slice(0,5),n=it.length,y0=-(n*140-40)/2;
  v4title(v.title||'Au programme',y0-92);
  it.forEach((t,i)=>{const k=V4K(l,.18+i*.3,.55),y=y0+i*140;if(k<=0)return;g.save();g.globalAlpha=Math.min(1,k*1.6);
    const dx=(1-outC(k))*-260;g.translate(dx,0);v4card(-390,y-54,780,108,30,C4.pos,k);
    v4mark(-320,y,true,clamp((k-.3)/.4));
    g.fillStyle='#0B121F';g.font=`600 40px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';g.fillText(t,-260,y);
    g.restore();
    if(k>=1&&DYN){const s=(l*1.1+i*.5)%1;g.save();g.globalAlpha=.5*(1-s);g.strokeStyle=C4.pos;g.lineWidth=4;circ(-320,y,30+s*20);g.stroke();g.restore()}});
};
/* ---- timeline : frise verticale ---- */
VIS.timeline=(l,v)=>{const st=(v.steps||[]).slice(0,4),n=st.length,y0=-(n*230-30)/2;
  v4title(v.title||'Les étapes',y0-92);
  g.save();g.strokeStyle=rgbaS(BLUE,.3);g.lineWidth=8;g.lineCap='round';const ph=V4K(l,.2,1.2);
  g.beginPath();g.moveTo(0,y0-40);g.lineTo(0,y0-40+(st.length-1)*230*Math.min(1,ph*1.2));g.stroke();g.restore();
  st.forEach((s,i)=>{const k=V4K(l,.3+i*.32,.5),y=y0+i*230;if(k<=0)return;const side=i%2?1:-1;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate((1-outC(k))*side*260,0);
    const num=String(i+1),col=i===st.length-1?C4.hi:C4.pos;
    g.fillStyle=col;circ(0,y,46);g.fill();g.fillStyle='#fff';g.font=`800 44px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(num,0,y+2);
    g.fillStyle='#0B121F';g.font=`700 40px InterE, Inter, sans-serif`;g.textAlign=side>0?'right':'left';
    g.fillText(s.title||'',side*(70+18),y-18);
    if(s.sub){g.fillStyle='#5a6474';g.font=`500 30px InterE, Inter, sans-serif`;g.fillText(s.sub,side*(70+18),y+26)}
    g.restore()});
};
/* ---- roadmap : parcours etapes numerotees ---- */
VIS.roadmap=(l,v)=>{const st=(v.steps||[]).slice(0,4),n=st.length;
  v4title(v.title||'Votre parcours',-600);
  st.forEach((s,i)=>{const k=V4K(l,.15+i*.28,.55),y=-380+i*250,x=(i%2?1:-1)*60;if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate(x+(1-outC(k))*(i%2?260:-260),0);
    const col=i===n-1?C4.hi:C4.pos;
    g.save();g.translate(-190+i%2*380,0);
    v4card(-150,-80,300,160,30,col,k);g.restore();
    g.fillStyle=col;g.font=`800 54px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(String(i+1),-190+i%2*380,y-30);
    g.fillStyle='#0B121F';g.font=`700 34px InterE, Inter, sans-serif`;g.textAlign='center';g.fillText(s.title||'',-190+i%2*380,y+22);
    if(k>.6&&DYN){const u=(l*.8+i*.4)%1;g.save();g.globalAlpha=.4*(1-u);g.strokeStyle=col;g.lineWidth=5;circ(-190+i%2*380,y-30,70+u*40);g.stroke();g.restore()}
    g.restore()});
};
/* ---- ranking : classement qui se reordonne ---- */
VIS.ranking=(l,v)=>{const it=(v.items||[]).slice(0,4),n=it.length,y0=-(n*150-30)/2;
  v4title(v.title||'Le classement',y0-92);
  it.forEach((t,i)=>{const d=t.rank!=null?t.rank:i,k=V4K(l,.15+i*.2,.5),y=y0+d*150;if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate((1-outB(k,1.4))*0,0);
    const col=i===0?C4.hi:C4.pos;v4card(-360,y-56,720,112,30,col,k);
    g.fillStyle=col;g.font=`800 52px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';g.fillText(String(i+1),-320,y);
    g.fillStyle='#0B121F';g.font=`700 40px InterE, Inter, sans-serif`;g.fillText(t.label||'',-230,y);
    if(t.value){g.fillStyle=C4.mut;g.font=`700 36px InterE, Inter, sans-serif`;g.textAlign='right';g.fillText(t.value,310,y)}
    g.restore()});
};
/* ---- podium : 1er 2e 3e ---- */
VIS.podium=(l,v)=>{const p=(v.items||[]).slice(0,3);v4title(v.title||'Le podium',-620);
  const hs=[300,220,170],xs=[-240,0,240],ord=[1,0,2];
  ord.forEach((idx,pos)=>{const t=p[idx];if(!t)return;const k=V4K(l,.2+idx*.25,.6),h=hs[pos]*outB(k,1.6),x=xs[pos];
    g.save();g.globalAlpha=Math.min(1,k*1.5);
    const col=idx===0?C4.hi:(idx===1?C4.pos:C4.mut);
    g.fillStyle=vgrad(x,-330-h,0,-330,shade(rgbOf(col),1.1),shade(rgbOf(col),.85));rr(x-110,-330,220,h+40,24);g.fill();
    g.fillStyle='#fff';g.font=`800 56px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(String(idx+1),x,-330-h/2);
    g.fillStyle='#0B121F';g.font=`700 38px InterE, Inter, sans-serif`;g.fillText(t.label||'',x,-360);
    if(idx===0&&DYN){for(let j=0;j<5;j++){const u=((l*1.2+j*.2)%1);g.save();g.globalAlpha=.8*(1-u);g.fillStyle=j%2?'#fff':C4.hi;
      circ(x+Math.sin(j*5)*60,-380-u*90,8);g.fill();g.restore()}}
    g.restore()});
};
