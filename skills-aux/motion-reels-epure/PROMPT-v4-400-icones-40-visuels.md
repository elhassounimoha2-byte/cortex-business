# PROMPT À DONNER À L'IA DE CODE (Claude Code, Codex…)

Copie tout ce qui suit, sous cette ligne, dans l'IA. Donne-lui aussi le dossier du projet (`build/`).

---

## 0. RÔLE ET RÈGLES DU PROJET

Tu es développeur motion design senior (canvas 2D, WebGL, JavaScript sans dépendance). Tu travailles sur **Motion Studio**, un générateur de vidéos verticales (1080×1920, 30 images/s) qui tient dans UN SEUL fichier HTML. Un LLM (Mistral) écrit seulement un script JSON, Motion Studio dessine les animations, ajoute la voix et exporte la vidéo.

Règles absolues :
- Aucune dépendance externe, aucun appel réseau, aucune police à télécharger. Tout est embarqué dans le HTML final.
- Le rendu est **déterministe** : `render(t)` doit donner la même image pour le même `t`. Interdit : `Math.random()`, `Date.now()`, état qui persiste entre deux images. Utilise `rnd(n)` (déjà présent) pour l'aléatoire stable.
- Ne casse rien d'existant : les scripts JSON actuels doivent rendre pareil. Toute nouveauté est facultative et a un repli quand `DYN` est faux (`energy:"calme"`) ou quand WebGL manque (`FX` nul).
- Style de marque : fond `#FEFEFE`, marine `#0B121F`, turquoise `#9AE6DC`, police Inter, logo en haut à gauche. Les icônes et graphiques ont le droit d'être colorés (voir la palette plus bas), le reste garde le style épuré.
- Tout texte visible est en français.

## 1. ARCHITECTURE ACTUELLE (à lire avant de coder)

`build.py` assemble `skill/motion-studio.html` en concaténant, dans cet ordre : `engine.js`, `motion.js`, `viz.js`, `fx3d.js`, `cam3d.js`, `sound.js`, `voice.js`, `export.js`, `ui.js`. Le résultat est aussi mis en zip (`web/motion-studio-site.zip`).

- `engine.js` : canvas `cv`, contexte `g` (déclaré avec `let`, il est permuté pour dessiner hors écran), constantes `W=1080,H=1920,FPS=30`, helpers `box`, `text`, `enter`, `rr`, `circ`, `outC`, `clamp`, `mix`, scènes historiques `SC.*`, système `compose` (`SC.compose`) et registre de visuels **`VIS`** (`VIS.icon`, `grid`, `crowd`, `counter`, `bars`, `curve`, `slider`, `card`, `list`, `pills`, `compare`, `profile`).
- `motion.js` : 1 512 icônes Phosphor duotone. `PH[nom]=[chemin_fond, chemin_trait]` (viennent de `icons.json`), `phName()` gère les alias, `phosphor(nom,draw)` dessine l'icône, `DRAW` (0→1) trace l'icône. Aussi `liveIcon`, `VIS.orbit`, `VIS.flow`, `VIS.icons`, transitions, `decor`, `collectCues()` (liste des bruitages déduite de ce qui apparaît à l'écran, via `cue(at,kind)`).
- `viz.js` : tableaux et graphiques animés actuels (`list`, `icons`, `bars`, `curve`, `slider`, `compare`, `pills`, `counter`), avec les constantes de couleur `GREEN/RED/BLUE/GOLD`, `rgbaS`, `vgrad`, `partial`, `confetti`. Modèle à suivre pour tout nouveau visuel : sauvegarde l'ancien (`const xOld=VIS.x`), repli `if(!DYN)return xOld(l,v)`.
- `fx3d.js` : WebGL `FX.slab(...)` (objet épais en perspective), `layer()`, couleurs d'icônes (`C`, `RULES`, `iconRGB`, `phosphor` recoloré), actions propres aux icônes (`ACTS`, `actKind`), surcharge 3D de `text`, `box`, `decor`, `VIS.*` (chaque visuel hors `icon/counter/profile` est posé sur un panneau incliné).
- `cam3d.js` : caméra, fond en parallaxe avec sol en perspective, transitions en volume (cube, porte, retournement, zoom, push), nouveau `render(t)`.
- `ui.js`, `export.js`, `voice.js`, `sound.js` : interface, montage image par image (`.mov`), voix Tristan, bruitages. N'y touche pas sauf nécessité.
- `SKILL.md` : le skill de Mistral (format JSON, limites de caractères, tableau des visuels, liste d'icônes). Il doit rester synchronisé avec le moteur. Copie dans `web/SKILL.md`.

Tests existants à réutiliser : Playwright + Chromium (`--use-gl=swiftshader --enable-unsafe-swiftshader`). Principe : ouvrir `skill/motion-studio.html`, remplir `#json`, cliquer `#apply`, appeler `render(t)` puis `cv.toDataURL()`. Le clic `#apply` peut durer plus de 30 s (calcul du son) : mets `timeout=300000`.

## 2. OBJECTIF A : 400 ICÔNES CHOISIES, AVEC LEURS COULEURS PRÉCISES

### 2.1 Palette fermée (6 teintes maximum, jamais d'autres)
Chaque teinte a 4 tons dérivés par une fonction unique `tone(hex)` qui renvoie `{light, base, dark, ink}` (`light` = base mélangé à 35 % de blanc, `dark` = base à 78 % de luminosité, `ink` = base à 26 %).

| Jeton | Hex de base | Sens |
|---|---|---|
| `teal` | `#12B5A4` | marque, positif, neutre par défaut, communication, technologie |
| `coral` | `#FF5C48` | passion, énergie, danger, urgence, nourriture chaude |
| `sun` | `#FFBE1E` | valeur, récompense, idée, argent, lumière |
| `navy` | `#223458` | sérieux, temps, sécurité, logos, outils |
| `leaf` | `#2FBF71` | nature, santé, croissance (réservé à cette catégorie) |
| `sky` | `#4DA3FF` | eau, ciel, voyage, air (réservé à cette catégorie) |

Règles :
1. Le **sens passe avant la ressemblance** (une horloge est marine, jamais bleu vif ; un cœur est corail ; un trophée est soleil).
2. Une icône = **une seule teinte dominante** (dégradé `light→dark` de cette teinte) et le trait en `ink` de la même teinte. Pas de multicolore, sauf pour les 3 exceptions ci-dessous.
3. Exceptions autorisées (maximum 20 icônes, listées dans le fichier de style avec `"duo":[teinte1,teinte2]`) : drapeaux, arc-en-ciel, ballon, cadeau, feux tricolores, palette de peintre.
4. Deux icônes de sens voisin ont la **même** teinte (toutes les icônes d'argent sont `sun`, toutes les icônes de santé `leaf`, etc.). Pas de teinte « au hasard » : supprime toute coloration par hachage du nom.
5. Contraste : le trait `ink` doit avoir un rapport de contraste ≥ 4,5 contre le fond de l'icône (vérifie par calcul, pas à l'œil).

### 2.2 Fichier de style : `icons_style.json`
Pour chacune des 400 icônes :
```json
"fork-knife": {"cat":"food","tint":"coral","anim":"steam","kw":["restaurant","menu","repas"]}
```
- `tint` : un jeton de la palette. `duo` seulement pour les exceptions.
- `anim` : un des comportements de la section 2.4.
- `kw` : 2 à 4 mots-clés français, pour que le LLM trouve l'icône par le sens.
Le moteur lit ce fichier (injecté par `build.py` dans le HTML) à la place des règles `RULES` actuelles. Les icônes absentes du fichier gardent le repli `teal` + `float`.

### 2.3 Les 400 icônes (utilise exactement les noms Phosphor présents dans `icons.json`)
Répartition imposée (vérifie chaque nom : il doit exister dans `PH` après `phName`, sinon choisis-en un autre) :
business 30 · finance 30 · réseaux et médias 30 · personnes 20 · technologie 35 · temps et statut 20 · santé et sport 30 · nourriture et boissons 30 · immobilier et bâtiments 20 · voyage et transport 25 · commerce 25 · éducation 20 · nature et météo 25 · création et arts 20 · sécurité 15 · communication 25.
Choisis les icônes les plus utiles pour des pubs de petits commerces et de services (coiffeur, restaurant, coach, artisan, agence, boutique, e-commerce, immobilier, formation, santé). Pas de doublons visuels (une seule icône par idée). Écris la liste finale dans `icons_style.json` ET dans le skill (section 4).

### 2.4 Bibliothèque de comportements (`anim`)
Crée au moins **16 comportements** réutilisables, chacun une fonction déterministe `{mv(t):{dy,rz,k}, fx(t,c)}` branchée sur le système `ACTS` existant (`fx3d.js`) : `float`, `pulse` (battement), `swing` (balancier), `spin`, `bounce`, `shake`, `blink`, `flicker`, `rise` (particules qui montent), `orbit` (satellites), `tick` (compte à rebours), `wave` (ondes), `steam` (vapeur), `sparkle`, `drip`, `grow` (pousse). Garde les actions spéciales actuelles (fusée, cœur, cloche, argent, ampoule, éclair, trophée, horloge, validation, feu, mégaphone, courbe). Les particules utilisent uniquement les tons de la teinte de l'icône (+ blanc). Aucune action ne dépasse 6 % de la surface de l'écran en dehors de l'icône.

### 2.5 Planche de contrôle (obligatoire)
Script `contact_sheet.py` : rend les 400 icônes en grille (20 par ligne, nom dessous, groupées par catégorie) sur fond blanc et sur fond marine, à deux instants (`t=0,25` trait en cours et `t=1,5` final). Vérifie visuellement et par code : teinte unique, contraste, aucune icône vide ou coupée.

## 3. OBJECTIF B : DES DIZAINES DE TABLEAUX ET DE GRAPHIQUES

Ajoute **au moins 40 visuels** dans `VIS`, dans un nouveau fichier `viz2.js` (inséré dans `build.py` juste après `viz.js`). Chacun : entrée animée en 3D (via le panneau incliné de `fx3d.js`), comptage ou tracé progressif, sortie propre, repli `!DYN`, limites de caractères, données **fournies par le script** (jamais de chiffre inventé par le moteur, sauf rapport calculé à partir des données comme `×2,5`).

**Tableaux et blocs (22) :** `table2` (comparaison à 2 colonnes avec ✓/✗), `pricing` (3 offres, une mise en avant), `matrix` (fonctionnalités × offres), `checklist`, `timeline` (frise verticale), `roadmap` (parcours avec étapes numérotées), `ranking` (classement qui se réordonne), `podium` (1er, 2e, 3e), `kpis` (4 cartes de chiffres), `dashboard` (3 mini-graphiques + 1 chiffre), `calendar` (mois avec jours cochés), `kanban` (3 colonnes, cartes qui glissent), `invoice` (facture, total qui compte), `menu` (carte de restaurant), `reviews` (avis avec étoiles qui se remplissent), `chat` (bulles de conversation), `notifications` (pile de notifications), `phone` (téléphone avec fil de publications), `profile2` (profil réseau + statistiques), `testimonial` (citation fournie), `swot` (4 cadrans), `proscons` (deux colonnes).

**Graphiques (20) :** `bars_h` (barres horizontales), `bars_group` (groupées), `bars_stack` (empilées), `line` (1 courbe), `line_multi` (jusqu'à 3 courbes), `area`, `pie`, `donut` (avec chiffre au centre), `gauge` (demi-cercle), `radial` (anneaux concentriques), `radar`, `scatter`, `bubble`, `waterfall`, `funnel` (entonnoir), `pyramid`, `venn` (2-3 cercles), `cycle` (flèches circulaires), `heatmap`, `sparkline_kpi` (chiffre + mini-courbe).

Pour chaque visuel écris : le format JSON exact, les limites (nombre d'éléments, caractères par ligne), la règle de couleur (positif `teal`, négatif `coral`, mise en avant `sun`, neutre `navy`/gris, jamais plus de 3 teintes dans un même visuel), l'animation d'entrée (durée 0,4 à 1,2 s), l'animation d'attente (mouvement léger permanent, jamais d'image figée) et l'animation de mise en valeur (confettis, brillance, pulsation). Les valeurs affichées utilisent `fmt()` (espace fine français, virgule décimale).

Qualité attendue (« wow ») : ombres portées teintées, dégradés, reflets qui balaient, ressorts à dépassement (`outB`), apparition décalée élément par élément, tracé progressif des lignes, compteurs qui roulent. Chaque visuel doit être lisible en 1,5 s, dans la zone sûre TikTok : texte important entre y=250 et y=1500, rien de crucial dans les 15 % du bas ni sur les 120 px de droite.

## 4. OBJECTIF C : MISE À JOUR DU SKILL MISTRAL (`SKILL.md`)
- Remplace la liste d'icônes par les **400 noms**, groupés par catégorie, avec un mot-clé français par icône ou par petit groupe. Consigne : « choisis l'icône dont le sens est le plus précis ; ne nomme jamais une icône hors liste ».
- Ajoute le tableau des 40+ visuels : situation à illustrer → format JSON → limites. Un exemple valide par visuel dans un fichier `exemples_visuels.json`.
- Garde les règles existantes : champ `voix` par scène, `"sound":{"music":false,"sfx":true}`, interdiction de fabriquer la vidéo, tutoiement cohérent, aucun chiffre inventé.
- Fournis `check_script.py` : valide un script JSON (noms d'icônes, limites de caractères, champs obligatoires, visuels inconnus) et affiche des erreurs lisibles en français. Le skill dit à Mistral de relire sa sortie selon cette liste.
- Taille du `SKILL.md` : reste sous 30 000 caractères ; si ça dépasse, déplace le catalogue d'icônes dans un second fichier `ICONES.md` et dis-le clairement.

## 5. OBJECTIF D : CAMÉRA (petits bugs à corriger)
La caméra de `cam3d.js` provoque de petits défauts. Diagnostique chaque cas avec des images avant/après, puis corrige. Pistes à vérifier : flou de ré-échantillonnage quand le calque est incliné (active `gl.generateMipmap` ou limite l'inclinaison), bords du fond qui apparaissent (marge de `face(BGc,…)`), saccade du « coup de caméra » du début de scène (`kick`), tremblement `rz` trop fort, texte du premier plan qui vibre, transitions en cube dont l'image entrante démarre vide. Ajoute dans le JSON un réglage `"camera":0..1` (défaut 0,6) qui multiplie tous les mouvements de caméra ; `0` désactive la caméra sans désactiver le reste.

## 6. CONTRAINTES DE PERFORMANCE
- Rendu d'une image : viser moins de 60 ms sur un iPhone récent. Mesure le temps de `render(t)` sur 100 images dans Chromium et garde le chiffre ; ne le dégrade pas de plus de 25 % par rapport à aujourd'hui.
- Réutilise les toiles hors écran (pas de création de canvas par image), mets en cache les `Path2D`, les dégradés fixes et les mesures de texte.
- Le montage image par image (`export.js`) ne doit pas changer.

## 7. CRITÈRES D'ACCEPTATION (tu ne dis « terminé » que si tout est vrai)
1. `python3 build.py` réussit ; le HTML reste autonome (aucune URL externe) ; le zip se génère.
2. `contact_sheet.py` montre 400 icônes, une teinte chacune, aucune hors palette (test automatique qui lit les pixels dominants et compare à la palette).
3. Les 40+ visuels rendent sans erreur console, à 3 instants chacun, avec leurs limites poussées au maximum (texte le plus long, 4 éléments, 0 élément, valeur 0, valeur énorme). Fournis une planche d'images.
4. Les anciens scripts (`showcase.json`, `default.json`) donnent des images presque identiques en mode `calme` (écart moyen < 2/255).
5. Un script de 8 scènes mélangeant les nouveaux visuels s'exporte en `.mov` lisible (`ffprobe` sans erreur, `ffmpeg -v error -i … -f null -` sans message).
6. `check_script.py` rejette un nom d'icône inventé, un texte trop long, un visuel inconnu.
7. `SKILL.md` et `web/SKILL.md` sont identiques, à jour, et un script JSON écrit en suivant seulement le skill passe `check_script.py`.
8. Tu fournis un court compte rendu : ce qui marche, ce qui n'a pas pu être testé (iPhone, vraie carte graphique, voix Tristan réelle), et les temps de rendu mesurés.

## 8. MÉTHODE
Travaille par étapes et montre une preuve visuelle à chaque étape : (1) palette et fichier de style, (2) planche des 400 icônes, (3) comportements d'animation, (4) 10 premiers visuels, (5) les 30 suivants, (6) skill et validateur, (7) correctifs caméra, (8) tests finaux. Sauvegarde les fichiers modifiés dans un dossier `bak/` avant chaque étape. N'invente jamais de résultat de test : si tu ne peux pas vérifier quelque chose, écris-le.
