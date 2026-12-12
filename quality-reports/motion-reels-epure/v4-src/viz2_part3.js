/* ================= V4 part3 : graphiques ================= */
const v4ax=(y,col='#c9ced8')=>{g.strokeStyle=col;g.lineWidth=3;g.lineCap='round';g.beginPath();g.moveTo(-380,y);g.lineTo(380,y);g.stroke()};
const v4lbl=(t,x,y,col='#5a6474',sz=28)=>{g.fillStyle=col;g.font=`600 ${sz}px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(t,x,y)};
/* ---- bars_h : barres horizontales ---- */
VIS.bars_h=(l,v)=>{const it=(v.items||[]).slice(0,5),max=Math.max(...it.map(x=>Number(x.value)||0),1),n=it.length,y0=-(n*140-30)/2;
  v4title(v.title||'Le classement',y0-92);
  it.forEach((r,i)=>{const k=V4K(l,.15+i*.18,.55);if(k<=0)return;const y=y0+i*140;
    g.save();g.globalAlpha=Math.min(1,k*1.4);
    g.fillStyle=rgbaS(C4.neu,.12);rr(-360,y-38,720,76,20);g.fill();
    const w=660*(Number(r.value)||0)/max*outC(k);const col=i===0?C4.hi:C4.pos;
    g.fillStyle=col;rr(-360,y-38,Math.max(w,20),76,20);g.fill();
    g.fillStyle='#fff';g.font=`800 34px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
    g.save();g.beginPath();rr(-360,y-38,Math.max(w,20),76,20);g.clip();g.fillText(r.label||'',-330,y);g.restore();
    g.fillStyle='#0B121F';g.font=`800 34px InterE, Inter, sans-serif`;g.textAlign='right';g.fillText(fmt((Number(r.value)||0)*outC(k)),360,y);
    g.restore()});};
/* ---- bars_group : barres groupees ---- */
VIS.bars_group=(l,v)=>{const gs=(v.groups||[]).slice(0,4);v4title(v.title||'La comparaison',-560);
  v4ax(300);const max=Math.max(...gs.flatMap(gp=>(gp.values||[]).map(Number)),1);
  gs.forEach((gp,i)=>{const k=V4K(l,.15+i*.2,.55);if(k<=0)return;const cx=-270+i*180,vs=(gp.values||[]).slice(0,3);
    vs.forEach((n,j)=>{const fk=clamp((k-.15-j*.12)/.4),h=(Number(n)/max)*380*fk;if(h<=0)return;
      g.fillStyle=[C4.pos,C4.hi,C4.neu][j];rr(cx-52+j*38,300-h,30,h,8);g.fill()});
    g.globalAlpha=Math.min(1,k*1.4);v4lbl(gp.label||'',cx,352,'#0B121F',30);g.globalAlpha=1;});
  if(v.legend)v4lbl(v.legend,0,430,C4.mut,26);};
/* ---- bars_stack : barres empilees ---- */
VIS.bars_stack=(l,v)=>{const gs=(v.groups||[]).slice(0,4);v4title(v.title||'La repartition',-560);
  v4ax(300);const max=Math.max(...gs.map(gp=>(gp.values||[]).reduce((a,b)=>a+(Number(b)||0),0)),1);
  gs.forEach((gp,i)=>{const k=V4K(l,.15+i*.2,.55);if(k<=0)return;const cx=-270+i*180;let y=300;
    (gp.values||[]).slice(0,3).forEach((n,j)=>{const fk=clamp((k-.15-j*.12)/.4),h=((Number(n)||0)/max)*380*fk;
      if(h<=0)return;y-=h;g.fillStyle=[C4.pos,C4.hi,C4.neu][j];rr(cx-55,y,110,h,8);g.fill()});
    g.globalAlpha=Math.min(1,k*1.4);v4lbl(gp.label||'',cx,352,'#0B121F',30);g.globalAlpha=1;});};
/* ---- line : courbe ---- */
VIS.line=(l,v)=>{const d=(v.data||[]).map(Number).filter(x=>!isNaN(x)).slice(0,6),max=Math.max(...d,1),min=Math.min(...d,0);v4title(v.title||'La progression',-560);
  v4ax(360);const k=V4K(l,.2,1.1);
  g.save();g.beginPath();rr(-380,-380,760,740,20);g.clip();
  if(d.length<2){g.restore();if(v.label)v4lbl(v.label,0,430,'#0B121F',32);return}
  const pt=i=>[-330+i*(660/Math.max(d.length-1,1)),320-((d[i]-min)/(max-min||1))*600];
  g.strokeStyle=rgbaS(C4.pos,.15);g.lineWidth=3;g.beginPath();pt(0);d.forEach((n,i)=>{if(i){const p=pt(i);g.lineTo(p[0],p[1])}});g.lineTo(330,360);g.lineTo(-330,360);g.closePath();g.fillStyle=rgbaS(C4.pos,.15);g.fill();
  g.strokeStyle=C4.pos;g.lineWidth=10;g.lineCap=g.lineJoin='round';
  const pts=d.map((n,i)=>pt(i));partial(pts,clamp(k*1.1));g.stroke();
  d.forEach((n,i)=>{const fk=clamp((k-i/(d.length-1))/.2);if(fk<=0)return;const p=pt(i);
    g.fillStyle='#fff';circ(p[0],p[1],16*outB(fk,1.8));g.fill();g.strokeStyle=C4.pos;g.lineWidth=6;g.stroke();
    if(i===d.length-1){g.fillStyle=C4.pos;g.font=`800 40px InterE, Inter, sans-serif`;g.textAlign='center';g.fillText(fmt(n*outC(k)),p[0],p[1]-46)}});
  g.restore();if(v.label)v4lbl(v.label,0,430,'#0B121F',32);};
/* ---- line_multi : plusieurs courbes ---- */
VIS.line_multi=(l,v)=>{const ss=(v.series||[]).slice(0,3);v4title(v.title||'Les courbes',-560);v4ax(360);
  const all=ss.flatMap(s=>(s.data||[]).map(Number)),max=Math.max(...all,1),min=Math.min(...all,0);
  ss.forEach((s,si)=>{const d=((s.data||[]).map(Number)).slice(0,6);if(d.length<2)return;const k=V4K(l,.15+si*.25,1.1),col=[C4.pos,C4.hi,C4.neu][si];
    g.save();g.beginPath();rr(-380,-380,760,740,20);g.clip();
    g.strokeStyle=col;g.lineWidth=8;g.lineCap=g.lineJoin='round';g.beginPath();
    const nf=clamp(k*1.15),npts=1+ (d.length-1)*nf;
    d.forEach((n,i)=>{if(i>npts)return;const x=-330+i*(660/Math.max(d.length-1,1)),y=320-((n-min)/(max-min||1))*600;g[i?'lineTo':'moveTo'](x,y)});g.stroke();
    if(nf>=1){const p=[-330+(d.length-1)*(660/Math.max(d.length-1,1)),320-((d[d.length-1]-min)/(max-min||1))*600];
      g.fillStyle=col;circ(p[0],p[1],13);g.fill()}
    g.restore();
    v4lbl(s.label||'',-260+si*260,430,col,28);});};
/* ---- area : aire sous courbe ---- */
VIS.area=(l,v)=>{const d=(v.data||[]).map(Number).filter(x=>!isNaN(x)).slice(0,6),max=Math.max(...d,1),min=Math.min(...d,0);v4title(v.title||'Le volume',-560);
  v4ax(360);const k=V4K(l,.2,1.1);
  g.save();g.beginPath();rr(-380,-380,760,740,20);g.clip();
  if(d.length<2){g.restore();if(v.label)v4lbl(v.label,0,430,'#0B121F',32);return}
  const pt=i=>[-330+i*(660/Math.max(d.length-1,1)),320-((d[i]-min)/(max-min||1))*600];
  g.beginPath();g.moveTo(-330,360);d.forEach((n,i)=>{const p=pt(i);g.lineTo(p[0],p[1])});g.lineTo(330,360);g.closePath();
  const gr=vgrad(0,-360,0,360,rgbaS(C4.hi,.45),rgbaS(C4.hi,.04));g.fillStyle=gr;g.fill();
  g.strokeStyle=C4.hi;g.lineWidth=9;g.lineCap=g.lineJoin='round';g.beginPath();
  d.forEach((n,i)=>{if(i/(d.length-1)>k)return;const p=pt(i);g[i?'lineTo':'moveTo'](p[0],p[1])});g.stroke();
  g.restore();if(v.label)v4lbl(v.label,0,430,'#0B121F',32);};
/* ---- pie : camembert ---- */
VIS.pie=(l,v)=>{const ss=(v.slices||[]).slice(0,4),tot=ss.reduce((a,b)=>a+(Number(b.value)||0),0)||1;
  const k=V4K(l,.15,1.0);let a0=-Math.PI/2;const R=270;
  g.save();g.translate(0,-40);g.shadowColor=rgbaS(BLUE,.25);g.shadowBlur=40;g.shadowOffsetY=18;
  ss.forEach((s,i)=>{const fk=clamp((k-i*.12)/.4);if(fk<=0)return;const a1=a0+(Number(s.value)||0)/tot*Math.PI*2*fk;
    g.beginPath();g.moveTo(0,0);g.arc(0,0,R,a0,a1);g.closePath();g.fillStyle=[C4.pos,C4.hi,C4.neu,C4.neg][i];g.fill();a0=a0+(Number(s.value)||0)/tot*Math.PI*2});
  shadow(false);g.restore();
  ss.forEach((s,i)=>{const fk=V4K(l,.4+i*.15,.4);g.globalAlpha=clamp(fk);
    v4lbl((s.label||'')+' '+fmt1((Number(s.value)||0)/tot*100)+'%',0,320+i*54,[C4.pos,C4.hi,C4.neu,C4.neg][i],32);g.globalAlpha=1;});};
/* ---- donut : anneau ---- */
VIS.donut=(l,v)=>{const ss=(v.slices||[]).slice(0,4),tot=ss.reduce((a,b)=>a+(Number(b.value)||0),0)||1;
  const k=V4K(l,.15,1.0);let a0=-Math.PI/2;
  g.save();g.translate(0,-40);g.lineCap='butt';
  ss.forEach((s,i)=>{const fk=clamp((k-i*.12)/.4);if(fk<=0)return;const a1=a0+(Number(s.value)||0)/tot*Math.PI*2*fk;
    g.beginPath();g.arc(0,0,220,a0,a1);g.strokeStyle=[C4.pos,C4.hi,C4.neu,C4.neg][i];g.lineWidth=76;g.stroke();
    a0=a0+(Number(s.value)||0)/tot*Math.PI*2});g.restore();
  if(v.center!=null){const kc=V4K(l,.5,.5);g.fillStyle='#0B121F';g.font=`800 92px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    const _ct=v4num(v.center,kc);g.font=`800 ${v4fit(_ct,92,380,6)}px InterE, Inter, sans-serif`;g.fillText(_ct,0,-40);g.fillStyle='#5a6474';g.font=`600 32px InterE, Inter, sans-serif`;g.fillText(v.centerLabel||'',0,40)}
  ss.forEach((s,i)=>{const fk=V4K(l,.4+i*.15,.4);g.globalAlpha=clamp(fk);
    v4lbl((s.label||'')+' '+fmt1((Number(s.value)||0)/tot*100)+'%',0,320+i*54,[C4.pos,C4.hi,C4.neu,C4.neg][i],32);g.globalAlpha=1;});};
/* ---- gauge : jauge demi-cercle ---- */
VIS.gauge=(l,v)=>{const n=Math.max(0,Math.min(100,Number(v.value)||0)),k=V4K(l,.15,1.0);
  v4title(v.title||'Ton score',-420);
  g.save();g.translate(0,-40);g.lineWidth=70;g.lineCap='round';
  g.strokeStyle='rgba(34,52,88,.14)';g.beginPath();g.arc(0,0,240,Math.PI,2*Math.PI);g.stroke();
  g.strokeStyle=C4.pos;g.beginPath();g.arc(0,0,240,Math.PI,Math.PI+Math.PI*clamp(k)*n/100);g.stroke();
  const a=Math.PI+Math.PI*clamp(k)*n/100;
  g.fillStyle=C4.pos;circ(Math.cos(a)*240,Math.sin(a)*240,26*outB(clamp(k*1.2),1.8));g.fill();g.restore();
  g.fillStyle='#0B121F';g.textAlign='center';g.textBaseline='middle';
  const _gt=fmt(n*outC(k));g.font=`800 ${v4fit(_gt,130,500,8)}px InterE, Inter, sans-serif`;g.fillText(_gt,0,60);
  if(v.label)v4lbl(v.label,0,170,'#5a6474',34);};
/* ---- radial : cercles concentriques ---- */
VIS.radial=(l,v)=>{const n=Math.max(0,Math.min(100,Number(v.value)||0)),k=V4K(l,.15,1.0);
  v4title(v.title||'Ou tu en es',-420);
  g.save();g.translate(0,-40);
  g.strokeStyle='rgba(34,52,88,.12)';g.lineWidth=54;circ(0,0,240);g.stroke();
  g.strokeStyle=C4.pos;g.lineWidth=54;g.lineCap='round';
  g.beginPath();g.arc(0,0,240,-Math.PI/2,-Math.PI/2+Math.PI*2*clamp(k)*n/100);g.stroke();g.restore();
  g.fillStyle='#0B121F';g.textAlign='center';g.textBaseline='middle';
  const _rt=fmt(n*outC(k))+'%';g.font=`800 ${v4fit(_rt,130,500,8)}px InterE, Inter, sans-serif`;g.fillText(_rt,0,-40);
  if(v.label)v4lbl(v.label,0,240,'#5a6474',34);};
/* ---- radar : toile ---- */
VIS.radar=(l,v)=>{const ax=(v.axes||[]).slice(0,6),n=ax.length;if(n<3)return;const R=300,cy=-40;
  v4title(v.title||'Ton profil',-560);
  const k=V4K(l,.15,1.0),pt=(i,f)=>{const a=-Math.PI/2+i*Math.PI*2/n;return[Math.cos(a)*R*f, cy+Math.sin(a)*R*f]};
  for(let ring=1;ring<=4;ring++){g.strokeStyle='rgba(34,52,88,.14)';g.lineWidth=2;g.beginPath();
    for(let i=0;i<=n;i++){const p=pt(i%n,ring/4);g[i?'lineTo':'moveTo'](p[0],p[1])}g.stroke()}
  for(let i=0;i<n;i++){const p=pt(i,1);g.strokeStyle='rgba(34,52,88,.14)';g.beginPath();g.moveTo(0,cy);g.lineTo(p[0],p[1]);g.stroke()}
  g.beginPath();for(let i=0;i<=n;i++){const f=(Number(ax[i%n].value)||0)/100*clamp(k);const p=pt(i%n,Math.max(f,.02));g[i?'lineTo':'moveTo'](p[0],p[1])}
  g.closePath();g.fillStyle=rgbaS(C4.pos,.25);g.fill();g.strokeStyle=C4.pos;g.lineWidth=7;g.lineJoin='round';g.stroke();
  ax.forEach((a,i)=>{const fk=clamp((k-.3-i*.08)/.4);if(fk<=0)return;const p=pt(i,1.22);
    g.globalAlpha=clamp(fk);v4lbl(a.label||'',p[0],p[1],'#0B121F',28);g.globalAlpha=1});};
/* ---- scatter : nuage de points ---- */
VIS.scatter=(l,v)=>{const ps=(v.points||[]).slice(0,8).map(Number).filter(x=>!isNaN(x));v4title(v.title||'Les donnees',-560);
  v4ax(360);g.strokeStyle='#c9ced8';g.beginPath();g.moveTo(0,-400);g.lineTo(0,360);g.stroke();
  const max=Math.max(...ps,1),k=V4K(l,.15,1.0);
  ps.forEach((n,i)=>{const fk=clamp((k-.1-i*.08)/.4);if(fk<=0)return;
    const x=-320+i*(640/Math.max(ps.length-1,1)),y=300-((Number(n)||0)/max)*600;
    g.save();g.globalAlpha=Math.min(1,fk*1.4);g.fillStyle=i===ps.length-1?C4.hi:C4.pos;
    circ(x,y,(18+(n/max*16))*outB(fk,1.8));g.fill();g.restore()});
  if(v.label)v4lbl(v.label,0,430,'#0B121F',32);};
/* ---- bubble : bulles ---- */
VIS.bubble=(l,v)=>{const bs=(v.bubbles||[]).slice(0,5);v4title(v.title||'Le poids de chaque poste',-560);
  const tot=bs.reduce((a,b)=>a+(Number(b.value)||0),0)||1;
  const pos=[[-180,-160],[120,-240],[210,60],[-160,160],[60,240]];
  bs.forEach((b,i)=>{const k=V4K(l,.12+i*.16,.6);if(k<=0)return;const f=(Number(b.value)||0)/tot,r=(90+f*180)*outB(k,1.5),p=pos[i]||[0,0];
    g.save();g.globalAlpha=Math.min(1,k*1.3);g.translate(p[0]+Math.sin(l*1.2+i*2)*6,p[1]);
    g.shadowColor=rgbaS([C4.pos,C4.hi,C4.neu,C4.neg,C4.pos][i],.3);g.shadowBlur=30;g.shadowOffsetY=14;
    g.fillStyle=rgbaS([C4.pos,C4.hi,C4.neu,C4.neg,C4.pos][i],.85);circ(0,0,r);g.fill();shadow(false);
    g.fillStyle='#fff';g.font=`800 ${r>120?44:30}px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillText(fmt1(f*100)+'%',0,0);
    if(r>110){g.fillStyle='#fff';g.font=`600 28px InterE, Inter, sans-serif`;g.fillText(b.label||'',0,44)}
    g.restore()});};
/* ---- waterfall : cascade ---- */
VIS.waterfall=(l,v)=>{const it=(v.items||[]).slice(0,5);v4title(v.title||'D ou vient le resultat',-560);
  const max=Math.max(...it.map(x=>Math.abs(Number(x.value)||0)),1);
  let acc=0;v4ax(340);
  it.forEach((r,i)=>{const k=V4K(l,.15+i*.18,.5);if(k<=0)return;const n=Number(r.value)||0,cx=-300+i*150;
    const h=Math.abs(n)/max*520*outC(k),neg=n<0;const y0=neg?acc:acc- Math.abs(n)/max*520;
    g.fillStyle=neg?C4.neg:(i===it.length-1?C4.hi:C4.pos);
    rr(cx-55,y0+340,110,h,10);g.fill();
    acc+=neg?-Math.abs(n)/max*520:Math.abs(n)/max*520;
    g.globalAlpha=Math.min(1,k*1.4);v4lbl(r.label||'',cx,400,'#0B121F',26);g.globalAlpha=1;});};
/* ---- funnel : entonnoir ---- */
VIS.funnel=(l,v)=>{const st=(v.steps||[]).slice(0,4),n=st.length;v4title(v.title||'Le parcours',-560);
  const max=Math.max(...st.map(s=>Number(s.value)||0),1);
  st.forEach((s,i)=>{const k=V4K(l,.15+i*.22,.55);if(k<=0)return;
    const y=-330+i*210,w0=760*(1-i*.18),w1=760*(1-(i+1)*.18);
    g.save();g.globalAlpha=Math.min(1,k*1.4);
    g.fillStyle=[C4.pos,C4.hi,C4.neu,C4.neg][i];
    g.beginPath();g.moveTo(-w0/2*outC(k),y);g.lineTo(w0/2*outC(k),y);g.lineTo(w1/2,y+180);g.lineTo(-w1/2,y+180);g.closePath();g.fill();
    g.fillStyle='#fff';g.font=`800 36px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillText(s.label||'',0,y+70);
    if(s.value!=null)g.fillText(fmt((Number(s.value)||0)*outC(k)),0,y+115);g.restore()});};
/* ---- pyramid : pyramide ---- */
VIS.pyramid=(l,v)=>{const st=(v.steps||[]).slice(0,4),n=st.length;v4title(v.title||'La pyramide',-560);
  st.forEach((s,i)=>{const k=V4K(l,.15+i*.2,.55);if(k<=0)return;const lvl=n-1-i;
    const y=-330+lvl*200,w=200+lvl*190;
    g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate((1-outC(k))*(i%2?160:-160),0);
    g.fillStyle=[C4.hi,C4.pos,C4.neu,C4.neg][lvl%4];
    g.beginPath();g.moveTo(0,y);g.lineTo(w/2,y+180);g.lineTo(-w/2,y+180);g.closePath();g.fill();
    g.fillStyle='#fff';g.font=`800 34px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillText(s.label||'',0,y+110);g.restore()});};
/* ---- venn : 2 cercles qui se rejoignent ---- */
VIS.venn=(l,v)=>{v4title(v.title||'La combinaison',-460);
  const k=V4K(l,.2,1.0),sep=430-(430-240)*outC(k);
  g.save();g.translate(0,-40);
  [[-sep,C4.pos],[sep,C4.hi]].forEach((c,i)=>{const fk=clamp((k-i*.15)/.5);if(fk<=0)return;
    g.save();g.globalAlpha=Math.min(.8,fk);g.fillStyle=rgbaS(c[1],.5);circ(c[0],0,250*outB(fk,1.4));g.fill();g.restore()});
  g.restore();
  const lbl=(t,x,y,fk)=>{if(fk<=0)return;g.globalAlpha=clamp(fk);g.fillStyle='#0B121F';g.font=`800 36px InterE, Inter, sans-serif`;
    g.textAlign='center';g.textBaseline='middle';g.fillText(t,x,y-40);g.globalAlpha=1};
  lbl(v.a||'',-sep,-40,V4K(l,.45,.4));
  lbl(v.b||'',sep,-40,V4K(l,.55,.4));
  if(v.c)lbl(v.c,0,-40,V4K(l,.75,.4));};
/* ---- cycle : roue d etapes ---- */
VIS.cycle=(l,v)=>{const st=(v.steps||[]).slice(0,4),n=st.length;if(!n)return;
  v4title(v.title||'Le cercle vertueux',-560);const R=280,k=V4K(l,.2,.8);
  g.save();g.translate(0,-60);g.rotate(DYN?l*.25:0);
  g.strokeStyle=rgbaS(C4.neu,.25);g.lineWidth=8;g.setLineDash([14,18]);circ(0,0,R);g.stroke();g.setLineDash([]);g.restore();
  st.forEach((s,i)=>{const a=-Math.PI/2+i*Math.PI*2/n,x=Math.cos(a)*R,y=-60+Math.sin(a)*R;
    const k2=V4K(l,.25+i*.18,.5);if(k2<=0)return;
    g.save();g.globalAlpha=Math.min(1,k2*1.5);g.translate(x,y);
    g.fillStyle=[C4.pos,C4.hi,C4.neu,C4.neg][i%4];circ(0,0,64*outB(k2,1.7));g.fill();
    g.fillStyle='#fff';g.font=`800 40px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(String(i+1),0,2);g.restore();
    if(s.label){g.globalAlpha=clamp((k2-.2)/.4);v4lbl(s.label,Math.cos(a)*(R+110),y,'#0B121F',28);g.globalAlpha=1}});};
/* ---- heatmap : grille d intensite ---- */
VIS.heatmap=(l,v)=>{const rows=(v.rows||[]).slice(0,4);v4title(v.title||'Les moments forts',-560);
  const max=Math.max(...rows.flatMap(r=>(r.cells||[]).map(Number)),1);
  const cw=Math.min(150,(680/Math.max(rows[0]?(rows[0].cells||[]).length:1,1)));
  rows.forEach((r,i)=>{const k=V4K(l,.12+i*.14,.5);if(k<=0)return;
    (r.cells||[]).slice(0,6).forEach((n,j)=>{const fk=clamp((k-.1-j*.06)/.4);if(fk<=0)return;const f=(Number(n)||0)/max;
      g.save();g.globalAlpha=Math.min(1,fk*1.4);
      g.fillStyle=rgbaS(f>.6?C4.pos:(f>.3?C4.hi:C4.neu),.15+f*.75);
      rr(-340+j*cw,-380+i*190,cw-12,170,18);g.fill();
      if(f>.25){g.fillStyle='#fff';g.font=`800 30px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
        g.fillText(fmt1(f*10),-340+j*cw/2-6,-380+i*190+85)}
      g.restore()});
    g.save();g.globalAlpha=Math.min(1,k*1.4);g.fillStyle='#0B121F';g.font=`600 26px InterE, Inter, sans-serif`;
    g.textAlign='right';g.textBaseline='middle';g.fillText(r.label||'',-352,-380+i*190+85);g.restore();});};
/* ---- sparkline_kpi : grand chiffre + mini courbe ---- */
VIS.sparkline_kpi=(l,v)=>{const d=(v.data||[]).map(Number).filter(x=>!isNaN(x)).slice(0,8),k=V4K(l,.1,.5);
  g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate((1-outC(k))*-160,0);
  v4card(-400,-320,800,640,40,C4.pos,k);g.restore();
  g.fillStyle='#0B121F';g.font=`600 34px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
  g.globalAlpha=clamp((k-.1)/.4);g.fillText(v.label||'',-330,-220);g.globalAlpha=1;
  const val=Number(v.value);if(!isNaN(val)){g.fillStyle=C4.pos;g.font=`800 120px InterE, Inter, sans-serif`;g.textAlign='left';
    g.fillText(v4num(v.value,clamp((k-.2)/.4))+(v.suffix||''),-330,-80)}
  if(d.length>1){const max=Math.max(...d),min=Math.min(...d),kk=V4K(l,.45,.8);
    g.save();g.beginPath();rr(-340,40,680,240,16);g.clip();
    g.strokeStyle=C4.hi;g.lineWidth=8;g.lineCap=g.lineJoin='round';g.beginPath();
    d.forEach((n,i)=>{const x=-320+i*(640/(d.length-1)),y=260-((n-min)/(max-min||1))*200;
      if(i/(d.length-1)<=kk*1.02)g[i?'lineTo':'moveTo'](x,y)});g.stroke();g.restore()}};
