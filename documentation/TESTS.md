# Tests réalisés (exécution réelle, vidéo promo-seo du 2025-12-09)

Chaque test ci-dessous a été exécuté pour de vrai ; les artefacts sont dans `quality-reports/promo-seo/`.

| # | Test | Résultat | Preuve |
|---|------|----------|--------|
| 1 | Dépôt ÍRIS intégralement récupéré | ✅ | `iris-original/` (moteur, skill, benchmark, licence MIT) |
| 2 | Moteur d'inspection original fonctionne | ✅ | `iris/medidas.json` + 4 planches sur la vraie vidéo (40,6 s, 1080×1920, 10 scènes, 0 coupe, 0 figement, 0 écran noir) |
| 3 | Mistral examine réellement les images | ✅ | révision multimodale des 4 planches + vérifications pleine résolution (`verif_*.png`) ; 3 faux positifs des vignettes écartés après vérification — `iris/revisao.json` note 9,0, validée par `review.valider()` |
| 4 | Serveur/API SFXMint fonctionne | ✅ | recherche structurée réelle (`library_fit: full`), rôles, sets, `GET /sounds/{slug}` |
| 5 | Recherches de bruitages | ✅ | `plan_sonore.json` : 19 événements → 13 slugs réels (whoosh, pop UI, chime…) avec acoustiques + licence |
| 6 | Préécoute | ✅ | page d'écoute réelle créée : `https://sfxmint.com/listen/652173b256` (l'humain y joue les MP3 et choisit) |
| 7 | Téléchargements autorisés | ⚠️ | sans clé : `429 download_limit` (tier=anon, limit=0) — comportement officiel, flux `connect` documenté ; avec clé gratuite : 3 sons/jour. Test complet de téléchargement à refaire avec la clé de l'utilisateur |
| 8 | Intégration des bruitages dans une vidéo | ✅ | 19 poses ffmpeg réelles, alignées par `peak_ms` mesuré sur les fichiers — `promo-seo-avec-sfx.mp4` (sons : les 4 vrais SFXMint WAV fournis dans le dépôt original, provenance conservée) |
| 9 | Synchronisation audio/vidéo | ✅ | `volumedetect` : énergie aux événements (−32,4 dB au whoosh 2,95 s, −50,2 dB au pop 0,45 s) vs silence réel entre eux (−91 dB) |
| 10 | Génération des rapports | ✅ | `etat.json`, `plan_sonore.json`, `validation_finale.md`, `revisao.md` |
| 11 | Mémoire des erreurs | ✅ | `.iris/historico.json` (leçon « confirmer les alertes de planches en pleine résolution ») + `quality-history/historique.json` (corrections avec champ `verifie`) |
| 12 | Processus complet sur une vidéo réelle | ✅ | étapes 2→8 enchaînées par l'orchestrateur, verdict **VALIDÉE** sans blocage |

## Fonctionnalités nécessitant encore une adaptation

- **Téléchargements SFXMint** : nécessitent la clé API gratuite de l'utilisateur (ou le connecteur MCP
  Studio). Le flux sans clé (429 → `connect_url`) est implémenté et documenté.
- **Régénération des scènes (adaptateur ComfyUI d'ÍRIS)** : conservé tel quel (`iris-original/iris/comfyui.py`),
  non branché — aucun générateur ComfyUI/Kling n'est présent dans l'environnement aujourd'hui. Le champ
  `refazer` de la révision ÍRIS est prêt à alimenter un tel branchement.
- **Préécoute intégrée à l'agent** : l'agent ne « entend » pas les fichiers ; la sélection humaine passe par
  la page d'écoute SFXMint (officielle) ou par l'acoustique mesurée (`peak_dbfs`, `centroid_hz`).

## Limites assumées

- La pré-sélection sonore du test utilise les 4 seuls fichiers SFXMint réels disponibles localement
  (`sfxmint-original/examples/remotion/originals/`, slugs et URL sources conservés) ; les 13 candidats réels
  trouvés par l'API remplaceront ces provisoires dès que la clé permet les téléchargements.
- L'inspection ÍRIS « narration » (Whisper) et « identité de voix » (librosa) restent optionnelles comme dans
  le projet original : inutiles ici (vidéos sans voix off, règle Cortex).
