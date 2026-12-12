# Utilisation

Tout se pilote depuis la racine du dépôt avec
`export PYTHONPATH=iris-mistral-adapter:sfxmint-mistral-adapter:quality-control-orchestrator`.

## Cycle complet (orchestrateur, 8 étapes)

```python
from pathlib import Path
from orchestrator.orchestrateur import Orchestrateur

o = Orchestrateur(Path("video.mp4"), "nom-video")

# ÉTAPE 2 — inspection ÍRIS (moteur original) + brief de révision pour l'agent
res = o.inspecter(Path("quality-reports/roteiro-mon-video.json"))
# -> l'agent Mistral lit RÉELLEMENT les planches (quality-reports/nom-video/iris/folha_*.jpg)
#    et écrit iris/revisao.json au format ÍRIS ; puis :
o.enregistrer_revision()            # valide le format + met à jour la mémoire

# ÉTAPE 3 — sound design SFXMint (recherche réelle + plan à faire valider)
plan = o.sound_design(Path("quality-reports/roteiro-mon-video.json"))
o.page_ecoute()                     # page d'écoute réelle à donner à l'humain

# ÉTAPES 4-5 — mixage + inspection audio + contrôle A/V
o.mixer(Path("quality-reports/roteiro-mon-video.json"), fichiers={"slug": Path("son.wav")})

# ÉTAPES 6-7 — correction ciblée + ré-inspection complète
o.corriger_et_reinspecter(["correction appliquée à la scène 3"], roteiro)

# ÉTAPE 8 — validation finale (rapport + verdict)
o.valider()
```

## ÍRIS seul (adaptateur)

```bash
python3 -m iris_mistral.cli inspect video.mp4 --roteiro roteiro.json --sortie .iris/video
python3 -m iris_mistral.cli brief   .iris/video     # le brief à donner à l'agent (révision multimodale)
python3 -m iris_mistral.cli validate .iris/video    # valide revisao.json + génère revisao.md
python3 -m iris_mistral.cli lecons                  # mémoire ÍRIS + erreurs récurrentes
```

## SFXMint seul (client de la vraie API)

```bash
python3 -m sfxmint_mistral.cli search "whoosh transition" --limit 5
python3 -m sfxmint_mistral.cli event transition        # candidats pour un type d'événement Cortex
python3 -m sfxmint_mistral.cli role notification        # son par rôle (clic, notification, succès…)
python3 -m sfxmint_mistral.cli sets                     # packs réels (video-editing, ui-crisp…)
python3 -m sfxmint_mistral.cli sound <slug>             # métadonnées + acoustiques + licence
python3 -m sfxmint_mistral.cli listen plan_sonore.json  # page d'écoute pour l'humain
python3 -m sfxmint_mistral.cli download <slug> --dest sons --format wav
python3 -m sfxmint_mistral.cli connect <connect_id>     # clé après connexion du compte
```

## Règles de sound design Cortex (appliquées par `sound_design.py`)

- Uniquement des sound effects SFXMint — jamais de musique, jamais de voix.
- Sons alignés sur l'événement visuel via `acoustics.peak_ms` (départ = t événement − pic).
- Variété : rotation parmi les candidats, jamais le même slug deux fois de suite, alerte au-delà de 3 usages.
- Pas de son agressif (pic ≤ −1 dBFS exigé), volumes équilibrés, silences respectés.
- Son manquant → signalé (`SON_MANQUANT`), jamais remplacé par un son inventé ou synthétisé.

## Script (roteiro)

`quality-reports/roteiro-promo-seo.json` montre le format : `cenas` avec `inicio_s`/`fim_s` (temps EXACTS de
la génération — même source que l'animation) et `evenements_sonores` `[{"t_s", "type", "description"}]`.
Types connus : `transition`, `apparition`, `disparition`, `glissement`, `validation`, `notification`, `clic`,
`impact`, `chargement`, `technologique`, `ambiance` (liste extensible dans `sound_design.EVENTS`).
