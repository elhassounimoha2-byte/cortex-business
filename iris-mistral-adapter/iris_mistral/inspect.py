"""Exécution du moteur d'inspection ÍRIS ORIGINAL, inchangé.

On appelle le vrai script du dépôt original (iris-original/skills/revisar-video/
scripts/inspecionar.py) en sous-processus. Rien n'est réécrit, simplifié ni imité.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
MOTEUR = RACINE.parent / "iris-original" / "skills" / "revisar-video" / "scripts" / "inspecionar.py"
SKILL = RACINE.parent / "iris-original" / "skills" / "revisar-video"


def inspecter(video: Path, sortie: Path, roteiro: Path | None = None,
              max_refazer: int = 3) -> dict:
    """Exécute le moteur original et retourne les chemins produits (medidas.json, folhas)."""
    from . import environ
    environ.assurer_ffmpeg()
    video, sortie = Path(video), Path(sortie)
    if not video.exists():
        raise FileNotFoundError(video)
    cmd = [sys.executable, str(MOTEUR), str(video), "--saida", str(sortie),
           "--max-refazer", str(max_refazer)]
    if roteiro:
        cmd += ["--roteiro", str(roteiro)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"moteur ÍRIS original en échec (code {r.returncode}):\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return {"dossier": str(sortie), "medidas": sortie / "medidas.json",
            "folhas": sorted(sortie.glob("folha_*.jpg")),
            "sortie_moteur": r.stdout.strip().splitlines()}


def charger_medidas(passe: Path) -> dict:
    return json.loads((Path(passe) / "medidas.json").read_text(encoding="utf-8"))
