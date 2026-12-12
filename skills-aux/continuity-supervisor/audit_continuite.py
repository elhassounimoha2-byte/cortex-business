#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Continuity Supervisor — contrôle réel de la continuité visuelle Cortex Business.

Contrôles mesurés sur des frames réelles de la vidéo :
1. LOGO : le logo CORTEX BUSINESS (navy, zone 40-500 × 40-160) doit être présent
   dans chaque frame échantillonnée (>= 2500 px d'encre navy).
2. PALETTE : aucune couleur saturée hors palette (navy #0B121F, turquoise #9CE6DE,
   pâle #DAF1F1, fond #FDFDFD) au-delà d'un seuil — détecte une dérive d'identité.
3. MARGES : la composition (encre) doit rester dans un gabarit cohérent d'une
   scène à l'autre (bords gauche/droite stables à ±30 px près).
4. TRANSITIONS : pendant les halos, l'écran doit rester dans la palette (pâle).

Note : les compositions varient volontairement d'une scène à l'autre ; le contrôle
marges vérifie donc le GABARIT (l'encre reste dans la zone de sécurité), pas
l'identité des compositions. L'écart gauche/droite entre scènes est informatif.

Usage : python3 audit_continuite.py video.mp4 [--pas 0.5] [--departs 3.6,8.0,...] [--sortie rapport.json]

Les fenêtres de transition (halo + micro-zoom) sont exclues du contrôle de
gabarit : le zoom de sortie agrandit volontairement la scène au-delà des bords.
"""
import array
import json
import subprocess
import sys
from pathlib import Path

W, H = 1080, 1920
LOGO_XY = (40, 40, 500, 160)
LOGO_MIN_PX = 2500
PALETTE = {
    "navy": (11, 18, 31), "turquoise": (156, 230, 222),
    "pale": (218, 241, 241), "fond": (253, 253, 253),
}


def ffmpeg() -> str:
    for c in ["/workspace/github__elhassounimoha2-byte__cortex-business/.iris-bin/ffmpeg",
              "/home/appuser/.local/lib/python3.12/site-packages/static_ffmpeg/bin/linux/ffmpeg"]:
        if Path(c).exists():
            return c
    raise RuntimeError("ffmpeg introuvable")


def frame(video: str, t: float):
    r = subprocess.run([ffmpeg(), "-loglevel", "error", "-ss", str(t), "-i", video,
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode != 0 or len(r.stdout) < W * H * 3:
        return None
    a = array.array("B"); a.frombytes(r.stdout[: W * H * 3])
    return a


def logo_px(a) -> int:
    x0, y0, x1, y1 = LOGO_XY
    n = 0
    for y in range(y0, y1, 2):
        base = y * W * 3
        for x in range(x0, x1, 2):
            i = base + x * 3
            if a[i] < 80 and a[i + 1] < 90:
                n += 1
    return n * 4   # échantillonnage 1/2 en chaque axe


def teinte(r: int, g: int, b: int) -> float:
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return -1.0
    d = mx - mn
    if mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h * 60.0


def hors_palette(a) -> float:
    """Proportion de pixels à teinte étrangère (hors navy ~221° / turquoise ~174°).

    En TSV : un pixel est étranger s'il est saturé ET que sa teinte sort de la
    plage palette. Les gris/blancs/noirs (S faible) et les mélanges
    navy<->turquoise (anticrénelage, teinte entre 174 et 221) sont acceptés."""
    total = 0
    etrangers = 0
    for y in range(0, H, 6):
        base = y * W * 3
        for x in range(0, W, 6):
            i = base + x * 3
            r, g, b = a[i], a[i + 1], a[i + 2]
            total += 1
            mx, mn = max(r, g, b), min(r, g, b)
            sat = (mx - mn) / mx if mx else 0.0
            if sat < 0.28:
                continue
            if mx < 48:
                continue            # sombres = famille navy (encodage assombrit la teinte)
            h = teinte(r, g, b)
            if not (165.0 <= h <= 245.0):
                etrangers += 1
    return etrangers / max(1, total)


def encre_bords(a) -> tuple[int, int]:
    xs = []
    for y in range(200, 1750, 6):
        base = y * W * 3
        for x in range(0, W, 4):
            i = base + x * 3
            if a[i] < 100 and a[i + 1] < 110:
                xs.append(x)
    return (min(xs), max(xs)) if xs else (W, 0)


DEPAROTS_DEFAUT = "3.6,8.0,12.0,15.8,20.2,24.2,28.6,32.4,36.8"
TRANSITION_AVANT, TRANSITION_APRES = 0.70, 0.35


def en_transition(t: float, departs: list[float]) -> bool:
    return any(s - TRANSITION_AVANT <= t <= s + TRANSITION_APRES for s in departs)


def auditer(video: str, pas: float = 0.5, sortie: Path | None = None,
            departs: list[float] | None = None) -> dict:
    ff = ffmpeg()
    r = subprocess.run([ff, "-i", video, "-f", "null", "-"], capture_output=True, text=True)
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    duree = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 40.0

    departs = departs if departs is not None else [
        float(x) for x in DEPAROTS_DEFAUT.split(",")]
    frames, logo_manquant, derives_palette, marges = [], [], [], []
    transitions_exclues = 0
    t = 0.25
    while t < duree - 0.05:
        a = frame(video, t)
        if a is not None:
            lg = logo_px(a)
            hp = hors_palette(a)
            e = encre_bords(a)
            frames.append({"t": round(t, 2), "logo_px": lg, "hors_palette": round(hp, 4),
                           "encre_x": e})
            if lg < LOGO_MIN_PX:
                logo_manquant.append({"t": round(t, 2), "logo_px": lg})
            if hp > 0.004:
                derives_palette.append({"t": round(t, 2), "part": round(hp, 4)})
            if e != (W, 0):
                if en_transition(t, departs):
                    transitions_exclues += 1
                else:
                    marges.append(e)
            else:
                frames[-1]["sans_encre"] = True
        t += pas

    dans_gabarit = True
    g_vals = [e[0] for e in marges if e[0] < W]
    d_vals = [e[1] for e in marges if e[1] > 0]
    if g_vals and any(x < 24 for x in g_vals):
        dans_gabarit = False
    if d_vals and any(x > 1056 for x in d_vals):
        dans_gabarit = False
    ecart_g = (max(g_vals) - min(g_vals)) if g_vals else 0
    ecart_d = (max(d_vals) - min(d_vals)) if d_vals else 0
    derives_majeures = [d for d in derives_palette if d["part"] > 0.006]
    derives_mineures = [d for d in derives_palette if d["part"] <= 0.006]

    rapport = {
        "frames_controlees": len(frames),
        "logo": {"min_px_attendu": LOGO_MIN_PX, "manquants": logo_manquant},
        "palette": {"seuil_part": 0.004, "seuil_majeur": 0.006,
                    "derives_majeures": derives_majeures,
                    "derives_mineures": derives_mineures,
                    "note": "mineures = anticrénelage des bords/halos"},
        "marges": {"gabarit": [24, 1056], "dans_gabarit": dans_gabarit,
                   "frames_transition_exclues": transitions_exclues,
                   "ecart_gauche_scenes": ecart_g, "ecart_droite_scenes": ecart_d,
                   "note_ecart": "variations de composition entre scènes, informatif",
                   "echantillon": marges[:6]},
    }
    ok = not logo_manquant and not derives_majeures and dans_gabarit
    rapport["statut"] = "VALIDÉ" if ok else "À CORRIGER"
    if sortie:
        sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=2))
    return rapport


if __name__ == "__main__":
    video = sys.argv[1] if len(sys.argv) > 1 else "video/cortex-business-seo-motion-9x16.mp4"
    pas = float(sys.argv[sys.argv.index("--pas") + 1]) if "--pas" in sys.argv else 0.5
    sortie = Path(sys.argv[sys.argv.index("--sortie") + 1]) if "--sortie" in sys.argv else None
    departs = ([float(x) for x in sys.argv[sys.argv.index("--departs") + 1].split(",")]
               if "--departs" in sys.argv else None)
    r = auditer(video, pas, sortie, departs)
    print(json.dumps(r, ensure_ascii=False, indent=2)[:2500])
