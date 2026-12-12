# Skills auxiliaires — Cortex Business

Scripts d'audit réels exécutés par les skills Mistral correspondants.
Chaque skill du système Mistral référence ces scripts comme source de vérité ;
les assets des skills sont des lanceurs vers ces scripts (jamais de copie divergente).

| Script | Skill Mistral | Rôle |
|---|---|---|
| `text-typography-auditor/audit_textes.py` | `text-typography-auditor` | Cohérence script/écran, orthographe FR, zone de sécurité pixel |
| `continuity-supervisor/audit_continuite.py` | `continuity-supervisor` | Logo permanent, palette TSV, gabarit, transitions |

## Les 6 skills installés (système Mistral, tous version 1, private)

1. `iris-video-inspector` — moteur ÍRIS original (`iris-original/`) via `iris-mistral-adapter/` (check-env, inspect, révision multimodale, mémoire).
2. `sfxmint-sound-designer` — client SFXMint réel (`sfxmint-mistral-adapter/`) : recherche, événements, téléchargements, quotas CC0.
3. `opus-motion-library` — bibliothèque réelle clonée dans `/workspace/opus-motion-library` (MIT, 617 animations, CLI + MCP testés).
4. `motion-design-director` — direction du mouvement, grammaire validée du moteur `/workspace/cortex_motion/`.
5. `text-typography-auditor` — voir ci-dessus.
6. `continuity-supervisor` — voir ci-dessus.

Les 5 skills préexistants (cortex-motion-identity, caveman, animation-vocabulary, antislop, frontend-design) sont intacts.

## Compétences de référence externes (dépôts MIT clonés dans /workspace)

| Dépôt | Skills installés (système Mistral) | Usage Cortex |
|---|---|---|
| `iart-ai/motion-design-skills` | `motion-design-skills` | principes d'animation, DA, composition 9:16 |
| `greensock/gsap-skills` | `gsap-skills` | animations web réelles + grammaire de séquençage (transposée) |
| `iart-ai/data-animation-skills` | `data-animation-skills` | graphiques, compteurs, infographies |
| `iart-ai/kinetic-typography-skills` | `kinetic-typography-skills` | titres et textes animés |
| `remotion-dev/skills` | `remotion-agent-skills` | CONDITIONNEL (pipeline Remotion) + licence |

## Motion Reels épuré (skill 18, installé v4)

| Fichier | Rôle |
|---|---|
| `motion-reels-epure/motion-studio.html` | Lecteur canonical (copie conforme du fichier fourni par le propriétaire — ne pas modifier) |
| `motion-reels-epure/exemple-script.json` | Script d'exemple validé, prêt à coller dans le lecteur |

Skill Mistral `motion-reels-epure` (v6, private) : transforme tout sujet en script
JSON style motion épuré (9:16, fond blanc, navy, surlignage turquoise, icônes plates)
pour le lecteur `motion-studio.html` (appliquer le script → exporter la vidéo).
Procédure canonique du propriétaire conservée à l'identique ; section intégration
Cortex ajoutée (marque `CORTEX`/`BUSINESS` + `#0B121F`/`#9AE6DC` exactes de la référence,
plan de fin obligatoire : CTA exact `Le Cortex Business` / `le-cortex-business.netlify.app` /
`@le_cortex_business`). Ciblage orchestrateur :
mots-clés reel/short/épuré/motion-studio dans `orchestrator/selection.py`.

`cortex-skill-orchestrator` coordonne les 18 compétences : inventaire réel
(`mistral_mcp_list_skills`), sélecteur exécutable testé
(`skills-aux/orchestrator/selection.py`), mobilisation par phases (création) ou
ciblée (perfectionnement), contrôle final obligatoire (ÍRIS + typo + continuité).

## Rapports de référence (promo SEO v3)

- `../quality-reports/promo-seo/rapport_textes.json` — VALIDÉ (24/24 textes, 0 doute, 0 hors zone)
- `../quality-reports/promo-seo/rapport_continuite.json` — VALIDÉ (81 frames, logo présent partout, 0 dérive majeure)

## Limites documentées

- Rendu Remotion d'Opus bloqué dans le bac à sable (libnspr4.so absente, pas de root) — CLI/MCP/recherche opérationnels.
- Téléchargements SFXMint : 3/jour et 10/mois avec clé gratuite (sfxmint.com/dashboard/keys) ; sans clé, 429 après quota — variantes DSP documentées des WAV réels CC0 utilisées à la place.
