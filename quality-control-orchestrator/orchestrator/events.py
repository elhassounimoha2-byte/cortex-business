"""Carte des événements visuels : quels sons, à quelles secondes.

Les temps viennent des MESURES ÍRIS réelles (medidas.json : cenas, cortes_bruscos_s,
congelamentos, telas_pretas) et du script (roteiro.json) quand il existe — jamais
estimés au doigt. Pour une vidéo générée par code (le cas Cortex), le script du
rendu est la source exacte des temps (même constante que l'animation, cf. la skill
SFXMint « read each event's frame from the code »).
"""
from __future__ import annotations

import json
from pathlib import Path


def depuis_roteiro(roteiro: dict, mesures: dict | None = None) -> list[dict]:
    """Construit la liste d'événements [{t_s, type, description, source}].
    Le roteiro contient des 'evenements_sonores' par scène :
    [{"t_s": 3.6, "type": "transition", "description": "halo vers scène 2"}]."""
    ev = []
    for c in roteiro.get("cenas", []):
        for e in c.get("evenements_sonores", []):
            ev.append({"t_s": float(e["t_s"]), "type": e["type"],
                       "description": e.get("description", ""),
                       "scene": c.get("n"), "source": "roteiro"})
    if mesures:
        for t in mesures.get("cortes_bruscos_s", []):
            ev.append({"t_s": float(t), "type": "transition",
                       "description": "coupe brusque détectée par ÍRIS", "source": "iris"})
        for t in mesures.get("telas_pretas", []):
            ev.append({"t_s": float(t["inicio_s"]), "type": "impact",
                       "description": "écran noir détecté par ÍRIS", "source": "iris"})
    return sorted(ev, key=lambda e: e["t_s"])


def charger(roteiro_path: Path, medidas_path: Path) -> list[dict]:
    roteiro = json.loads(Path(roteiro_path).read_text(encoding="utf-8"))
    mesures = json.loads(Path(medidas_path).read_text(encoding="utf-8")) if medidas_path else None
    return depuis_roteiro(roteiro, mesures)
