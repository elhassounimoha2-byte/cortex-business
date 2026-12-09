#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sound design dynamique v3 — ~70 événements, timbres chauds, stéréo, couches.

Sources : uniquement les 4 fichiers SFXMint réels embarqués (CC0 1.0). Les variantes
sont des transformations DSP de ces vrais fichiers (atrim, asetrate, areverse, lowpass,
aecho, afade, pan) — la pratique standard d'un kit UI : un échantillon réel, décliné en
hauteurs et en traitement. Aucune synthèse, aucun son inventé, aucune fausse provenance.

Parti pris :
- Timbres chauds : clics filtrés (lowpass) + écho très court = wood-tick, jamais agressif.
- Stéréo suivant les visuels (résultats G/D/C, barres L→R, checks L→R).
- Anticipation : risers inversés (whoosh à l'envers) juste avant les révélations clés.
- Couches : impacts + chime doux superposés sur les moments forts.
- Arc dynamique : doux (s1-s3) → affirmé (s4-s6) → énergique (s7-s8) → final (s9-s10).
"""
import json
import math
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
DER = RACINE / "quality-reports" / "promo-seo" / "sons-derives-v3"
DER.mkdir(parents=True, exist_ok=True)

SR = 48000
ECHO = "aecho=0.5:0.3:45:0.22"


def tick(pitch):
    """Tick chaud : transitoire doux du click réel, filtré, écho court."""
    r = int(SR * pitch)
    st = round(0.06 / pitch, 3)
    return ("click.wav",
            [f"atrim=0:0.06", f"asetrate={r}", "aresample=48000",
             "lowpass=f=6500", ECHO, f"afade=t=out:st={st - 0.03}:d=0.03"])


def pop(pitch):
    """Pop plein : transitoire principal du click réel, filtré, écho court."""
    r = int(SR * pitch)
    dur = round(0.13 / pitch, 3)
    return ("click.wav",
            [f"atrim=0.18:0.31", f"asetrate={r}", "aresample=48000",
             "lowpass=f=9000", ECHO, f"afade=t=out:st={dur - 0.05}:d=0.05"])


PITCHES_TICK = [0.78, 0.85, 0.90, 0.95, 1.00, 1.06, 1.12, 1.20, 1.28,
                0.82, 0.98, 1.09]
PITCHES_POP = [1.20, 1.30, 1.40, 1.50, 1.35]

VARIANTS = {}
for i, p in enumerate(PITCHES_TICK, 1):
    VARIANTS[f"tw-{i:02d}"] = tick(p)
for i, p in enumerate(PITCHES_POP, 1):
    VARIANTS[f"pp-{i:02d}"] = pop(p)
VARIANTS.update({
    "wh-A": ("transition.wav", []),
    "wh-B": ("transition.wav", ["asetrate=53760", "aresample=48000"]),
    "wh-C": ("transition.wav", ["asetrate=42240", "aresample=48000"]),
    "wh-E": ("transition.wav", ["asetrate=45600", "aresample=48000", "lowpass=f=3500"]),
    "riser-1": ("transition.wav", ["areverse", "asetrate=34560", "aresample=48000",
                                   "afade=t=in:st=0:d=0.35", "afade=t=out:st=0.62:d=0.12"]),
    "riser-2": ("transition.wav", ["areverse", "asetrate=38400", "aresample=48000",
                                   "afade=t=in:st=0:d=0.35", "afade=t=out:st=0.62:d=0.12"]),
    "imp-1": ("transition.wav", ["asetrate=34560", "aresample=48000", "lowpass=f=900",
                                 ECHO, "afade=t=out:st=0.5:d=0.25"]),
    "imp-2": ("transition.wav", ["asetrate=39360", "aresample=48000", "lowpass=f=1300",
                                 ECHO, "afade=t=out:st=0.45:d=0.22"]),
    "gl-1": ("transition.wav", ["asetrate=40800", "aresample=48000", "lowpass=f=4000",
                                "afade=t=out:st=0.4:d=0.25"]),
    "gl-2": ("transition.wav", ["areverse", "asetrate=45600", "aresample=48000",
                                "lowpass=f=5000", "afade=t=out:st=0.4:d=0.2"]),
    "ch-A": ("success.wav", ["atrim=0:1.0", "aresample=48000", ECHO,
                             "afade=t=out:st=0.55:d=0.45"]),
    "ch-B": ("success.wav", ["atrim=0:1.0", "asetrate=51840", "aresample=48000", ECHO,
                             "afade=t=out:st=0.5:d=0.42"]),
    "ch-C": ("success.wav", ["atrim=0:1.0", "asetrate=44640", "aresample=48000", ECHO,
                             "afade=t=out:st=0.58:d=0.42"]),
    "logo-final": ("logo.wav", ["atrim=0:1.25", "aresample=48000", ECHO,
                                "afade=t=out:st=0.72:d=0.5"]),
})

GAIN_TICK, GAIN_POP, GAIN_WHOOSH = -8, -6, -4
GAIN_IMPACT, GAIN_CHIME, GAIN_CHIME_LAYER = -4, -8, -16
GAIN_GLIDE, GAIN_RISER, GAIN_LOGO = -6, -8, -2.5

# (t_s, famille, type, description, scène, pan)
CRUD = [
    # s1 — accroche, doux
    (0.30, "tick", "apparition", "texte « Ton site existe. »", 1, -0.3),
    (1.00, "tick", "apparition", "mot-clé « Google »", 1, 0.3),
    (1.60, "tick", "apparition", "texte « ne le trouve pas. »", 1, 0.0),
    (2.10, "pop", "apparition", "pop carte recherche", 1, 0.0),
    (2.90, "wh-A", "transition", "halo 1→2", 1, 0.0),
    # s2 — problème, résultats qui défilent en stéréo
    (3.90, "tick", "apparition", "texte « Tu cherches ton activité. »", 2, -0.3),
    (5.15, "pop", "apparition", "pop carte résultats", 2, 0.0),
    (5.35, "tick", "apparition", "résultat 1", 2, -0.4),
    (5.57, "tick", "apparition", "résultat 2", 2, 0.0),
    (5.79, "tick", "apparition", "résultat 3", 2, 0.4),
    (5.85, "riser-1", "apparition", "anticipation mot-clé", 2, 0.0),
    (6.10, "imp-1", "apparition", "mot-clé « pas ton site »", 2, 0.0),
    (6.12, "ch-C", "apparition", "couche chime mot-clé", 2, 0.0),
    (6.35, "tick", "apparition", "surligneur turquoise", 2, 0.2),
    (7.30, "wh-B", "transition", "halo 2→3", 2, 0.0),
    # s3 — stats faibles, sonorité sombre
    (8.30, "tick", "apparition", "texte « Côté visites : »", 3, -0.3),
    (8.95, "tick", "apparition", "mot-clé « quasi rien » (grave)", 3, 0.0),
    (9.55, "pop", "apparition", "pop carte stats", 3, 0.0),
    (9.85, "gl-1", "glissement", "courbe plate qui se trace", 3, 0.0),
    (11.30, "wh-C", "transition", "halo 3→4", 3, 0.0),
    # s4 — la méthode, étapes en stéréo
    (12.30, "tick", "apparition", "texte « La méthode : »", 4, -0.3),
    (12.80, "tick", "apparition", "mot-clé « étape par étape »", 4, 0.3),
    (13.45, "tick", "apparition", "étape 01", 4, -0.4),
    (13.87, "tick", "apparition", "étape 02", 4, 0.0),
    (14.29, "tick", "apparition", "étape 03", 4, 0.4),
    (15.10, "wh-A", "transition", "halo 4→5", 4, 0.0),
    # s5 — mots-clés, barres en pitch + pan ascendants
    (16.10, "tick", "apparition", "texte « Tu trouves ce que »", 5, -0.3),
    (16.65, "tick", "apparition", "mot-clé « tes clients »", 5, 0.3),
    (17.65, "pop", "apparition", "pop carte mots-clés", 5, 0.0),
    (18.10, "pp-01", "apparition", "barre 1 (pitch + pan ascendants)", 5, -0.4),
    (18.36, "pp-02", "apparition", "barre 2 (pitch + pan ascendants)", 5, 0.0),
    (18.62, "pp-03", "apparition", "barre 3 (pitch + pan ascendants)", 5, 0.4),
    (19.50, "wh-B", "transition", "halo 5→6", 5, 0.0),
    # s6 — article + validation chaleureuse
    (20.50, "tick", "apparition", "texte « Tu réponds à une »", 6, -0.3),
    (21.05, "tick", "apparition", "mot-clé « vraie question »", 6, 0.3),
    (21.75, "pop", "apparition", "pop carte article", 6, 0.0),
    (22.30, "ch-A", "validation", "check article (chime chaud)", 6, 0.0),
    (23.50, "wh-C", "transition", "halo 6→7", 6, 0.0),
    # s7 — la progression, énergie montante
    (24.50, "tick", "apparition", "texte « Ta visibilité »", 7, -0.3),
    (25.10, "tick", "apparition", "mot-clé « progresse »", 7, 0.3),
    (25.80, "pop", "apparition", "pop carte progression", 7, 0.0),
    (26.20, "gl-2", "glissement", "courbe qui monte", 7, 0.0),
    (26.80, "tick", "apparition", "pointe de courbe 1", 7, -0.3),
    (27.15, "tick", "apparition", "pointe de courbe 2", 7, 0.3),
    (27.45, "tick", "apparition", "pointe de courbe 3", 7, 0.0),
    (27.90, "wh-A", "transition", "halo 7→8", 7, 0.0),
    # s8 — le moment fort : position #1
    (28.90, "tick", "apparition", "texte « Ton site »", 8, -0.3),
    (29.45, "tick", "apparition", "mot-clé « apparaît »", 8, 0.3),
    (30.15, "pop", "apparition", "pop carte recherche", 8, 0.0),
    (30.25, "riser-2", "apparition", "anticipation position #1", 8, 0.0),
    (30.60, "imp-2", "validation", "position #1 (impact)", 8, 0.0),
    (30.62, "ch-B", "validation", "couche chime position #1", 8, 0.0),
    (31.20, "ch-A", "validation", "confirmation résultat", 8, 0.0),
    (31.70, "wh-C", "transition", "halo 8→9", 8, 0.0),
    # s9 — modules, checks en montée stéréo
    (32.65, "tick", "apparition", "texte « La formation : »", 9, -0.3),
    (33.05, "tick", "apparition", "texte « Référencer son site »", 9, 0.0),
    (33.45, "tick", "apparition", "mot-clé formation", 9, 0.3),
    (33.95, "pop", "apparition", "pop carte modules", 9, 0.0),
    (34.40, "tw-02", "validation", "check module 1 (montée)", 9, -0.5),
    (34.62, "tw-05", "validation", "check module 2 (montée)", 9, -0.25),
    (34.84, "tw-06", "validation", "check module 3 (montée)", 9, 0.0),
    (35.06, "tw-07", "validation", "check module 4 (montée)", 9, 0.25),
    (35.28, "tw-08", "validation", "check module 5 (montée)", 9, 0.5),
    (35.60, "ch-B", "validation", "modules validés", 9, 0.0),
    (36.10, "wh-B", "transition", "halo 9→10", 9, 0.0),
    # s10 — finale
    (37.05, "tick", "apparition", "titre ligne 1", 10, -0.3),
    (37.35, "tick", "apparition", "titre ligne 2", 10, 0.3),
    (37.85, "wh-E", "transition", "trait turquoise", 10, 0.0),
    (38.20, "pop", "apparition", "pastille lien", 10, -0.2),
    (38.55, "pop", "apparition", "carte Instagram", 10, 0.2),
    (38.85, "riser-1", "validation", "anticipation finale", 10, 0.0),
    (39.40, "logo-final", "validation", "écran final marque", 10, 0.0),
]


def _pic_dbfs(f: Path) -> float:
    r = subprocess.run([FF, "-hide_banner", "-i", str(f), "-af",
                        "astats=measure_perchannel=none:measure_overall=Peak_level",
                        "-f", "null", "-"], capture_output=True, text=True)
    import re
    m = re.findall(r"Peak level dB:\s*(-?[\d.]+)", r.stderr)
    return float(m[-1]) if m else -90.0


def construire_variantes() -> dict:
    fichiers, manifeste = {}, []
    for slug, (src, chaine) in VARIANTS.items():
        sortie = DER / f"{slug}.wav"
        brut = DER / f"_{slug}_brut.wav"
        cmd = [FF, "-y", "-loglevel", "error", "-i", str(SRC / src)]
        if chaine:
            cmd += ["-af", ",".join(chaine)]
        cmd += ["-ac", "2", "-ar", "48000", str(brut)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{slug} : {r.stderr[-300:]}")
        pic = _pic_dbfs(brut)
        vol = -6.0 - pic
        r2 = subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(brut),
                             "-af", f"volume={vol:.2f}dB", "-ac", "2", "-ar", "48000",
                             str(sortie)], capture_output=True, text=True)
        brut.unlink()
        if r2.returncode != 0:
            raise RuntimeError(f"{slug} normalisation : {r2.stderr[-300:]}")
        fichiers[slug] = sortie
        manifeste.append({"slug": slug, "source_sfxmint": src,
                          "chaine_dsp": chaine + [f"volume={vol:.2f}dB (normalisation crête à -6 dBFS)"],
                          "licence": "CC0-1.0",
                          "fichier": str(sortie.relative_to(RACINE))})
    (DER / "manifest.json").write_text(json.dumps({
        "note": "Variantes dérivées uniquement des fichiers SFXMint réels embarqués "
                "(sfxmint-original/examples/remotion/originals, CC0 1.0). Kit UI standard : "
                "un échantillon réel décliné en hauteurs (asetrate) + traitement (lowpass, "
                "aecho, areverse, afade, pan). Aucune synthèse, aucun son inventé.",
        "variantes": manifeste}, ensure_ascii=False, indent=2))
    return fichiers


def cues() -> list:
    C = []
    familles_auto = {"tick": [f"tw-{i:02d}" for i in range(1, 13)],
                     "pop": [f"pp-{i:02d}" for i in range(1, 6)]}
    compte = {v: 0 for v in sum(familles_auto.values(), [])}
    for (t, fam, typ, desc, sc, pan) in CRUD:
        if fam in compte:
            compte[fam] += 1
    for (t, fam, typ, desc, sc, pan) in CRUD:
        if fam in familles_auto:
            k = 0
            vs = familles_auto[fam]
            while compte[vs[k % len(vs)]] >= 3:
                k += 1
            slug = vs[k % len(vs)]
            compte[slug] += 1
        else:
            slug = fam
        gain = {"tw": GAIN_TICK, "pp": GAIN_POP, "wh": GAIN_WHOOSH,
                "imp": GAIN_IMPACT, "ch": GAIN_CHIME, "gl": GAIN_GLIDE,
                "riser": GAIN_RISER, "logo": GAIN_LOGO}[slug.split("-")[0]]
        if desc.startswith("couche"):
            gain = GAIN_CHIME_LAYER
        C.append({"t_s": t, "slug": slug, "type_evenement": typ,
                  "description": desc, "scene": sc, "pan": pan, "gain_db": gain})
    return sorted(C, key=lambda c: c["t_s"])


def main():
    fichiers = construire_variantes()
    plan = cues()
    video = RACINE / "video" / "cortex-business-seo-motion-9x16.mp4"
    sortie = RACINE / "quality-reports" / "promo-seo" / "promo-seo-avec-sfx-v3.mp4"
    res = mixer(video, plan, fichiers, sortie)
    print(f"mix OK : {len(res['poses'])} poses, mesures: {res['mesures_mix']}")

    evenements = [{"t_s": c["t_s"], "type": c["type_evenement"],
                   "description": c["description"], "scene": c["scene"]} for c in plan]
    passe = RACINE / "quality-reports" / "promo-seo" / "iris-mix-v3"
    etape4 = inspecter_audio(sortie, passe)
    etape5 = controler_plan(res["poses"], evenements, res["poses"])
    print("étape 4 :", json.dumps(etape4["constats"], ensure_ascii=False)[:300])
    print("étape 5 ok:", etape5["ok"], "| erreurs:", etape5["erreurs"])
    print("avertissements:", len(etape5["avertissements"]), etape5["avertissements"][:8])

    (RACINE / "quality-reports" / "promo-seo" / "plan_sonore.json").write_text(json.dumps({
        "version": "3-dynamique",
        "note": "Kit de sound design : 4 fichiers SFXMint réels (CC0) déclinés en timbres "
                "chauds (lowpass + écho court), pan stéréo suivant les visuels, risers "
                "d'anticipation, couches chime sur les impacts, arc dynamique. Alignement "
                "par pic acoustique (règle SFXMint). Détail des chaînes : sons-derives-v3/manifest.json",
        "evenements_visuels": evenements,
        "poses": res["poses"],
        "mesures_mix": res["mesures_mix"],
        "etape4_inspection_audio": etape4["constats"],
        "etape5_controle": etape5,
    }, ensure_ascii=False, indent=2))
    print("plan_sonore.json mis à jour")


if __name__ == "__main__":
    main()
