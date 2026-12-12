# CORTEX VIDEO QUALITY SYSTEM

Système professionnel de **génération → inspection → sound design → correction → validation** de vidéos,
construit autour de deux projets open source **originaux**, adaptés à l'environnement Mistral sans les
reconstruire ni les simplifier.

```
générer  →  ÍRIS (inspection)  →  SFXMint (sound design)  →  contrôles audio + A/V
        →  corriger seulement ce qui est défectueux  →  ré-inspecter  →  valider
```

## Composants

| Dossier | Rôle | Origine |
|---|---|---|
| `iris-original/` | Moteur d'inspection vidéo (mesures ffmpeg, planches de contact, mémoire) — **inchangé** | [HiveControlAgents/iris](https://github.com/HiveControlAgents/iris), MIT |
| `iris-mistral-adapter/` | Adaptateur : environnement ffmpeg/ffprobe, appel du moteur original, brief de révision multimodale pour l'agent, validation du format ÍRIS, mémoire | écrit pour Mistral |
| `sfxmint-original/` | Projet SFXMint original (skill, plugins, exemples) — **inchangé** | [sfxmint/sfxmint-mcp](https://github.com/sfxmint/sfxmint-mcp) |
| `sfxmint-mistral-adapter/` | Client de la **vraie** API SFXMint : recherche, rôles, sets, page d'écoute, téléchargements, quotas, règles de sound design Cortex | écrit pour Mistral |
| `quality-control-orchestrator/` | Orchestrateur des 8 étapes (état, événements, mixage ffmpeg, contrôles audio et A/V, validation) | écrit pour Mistral |
| `quality-reports/` | Rapports réels (inspection ÍRIS, plan sonore, mix, validation) | généré |
| `quality-history/` | Historique commun des erreurs/corrections + quotas et cache SFXMint | généré |
| `documentation/` | Installation, utilisation, architecture, tests — en français | écrit pour Mistral |

## Ce qui a été adapté — et ce qui ne l'a PAS été

- **ÍRIS** : le moteur de mesure (`inspecionar.py`), les critères (`criterios.md`), le format de révision
  (`revisao.json`) et la mémoire (`historico.json`) sont ceux du dépôt original, exécutés sans modification.
  Le SEUL point adapté est l'agent qui lit les planches de contact : dans le projet original c'est Claude Code
  (`iris/__main__.py : revisar()`), ici c'est l'agent Mistral de la session, avec sa vision multimodale —
  il regarde réellement chaque planche, et sa révision est validée contre le format original avant acceptation.
- **SFXMint** : aucune bibliothèque fictive. Le client interroge la vraie API (`https://sfxmint.com/api/v1/...`)
  et le serveur MCP distant (`https://sfxmint.com/mcp`). Chaque son porte son URL source, sa licence CC0 et
  son sha256. Si la bibliothèque n'a pas le son demandé, le système le **signale** (`library_fit`, son manquant),
  il n'en invente jamais.
- **Aucune intégration Kling/ComfyUI n'est prétendue existante** : l'adaptateur ComfyUI original
  (`iris-original/iris/comfyui.py`) est conservé tel quel ; les régénérations de scènes restent à brancher
  si un jour un générateur est connecté.

## Démarrage rapide

```bash
pip install static-ffmpeg          # ffmpeg + ffprobe réels pour le moteur ÍRIS
cd quality-control-orchestrator
export PYTHONPATH=../iris-mistral-adapter:../sfxmint-mistral-adapter:.
python3 -c "
from orchestrator.orchestrator import Orchestrateur
from pathlib import Path
o = Orchestrateur(Path('video.mp4'), 'mon-video')
print(o.inspecter()['brief'])      # à donner à l'agent Mistral pour la révision visuelle"
```

Détails : [documentation/INSTALLATION.md](INSTALLATION.md) · [documentation/UTILISATION.md](UTILISATION.md) ·
[documentation/TESTS.md](TESTS.md) · [documentation/ARCHITECTURE.md](ARCHITECTURE.md)

## État des tests (voir documentation/TESTS.md)

Moteur ÍRIS original sur la vraie vidéo promo-seo ✅ · révision multimodale réelle ✅ · recherche/rôles/sets
SFXMint réels ✅ · page d'écoute réelle ✅ · téléchargement (429 sans clé + flux de connexion documenté) ✅ ·
mixage 19 sons alignés par `peak_ms` ✅ · inspection audio ÍRIS du mix ✅ · contrôle A/V par volumedetect ✅ ·
validation finale ✅ · mémoire ✅.

**Reste à faire (nécessite l'humain)** : créer la clé API gratuite SFXMint (3 téléchargements/jour) ou
connecter le connecteur MCP SFXMint dans le Studio Mistral pour télécharger les sons choisis sur la page
d'écoute ; brancher un générateur d'images/scènes pour automatiser l'étape 1 et les régénérations.
