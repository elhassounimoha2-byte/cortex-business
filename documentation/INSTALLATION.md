# Installation

## Prérequis

- Python 3.10+
- `pip install static-ffmpeg` — fournit les binaires **réels** ffmpeg et ffprobe exigés par le moteur ÍRIS
  original (sinon ffmpeg/ffprobe système sur le PATH).
- `pip install Pillow` — requis par le moteur ÍRIS (planches de contact).
- Connexion réseau pour l'API SFXMint (recherche sans clé).

## Mise en place

```bash
cd cortex-business
pip install static-ffmpeg Pillow

# vérifier l'environnement du moteur ÍRIS
export PYTHONPATH=iris-mistral-adapter:sfxmint-mistral-adapter:quality-control-orchestrator
python3 -m iris_mistral.cli check-env
# -> {"ffmpeg": {"ok": true, ...}, "ffprobe": {"ok": true, ...}}
```

## Clé API SFXMint (téléchargements)

La recherche et l'écoute sont **gratuites sans clé** (20 requêtes/jour par réseau). Les téléchargements via
l'API exigent une clé gratuite (3 sons/jour, 10/mois) :

1. Créer la clé sur <https://sfxmint.com/dashboard/keys> (aucune carte), ou laisser l'adaptateur déclencher le
   flux de connexion : un téléchargement sans clé renvoie `429 download_limit` avec `connect_url` + `user_code` ;
   après connexion, `python3 -m sfxmint_mistral.cli connect <connect_id>` renvoie la clé **une seule fois**.
2. Enregistrer la clé dans `.env` à la racine du dépôt : `SFXMINT_API_KEY=sfx_live_...`
   (le client la lit automatiquement ; elle n'est jamais écrite dans les rapports).

## Connecteur MCP SFXMint (Studio Mistral)

Le serveur MCP distant officiel `https://sfxmint.com/mcp` peut aussi être ajouté comme connecteur du Studio
Mistral (bouton « Ajouter un connecteur personnalisé »). Les deux voies (client REST de cet adaptateur et
connecteur MCP) utilisent la même API réelle et partagent les mêmes quotas.

## Quotas respectés

- Compteur local : `quality-history/sfxmint_quotas.json` (requêtes et téléchargements du jour).
- Cache quotidien : `quality-history/sfxmint_cache.json` — une même consultation du même jour ne consomme pas
  deux fois le quota. Les téléchargements et les pages d'écoute ne sont jamais mis en cache.
