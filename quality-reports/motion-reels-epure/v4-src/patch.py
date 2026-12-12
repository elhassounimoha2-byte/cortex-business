# -*- coding: utf-8 -*-
"""Patch v4 sur motion-studio-2.html : palette etendue, 400 styles d'icones,
16 comportements, 42 visuels, camera reglable. Sauvegarde avant application."""
import json, os, shutil, sys

REPO='/workspace/github__elhassounimoha2-byte__cortex-business'
HTML=REPO+'/skills-aux/motion-reels-epure/motion-studio-2.html'
BAK=REPO+'/bak'; BAK2='/tmp/v4/bak'
os.makedirs(BAK,exist_ok=True); os.makedirs(BAK2,exist_ok=True)

h=open(HTML,encoding='utf-8').read()
orig_len=len(h)
shutil.copyfile(HTML,BAK+'/motion-studio-2.v12.11.html')
shutil.copyfile(HTML,BAK2+'/motion-studio-2.v12.11.html')
print('backup ok (%d octets)'%orig_len)

def rep(old,new,label):
    global h
    n=h.count(old)
    assert n==1,'ANCRE %s : %d occurrences (attendu 1)'%(label,n)
    h=h.replace(old,new)
    print('  [ok]',label)

# ---- 1. palette etendue ----
rep("const C={teal:[18,181,164],coral:[255,92,72],yellow:[255,190,30],navy:[34,52,88]};",
    "const C={teal:[18,181,164],coral:[255,92,72],yellow:[255,190,30],navy:[34,52,88],leaf:[47,191,113],sky:[77,163,255]};",
    '1 palette')

# ---- 2. ICONS_STYLE + TONE + iconRGB ----
style=json.load(open('/tmp/v4/icons_style.json',encoding='utf-8'))
style_js=json.dumps(style,ensure_ascii=False,separators=(',',':'))
new_iconrgb=(
"const ICONS_STYLE="+style_js+";\n"
"const TONE_HEX={teal:'#12B5A4',coral:'#FF5C48',sun:'#FFBE1E',navy:'#223458',leaf:'#2FBF71',sky:'#4DA3FF'};\n"
"const TONE_RGB={teal:C.teal,coral:C.coral,sun:C.yellow,navy:C.navy,leaf:C.leaf,sky:C.sky};\n"
"const _toneC={};\n"
"function tone(c){if(_toneC[c])return _toneC[c];const b=TONE_RGB[c]||C.teal,h=n=>'#'+b.map(x=>Math.round(Math.max(0,Math.min(255,n==='light'?x+(255-x)*.35:n==='dark'?x*.78:n==='ink'?x*.26:x))).toString(16).padStart(2,'0')).join('');return _toneC[c]={light:h('light'),base:h('base'),dark:h('dark'),ink:h('ink')}}\n"
"const iconRGB=n=>{const s=n?ICONS_STYLE[phName(n)]:null;if(s&&TONE_RGB[s.tint])return TONE_RGB[s.tint];n=String(n||'').toLowerCase();for(const[k,re]of RULES)if(re.test(n))return C[k];return C.teal};")
rep("const iconRGB=n=>{n=String(n||'').toLowerCase();for(const[k,re]of RULES)if(re.test(n))return C[k];return C.teal};",
    new_iconrgb,'2 iconRGB+style')

# ---- 3. duo dans phosphor ----
rep("const [bg,fg]=PH[phName(name)],c=iconRGB(phName(name));",
    "const [bg,fg]=PH[phName(name)],_st4=ICONS_STYLE[phName(name)],c=iconRGB(phName(name)),c2=_st4&&_st4.duo?(TONE_RGB[_st4.duo[1]]||null):null;",
    '3a duo-decl')
rep("g.globalAlpha=a*fill;g.fillStyle=shade(c,.26);g.fill(p2(fg));",
    "g.globalAlpha=a*fill;g.fillStyle=shade(c2||c,.26);g.fill(p2(fg));",
    '3b duo-fill')

# ---- 4. actKind : comportements du style ----
rep("function actKind(n){n=String(n||'');",
    "function actKind(n){n=String(n||'');\n  const _st=ICONS_STYLE[phName(n)];if(_st&&_st.anim&&window.__V4ANIMS&&window.__V4ANIMS['anim:'+_st.anim])return'anim:'+_st.anim;",
    '4 actKind')

# ---- 5+6. ANIMS (16 comportements) + 42 visuels, avant le bloc FX ----
anims_js="""/* ---- V4 : 16 comportements d'icones ---- */
var ANIMS=window.__V4ANIMS=window.__V4ANIMS||{};
Object.assign(ANIMS,{
'anim:float':{mv:t=>({dy:-Math.sin(t*1.6)*16,k:1}),fx(){}},
'anim:pulse':{mv:t=>({k:1+.06*(.5+.5*Math.sin(t*5)),dy:0}),fx(){}},
'anim:swing':{mv:t=>({rz:Math.sin(t*3.2)*.14,dy:0}),fx(){}},
'anim:spin':{mv:t=>({rz:t*2.2,dy:0}),fx(){}},
'anim:bounce':{mv:t=>({dy:-Math.abs(Math.sin(t*4.2))*44,k:1+.06*Math.max(0,Math.cos(t*4.2))}),fx(){}},
'anim:shake':{mv:t=>({rz:Math.sin(t*26)*.05*Math.exp(-(t%1.8)*2.5),dy:0}),fx(){}},
'anim:blink':{mv:()=>({k:1,dy:0}),fx(t,c){const b=Math.sin(t*6.5);if(b>.55){g.globalAlpha=.28*(b-.55)/.45;g.fillStyle='#fff';circ(0,0,215);g.fill();g.globalAlpha=1}}},
'anim:flicker':{mv:()=>({k:1,dy:0}),fx(t,c){const f=Math.max(0,Math.sin(t*21)*Math.sin(t*7.3));g.globalAlpha=.22*f;g.fillStyle=shade(c,1.5);circ(0,0,205);g.fill();g.globalAlpha=1}},
'anim:rise':{mv:t=>({dy:-(8+Math.sin(t*1.3)*8),k:1}),fx(){}},
'anim:orbit':{mv:t=>({dy:Math.sin(t*2.1)*16,rz:Math.cos(t*2.1)*.09}),fx(){}},
'anim:tick':{mv:t=>({k:1+.1*Math.pow(Math.max(0,Math.sin(t*4)),6),dy:0,rz:Math.sin(t*4)*.02}),fx(){}},
'anim:wave':{mv:t=>({rz:Math.sin(t*5)*.12,dy:Math.sin(t*5+1)*10,k:1}),fx(){}},
'anim:steam':{mv:()=>({k:1,dy:0}),fx(t,c){for(let i=0;i<4;i++){const u=((t*.5+i/4)%1);g.globalAlpha=.4*(1-u)*Math.min(1,u*4);g.fillStyle=shade(c,1.35);circ(-60+i*40,-140-u*220,22+u*26);g.fill()}g.globalAlpha=1}},
'anim:sparkle':{mv:()=>({k:1,dy:0}),fx(t,c){for(let i=0;i<3;i++){const u=(t*.7+i/3)%1,a=i*2.1+t*.4;sparkle(Math.cos(a)*200,Math.sin(a*1.7)*180,14*(1-u)+5,t*2+i,shade(c,1.3))}}},
'anim:drip':{mv:()=>({k:1,dy:0}),fx(t,c){const u=(t*.8)%1;g.globalAlpha=.75*(1-u);g.fillStyle=shade(c,.9);circ(30,-40+u*260,10+u*6);g.fill();g.globalAlpha=1}},
'anim:grow':{mv:t=>({k:1+.045*Math.sin(t*3),dy:0}),fx(){}}
});
"""
viz2=open('/tmp/v4/_chk.js',encoding='utf-8').read()
rep("if(FX){\n  const iconPool=[FX.make(560,560),FX.make(560,560)],textFace=FX.make(1080,420),groupFace=[FX.make(1080,1300)];",
    anims_js+viz2+"\nif(FX){\n  const iconPool=[FX.make(560,560),FX.make(560,560)],textFace=FX.make(1080,420),groupFace=[FX.make(1080,1300)];",
    '5-6 ANIMS+visuels')

# ---- 7. camera reglable ----
rep("function cam(i,l){const s=CFG.scenes[i],u=clamp(l/s.dur),k=i%2?1:-1,kick=Math.exp(-l*6.5);\n    return{s:1+.075*u+.12*kick,ry:k*(.11*Math.sin(l*.9)-.09*kick),rx:.05*Math.sin(l*.7+i)+.05*kick,rz:Math.sin(l*72)*.007*Math.exp(-l*8)+k*.025*kick}}",
    "function cam(i,l){const s=CFG.scenes[i],u=clamp(l/s.dur),k=i%2?1:-1,CM=(CFG.camera==null?.6:CFG.camera),kick=Math.exp(-l*6.5)*clamp(l/.14);\n    return CM<=0?{s:1,ry:0,rx:0,rz:0}:{s:1+CM*(.075*u+.12*kick),ry:k*CM*(.11*Math.sin(l*.9)-.09*kick),rx:CM*(.05*Math.sin(l*.7+i)+.05*kick),rz:CM*(Math.sin(l*72)*.007*Math.exp(-l*8)+k*.025*kick)}}",
    '7a cam')
rep("s:c.s*1.3*1.2","s:c.s*1.42",'7b fond')
rep("move(1+.045*clamp(l/s.dur),0); /* camera : zoom lent */",
    "move(1+.045*(CFG.camera==null?.6:CFG.camera)*clamp(l/s.dur),0); /* camera : zoom lent */",
    '7c zoom2d')
rep("face(FB,{...c,s:c.s*d},{zpre:-540,zpost:540,ry:Math.PI/2-a,rx:0,rz:0})",
    "face(FB,{...c,s:c.s*d},{zpre:-540,zpost:540,ry:Math.PI/2-a,rx:0,rz:0,alpha:clamp(e*1.6)})",
    '7d cube-alpha')
rep("else face(FB,{...c,s:c.s*d},{ry:(e-1)*Math.PI,rx:0})",
    "else face(FB,{...c,s:c.s*d},{ry:(e-1)*Math.PI,rx:0,alpha:clamp((e-.5)*3.2)})",
    '7e flip-alpha')

open(HTML,'w',encoding='utf-8').write(h)
print('PATCH APPLIQUE : %d -> %d octets'%(orig_len,len(h)))
