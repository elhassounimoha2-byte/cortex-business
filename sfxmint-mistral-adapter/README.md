# SFXMint — intégration Mistral

Client de la **vraie** API SFXMint (`https://sfxmint.com`) — aucune bibliothèque fictive, aucun son
synthétique de remplacement, aucune URL inventée.

- `client.py` : recherche en langage naturel (`response=structured`), rôles, packs (sets), fiches son
  (acoustiques mesurées, licence CC0, sha256), pages d'écoute réelles, téléchargements WAV/MP3 avec
  `Authorization: Bearer` (clé gratuite), flux `429 → connect_url → check_connect`, compteur de quotas et
  cache quotidien (`quality-history/`).
- `sound_design.py` : règles Cortex (que des SFX, pas de musique/voix, pas de son agressif, rotation des
  candidats pour éviter les répétitions, silences respectés) et signalement explicite des sons manquants.

```bash
export PYTHONPATH=.:../iris-mistral-adapter:../quality-control-orchestrator
python3 -m sfxmint_mistral.cli search "whoosh transition" --limit 5
python3 -m sfxmint_mistral.cli event validation      # candidats réels pour un type d'événement
python3 -m sfxmint_mistral.cli download <slug> --dest sons --format wav
python3 -m sfxmint_mistral.cli connect <connect_id>  # après connexion du compte (clé gratuite)
```

Limites officielles respectées : 20 requêtes/jour sans clé (100 avec clé), 3 téléchargements/jour et
10/mois via API. Les sons restent CC0 1.0 ; chaque fichier téléchargé est accompagné d'un `.meta.json`
(URL source, licence, sha256, acoustiques).
