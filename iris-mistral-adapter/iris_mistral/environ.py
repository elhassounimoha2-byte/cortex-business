"""Environnement d'exécution du moteur ÍRIS original : ffmpeg + ffprobe RÉELS sur le PATH.

Le moteur original exige ffmpeg et ffprobe (inspecionar.py : « ffmpeg e ffprobe precisam
estar no PATH »). Dans l'environnement Mistral, ils viennent du paquet static-ffmpeg
(binaires réels) ou d'une installation système déjà présente. Aucun moteur n'est réécrit.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def assurer_ffmpeg() -> dict:
    """Garantit ffmpeg+ffprobe sur le PATH. Retourne {'ffmpeg': chemin, 'ffprobe': chemin}."""
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return {"ffmpeg": shutil.which("ffmpeg"), "ffprobe": shutil.which("ffprobe")}
    try:
        from static_ffmpeg import run
        ffp, ffpr = run.get_or_fetch_platform_executables_else_raise()
    except ImportError as e:
        raise RuntimeError("ffmpeg/ffprobe introuvables : installez ffmpeg+ffprobe "
                           "ou `pip install static-ffmpeg`.") from e
    shim = Path(__file__).resolve().parents[2] / ".iris-bin"
    shim.mkdir(exist_ok=True)
    for src, nom in ((ffp, "ffmpeg"), (ffpr, "ffprobe")):
        lien = shim / nom
        if not lien.exists():
            try:
                lien.symlink_to(src)
            except OSError:
                lien.write_text(f"#!/bin/sh\nexec '{src}' \"$@\"\n")
                lien.chmod(0o755)
    os.environ["PATH"] = f"{shim}{os.pathsep}{os.environ['PATH']}"
    return {"ffmpeg": str(shim / "ffmpeg"), "ffprobe": str(shim / "ffprobe")}


def verifier(environ: dict | None = None) -> dict:
    """Vérifie que les deux binaires répondent vraiment (exécution réelle, pas un simple which)."""
    e = environ or assurer_ffmpeg()
    out = {}
    for nom in ("ffmpeg", "ffprobe"):
        r = subprocess.run([e[nom], "-version"], capture_output=True, text=True)
        out[nom] = {"ok": r.returncode == 0, "version": r.stdout.splitlines()[0] if r.stdout else ""}
    return out
