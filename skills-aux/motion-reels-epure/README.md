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
