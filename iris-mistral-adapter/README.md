# ÍRIS — adaptateur Mistral

Le moteur ÍRIS **original** (`../iris-original/`, MIT) est exécuté sans modification. Cet adaptateur fait
exactement trois choses :

1. **Environnement** (`environ.py`) : met les binaires réels `ffmpeg`/`ffprobe` sur le PATH
   (static-ffmpeg), comme l'exige `inspecionar.py`.
2. **Inspection** (`inspect.py`) : lance le moteur original en sous-processus (medidas.json + planches de
   contact), avec le script (`--roteiro`) pour des scènes aux temps exacts.
3. **Révision multimodale** (`review.py`) : dans le projet original, Claude Code lit les planches ; ici
   l'agent Mistral de la session les lit réellement (vision), en suivant la skill et les critères ORIGINAUX.
   La révision est validée contre le format ÍRIS (`nota`, `problemas`, `refazer` ≤ max, `licoes`) avant
   d'être acceptée — une révision absente ou mal formée est rejetée, jamais simulée.
4. **Mémoire** (`memory.py`) : `.iris/historico.json` au format original (leçons dédupliquées, max 40,
   vidéos max 30) + historique commun `quality-history/historique.json`.

```bash
export PYTHONPATH=.:../sfxmint-mistral-adapter:../quality-control-orchestrator
python3 -m iris_mistral.cli check-env
python3 -m iris_mistral.cli inspect video.mp4 --roteiro roteiro.json
python3 -m iris_mistral.cli brief   .iris/video    # brief pour l'agent
python3 -m iris_mistral.cli validate .iris/video
python3 -m iris_mistral.cli lecons
```

Non adapté (et non prétendu) : le branchement ComfyUI (`iris-original/iris/comfyui.py`) reste le fichier
original ; les régénérations de scènes seront branchées le jour où un générateur est disponible.
