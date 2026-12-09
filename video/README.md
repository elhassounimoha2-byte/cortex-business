# Vidéo promo — « Référencer son site sur Google de A à Z » (Le Cortex Business)

**Fichier :** `cortex-business-seo-motion-9x16.mp4` — 1080 × 1920 (9:16), 30 FPS, 40,6 s, H.264, **sans audio**.

Production 100 % motion design par code (Python/ffmpeg), conforme à la charte Cortex Business :
fond `#FDFDFD`, texte navy `#0B121F`, accent turquoise `#9CE6DE`, grandes formes `#DAF1F1`,
typographie Inter grasse, logo CORTEX BUSINESS en haut à gauche sur toutes les scènes,
cartes blanches arrondies, contours navy fins.

Aucune voix, aucune musique, aucun bruitage : vidéo totalement silencieuse (prête pour
une ajout de son directement dans l'appli de publication si souhaité).

## Storyboard

| # | Timecode | Étape | Texte à l'écran | Mot-clé dominant | Illustration |
|---|----------|-------|-----------------|------------------|--------------|
| 1 | 0:00–0:02,9 | Accroche | « Ton site existe. » / « Google » / « ne le trouve pas. » | Google | Carte recherche avec curseur clignotant |
| 2 | 0:03,6–0:07,3 | Problème | « Tu cherches ton activité. » / « Des concurrents ressortent… » / « pas ton site. » | pas ton site | Résultats concurrents (squelettes) + loupe vide |
| 3 | 0:08,0–0:11,3 | Problème | « Côté visites : » / « quasi rien. » | quasi rien | Graphique à plat qui se trace |
| 4 | 0:12,0–0:15,1 | Méthode | « La méthode : » / « étape par étape. » + 01 · 02 · 03 | étape par étape | 3 cartes étapes numérotées |
| 5 | 0:15,8–0:19,5 | Méthode | « Tu trouves ce que » / « tes clients » / « tapent vraiment. » | tes clients | Recherche + 3 barres d'expressions |
| 6 | 0:20,2–0:23,5 | Méthode | « Tu réponds à une » / « vraie question. » | vraie question | Pastille QUESTION + article |
| 7 | 0:24,2–0:27,9 | Preuve | « Ta visibilité » / « progresse. » | progresse | Courbe ascendante tracée progressivement |
| 8 | 0:28,6–0:31,7 | Preuve | « Ton site » / « apparaît. » | apparaît | Résultat n°1 « ton site » |
| 9 | 0:32,4–0:36,1 | Offre | « La formation : » / « Référencer son site » / « sur Google de A à Z » + 5 modules | sur Google de A à Z | Carte modules avec coches |
| 10 | 0:36,8–0:40,6 | CTA | Titre + trait turquoise + pastille « le-cortex-business.netlify.app » + carte « @le_cortex_business » | sur Google de A à Z | Écran final charte |

## Animations
- Easing cubic-bezier(.2,.8,.2,1) partout.
- Entrées de texte : flou → net, montée, fondu (420 ms), recentrage progressif du groupe à chaque ligne.
- Mot-clé dominant : gris → navy, léger agrandissement (bride automatique à la zone), surligneur
  turquoise calé sur la boîte d'encre du texte, balayage gauche → droite (420 ms).
- Illustrations : entrée par échelle + fondu ; **flottement continu** de chaque carte (mouvement lent sinusoïdal).
- Grandes formes de fond : dérive lente permanente (parallaxe douce).
- Graphiques : tracé progressif avec zone turquoise, grille discrète, curseur au bout de la courbe.
- Transitions : halo circulaire 0,7 s — cercle fin et vide navy qui s'étend (0,28 s) avec remplissage
  progressif `#DAF1F1`, puis le voile **s'estompe sur place** (0,42 s) sur la scène entrante + micro-zoom.
- Détails animés : frappe clavier dans la barre de recherche (s1), interface navigateur progressive (s2),
  points de données sur les courbes (s3/s7), badges numérotés à rebond (s4/s8), pointes de barres (s5),
  article qui s'écrit ligne à ligne (s6), coches à rebond (s9).

## Textes
Tutoiement, phrases courtes, aucun chiffre inventé, liens réels uniquement
(le-cortex-business.netlify.app · @le_cortex_business).

## Contenu du dossier
- `cortex-business-seo-motion-9x16.mp4` — la vidéo finale (sans audio)
- `frames/` — les 10 scènes au repos (1080×1920)
