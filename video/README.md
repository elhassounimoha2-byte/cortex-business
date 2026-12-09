# Vidéo promo — « Référencer son site sur Google de A à Z » (Le Cortex Business)

**Fichier :** `cortex-business-seo-motion-9x16.mp4` — 1080 × 1920 (9:16), 30 FPS, 38,6 s, H.264 + AAC (bruitages).

Production 100 % motion design par code (Python/ffmpeg), conforme à la charte Cortex Business :
fond `#FDFDFD`, texte navy `#0B121F`, accent turquoise `#9CE6DE`, grandes formes `#DAF1F1`,
typographie Inter grasse, logo CORTEX BUSINESS en haut à gauche sur toutes les scènes,
cartes blanches arrondies, contours navy fins.

Aucune voix off, aucune musique — uniquement des bruitages synchronisés.

## Storyboard

| # | Timecode | Étape | Texte à l'écran | Mot-clé dominant | Illustration | Animations |
|---|----------|-------|-----------------|------------------|--------------|------------|
| 1 | 0:00–0:02,9 | Accroche | « Ton site existe. » / « Google » / « ne le trouve pas. » | Google | Carte navigateur avec barre de recherche et curseur clignotant | Entrées de texte flou→net avec recentrage ; carte par échelle + fondu |
| 2 | 0:03,4–0:07,1 | Problème | « Tu cherches ton activité. » / « Des concurrents ressortent… » / « pas ton site. » | pas ton site | Carte résultats : 3 squelettes de résultats concurrents + loupe vide | Lignes résultats qui apparaissent l'une après l'autre |
| 3 | 0:07,6–0:10,9 | Problème | « Côté visites : » / « quasi rien. » | quasi rien | Graphique à plat qui se trace, zone turquoise | Tracé progressif de la courbe |
| 4 | 0:11,4–0:14,5 | Méthode | « La méthode : » / « étape par étape. » + 01 Les mots-clés · 02 Des pages optimisées · 03 Du contenu utile | étape par étape | 3 cartes étapes numérotées turquoise | Entrées en cascade avec flou→net |
| 5 | 0:15,0–0:18,7 | Méthode | « Tu trouves ce que » / « tes clients » / « tapent vraiment. » | tes clients | Barre de recherche + 3 barres d'expressions (large / précise / question) | Barres qui grandissent depuis la gauche |
| 6 | 0:19,2–0:22,5 | Méthode | « Tu réponds à une » / « vraie question. » | vraie question | Pastille QUESTION + article squelette + coche | Carte par échelle + fondu |
| 7 | 0:23,0–0:26,7 | Preuve | « Ta visibilité » / « progrese. » | progrese | Courbe ascendante qui se trace avec zone turquoise et curseur | Tracé progressif + validation |
| 8 | 0:27,2–0:30,3 | Preuve | « Ton site » / « apparaît. » | apparaît | Recherche « ton activité » + résultat avec pastille 1 et libellé « ton site » | Résultat qui entre par la gauche |
| 9 | 0:30,8–0:34,5 | Offre | « La formation : » / « Référencer son site » / « sur Google de A à Z » + 5 modules | sur Google de A à Z | Carte modules avec coches turquoise | Coches qui apparaissent ligne par ligne |
| 10 | 0:35,0–0:38,6 | CTA | Titre de la formation + trait turquoise + pastille « le-cortex-business.netlify.app » + carte Instagram « @le_cortex_business » | sur Google de A à Z | Écran final charte | Apparitions successives, maintien final |

Transitions : halo circulaire (disque `#DAF1F1`, fin contour navy) entre chaque scène.

## A. Textes à l'écran
Dans l'ordre : Ton site existe. → Google → ne le trouve pas. → Tu cherches ton activité. →
Des concurrents ressortent… → pas ton site. → Côté visites : → quasi rien. → La méthode : →
étape par étape. → 01 Les mots-clés → 02 Des pages optimisées → 03 Du contenu utile →
Tu trouves ce que → tes clients → tapent vraiment. → Tu réponds à une → vraie question. →
Ta visibilité → progrese. → Ton site → apparaît. → La formation : → Référencer son site →
sur Google de A à Z → modules (5) → titre final + lien + Instagram.

## B. Assets
Logo CORTEX BUSINESS (dessiné au code : constellation 5 points + pastille turquoise),
icônes plates (loupe, page, graphique, coche, Instagram), cartes blanches arrondies.
Liens réels uniquement : le-cortex-business.netlify.app · @le_cortex_business.

## C. Plan d'animation
Easing cubic-bezier(.2,.8,.2,1) partout. Entrées texte : flou 7 px→0, montée 44 px, fondu, 420 ms.
Recentrage du groupe à chaque nouvelle ligne (350 ms). Mot-clé : gris → navy, ×1,13,
surligneur turquoise à +250 ms, balayage 400 ms de gauche à droite. Graphiques : tracé progressif,
zone turquoise sous la courbe. Cartes : échelle 0,92→1 + fondu, 400 ms.

## D. Plan de sound design (bruitages uniquement, aucune musique)
| Bruitage | Scènes | Déclenchement | Fonction |
|---|---|---|---|
| Tick cristallin | 1–10 | Chaque apparition de ligne/mot-clé | Marquer le texte |
| Whoosh doux | 2, 4, 10 + chaque transition | Entrée d'un élément ou halo | Accompagner le déplacement |
| Impact feutré | 1, 2, 3, 5, 6, 7, 8, 9, 10 | Apparition d'une carte | Asseoir l'élément |
| Glissement | 2, 4, 5, 6, 7, 8, 9 | Balayage du surligneur | Synchroniser le highlight |
| Progression | 3, 7 | Tracé des courbes | Renforcer la croissance |
| Validation | 7, 8, 10 | Coche / pastille 1 / lien final | Action terminée |

Silences conservés entre les événements. Volume maximal −6,9 dB, moyenne −28,7 dB.

## E. Informations
Aucun chiffre inventé : pas de statistiques ni de promesses de résultat à l'écran.

## Contenu du dossier
- `cortex-business-seo-motion-9x16.mp4` — la vidéo finale (avec bruitages)
- `frames/` — les 10 scènes au repos (1080×1920)
