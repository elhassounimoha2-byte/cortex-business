/* ================= V4 part2 : blocs metier ================= */
const v4num=(val,k)=>{const n=Number(val);return isNaN(n)?String(val):fmt(n*outC(clamp(k)))};
const v4fit=(txt,base,maxW,step=6,min=24)=>{let fs=base;g.font=`800 ${fs}px InterE, Inter, sans-serif`;while(g.measureText(txt).width>maxW&&fs>min){fs-=step;g.font=`800 ${fs}px InterE, Inter, sans-serif`}return fs};
const v4wrap=(txt,x,y,maxW,lh)=>{g.font=`600 36px InterE, Inter, sans-serif`;const words=String(txt||'').split(' ');let line='',yy=y;
  words.forEach(w=>{const t=line?line+' '+w:w;if(g.measureText(t).width>maxW&&line){g.fillText(line,x,yy);yy+=lh;line=w}else line=t});
  if(line)g.fillText(line,x,yy);return yy};
const v4stars=(x,y,n,k)=>{for(let i=0;i<5;i++){const fk=clamp((k-.15-i*.1)/.35);if(fk<=0)continue;g.save();g.translate(x+i*58,y);g.scale(fk,fk);
  g.fillStyle=i<n?C4.hi:'#d7dbe2';g.beginPath();for(let j=0;j<10;j++){const r=j%2?9:22,a=-Math.PI/2+j*Math.PI/5;g[j?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)}g.closePath();g.fill();g.restore()}};
const v4idle=(l,x,y,a=1)=>{if(!DYN)return;g.save();g.translate(x,y+Math.sin(l*1.6)*8);g.globalAlpha*=a;g.restore()};
/* ---- kpis : 4 cartes chiffres cles ---- */
VIS.kpis=(l,v)=>{const ks=(v.kpis||[]).slice(0,4);v4title(v.title||'Les chiffres',-620);
  ks.forEach((p,i)=>{const k=V4K(l,.15+i*.18,.55);if(k<=0)return;const x=i%2?230:-230,y=i<2?-190:190;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate(x,y+(1-outC(k))*110);
    const col=i===0?C4.hi:(i===1?C4.pos:C4.neu);v4card(-205,-135,410,270,30,col,k);
    g.fillStyle='#0B121F';g.textAlign='center';g.textBaseline='middle';
    const _kt=v4num(p.value,k);g.font=`800 ${v4fit(_kt,86,360)}px InterE, Inter, sans-serif`;
    g.fillText(_kt,0,-20);
    g.fillStyle='#5a6474';g.font=`600 32px InterE, Inter, sans-serif`;g.fillText(p.label||'',0,70);
    if(k>=1&&DYN){g.save();g.globalAlpha=.12;g.fillStyle=col;circ(0,0,180+Math.sin(l*2+i)*10);g.fill();g.restore()}
    g.restore()});};
/* ---- dashboard : 1 kpi + 3 mini-vues ---- */
VIS.dashboard=(l,v)=>{v4title(v.title||'Tableau de bord',-620);const d=(v.data||[]).map(Number).filter(x=>!isNaN(x));
  const k0=V4K(l,.1,.5);g.save();g.globalAlpha=k0;g.translate(0+(1-outC(k0))*-200,(1-outC(k0))*-120);
  v4card(-430,-560,860,300,34,C4.hi,k0);
  g.fillStyle='#0B121F';g.font=`600 34px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText((v.kpi&&v.kpi.label)||'',0,-470);
  g.font=`800 110px InterE, Inter, sans-serif`;g.fillStyle=C4.hi;g.fillText(v4num((v.kpi&&v.kpi.value)??0,k0),0,-370);g.restore();
  const bx=[-230,0,230];
  /* mini barres */ g.save();const k1=V4K(l,.3,.6);g.globalAlpha=k1;v4card(bx[0]-180,-220,360,330,26,C4.pos,k1);
  d.slice(0,5).forEach((n,i)=>{const fk=clamp((k1-.2-i*.12)/.4),h=(n/Math.max(...d,1))*180*fk;g.fillStyle=C4.pos;rr(bx[0]-120+i*52,10-h,36,h+8,8);g.fill()});g.restore();
  /* mini ligne */ g.save();const k2=V4K(l,.45,.6);g.globalAlpha=k2;v4card(bx[1]-180,-220,360,330,26,C4.neu,k2);
  g.save();g.beginPath();rr(bx[1]-150,-190,300,220,14);g.clip();const pts=d.slice(0,6);const pk=V4K(l,.45,.9);
  g.strokeStyle=C4.pos;g.lineWidth=7;g.lineCap='round';g.beginPath();
  pts.forEach((n,i)=>{const px=bx[1]-120+i*(240/Math.max(pts.length-1,1)),py=20-((n-Math.min(...d))/(Math.max(...d)-Math.min(...d)||1))*180;
    g[i?'lineTo':'moveTo'](px,py)});g.stroke();g.restore();g.restore();
  /* mini donut */ g.save();const k3=V4K(l,.6,.6);g.globalAlpha=k3;v4card(bx[2]-180,-220,360,330,26,C4.hi,k3);
  const sp=(v.split||[60,40]).map(Number),tot=sp.reduce((a,b)=>a+b,0)||1;let a0=-Math.PI/2;
  sp.slice(0,3).forEach((s,j)=>{const fk=clamp((k3-.2-j*.15)/.4),a1=a0+(s/tot)*Math.PI*2*fk;
    g.beginPath();g.arc(bx[2],-55,80,a0,a1);g.strokeStyle=[C4.hi,C4.pos,C4.neu][j];g.lineWidth=34;g.lineCap='butt';g.stroke();a0=a1});g.restore();};
/* ---- calendar : jours coches ---- */
VIS.calendar=(l,v)=>{const days=(v.days||[]).map(Number).filter(n=>n>=1&&n<=31),tot=31;v4title(v.title||'Ce mois-ci',-620);
  g.save();g.globalAlpha=V4K(l,.1,.4);
  for(let i=0;i<tot;i++){const col=i%7,row=(i/7)|0,x=-330+col*110,y=-420+row*104,day=i+1;
    const done=days.includes(day),k=done?V4K(l,.15+days.indexOf(day)*.12,.4):0;
    g.save();g.translate(x,y);if(k>0){g.globalAlpha=Math.min(1,k*1.4);g.fillStyle=C4.pos;circ(0,0,42*outB(k,1.8));g.fill();
      g.strokeStyle='#fff';g.lineWidth=6;g.lineCap='round';g.globalAlpha=clamp((k-.3)/.4);
      g.beginPath();g.moveTo(-13,2);g.lineTo(-3,12);g.lineTo(15,-10);g.stroke()}
    else{g.globalAlpha=.35;g.fillStyle='#c9ced8';circ(0,0,34);g.fill()}
    if(!done){g.globalAlpha=.8;g.fillStyle='#5a6474';g.font=`600 26px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(String(day),0,1)}
    g.restore()}
  g.restore();};
/* ---- kanban2 : 3 colonnes ---- */
VIS.kanban2=(l,v)=>{const cs=(v.cols||[]).slice(0,3);v4title(v.title||'Ton organisation',-620);
  cs.forEach((c,i)=>{const k=V4K(l,.12+i*.2,.5),x=(i-1)*330;if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate(x+(1-outC(k))*((i-1)||-1)*160,0);
    const col=[C4.pos,C4.hi,C4.neu][i];v4card(-150,-440,300,860,30,col,k);
    g.fillStyle=col;g.font=`800 32px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(c.title||'',0,-390);
    (c.cards||[]).slice(0,3).forEach((t,j)=>{const fk=clamp((k-.25-j*.18)/.4);if(fk<=0)return;
      g.save();g.translate(0,-300+j*180);g.globalAlpha=fk;g.translate((1-outC(fk))*-120,0);
      g.shadowColor=rgbaS(C4.neu,.18);g.shadowBlur=16;g.shadowOffsetY=8;rr(-125,-70,250,140,20);g.fillStyle='#fff';g.fill();shadow(false);
      g.fillStyle='#0B121F';g.font=`600 27px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
      g.save();g.beginPath();rr(-115,-60,230,120,14);g.clip();v4wrap(t,0,-28,220,40);g.restore();g.restore()});g.restore()});};
/* ---- invoice : facture avec total qui compte ---- */
VIS.invoice=(l,v)=>{const ls=(v.lines||[]).slice(0,5),tot=ls.reduce((a,b)=>a+(Number(b.amount)||0),0);
  const k=V4K(l,.1,.5);g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate((1-outC(k))*-180,0);
  v4card(-400,-540,800,1080,40,C4.neu,k);g.restore();
  g.fillStyle='#0B121F';g.font=`800 44px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
  g.globalAlpha=clamp((k-.1)/.4);g.fillText(v.title||'Facture',-340,-450);
  ls.forEach((r,i)=>{const fk=V4K(l,.3+i*.16,.45);if(fk<=0)return;g.save();g.globalAlpha=Math.min(1,fk*1.4);
    const y=-330+i*130;g.fillStyle='#0B121F';g.font=`600 36px InterE, Inter, sans-serif`;g.textAlign='left';g.fillText(r.label||'',-340,y);
    g.font=`800 40px InterE, Inter, sans-serif`;g.textAlign='right';g.fillStyle=C4.pos;g.fillText(fmt((Number(r.amount)||0)*outC(fk))+' €',340,y);
    g.strokeStyle='rgba(10,20,40,.12)';g.lineWidth=2;g.beginPath();g.moveTo(-340,y+55);g.lineTo(340,y+55);g.stroke();g.restore()});
  const kt=V4K(l,.3+ls.length*.16,.5);g.save();g.globalAlpha=clamp(kt);
  g.fillStyle=C4.hi;rr(-340,360,680,110,26);g.fill();
  g.fillStyle='#0B121F';g.font=`800 40px InterE, Inter, sans-serif`;g.textAlign='left';g.fillText('Total',-300,416);
  g.textAlign='right';const _tt=fmt(tot*outC(kt))+' €';g.font=`800 ${v4fit(_tt,40,420)}px InterE, Inter, sans-serif`;g.fillText(_tt,300,416);g.restore();g.globalAlpha=1;};
/* ---- menu : liste avec prix ---- */
VIS.menu=(l,v)=>{const it=(v.items||[]).slice(0,5),n=it.length,y0=-(n*150-30)/2;v4title(v.title||'Au menu',y0-92);
  it.forEach((r,i)=>{const k=V4K(l,.15+i*.18,.5),y=y0+i*150;if(k<=0)return;g.save();g.globalAlpha=Math.min(1,k*1.5);
    g.translate((1-outC(k))*(i%2?240:-240),0);v4card(-380,y-58,760,116,28,C4.hi,k);
    g.fillStyle='#0B121F';g.font=`700 38px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';g.fillText(r.name||'',-330,y);
    g.fillStyle=C4.hi;g.font=`800 42px InterE, Inter, sans-serif`;g.textAlign='right';g.fillText(r.price!=null?String(r.price):'',330,y);
    g.strokeStyle='rgba(180,130,20,.35)';g.lineWidth=3;g.setLineDash([4,10]);
    g.beginPath();g.moveTo(-330+g.measureText(r.name||'').width+30,y);g.lineTo(330-g.measureText(String(r.price!=null?r.price:'')).width-30,y);g.stroke();g.setLineDash([]);g.restore()});};
/* ---- reviews : avis clients ---- */
VIS.reviews=(l,v)=>{const rs=(v.list||[]).slice(0,3);v4title(v.title||'Ils en parlent',-620);
  rs.forEach((r,i)=>{const k=V4K(l,.15+i*.3,.55),y=-330+i*330;if(k<=0)return;g.save();g.globalAlpha=Math.min(1,k*1.4);
    g.translate((1-outC(k))*-220,0);v4card(-400,y-140,800,280,32,C4.hi,k);
    v4stars(-180,y-60,Math.min(5,Math.max(1,Math.round(Number(r.stars)||5))),k);
    g.fillStyle='#0B121F';g.font=`600 33px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
    g.save();g.beginPath();rr(-360,-20,720,120,14);g.clip();v4wrap(r.text||'',-360,15,700,44);g.restore();
    g.fillStyle='#5a6474';g.font=`600 30px InterE, Inter, sans-serif`;g.fillText(r.author||'',-360,y+105);g.restore()});};
/* ---- chat : conversation ---- */
VIS.chat=(l,v)=>{const ms=(v.msgs||[]).slice(0,4),n=ms.length,y0=-(n*160-20)/2;
  v4title(v.title||'La conversation',y0-96);
  ms.forEach((m,i)=>{const k=V4K(l,.18+i*.3,.5),y=y0+i*160;if(k<=0)return;const me=m.me!==false;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate((1-outC(k))*(me?260:-260),0);
    const w=Math.min(560,120+g.measureText(m.text||'').width*.9);const x=me?260-w:-260;
    g.shadowColor=rgbaS(me?C4.pos:C4.neu,.25);g.shadowBlur=22;g.shadowOffsetY=10;
    g.fillStyle=me?C4.pos:C4.neu;rr(x,y-50,w,100,28);g.fill();shadow(false);
    g.fillStyle='#fff';g.font=`600 34px InterE, Inter, sans-serif`;g.textAlign=me?'right':'left';g.textBaseline='middle';
    g.fillText(m.text||'',me?x+w-36:x+36,y);g.restore()});};
/* ---- notifications : pile qui tombe ---- */
VIS.notifications=(l,v)=>{const ns=(v.items||[]).slice(0,4),n=ns.length,y0=-(n*170-40)/2;
  v4title(v.title||'Sur ton telephone',y0-96);
  ns.forEach((m,i)=>{const k=V4K(l,.15+i*.24,.55),y=y0+i*170;if(k<=0)return;g.save();g.globalAlpha=Math.min(1,k*1.5);
    g.translate(0,(1-outB(k,1.3))*-420);v4card(-370,y-64,740,128,30,C4.pos,k);
    g.save();g.translate(-290,y);g.fillStyle=C4.pos;circ(0,0,38);g.fill();g.scale(.14,.14);icon(m.icon||'bell',null);g.restore();
    g.fillStyle='#0B121F';g.font=`600 34px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';
    g.save();g.beginPath();rr(-230,y-50,560,100,12);g.clip();v4wrap(m.text||'',-230,y-14,540,42);g.restore();g.restore()});};
/* ---- phone : smartphone + fil ---- */
VIS.phone=(l,v)=>{const ms=(v.msgs||[]).slice(0,3);const k=V4K(l,.1,.55);
  g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate((1-outB(k,1.4))*(1-outC(k))*-300,(1-outC(k))*-80);
  g.shadowColor=rgbaS(BLUE,.35);g.shadowBlur=50;g.shadowOffsetY=24;g.fillStyle='#0B121F';rr(-190,-560,380,1120,64);g.fill();shadow(false);
  g.fillStyle='#fff';rr(-165,-530,330,1060,48);g.fill();
  g.fillStyle='#0B121F';rr(-70,-505,140,18,9);g.fill();
  g.fillStyle='#12B5A4';rr(-150,-470,300,110,20);g.fill();
  g.fillStyle='#fff';g.font=`800 36px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(v.head||'Le Cortex Business',0,-415);
  g.restore();
  ms.forEach((m,i)=>{const fk=V4K(l,.4+i*.3,.5);if(fk<=0)return;const me=m.me!==false;g.save();g.globalAlpha=Math.min(1,fk*1.4);
    const w=Math.min(280,90+g.measureText(m.text||'').width*.62);const x=me?120-w:-120;
    g.translate((1-outC(fk))*(me?60:-60),0);
    g.fillStyle=me?C4.pos:C4.neu;rr(x,-320+i*230,w,150,22);g.fill();
    g.fillStyle='#fff';g.font=`600 27px InterE, Inter, sans-serif`;g.textAlign=me?'right':'left';g.textBaseline='middle';
    g.fillText(m.text||'',me?x+w-20:x+20,-320+i*230+45);g.restore()});};
/* ---- profile2 : profil + stats ---- */
VIS.profile2=(l,v)=>{const st=(v.stats||[]).slice(0,3),k=V4K(l,.1,.5);
  g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate(0,(1-outC(k))*-140);
  v4card(-390,-540,780,560,40,C4.pos,k);
  g.fillStyle=C4.pos;circ(0,-360,110*outB(k,1.6));g.fill();
  g.fillStyle='#fff';g.font=`800 90px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
  g.fillText((v.name||'CB').split(' ').map(w=>w[0]||'').join('').slice(0,2).toUpperCase(),0,-356);
  g.fillStyle='#0B121F';g.font=`800 52px InterE, Inter, sans-serif`;g.fillText(v.name||'',0,-180);
  g.fillStyle='#5a6474';g.font=`600 34px InterE, Inter, sans-serif`;g.fillText(v.handle||'',0,-120);g.restore();
  st.forEach((s,i)=>{const fk=V4K(l,.35+i*.16,.5);if(fk<=0)return;const x=(i-(st.length-1)/2)*250;
    g.save();g.globalAlpha=Math.min(1,fk*1.4);g.translate(x,(1-outC(fk))*90);
    g.fillStyle=C4.pos;g.font=`800 62px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillText(v4num(s.value,fk),0,120);g.fillStyle='#5a6474';g.font=`600 30px InterE, Inter, sans-serif`;g.fillText(s.label||'',0,190);g.restore()});};
/* ---- testimonial : grande citation ---- */
VIS.testimonial=(l,v)=>{const k=V4K(l,.1,.5);
  g.save();g.globalAlpha=Math.min(1,k*1.3);v4card(-420,-460,840,700,44,C4.hi,k);g.restore();
  g.save();g.globalAlpha=clamp((k-.15)/.4);g.fillStyle=C4.hi;g.font=`800 200px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='alphabetic';
  g.fillText('\u201C',-370,-260);g.restore();
  g.save();g.globalAlpha=clamp((k-.3)/.5);g.fillStyle='#0B121F';g.textAlign='left';g.textBaseline='middle';
  const endY=v4wrap(v.text||'',-330,-120,660,54);
  g.fillStyle=C4.hi;g.font=`700 34px InterE, Inter, sans-serif`;g.fillText(v.author||'',-330,Math.max(endY+70,160));g.restore();
  if(DYN&&k>=1){g.save();g.globalAlpha=.15;g.strokeStyle=C4.hi;g.lineWidth=6;circ(310,-360,40+Math.sin(l*2)*8);g.stroke();g.restore()}};
/* ---- swot : 4 cadrans ---- */
VIS.swot=(l,v)=>{const q=[['Forces',v.s||[],C4.pos],['Faiblesses',v.w||[],C4.neg],['Opportunites',v.o||[],C4.hi],['Risques',v.t||[],C4.neu]];
  v4title(v.title||'Bilan',-620);
  q.forEach((qq,i)=>{const k=V4K(l,.1+i*.16,.5),x=i%2?10:-410,y=i<2?10:-410;if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.4);g.translate(x+(1-outC(k))*(i%2?120:-120),(1-outC(k))*(i<2?90:-90));
    v4card(0,0,400,400,30,qq[2],k);
    g.fillStyle=qq[2];g.font=`800 36px InterE, Inter, sans-serif`;g.textAlign='left';g.textBaseline='middle';g.fillText(qq[0],36,58);
    qq[1].slice(0,2).forEach((t,j)=>{const fk=clamp((k-.3-j*.15)/.4);g.globalAlpha=Math.min(1,fk*1.4);
      g.fillStyle='#0B121F';g.font=`600 28px InterE, Inter, sans-serif`;
      g.save();g.beginPath();rr(30,100+j*140,340,120,10);g.clip();v4wrap(t,36,130+j*140,320,36);g.restore()});g.restore()});};
/* ---- proscons : 2 colonnes ---- */
VIS.proscons=(l,v)=>{const pr=(v.pros||[]).slice(0,3),co=(v.cons||[]).slice(0,3);v4title(v.title||'Le match',-620);
  const col=(items,x,ok,colr,delay)=>{items.forEach((t,i)=>{const k=V4K(l,delay+i*.2,.5);if(k<=0)return;
    g.save();g.globalAlpha=Math.min(1,k*1.5);g.translate(x+(1-outC(k))*(x<0?-140:140),0);
    v4card(-280,-190+i*200,560,170,28,colr,k);v4mark(x<0?-220:220,-105+i*200,ok,k);
    g.fillStyle='#0B121F';g.font=`600 32px InterE, Inter, sans-serif`;g.textAlign='center';g.textBaseline='middle';
    g.save();g.beginPath();rr(-250,-165,500,120,10);g.clip();v4wrap(t,0,-135,470,40);g.restore();g.restore()})};
  col(pr,-270,true,C4.pos,.15);col(co,270,false,C4.neg,.3);};
