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

---

# Vidéo 2 — « Le parcours d'une recherche Google » (formation SEO, exemple Atelier Brume)

**Fichier :** `cortex-business-parcours-google-9x16.mp4` — 1080 × 1920 (9:16), 30 FPS, 49,6 s, H.264, **sans audio**.

Même moteur (100 % code, aucune génération IA), même charte. Une mise en situation : une personne
cherche un cadeau (« bougie parfumée artisanale »), la vidéo remonte le parcours derrière un
résultat Google via le site fictif **Atelier Brume** (bougies artisanales), puis présente la formation.

## Storyboard (textes exacts à l'écran)

Voir `quality-reports/parcours-google/storyboard.md` — table générée automatiquement depuis le code
(23 textes, cohérence script/écran auditée).

| # | Départ | Scène |
|---|--------|-------|
| 1 | 0:00,0 | La recherche : frappe clavier « bougie parfumée artisanale » + résultats |
| 2 | 0:04,6 | Atelier Brume : boutique, 2 fiches produits bougies |
| 3 | 0:08,6 | Étape 1 — mots-clés : 3 requêtes + étiquettes de besoin, chaque recherche pointe vers une page |
| 4 | 0:13,3 | Étape 2 — page produit : URL, titre H1, sous-titres, image, description, liens internes |
| 5 | 0:18,0 | Étape 3 — coulisses techniques : graphe d'exploration + indexation, sitemap, mobile, vitesse, structure |
| 6 | 0:22,7 | Étape 4 — article utile + calendrier éditorial (8 sujets planifiés) |
| 7 | 0:27,4 | Étape 5 — Search Console : impressions, clics, requêtes, pages + courbe ascendante |
| 8 | 0:32,1 | Dossier SEO : 8 livrables cochés (audit, 30 mots-clés, 3 pages, audit 10 points, plan 90 jours…) |
| 9 | 0:37,0 | La nouvelle recherche : « coffret bougies cadeau », Atelier Brume dans les résultats + mention d'illustration |
| 10 | 0:41,3 | La formation : titre + 5 modules numérotés |
| 11 | 0:46,2 | Mention finale : « Apprenez à rendre votre site plus visible sur Google, étape par étape. » + site |

## Contrôle qualité (v1)

- Balayage temporel complet (1 488 frames) : **0 pic > 20 %**.
- ÍRIS (planches + révision multimodale) : **conforme**, nota 9,5 — `quality-reports/parcours-google/iris-v1/`.
- Text & Typography Auditor : **VALIDÉ** (23/23 textes, 38 frames, 0 hors zone) — `rapport_textes.json`.
- Continuity Supervisor : **VALIDÉ** (logo permanent, palette, gabarit, transitions) — `rapport_continuite.json`.
- Textes saisis à l'écran (hors table) : bougie parfumée artisanale · coffret bougies cadeau · atelierbrume.fr/bougies-artisanale · Coffrets · En France · Indexation · Sitemap · Vitesse · Mobile · Structure · Calendrier éditorial · 8 sujets planifiés · Impressions · Clics · Requêtes · Pages · Atelier Brume · Bougies artisanales · Audit de départ · 30 mots-clés associés aux pages · 3 pages optimisées · Audit technique · 10 points · 1 contenu publié · 1er rapport Search Console · Plan d'action sur 90 jours · Les bases du SEO · Les mots-clés · Optimiser vos pages · La Search Console · Votre stratégie sur 90 jours · le-cortex-business.netlify.app · LE CORTEX BUSINESS.
