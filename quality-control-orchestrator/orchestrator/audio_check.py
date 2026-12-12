"""Étapes 4 et 5 : inspection audio + contrôle audio/visuel du mix.

Étape 4 (audio seul) : le moteur ÍRIS original mesure le rendu mixé (saturation,
silences anormaux, sauts de volume) ; l'orchestrateur ajoute les contrôles propres
au sound design : superpositions sonores, répétitions, coupures en fin de vidéo.
Étape 5 (audio/visuel) : chaque son posé doit correspondre à UN événement visuel
de la carte, à ±150 ms près, et respecter les règles Cortex (pas de musique, pas
de voix — SFXMint n'en fournit de toute façon pas —, pas d'effet agressif).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from iris_mistral import inspect as iris_inspect

TOLERANCE_SYNC_S = 0.15
REPETITION_MAX = 3          # même slug plus de N fois sur une vidéo = répétition


def inspecter_audio(video: Path, passe: Path) -> dict:
    """Étape 4 — mesures ÍRIS originales sur la vidéo mixée (piste audio réelle)."""
    from iris_mistral.environ import assurer_ffmpeg
    assurer_ffmpeg()
    res = iris_inspect.inspecter(video, passe)
    m = iris_inspect.charger_medidas(res["dossier"])
    a = m.get("audio", {})
    constats = {
        "saturation": a.get("picos_cortados", {}).get("trechos", 0),
        "silences_anormaux": a.get("silencios", []),
        "sauts_volume": a.get("saltos_volume", []),
        "lufs_integre": a.get("lufs_integrado"),
        "pic_dbfs": a.get("pico_dbfs"),
    }
    return {"medidas": res["dossier"] + "/medidas.json", "constats": constats}


def controler_plan(plan: list[dict], evenements: list[dict], poses: list[dict]) -> dict:
    """Étape 5 — correspondance son <-> événement visuel, superpositions, répétitions."""
    erreurs, avertissements = [], []

    evs = sorted(evenements, key=lambda e: e["t_s"])
    for p in poses:
        cible = min(evs, key=lambda e: abs(e["t_s"] - p["t_evenement_s"])) if evs else None
        if cible is None or abs(cible["t_s"] - p["t_evenement_s"]) > TOLERANCE_SYNC_S:
            erreurs.append(f"{p['slug']} à {p['t_evenement_s']}s : aucun événement visuel à ±{TOLERANCE_SYNC_S}s")
        elif cible.get("type") not in _types_compatibles(p.get("type_evenement", "")):
            avertissements.append(f"{p['slug']} : type sonore « {p.get('type_evenement')} » pour événement « {cible.get('type')} »")

    intervalles = sorted((p["depart_s"], p["depart_s"] + (p.get("duree_s") or 0.0)) for p in poses)
    for (a1, b1), (b2, _) in zip(intervalles, intervalles[1:]):
        if b2 < b1 - 0.05:
            avertissements.append(f"superposition sonore : {b2:.2f}s chevauche un son qui finit à {b1:.2f}s")

    from collections import Counter
    c = Counter(p["slug"] for p in poses)
    for slug, n in c.items():
        if n > REPETITION_MAX:
            avertissements.append(f"répétition : « {slug} » posé {n} fois (max {REPETITION_MAX}) — varier les sons")

    for p in poses:
        if p.get("pic_dbfs_posé") is not None and p["pic_dbfs_posé"] > -0.5:
            erreurs.append(f"{p['slug']} : cue trop forte ({p['pic_dbfs_posé']} dBFS)")
    return {"ok": not erreurs, "erreurs": erreurs, "avertissements": avertissements}


def _types_compatibles(type_sonore: str) -> set:
    return {type_sonore, "generique"} if type_sonore else {"generique"}
