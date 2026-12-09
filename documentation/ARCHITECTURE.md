# Architecture technique

```
cortex-business/
├── iris-original/                     # dépôt ÍRIS ORIGINAL (MIT), inchangé
│   ├── iris/{__main__.py, comfyui.py} # CLI original + adaptateur ComfyUI original
│   └── skills/revisar-video/          # skill originale : moteur, critères, exemples
├── iris-mistral-adapter/              # SEULE adaptation : l'agent qui lit les planches
│   └── iris_mistral/
│       ├── environ.py                 #   ffmpeg/ffprobe réels sur le PATH (static-ffmpeg)
│       ├── inspect.py                 #   exécute le moteur ORIGINAL en sous-processus
│       ├── review.py                  #   brief multimodal + validation du format ÍRIS
│       └── memory.py                  #   .iris/historico.json (format original) + historique commun
├── sfxmint-original/                  # dépôt SFXMint ORIGINAL, inchangé
├── sfxmint-mistral-adapter/           # client de la VRAIE API sfxmint.com
│   └── sfxmint_mistral/
│       ├── client.py                  #   search/roles/sets/sound + écoute + download + quotas + cache
│       ├── sound_design.py            #   règles Cortex + rotation des candidats
│       └── cli.py
├── quality-control-orchestrator/
│   └── orchestrator/
│       ├── orchestrator.py            # machine à états des 8 étapes (etat.json)
│       ├── events.py                  # carte des événements visuels (roteiro + mesures ÍRIS)
│       ├── mix.py                     # mixage ffmpeg (alignement peak_ms, gains, mesures)
│       └── audio_check.py             # étape 4 (audio ÍRIS) + étape 5 (A/V, superpositions, répétitions)
├── quality-reports/<video>/           # état, medidas, folhas, revisao, plan_sonore, mix, validation
└── quality-history/                   # historique commun, quotas, cache SFXMint
```

## Flux de données

1. **Génération** (générateur existant de l'environnement) → `video.mp4` + `roteiro.json`
   (scènes aux temps exacts du générateur — même constante que l'animation).
2. **ÍRIS étape 2** : `inspecionar.py` (original) mesure le fichier (durée, résolution, scènes, coupes,
   figements, écrans noirs, luminosité/saturation, audio : LUFS, pics, silences, sauts) et produit les
   planches de contact. L'agent Mistral lit chaque planche (multimodal) + `criterios.md` et remplit
   `revisao.json`, validé par `review.valider()` avant tout usage.
3. **SFXMint étape 3** : la carte d'événements (temps du roteiro + détections ÍRIS) est envoyée à la vraie
   API ; les candidats réels (slug, acoustiques, licence, URL) forment le plan sonore ; la page d'écoute
   permet à l'humain de choisir.
4. **Mixage étapes 4-5** : chaque fichier est posé à `t − peak_ms` (alignement officiel SFXMint), les
   contrôles audio tournent via le moteur ÍRIS (sur le rendu mixé), et le contrôle A/V rapproche chaque son
   posé d'un événement visuel à ±150 ms, avec détection des superpositions et répétitions.
5. **Correction étape 6** : uniquement les éléments défectueux listés ; **ré-inspection étape 7** complète ;
   **validation étape 8** : verdict explicite, rapport signé `validation_finale.md`.
6. **Mémoire** : leçons ÍRIS (`.iris/historico.json`) + historique commun (`quality-history/historique.json`)
   consulté avant chaque génération ; aucune correction n'est marquée réussie sans `verifie` pointant vers
   le contrôle qui le prouve.

## Garanties de conformité aux projets originaux

- Aucun fichier d'ÍRIS n'est modifié ; l'adaptateur appelle le moteur en sous-processus.
- Aucun son n'est fabriqué : seules les URL renvoyées par l'API SFXMint sont utilisées, telles quelles.
- Licences conservées : `iris-original/LICENSE` (MIT), `sfxmint-original/LICENSE` + CC0 par son
  (meta JSON avec sha256 à chaque téléchargement).
- Les quotas API sont suivis localement et le cache évite toute consommation inutile.
