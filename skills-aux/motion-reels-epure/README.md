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
2. Le JSON est livré à l'utilisateur (ou enregistré ici : `scripts/<sujet>.json`).
3. L'utilisateur ouvre `motion-studio.html` dans son navigateur, colle le JSON, applique, exporte la vidéo.

## Plan de fin obligatoire

La dernière scène de CHAQUE script est toujours la même CTA (validée par le propriétaire) :

```json
{"type":"cta","dur":6,"pulse":true,"title":"Le Cortex Business","siteLabel":"SITE WEB","url":"le-cortex-business.netlify.app","socialLabel":"INSTAGRAM","handle":"@le_cortex_business","badge":"IG"}
```

Règle inscrite dans le skill (v6, avec marque `CORTEX`/`BUSINESS` et accent `#9AE6DC` exacts) ; le validateur des scripts (`scripts/`) la contrôle automatiquement.

## Position dans le système

- Style cohérent avec la référence propriétaire : fond #FEFEFE, navy #0B121F, accent #9AE6DC, Inter, logo `CORTEX` + pilule `BUSINESS` en haut à gauche, 1080×1920 @30 i/s.
- Coordonné par `cortex-skill-orchestrator` (inventaire : `quality-history/skills_inventory.json`).
- Ne remplace ni le moteur PIL (`/workspace/cortex_motion*/`) ni Opus Motion Library : c'est une voie de production alternative « script JSON → lecteur navigateur ».
