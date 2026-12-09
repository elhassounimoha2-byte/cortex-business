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

## Rapports de référence (promo SEO v3)

- `../quality-reports/promo-seo/rapport_textes.json` — VALIDÉ (24/24 textes, 0 doute, 0 hors zone)
- `../quality-reports/promo-seo/rapport_continuite.json` — VALIDÉ (81 frames, logo présent partout, 0 dérive majeure)

## Limites documentées

- Rendu Remotion d'Opus bloqué dans le bac à sable (libnspr4.so absente, pas de root) — CLI/MCP/recherche opérationnels.
- Téléchargements SFXMint : 3/jour et 10/mois avec clé gratuite (sfxmint.com/dashboard/keys) ; sans clé, 429 après quota — variantes DSP documentées des WAV réels CC0 utilisées à la place.
