TÂCHE ÍRIS — révision visuelle du vidéo « promo-seo.mp4 »

1. Lis intégralement /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/medidas.json.
2. Ouvre RÉELLEMENT chaque planche de contact (lecture d'image, multimodal) :
- /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/folha_1.jpg
- /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/folha_2.jpg
- /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/folha_3.jpg
- /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/folha_4.jpg
Chaque planche : 2 images/seconde, 6 par ligne, temps en jaune. Compare les images
voisines : c'est là que se voient les objets qui apparaissent/disparaissent/déforment.
3. Applique les critères originaux de ÍRIS : /workspace/github__elhassounimoha2-byte__cortex-business/iris-original/skills/revisar-video/criterios.md
   et la procédure complète : /workspace/github__elhassounimoha2-byte__cortex-business/iris-original/skills/revisar-video/SKILL.md (sections 3-5).
4. Écris /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/revisao.json au format ÍRIS original :
{
 "nota": "nombre 0-10",
 "resumo": "une phrase",
 "problemas": [
  {
   "segundo": "nombre",
   "cena": "numéro de scène",
   "tipo": "visual|narracao|ritmo|audio|legenda|tecnico",
   "gravidade": "alta|media|baixa",
   "descricao": "texte",
   "causa": "texte",
   "origem": "sorteio|pipeline"
  }
 ],
 "refazer": [
  {
   "cena": "numéro",
   "motivo": "texte",
   "ajuste_prompt": "texte ou vide"
  }
 ],
 "licoes": [
  {
   "tipo_assunto": "texte",
   "alvo": "roteiro|geracao|montagem",
   "regra": "texte"
  }
 ],
 "pipeline": [
  {
   "onde": "texte",
   "mudanca": "texte",
   "motivo": "texte"
  }
 ]
}
5. Écris /workspace/github__elhassounimoha2-byte__cortex-business/quality-reports/promo-seo/iris/revisao.md (révision courte en fr, note en haut, scènes à refaire).

Règles ÍRIS originales : défauts avec la seconde exacte ; distinguer « sorteio »
(une fois, re-génération) de « pipeline » (systématique) ; au maximum
3 scènes dans refazer ; ne jamais noter ce vidéo à partir de
l'historique seul. Ne rien inventer : chaque problème doit être vu sur une planche
ou présent dans medidas.json.