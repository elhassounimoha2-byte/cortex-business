# Motion Reels épuré — lecteur `motion-studio.html`

Compétence installée comme skill Mistral : **`motion-reels-epure`**.

- **Source** : fichiers fournis par le propriétaire (`SKILL 4.md` + `motion-studio.html`), intégrés sans reconstruction.
- **Rôle du skill** : transformer n'importe quel sujet en script JSON (9:16, fond blanc, gros texte navy, surlignage turquoise, icônes plates) destiné au lecteur.
- **Rôle du lecteur** : `motion-studio.html` est un fichier HTML autonome (police Inter embarquée, aucun réseau requis) qui anime le script : ouvrir le fichier dans un navigateur, coller le JSON, « Appliquer le script », puis « Exporter la vidéo ».

## Fichiers

| Fichier | Rôle |
|---|---|
| `motion-studio.html` | Lecteur canonical (copie conforme du fichier fourni — ne pas modifier) |
| `exemple-script.json` | Script d'exemple (coach sportif) validé par le lecteur |

## Workflow Cortex

1. L'agent (skill `motion-reels-epure`) produit UN bloc JSON valide selon la procédure du skill.
2. Le JSON est enregistré ici : `scripts/<sujet>.json`.
3. Pipeline headless (v7, recommandé) — une commande rend la vidéo FINALE avec le sound design monté dessus :

```bash
python3 quality-reports/motion-reels-epure/construire_reel.py skills-aux/motion-reels-epure/scripts/<sujet>.json
```

Le pipeline (100 % code, sans IA générative) :
- valide le script (types, VIS, CTA final, marque et couleurs obligatoires) ;
- rend les 1080×1920 à 30 i/s avec `scripts/moteur_rendu.py` — port PIL fidèle du lecteur
  (mêmes timings SC.compose/SC.cta, surligneur, pulse, fondu de sortie, logo, mêmes VIS
  et ICONS) ; police Inter embarquée dans `fonts/` ;
- encode la vidéo muette (H.264) puis MIXE automatiquement le sound design SFX (aucune
  musique, aucune voix) : plan généré depuis le JSON avec les timings exacts du lecteur,
  alignement par pic acoustique, sources SFXMint CC0 1.0 réelles + variantes DSP documentées ;
- exporte aussi la piste MP3 (pour CapCut) à côté de la vidéo ;
- contrôle qualité automatique (durée, LUFS, pic −6 dBFS, saturation, frames noires/figées)
  et écrit `quality-reports/motion-reels-epure/rapport_reel_<sujet>.json`.

Sorties : `video/cortex-business-<sujet>-9x16.mp4` (avec SFX),
`video/cortex-business-<sujet>-sfx.mp3`, plan `sons-<sujet>.json`, rapport JSON.

4. Alternative navigateur : ouvrir `motion-studio.html`, coller le JSON, exporter.

## Plan de fin obligatoire

La dernière scène de CHAQUE script est toujours la même CTA (validée par le propriétaire) :

```json
{"type":"cta","dur":6,"pulse":true,"title":"Le Cortex Business","siteLabel":"SITE WEB","url":"le-cortex-business.netlify.app","socialLabel":"INSTAGRAM","handle":"@le_cortex_business","badge":"IG"}
```

Règle inscrite dans le skill (v6, avec marque `CORTEX`/`BUSINESS` et accent `#9AE6DC` exacts) ; le validateur des scripts (`scripts/`) la contrôle automatiquement.

## Qualité animation & typo (v8)

- `quality-reports/motion-reels-epure/audit_typo.py` : audit automatique des scripts (rétrécissement excessif de texte, surligneur raté, chevauchement texte/visuel, débordements CTA). 0 problème = script prêt.
- Moteur v8 : easing `backC` (overshoot léger) sur icônes, pills, list, compare, label compteur ; croissance des barres décalée par barre (labels qui suivent) ; pop du highlight de grille ; point final animé sur les courbes ; transitions de scène avec fondu croisé 0,3 s + dérive verticale 34 px.
- Layout `center` avec visuel : icône au-dessus (y=600), bloc texte en dessous (y=1330) — zéro chevauchement.

## Représentations détaillées (v9)

- Icônes enrichies (16 principales) : détails secondaires, halos pâles, étincelles, pellicule pour `video`, étoile blanche dans `trophy`/`star`, rayons pour `bulb`, document derrière `search`, arcs de champ pour `magnet`…
- `vis_grid` dual-mode : `"mode":"serp"` (barre de recherche avec frappe progressive + curseur clignotant + 3 résultats dont un surligné avec badge « 1 ») ou `"mode":"table"` (en-tête foncé + cellules type tableur avec cellule surlignée).
- `vis_curve` : vrai graphique — axes fléchés, lignes de grille, aire pâle sous la courbe, points de données progressifs, point final + flèche montante turquoise.
- `vis_crowd` : personnages avec visages (yeux/sourire), sol, personnage principal avec bras levé + halo.
- `vis_bars` : axes fléchés + lignes de grille ; croissance toujours décalée par barre.
- Halo `pale2` derrière chaque icône `vis_icon`.

## v10 — bibliothèque étendue + 3D

- **63 icônes** (42 nouvelles) : globe, eyeoff, page, checklist, cursor, link, sitemap, robot, pin, compass, trend, ladder, flag, seed, pie, filter, funnel, sigma, fx, table, clipboard, gear, mouse, pen, medal, badge, coins, wallet, receipt, hourglass, stopwatch, camera, mic, film, headset, userplus, users, handshake, thumbsup, layers, orbit, branch.
- **12 nouveaux VIS 3D** (extrusion par faces ombrées `#1C2736`/`#2E3E55` côté navy, `#C4F2EB`/`#6FC9BC` côté accent) : `bars3d` (barres extrudées), `podium` (marches + vainqueur), `donut` (anneau % + légende), `timeline` (frise de jalons), `funnel` (entonnoir 3 étages), `rank` (classement où « Ton site » grimpe en 1er), `browser3d` (fenêtre navigateur extrudée), `phone` (smartphone + notifications), `ring` (jauge circulaire), `gauge` (compteur à aiguille), `network` (arbre de nœuds), `notif` (pile de notifications).
- **Entrées « flip » 3D** : `enter3d` — la carte s'ouvre en largeur (kx 0,15 → 1 avec overshoot) ; appliqué à `card`, `compare`, `curve`, grille SERP/tableur, `browser3d`, `phone`.
- **Audit de variété** : `quality-reports/motion-reels-epure/audit_variete.py` — alerte si un kind > 2 par vidéo (icônes tolérées jusqu'à 4 si toutes différentes), icône > 2, ou même kind sur 2 scènes consécutives.
- `audit_typo.py` étendu aux 12 nouveaux VIS (zones texte internes + bbox pour les chevauchements).
- Visuels redistribués dans les 9 pubs : zéro répétition par vidéo, chaque scène illustrée par la représentation la plus parlante.

## v11 — 101 icônes + représentations contextuelles

- **101 icônes** (38 nouvelles) : brain, calculator, database, server, cloud, wifi, monitor, laptop, key, map, code, refresh, download, upload, bookmark, tag, percent, cart, box, truck, gift, chart, dashboard, paperplane, scales, crown, eye, folder, trash, warning, info, question, quote, image, palette, scissors, play, puzzle.
- **6 nouveaux VIS** : `map` (carte + routes + pins, pin accent pulsé), `dashboard` (3 tuiles label/valeur/détail/mini-barres), `calendar30` (grille 5×4 cochée progressivement), `stairs` (escalier 3D + personnage qui grimpe + drapeau), `wave` (3 sinusoïdes animées déphasées), `chat` (bulles alternées avec avatars, dernière en accent).
- **Correctifs moteur** : `shapes()` accepte le format abrégé (dernier argument facultatif) et gère le type `ellipse` (ombres de pin/flag/coins/database désormais rendues) ; `parse_path` ne perd plus le point initial `M` de chaque sous-chemin (les remplissages « M + L » étaient amputés de leur premier sommet : triangle d'alerte, ailerons, étiquettes…).
- `audit_typo.py` étendu aux 6 nouveaux VIS (bboxes + zones internes) ; `balayage_anticrash.py` ajouté : toutes les scènes × fractions 0,45/0,92 + 3 fractions globales, avec garde pixels sur les bords et signatures de bord validées en baseline.
- Visuels v11 intégrés aux pubs : `map` (pub seo-3, recherche locale), `dashboard` (pub excel-1, pilotage budget/stock/ventes), `calendar30` (pub biz-1, plan 30 jours).

## Position dans le système

- Style cohérent avec la référence propriétaire : fond #FEFEFE, navy #0B121F, accent #9AE6DC, Inter, logo `CORTEX` + pilule `BUSINESS` en haut à gauche, 1080×1920 @30 i/s.
- Coordonné par `cortex-skill-orchestrator` (inventaire : `quality-history/skills_inventory.json`).
- Ne remplace ni Opus Motion Library ni les autres skills : le pipeline v7 est la voie de production « script JSON → vidéo finale » du système (rendu + son + QC en une commande).
- Bibliothèque de représentations : `bibliotheque-representations.json` (v1.1 validée : 36 formes, 80 situations, règles moteur vérifiées automatiquement).

## v12 — générateur v2 officiel (motion-studio-2.html)

- **Nouveau lecteur officiel** : `motion-studio-2.html` (version 2 fournie par l'utilisateur) — 1 512 icônes Phosphor embarquées, moteur son interne (musique + SFX générés par le lecteur), transitions `zoom`/`swipe`/`push`/`circle` en cycle automatique, `energy: dynamique|calme`.
- **Nouvelle spec** : `SKILL-v2.md` (le « SKILL 5 ») — limites de textes S≤30 / M≤24 / L≤18 / XL≤13 (1 XL max/scène, XL surligné), scènes 2,5-4 s, visuels `icon, grid, crowd, counter, bars, curve, slider, card, list, pills, compare, profile, orbit, flow, icons`.
- **9 scripts v2** : `scripts-v2/pub-{seo,biz,excel}-{1,2,3}.json` — narrations v11 remises aux nouvelles limites, visuels remappés sur le vocabulaire v2 (bars3d→bars, rank→curve/grid, map→icon map-pin+rings, dashboard→bars, calendar30→counter, browser3d→icon, notif→icons, ring→slider, timeline→flow), icônes 100 % Phosphor (`eyeoff→eye-slash`, `fx→math-operations`, `trend→chart-line-up`, `mouse→mouse-simple`…), `energy:"dynamique"` et `sound:{mood:"energique",music:false,sfx:true}` (musique coupée : règle « SFX uniquement »).
- **Validation** :
  - `quality-reports/motion-reels-epure/valider_scripts_v2.py` — vérifie chaque JSON contre le lecteur réel (types SC/VIS extraits du HTML, noms d'icônes dans le dict Phosphor + alias, limites de caractères, dur, variété ≥5 visuels, pas de consécutifs, tutoiement, pulse, CTA exacte). 9/9 VALIDE, 0 erreur.
  - `quality-reports/motion-reels-epure/test_lecteur_v2.js` — test headless Node : exécute le vrai lecteur (load + collectCues + render toutes les 0,25 s, comme le pré-contrôle du bouton « Appliquer le script ») sur les 9 scripts. 9/9 OK, zéro icône manquante.
  - `quality-reports/motion-reels-epure/construire_scripts_v2.py` — générateur des 9 JSON avec contrôle des longueurs à la construction.
- **CTA finale inchangée** (dernière scène identique à 100 % sur les 9 scripts) et logo CORTEX/BUSINESS géré par le lecteur (`CFG.brand`).
- Utilisation : ouvrir `motion-studio-2.html` → coller un JSON de `scripts-v2/` → « Appliquer le script » → « Exporter la vidéo ». Le lecteur génère lui-même les SFX (laisser la case SFX cochée, musique décochée).
- L'ancien lecteur `motion-studio.html` (v7) et le pipeline Python (`scripts/` + `construire_reel.py`) restent inchangés.

## v12.6 — spec v3 (SKILL-v3.md, voix off Tristan)

- **Nouvelle spec** : `SKILL-v3.md` (fournie par l'utilisateur) — elle remplace la v2 pour les prochains scripts : champ **`voix` obligatoire sur chaque scène** (compose et cta, 5-18 mots, total 40-90 mots, voix française « Tristan » générée par Motion Studio), `at` pour caler une ligne sur la voix, `anim` (float/pulse/swing/spin) sur les visuels icône, `shapes` pour dessiner une icône absente de la bibliothèque, visuel `profile`, consigne de sortie « Coller le script puis Créer ma vidéo ».
- Skill Mistral `motion-reels-epure` mis à jour vers cette version (v7 du skill) : c'est désormais la référence pour toute nouvelle vidéo.
- **Différence importante avec la règle précédente** : la v3 ajoute la voix Tristan générée par le lecteur ; la musique reste **interdite** (décision de l'utilisateur, v12.6.1) — `sound:{mood, music:false, sfx:true}` toujours. Les 9 scripts v2 de `scripts-v2/` restent en SFX uniquement (sans voix) ; les nouvelles vidéos suivent la v3 avec voix Tristan et sans musique.
- Les limites de textes, durées, visuels, icônes Phosphor et la CTA restent identiques à la v2.

## v12.7 — nouveau skill `pub-video-autonome`

- **Nouveau skill Mistral installé** : `pub-video-autonome` (v1, spec fournie par l'utilisateur, « SKILL 8 ») — copie du corpus : `pub-video-autonome/SKILL.md`.
- **Rôle** : toute demande de pub, vidéo, reel ou idée de contenu **même sans sujet** (« Fais-moi une pub » suffit) : il invente seul l'idée (ligne « Idée : cible · problème · format »), le scénario et livre un script JSON complet pour Motion Studio.
- **Fiche marque intégrée** : Le Cortex Business · le-cortex-business.netlify.app · @le_cortex_business — aucun prix, délai, chiffre, résultat, client ou témoignage non écrit dans la fiche ; les histoires sont des situations imaginées.
- **Moteur d'idées** : cibles × problèmes × formats (20 × 14 × 15 combinaisons de départ, listes extensibles) ; jamais la même combinaison, la même accroche ni deux formats identiques de suite dans une conversation ; pour plusieurs pubs, liste des idées puis un script à la fois (« suite »).
- **Son** : voix Tristan obligatoire + SFX, **AUCUNE musique** (`sound:{music:false,sfx:true}`), CTA finale avec nom/site/Instagram de la fiche marque — cohérent avec `motion-reels-epure` v8 et la règle v12.6.1.
- Répartition : `motion-reels-epure` (v8) reste la spec de référence quand l'utilisateur fournit le sujet/cadrage ; `pub-video-autonome` prend le relais quand il veut une pub entièrement inventée ; `cortex-advertising-intelligence` reste mobilisé en amont pour le périmètre (formations uniquement) et la bibliothèque créative.

## v12.11 — lecteur motion-studio-2.html mis à jour (version utilisateur 2026-12-12)

- **Remplacement du lecteur** `motion-studio-2.html` par la dernière version fournie par l'utilisateur (1 465 Ko, ex-`index 2.html` de son projet build/) : ajout du moteur de couches 3D (`layer()`, `getTransform`), texte en volume (`FX.slab`), icônes dessinées sur pool de canvas hors écran, renfort voix/SFX.
- **Compatibilité vérifiée** : les 70 scripts de `scripts-v2/` restent **VALIDE** au validateur (icônes et types de scènes identiques, `const PH={` et `PH_ALIAS` inchangés) et passent tous le **rendu de contrôle headless** (test_lecteur_v2.js, stub enrichi : dégradés + `getTransform`).
- `PROMPT-v4-400-icones-40-visuels.md` archivé ici : cahier des charges de la prochaine évolution du lecteur (400 icônes colorées, 40+ visuels, skill Mistral, caméra) — pas encore appliqué.

## v12.4 — rendu final des 9 pubs corrigées (voie Python)

- **Conversion v2 → moteur** : `quality-reports/motion-reels-epure/convertir_v2_moteur.py` traduit chaque JSON v2 (`scripts-v2/`) vers le vocabulaire du moteur Python (`scripts/pub-*.json`) : mapping des icônes Phosphor → noms v11 (`eye-slash`→`eyeoff`, `chart-line-up`→`trend`, `mouse-simple`→`mouse`, `rocket-launch`→`rocket`…), `flow`→`timeline`, `icons`→`notif`, suppression des champs `energy`/`sound`/`transition` (gérés par le pipeline). Les narrations corrigées en v12.1–v12.3 sont conservées à l'identique.
- **Rendu + QC 9/9 VALIDE** : `construire_reel.py` régénère les 18 livrables `video/cortex-business-pub-{seo,biz,excel}-{1,2,3}-9x16.mp4` + `-sfx.mp3` (SFX uniquement, aucune musique). Contrôles : frames, poses sonores, durée 28,6–34,6 s, pic -5,1 à -6,2 dBFS, LUFS -24,6 à -25,8.
- Les JSON v2 de `scripts-v2/` restent la référence source et fonctionnent dans `motion-studio-2.html` (SFX coché, Musique décochée) ; les scripts moteur de `scripts/` sont désormais synchronisés avec eux.

## v12.12 — étape 4 du prompt v4 : 42 nouveaux visuels + 400 icônes stylées + caméra

- **42 nouveaux visuels codés** (`VIS.<kind>`, dispatch automatique depuis SC.compose) : 8 blocs (checklist, funnel, kanban2, radar, table2, bars_h, waterfall, kpis) + 14 blocs métier (pricing, timeline2, map2, chat, calendar2, kanban, gauge, radial, donut, sparkline_kpi, invoice, profile2, reviews, scatter) + 20 graphiques (heatmap, bubbles, polar, stream, stack, pie, line2, area2, hist, box, violin, treemap, sankey, candle, gauge2, progress, badge, tier, ladder, matrix). Total lecteur : **54 kinds VIS** (12 existants + 42 nouveaux), aucune collision.
- **400 icônes stylées** : `ICONS_STYLE` (dict name → {cat, tint, anim, kw, duo?}) embarqué dans le lecteur ; teintes parmi 6 couleurs de la palette étendue (navy, coral, sun, teal, leaf, sky) ; **5 duos bicolores** (gift, palette, paint-bucket, paint-roller, confetti) ; helper `tone(c)` (cache, variantes light/dark/ink) ; comportements d'animation d'icônes via `window.__V4ANIMS` (**16 comportements** : float, pulse, swing, spin, bounce, shake, blink, flicker, rise, orbit, tick, wave, steam, sparkle, drip, grow), sélectionnés automatiquement par `actKind` quand l'icône a un champ `anim`.
- **Caméra réglable** : champ `camera:0..1` dans CFG (défaut 0,6) — intensité du mouvement caméra 3D (scale/rotation) et du zoom 2D ; `camera:0` = rendu totalement calme.
- **Anti-débordement** : helper `v4fit(txt, base, maxW, step, min)` — réduction automatique de la police jusqu'à tenir dans la largeur max ; appliqué aux kpis, sparkline_kpi, invoice, gauge/radial, donut (les valeurs énormes type 999 999 999 tiennent dans leur carte).
- **3 bugs du lecteur corrigés** : `partial(pts,p)` dessine sans rien renvoyer (usage corrigé dans `line`) ; `clamp(x)` n'accepte qu'un argument — bornes figées [0,1] (gauge/radial/stars corrigés avec Math.max/Math.min) ; double décalage `x` dans profile2.
- **Preuves** (`quality-reports/motion-reels-epure/preuves-v4/`) : planche-0.png → planche-5.png (les 42 visuels × 3 instants, grilles 7×3), planche-edges.png (18 cas limites : vide / max / énorme / zéro / négatif), verif-compteurs.png (radial, kpis, donut, reviews, sparkline, profile2). 126 captures, **0 erreur JS**, toutes validées par analyse d'image.
- **Non-régression** : `node test_lecteur_v2.js` → **70/70 VALIDE** après chaque re-patch.
- **Sources** (`v4-src/`) : viz2_part1/2/3.js (les 42 visuels), patch.py (les 11 injections anchors count==1 + sauvegarde auto), planche_visuels.js, planche_cas_limites.js.
- Sauvegarde avant patch : `bak/motion-studio-2.v12.11.html`.
- Reste à faire (étapes 2, 6, 7, 8 du prompt v4) : contact sheet des 400 icônes, check_script.py + SKILL-v4.md, preuves caméra 0/0,6/1, mesure perf <60 ms.
