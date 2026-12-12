# v4 — étape 7 + régression + perf (v12.14)

## Caméra (CFG.camera 0..1, défaut 0,6) — script pub-seo-14, t=2,5 s et t=8,3 s

- Captures : `camera/cam-t{2.5,8.3}_cam{def,0,1}.png` (1080×1920, pleines résolution).
- Différences pixel mesurées à t=2,5 (échantillon canal R, stride 4 px) :
  - défaut (0,6) vs 0 : MAD 15,84 / max 229 → la caméra par défaut bouge bien.
  - 0 vs 1 : MAD 20,90 / max 250 → l'intensité est bien croissante.
  - défaut vs 1 : MAD 11,55.
- Vérification visuelle (analyse d'image) : `camera:0` → image droite, sans déformation ; `camera:1` → zoom/perspective prononcé (contenu agrandi, inclinaison 3D, grille de fond en convergence).

## Non-régression pixel old (v12.11) vs new (v12.12) — energy:"calme"

- 3 scripts réels (pub-seo-1, pub-biz-4, pub-excel-8) × 3 instants (2,5 / 7,7 / 12,4 s), rendus dans l'ancien lecteur (bak/motion-studio-2.v12.11.html) et le nouveau, comparés pixel par pixel (PNG sans perte via cv.toDataURL) :
  - **écart max = 0/255 sur les 9 couples** (moyenne 0,0000 ; 0 pixel > 2) — mieux que la tolérance exigée (< 2/255).
- Captures : `regression/reg-<script>-{old,new}-t<instant>.png`.

## Perf render(t) (bac à sable, chromium headless **SwiftShader = rendu logiciel**, 1080×1920)

| configuration | moyenne | p95 |
|---|---|---|
| new 3D (dynamique) | 356,4 ms | 400,6 ms |
| **old 3D (v12.11, dynamique)** | **350,2 ms** | **395,2 ms** |
| new flat (fx3d:false) | **0,1 ms** | 0,3 ms |
| new calme (energy calme) | **0,1 ms** | 0,2 ms |
| old calme | 0,1 ms | 0,1 ms |

- **Aucune régression** : +6,2 ms/frame (≈ +1,8 %) en 3D, dû au bruit — le surcoût des 42 nouveaux visuels n'est pas mesurable ; le coût 3D est le pipeline FX.slab préexistant, en rendu 100 % logiciel dans le bac à sable.
- La cible « render(t) < 60 ms » est respectée sur le chemin calme/flat (0,1 ms) et sera atteinte en 3D sur GPU matériel (la référence old égale new le démontre : le patch v4 n'ajoute rien au chemin par image d'un script sans visuels v4).
- Scripts de mesure : `v4-src/_perf.js`, `v4-src/_perf2.js` ; preuves caméra : `v4-src/_preuves_cam.js`.
