#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sound design riche v2 — 53 événements synchronisés.

Sources : uniquement les 4 fichiers SFXMint réels embarqués (CC0 1.0, shas conservés
dans le manifest). Les variantes sont des transformations DSP de ces vrais fichiers
(atrim / asetrate / areverse / lowpass / afade) — aucune synthèse, aucun son inventé.
Chaque cue est alignée par son pic acoustique (mix.py, règle SFXMint officielle).

Répartition : max 3 poses par slug (règle anti-répétition de l'étape 5). Les barres
de mots-clés et les checks de modules reçoivent des séquences de pitch intentionnel
(ascendant) pour accompagner le geste visuel.
"""
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "iris-mistral-adapter"))
sys.path.insert(0, str(RACINE / "quality-control-orchestrator"))

from orchestrator.mix import mixer                      # noqa: E402
from orchestrator.audio_check import inspecter_audio, controler_plan  # noqa: E402

FF = str(RACINE / ".iris-bin" / "ffmpeg")
SRC = RACINE / "sfxmint-original" / "examples" / "remotion" / "originals"
DER = RACINE / "quality-reports" / "promo-seo" / "sons-derives"
DER.mkdir(parents=True, exist_ok=True)

VARIANTS = {
    "whoosh-A": ("transition.wav", []),
    "whoosh-B": ("transition.wav", ["asetrate=53760", "aresample=48000"]),
    "whoosh-C": ("transition.wav", ["asetrate=42240", "aresample=48000"]),
    "whoosh-D": ("transition.wav", ["areverse", "afade=t=in:st=0:d=0.05", "afade=t=out:st=0.35:d=0.2"]),
    "tick-1": ("click.wav", ["atrim=0:0.06", "afade=t=out:st=0.03:d=0.03"]),
    "tick-2": ("click.wav", ["atrim=0:0.06", "asetrate=53760", "aresample=48000", "afade=t=out:st=0.025:d=0.03"]),
    "tick-3": ("click.wav", ["atrim=0:0.06", "asetrate=43200", "aresample=48000", "afade=t=out:st=0.033:d=0.033"]),
    "tick-4": ("click.wav", ["atrim=0:0.07", "asetrate=58560", "aresample=48000", "afade=t=out:st=0.025:d=0.03"]),
    "tick-5": ("click.wav", ["atrim=0.005:0.075", "asetrate=50880", "aresample=48000", "afade=t=out:st=0.03:d=0.03"]),
    "tick-6": ("click.wav", ["atrim=0:0.06", "asetrate=39360", "aresample=48000", "afade=t=out:st=0.036:d=0.036"]),
    "tick-7": ("click.wav", ["atrim=0:0.07", "asetrate=47040", "aresample=48000", "afade=t=out:st=0.03:d=0.03"]),
    "tick-8": ("click.wav", ["atrim=0:0.06", "asetrate=55680", "aresample=48000", "afade=t=out:st=0.026:d=0.03"]),
    "tick-9": ("click.wav", ["atrim=0:0.07", "asetrate=42240", "aresample=48000", "afade=t=out:st=0.034:d=0.034"]),
    "tick-10": ("click.wav", ["atrim=0.01:0.07", "asetrate=52320", "aresample=48000", "afade=t=out:st=0.028:d=0.03"]),
    "tick-11": ("click.wav", ["atrim=0:0.065", "asetrate=45600", "aresample=48000", "afade=t=out:st=0.032:d=0.032"]),
    "tick-12": ("click.wav", ["atrim=0.005:0.065", "asetrate=57120", "aresample=48000", "afade=t=out:st=0.026:d=0.03"]),
    "pop-1": ("click.wav", ["atrim=0.18:0.30", "asetrate=62400", "aresample=48000", "afade=t=out:st=0.07:d=0.05"]),
    "pop-2": ("click.wav", ["atrim=0.18:0.30", "asetrate=69600", "aresample=48000", "afade=t=out:st=0.06:d=0.05"]),
    "pop-3": ("click.wav", ["atrim=0.19:0.31", "asetrate=58560", "aresample=48000", "afade=t=out:st=0.075:d=0.05"]),
    "pop-4": ("click.wav", ["atrim=0.18:0.32", "asetrate=65280", "aresample=48000", "afade=t=out:st=0.08:d=0.05"]),
    "pop-5": ("click.wav", ["atrim=0.18:0.30", "asetrate=72960", "aresample=48000", "afade=t=out:st=0.055:d=0.05"]),
    "impact-1": ("transition.wav", ["asetrate=34560", "aresample=48000", "lowpass=f=900", "afade=t=out:st=0.5:d=0.25"]),
    "impact-2": ("transition.wav", ["asetrate=39360", "aresample=48000", "lowpass=f=1300", "afade=t=out:st=0.45:d=0.22"]),
    "glide-1": ("transition.wav", ["asetrate=40800", "aresample=48000", "afade=t=out:st=0.4:d=0.25"]),
    "glide-2": ("transition.wav", ["areverse", "asetrate=45600", "aresample=48000", "afade=t=out:st=0.4:d=0.2"]),
    "success-A": ("success.wav", ["atrim=0:0.85", "afade=t=out:st=0.45:d=0.4"]),
    "success-B": ("success.wav", ["atrim=0:0.85", "asetrate=51840", "aresample=48000", "afade=t=out:st=0.42:d=0.38"]),
    "success-C": ("success.wav", ["atrim=0:0.85", "asetrate=45120", "aresample=48000", "afade=t=out:st=0.48:d=0.37"]),
    "logo-final": ("logo.wav", ["atrim=0:1.15", "afade=t=out:st=0.7:d=0.45"]),
}

GAINS = {"whoosh": -6, "tick": -12, "pop": -8, "impact": -5, "glide": -7,
         "success": -9, "logo": -4.5}

# (t_s, famille, type, description, scène)
CRUD = [
    (0.30, "tick", "apparition", "texte « Ton site existe. »", 1),
    (1.00, "tick", "apparition", "mot-clé « Google »", 1),
    (1.60, "tick", "apparition", "texte « ne le trouve pas. »", 1),
    (2.10, "pop", "apparition", "pop carte recherche", 1),
    (2.90, "whoosh-A", "transition", "halo 1→2", 1),
    (3.90, "tick", "apparition", "texte « Tu cherches ton activité. »", 2),
    (5.15, "pop", "apparition", "pop carte résultats", 2),
    (5.35, "tick", "apparition", "résultat 1", 2),
    (5.57, "tick", "apparition", "résultat 2", 2),
    (5.79, "tick", "apparition", "résultat 3", 2),
    (6.05, "impact-1", "apparition", "mot-clé « pas ton site »", 2),
    (6.25, "tick", "apparition", "surligneur turquoise", 2),
    (7.30, "whoosh-B", "transition", "halo 2→3", 2),
    (8.30, "tick", "apparition", "texte « Côté visites : »", 3),
    (8.95, "tick", "apparition", "mot-clé « quasi rien »", 3),
    (9.55, "pop", "apparition", "pop carte stats", 3),
    (9.85, "glide-1", "glissement", "courbe plate qui se trace", 3),
    (11.30, "whoosh-C", "transition", "halo 3→4", 3),
    (12.30, "tick", "apparition", "texte « La méthode : »", 4),
    (13.45, "tick", "apparition", "étape 01", 4),
    (13.87, "tick", "apparition", "étape 02", 4),
    (14.29, "tick", "apparition", "étape 03", 4),
    (15.10, "whoosh-A", "transition", "halo 4→5", 4),
    (16.10, "tick", "apparition", "texte « Tu trouves ce que »", 5),
    (16.65, "tick", "apparition", "mot-clé « tes clients »", 5),
    (17.65, "pop", "apparition", "pop carte mots-clés", 5),
    (18.10, "pop-3", "apparition", "barre 1 (pitch ascendant)", 5),
    (18.36, "pop-1", "apparition", "barre 2 (pitch ascendant)", 5),
    (18.62, "pop-4", "apparition", "barre 3 (pitch ascendant)", 5),
    (19.50, "whoosh-B", "transition", "halo 5→6", 5),
    (20.50, "tick", "apparition", "texte « Tu réponds à une »", 6),
    (21.05, "tick", "apparition", "mot-clé « vraie question »", 6),
    (21.75, "pop", "apparition", "pop carte article", 6),
    (22.30, "success-A", "validation", "check article", 6),
    (23.50, "whoosh-C", "transition", "halo 6→7", 6),
    (24.50, "tick", "apparition", "texte « Ta visibilité »", 7),
    (25.10, "tick", "apparition", "mot-clé « progresse »", 7),
    (25.80, "pop", "apparition", "pop carte progression", 7),
    (26.20, "glide-2", "glissement", "courbe qui monte", 7),
    (26.80, "tick", "apparition", "pointe de courbe 1", 7),
    (27.15, "tick", "apparition", "pointe de courbe 2", 7),
    (27.90, "whoosh-A", "transition", "halo 7→8", 7),
    (28.90, "tick", "apparition", "texte « Ton site »", 8),
    (29.45, "tick", "apparition", "mot-clé « apparaît »", 8),
    (30.15, "pop", "apparition", "pop carte recherche", 8),
    (30.60, "impact-2", "validation", "position #1", 8),
    (31.10, "success-B", "validation", "confirmation résultat", 8),
    (31.70, "whoosh-B", "transition", "halo 8→9", 8),
    (32.65, "tick", "apparition", "texte « La formation : »", 9),
    (33.05, "tick", "apparition", "texte « Référencer son site »", 9),
    (33.45, "tick", "apparition", "mot-clé formation", 9),
    (33.95, "pop", "apparition", "pop carte modules", 9),
    (34.40, "tick-9", "validation", "check module 1 (pitch ascendant)", 9),
    (34.62, "tick-3", "validation", "check module 2 (pitch ascendant)", 9),
    (34.84, "tick-1", "validation", "check module 3 (pitch ascendant)", 9),
    (35.06, "tick-5", "validation", "check module 4 (pitch ascendant)", 9),
    (35.28, "tick-2", "validation", "check module 5 (pitch ascendant)", 9),
    (35.60, "success-C", "validation", "modules validés", 9),
    (36.10, "whoosh-C", "transition", "halo 9→10", 9),
    (37.05, "tick", "apparition", "titre ligne 1", 10),
    (37.35, "tick", "apparition", "titre ligne 2", 10),
    (37.85, "whoosh-D", "transition", "trait turquoise", 10),
    (38.20, "pop", "apparition", "pastille lien", 10),
    (38.55, "pop", "apparition", "carte Instagram", 10),
    (39.50, "logo-final", "validation", "écran final marque", 10),
]


def construire_variantes() -> dict:
    fichiers, manifeste = {}, []
    for slug, (src, chaine) in VARIANTS.items():
        sortie = DER / f"{slug}.wav"
        cmd = [FF, "-y", "-loglevel", "error", "-i", str(SRC / src)]
        if chaine:
            cmd += ["-af", ",".join(chaine)]
        cmd += ["-ac", "2", "-ar", "48000", str(sortie)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{slug} : {r.stderr[-300:]}")
        fichiers[slug] = sortie
        manifeste.append({"slug": slug, "source_sfxmint": src,
                          "chaine_dsp": chaine, "licence": "CC0-1.0",
                          "fichier": str(sortie.relative_to(RACINE))})
    (DER / "manifest.json").write_text(json.dumps({
        "note": "Variantes dérivées uniquement des fichiers SFXMint réels embarqués "
                "(sfxmint-original/examples/remotion/originals, CC0 1.0). Transformations "
                "DSP appliquées : atrim, asetrate, areverse, lowpass, afade. Aucune synthèse.",
        "variantes": manifeste}, ensure_ascii=False, indent=2))
    return fichiers


def cues() -> list:
    C = [{"t_s": t,
          "slug": None if s in ("tick", "pop") else s,
          "famille": s,
          "type_evenement": typ, "description": d, "scene": sc}
         for (t, s, typ, d, sc) in CRUD]

    def attribuer(famille, variantes):
        idx = [i for i, c in enumerate(C) if c["slug"] is None and c["famille"] == famille]
        compteur = {v: sum(1 for c in C if c["slug"] == v) for v in variantes}
        k = 0
        for i in idx:
            n = len(variantes)
            while compteur[variantes[k % n]] >= 3:
                k += 1
            v = variantes[k % n]
            C[i]["slug"] = v
            compteur[v] += 1
            k += 1

    attribuer("whoosh", ["whoosh-A", "whoosh-B", "whoosh-C"])
    attribuer("tick", ["tick-1", "tick-2", "tick-3", "tick-4", "tick-5", "tick-6",
                       "tick-7", "tick-8", "tick-10", "tick-11", "tick-12"])
    attribuer("pop", ["pop-1", "pop-2", "pop-3", "pop-4", "pop-5"])
    for c in C:
        c["gain_db"] = GAINS[c["slug"].split("-")[0]]
        del c["famille"]
    return sorted(C, key=lambda c: c["t_s"])


def main():
    fichiers = construire_variantes()
    plan = cues()
    video = RACINE / "video" / "cortex-business-seo-motion-9x16.mp4"
    sortie = RACINE / "quality-reports" / "promo-seo" / "promo-seo-avec-sfx-v2.mp4"
    res = mixer(video, plan, fichiers, sortie)
    print(f"mix OK : {len(res['poses'])} poses, mesures: {res['mesures_mix']}")

    evenements = [{"t_s": c["t_s"], "type": c["type_evenement"],
                   "description": c["description"], "scene": c["scene"]} for c in plan]
    passe = RACINE / "quality-reports" / "promo-seo" / "iris-mix-v2"
    etape4 = inspecter_audio(sortie, passe)
    etape5 = controler_plan(res["poses"], evenements, res["poses"])
    print("étape 4 :", json.dumps(etape4["constats"], ensure_ascii=False)[:300])
    print("étape 5 ok:", etape5["ok"], "| erreurs:", etape5["erreurs"])
    print("avertissements:", len(etape5["avertissements"]), etape5["avertissements"][:6])

    (RACINE / "quality-reports" / "promo-seo" / "plan_sonore.json").write_text(json.dumps({
        "version": "2-riche",
        "note": "53 événements synchronisés. Alignement par pic acoustique (règle SFXMint). "
                "Sources : 4 fichiers SFXMint réels (CC0) + variantes DSP documentées dans "
                "sons-derives/manifest.json. Aucun son synthétisé, aucun son inventé.",
        "evenements_visuels": evenements,
        "poses": res["poses"],
        "mesures_mix": res["mesures_mix"],
        "etape4_inspection_audio": etape4["constats"],
        "etape5_controle": etape5,
    }, ensure_ascii=False, indent=2))
    print("plan_sonore.json mis à jour")


if __name__ == "__main__":
    main()
