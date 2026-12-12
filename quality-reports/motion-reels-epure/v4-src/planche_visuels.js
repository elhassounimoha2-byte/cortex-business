/* Planche des 42 nouveaux visuels : 3 instants + cas limites, capture pageerror */
const { chromium } = require('playwright');
const path = require('path');
const HTML = path.resolve('/workspace/github__elhassounimoha2-byte__cortex-business/skills-aux/motion-reels-epure/motion-studio-2.html');
const OUT = '/workspace/v4-preuves';
const KINDS = ['table2','pricing','matrix','checklist','timeline','roadmap','ranking','podium',
 'kpis','dashboard','calendar','kanban2','invoice','menu','reviews','chat','notifications','phone','profile2','testimonial','swot','proscons',
 'bars_h','bars_group','bars_stack','line','line_multi','area','pie','donut','gauge','radial','radar','scatter','bubble','waterfall','funnel','pyramid','venn','cycle','heatmap','sparkline_kpi'];
const DATA = {
 table2:{cols:['Avant','Apres'],rows:[['Visibilite',false,true],['Ventes',false,true],['Temps perdu',true,false]]},
 pricing:{title:'Nos offres',plans:[{name:'Solo',price:29,feat:['Acces complet','Support mail']},{name:'Pro',price:79,star:true,feat:['Tout Solo','Coaching','Communaute']},{name:'Team',price:149,feat:['5 comptes','Onboarding']}]},
 matrix:{title:'Ce qui est inclus',cols:['Gratuit','Pro','Elite'],rows:[{label:'Formations',cells:[true,true,true]},{label:'Coaching',cells:[false,true,true]},{label:'Fichiers',cells:[false,true,true]},{label:'Certificat',cells:[false,false,true]}]},
 checklist:{title:'Au programme',items:['Poser les bases','Ecrire sa page','Publier chaque jour','Mesurer','Ajuster']},
 timeline:{title:'Les etapes',steps:[{title:'Jour 1',sub:'Audit'},{title:'Semaine 1',sub:'Fondations'},{title:'Mois 1',sub:'Trafic'},{title:'Mois 3',sub:'Ventes'}]},
 roadmap:{title:'Ton parcours',steps:[{title:'Apprendre'},{title:'Pratiquer'},{title:'Publier'},{title:'Vendre'}]},
 ranking:{title:'Le classement',items:[{label:'Contenu video',value:'x12'},{label:'Posts',value:'x4'},{label:'Stories',value:'x2'}]},
 podium:{title:'Le podium',items:[{label:'Video'},{label:'Post'},{label:'Story'}]},
 kpis:{title:'Les chiffres',kpis:[{label:'Vues',value:120000},{label:'Clics',value:3400},{label:'Ventes',value:127},{label:'CA',value:9800}]},
 dashboard:{title:'Tableau de bord',kpi:{label:'Nouveaux prospects',value:312},data:[20,45,32,70,58,90],split:[55,30,15]},
 calendar:{title:'Ce mois-ci',days:[1,2,3,4,5,6,7,8,9,10,11,12,14,15,16,17,18,19,21]},
 kanban2:{title:'Ton organisation',cols:[{title:'A faire',cards:['Ecrire le script','Tourner']},{title:'En cours',cards:['Monter la video']},{title:'Fait',cards:['Publier','Analyser']}]},
 invoice:{title:'Facture',lines:[{label:'Formation',amount:297},{label:'Coaching',amount:150},{label:'Fichiers',amount:49}]},
 menu:{title:'Au menu',items:[{name:'Formation complete',price:'297 €'},{name:'Session groupe',price:'149 €'},{name:'Audit express',price:'79 €'}]},
 reviews:{title:'Ils en parlent',list:[{stars:5,text:'J ai double mes ventes en un mois.',author:'Karim B.'},{stars:5,text:'Enfin clair et applicable.',author:'Sofia M.'},{stars:4,text:'Tres concret, du vrai contenu.',author:'Yanis T.'}]},
 chat:{title:'La conversation',msgs:[{me:false,text:'Salut, tu fais quoi ?'},{me:true,text:'Je vends mes formations en ligne'},{me:false,text:'Comment tu fais ?'},{me:true,text:'Viens, je t explique'}]},
 notifications:{title:'Sur ton telephone',items:[{icon:'heart',text:'Nouveau like sur ta video'},{icon:'person',text:'3 nouveaux abonnes'},{icon:'money',text:'Vente realisee : 97 €'},{icon:'bell',text:'Rappel : live a 18 h'}]},
 phone:{head:'Le Cortex Business',msgs:[{me:false,text:'Ta video a explose'},{me:true,text:'Merci !'},{me:false,text:'Le lien ?'}]},
 profile2:{name:'Cortex Business',handle:'@le_cortex_business',stats:[{label:'Abonnes',value:12400},{label:'Vues',value:890000},{label:'Ventes',value:310}]},
 testimonial:{text:'J ai arrete de publier dans le vide. Des la deuxieme semaine, les messages ont commence a arriver.',author:'Nadia, cliente il y a 3 mois'},
 swot:{title:'Bilan',s:['Audience engagee','Contenu regulier'],w:['Pas d offre claire'],o:['Marche en croissance'],t:['Concurrence active']},
 proscons:{title:'Le match',pros:['Automatise 80 %','Resultats mesurables','Un seul abonnement'],cons:['Demande 30 min par jour','Necessite un suivi']},
 bars_h:{title:'Le classement',items:[{label:'Video',value:1200},{label:'Post',value:800},{label:'Story',value:450},{label:'Reel',value:300}]},
 bars_group:{title:'La comparaison',groups:[{label:'Janvier',values:[30,45]},{label:'Fevrier',values:[50,62]},{label:'Mars',values:[72,95]},{label:'Avril',values:[90,130]}],legend:'Avant / Apres'},
 bars_stack:{title:'La repartition',groups:[{label:'Organique',values:[60,25,15]},{label:'Pub',values:[40,35,25]},{label:'Direct',values:[70,20,10]}]},
 line:{title:'La progression',data:[12,25,22,40,55,78],label:'Vues par semaine'},
 line_multi:{title:'Les courbes',series:[{label:'Toi',data:[10,25,40,70,95]},{label:'Moyenne',data:[15,18,22,25,28]}]},
 area:{title:'Le volume',data:[20,35,30,50,65,80],label:'Audience cumulee'},
 pie:{title:'Tes canaux',slices:[{label:'Video',value:50},{label:'Posts',value:30},{label:'Stories',value:15},{label:'Autre',value:5}]},
 donut:{title:'Repartition',center:78,centerLabel:'fait au top 3',slices:[{label:'Video',value:45},{label:'Post',value:35},{label:'Story',value:20}]},
 gauge:{title:'Ton score',value:82,label:'Score de visibilite'},
 radial:{title:'Ou tu en es',value:64,label:'de la formation terminee'},
 radar:{title:'Ton profil',axes:[{label:'Contenu',value:80},{label:'Vente',value:45},{label:'Technique',value:65},{label:'Audience',value:55},{label:'Marque',value:40}]},
 scatter:{title:'Les donnees',points:[20,45,38,70,52,88,95],label:'Engagement par post'},
 bubble:{title:'Le poids de chaque poste',bubbles:[{label:'Video',value:45},{label:'Pub',value:25},{label:'Post',value:15},{label:'Story',value:10},{label:'Autre',value:5}]},
 waterfall:{title:'Ou va ton CA',items:[{label:'Prix',value:100},{label:'Pub',value:-25},{label:'Outils',value:-10},{label:'Net',value:65}]},
 funnel:{title:'Le parcours',steps:[{label:'Vues',value:10000},{label:'Clics',value:900},{label:'Prospects',value:220},{label:'Ventes',value:31}]},
 pyramid:{title:'La pyramide',steps:[{label:'Audience'},{label:'Engagement'},{label:'Confiance'},{label:'Vente'}]},
 venn:{title:'La combinaison',a:'Ton savoir',b:'Une audience',c:'Le Cortex'},
 cycle:{title:'Le cercle vertueux',steps:[{label:'Creer'},{label:'Publier'},{label:'Analyser'},{label:'Vendre'}]},
 heatmap:{title:'Les moments forts',rows:[{label:'Lundi',cells:[2,5,8,6,3,1]},{label:'Mercredi',cells:[4,7,9,5,2,2]},{label:'Vendredi',cells:[6,8,7,4,3,1]},{label:'Dimanche',cells:[1,2,3,4,5,6]}]},
 sparkline_kpi:{label:'Nouveaux abonnes ce mois',value:1240,suffix:' +18 %',data:[10,18,15,28,34,30,45,58]},
};
(async()=>{
 const browser = await chromium.launch();
 const page = await browser.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('console',m=>{if(m.type()==='error')errors.push('console: '+m.text())});
 await page.goto('file://'+HTML);
 await page.waitForTimeout(600);
 const ok=await page.evaluate((kinds)=>{
   try{load({scenes:kinds.map(k=>({type:'compose',dur:4,visual:{kind:k},title:'',voix:'Test.'})),sound:{mood:'energique',music:false,sfx:true}});return true}catch(e){return 'LOAD-ERR: '+e.message}
 },KINDS);
 console.log('load:',ok);
 await page.waitForTimeout(400);
 // screenshots: un fichier par visuel a 3 instants, monte en colonnes
 const times=[1.2,2.2,3.6];
 for(let ki=0;ki<KINDS.length;ki++){
   const k=KINDS[ki];
   // recalibre le temps global sur la scene courante
   const shots=[];
   for(const t of times){
     await page.evaluate(t=>{if(typeof seek==='function')seek(t);else if(typeof render==='function')render(t)},t);
     await page.waitForTimeout(30);
     const f=OUT+'/viz-'+k+'-'+t+'.png';
     await page.screenshot({path:f});shots.push(f);
   }
 }
 console.log('shots done:',KINDS.length*3);
 console.log('ERRORS:',errors.length?errors.slice(0,12):'aucune');
 await browser.close();
})();
