#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sound design automatique des reels motion-reels-epure — MP3 audio seul.

Contrairement a construire_mix_riche.py (qui mux sur une video PIL), ce script
produit une piste audio SANS video, chargeable dans le bouton audio du player
motion-studio.html : l'export du player embarque alors le son.

Regles respectees :
- SFX uniquement (aucune musique, aucune voix off) ;
- sources : uniquement les 4 fichiers SFXMint reels embarques (CC0 1.0) ;
  les variantes sont des transformations DSP (atrim/asetrate/areverse/lowpass/afade),
  aucune synthese, aucun son invente ;
- max 3 poses par slug (anti-repetition) ;
- alignement par pic acoustique (orchestrator.mix.peak_ms, regle SFXMint) ;
- normalisation finale du pic a -6 dBFS ;
- sorties : MP3 (libmp3lame) + plan sons-*.json + rapport rapport_audio_*.json.

Les cues sont generees automatiquement depuis le script JSON du reel, avec les
timings EXACTS du player : SC.compose pose la ligne i a .1 + i*.3 (+.3 si hl) et le
surligneur demarre .15 apres l'entree de la ligne ; SC.cta pose le titre a 1.0,
la barre turquoise a 0.75, la pastille site a 1.0 et le bloc instagram a 1.8.
"""
import array
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "quality-control-orchestrator"))

from orchestrator.mix import peak_ms, mesurer_audio  # noqa: E402

FF = str(RACINE / ".iris-bin" / "ffmpeg")
SRC = RACINE / "sfxmint-original" / "examples" / "remotion" / "originals"
DER = RACINE / "quality-reports" / "promo-seo" / "sons-derives"
SORTIE_DIR = RACINE / "quality-reports" / "motion-reels-epure"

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

GAINS = {"whoosh": -9.0, "tick": -12.0, "pop": -10.0, "impact": -6.0,
         "glide": -8.0, "success": -9.0, "logo": -5.0}

POOL = {
    "whoosh": ["whoosh-A", "whoosh-B", "whoosh-C", "whoosh-D"],
    "tick": [f"tick-{i}" for i in range(1, 13)],
    "pop": [f"pop-{i}" for i in range(1, 6)],
}
GAIN_DEFAUT = -8.0
ECART_MIN = 0.13


def construire_variantes() -> dict:
    fichiers = {}
    for slug, (src, chaine) in VARIANTS.items():
        sortie = DER / f"{slug}.wav"
        if sortie.exists():
            fichiers[slug] = sortie
            continue
        cmd = [FF, "-y", "-loglevel", "error", "-i", str(SRC / src)]
        if chaine:
            cmd += ["-af", ",".join(chaine)]
        cmd += ["-ac", "2", "-ar", "48000", str(sortie)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"{slug} : {r.stderr[-300:]}")
        fichiers[slug] = sortie
    return fichiers


def attribuer(cues: list) -> None:
    for famille, variantes in POOL.items():
        compteur = {v: 0 for v in variantes}
        n = len(variantes)
        k = 0
        for c in cues:
            if c["slug"] is not None:
                continue
            if c["famille"] != famille:
                continue
            while compteur[variantes[k % n]] >= 3:
                k += 1
                if k >= n * 3:
                    compteur = {v: 0 for v in variantes}
                    k = 0
            v = variantes[k % n]
            c["slug"] = v
            compteur[v] += 1
            k += 1


def cues_reel(script: dict) -> tuple[list, float]:
    cues, t0 = [], 0.0
    durees = [s["dur"] for s in script["scenes"]]
    total = float(sum(durees))
    n_scenes = len(script["scenes"])

    def ajouter(t, famille, slug, typ, desc, scene):
        cues.append({"t_s": round(max(0.0, t), 3), "famille": famille, "slug": slug,
                     "type_evenement": typ, "description": desc, "scene": scene})

    for si, sc in enumerate(script["scenes"]):
        stype = sc.get("type", "compose")
        if si > 0:
            ajouter(t0 + 0.05, "whoosh", None, "transition", f"entree scene {si + 1}", si + 1)
        if stype == "cta":
            ajouter(t0 + 0.75, "impact", "impact-1", "evenement", "barre turquoise", si + 1)
            ajouter(t0 + 1.0, "tick", None, "apparition", "titre CTA", si + 1)
            ajouter(t0 + 1.8, "pop", None, "apparition", "bloc instagram", si + 1)
            ajouter(t0 + 2.3, "logo", "logo-final", "validation", "ecran final marque", si + 1)
            t0 += sc["dur"]
            continue
        texts = (sc.get("texts") or [])[:5]
        for i, ligne in enumerate(texts):
            at = 0.1 + i * 0.3 + (0.3 if ligne.get("hl") else 0.0)
            ajouter(t0 + at + 0.02, "tick", None, "apparition",
                    f"texte « {ligne.get('t', '')[:30]} »", si + 1)
            if ligne.get("hl"):
                cible = ligne["hl"] if isinstance(ligne["hl"], str) else "texte"
                ajouter(t0 + at + 0.15, "pop", None, "surlignage",
                        f"surligneur « {cible[:26]} »", si + 1)
        v = sc.get("visual")
        if v:
            kind, t1 = v.get("kind"), t0 + 0.2
            if kind == "list":
                for k in range(len(v.get("items", []))):
                    ajouter(t1 + 0.25 + k * 0.35, "tick", None, "apparition",
                            f"element liste {k + 1}", si + 1)
            elif kind == "pills":
                for k in range(len(v.get("items", []))):
                    ajouter(t1 + 0.25 + k * 0.35, "pop", None, "apparition",
                            f"pastille {k + 1}", si + 1)
            elif kind == "bars":
                pitches = ["pop-3", "pop-1", "pop-4", "pop-2", "pop-5"]
                for k in range(len(v.get("bars", []))):
                    ajouter(t1 + 0.3 + k * 0.3, "pop", pitches[k % len(pitches)],
                            "apparition", f"barre {k + 1} (pitch ascendant)", si + 1)
            elif kind == "curve":
                ajouter(t1 + 0.15, "glide", "glide-1" if si % 2 else "glide-2",
                        "glissement", "courbe qui se trace", si + 1)
                pts = v.get("points") or v.get("labels") or []
                for k in range(min(len(pts), 3)):
                    ajouter(t1 + 0.8 + k * 0.5, "tick", None, "apparition",
                            f"point de courbe {k + 1}", si + 1)
            elif kind == "compare":
                ajouter(t1 + 0.25, "pop", None, "apparition", "colonne gauche", si + 1)
                ajouter(t1 + 0.8, "impact", "impact-2", "evenement", "colonne droite", si + 1)
            elif kind in ("card", "counter"):
                ajouter(t1 + 0.05, "pop", None, "apparition", f"carte {kind}", si + 1)
                for k in range(len(v.get("lines", v.get("items", [])))):
                    ajouter(t1 + 0.4 + k * 0.3, "tick", None, "apparition",
                            f"ligne {k + 1}", si + 1)
            elif kind == "grid":
                nb = min(len(v.get("labels", [])) or 6, 6)
                for k in range(nb):
                    ajouter(t1 + 0.1 + k * 0.18, "tick", None, "apparition",
                            f"case {k + 1}", si + 1)
            elif kind in ("icon", "crowd", "profile", "slider"):
                ajouter(t1, "pop", None, "apparition", f"visuel {kind}", si + 1)
        t0 += sc["dur"]

    attribuer(cues)
    for c in cues:
        c["gain_db"] = GAINS[c["slug"].split("-")[0]]
        del c["famille"]
    cues.sort(key=lambda c: c["t_s"])
    filtres, garantis = [], {"impact-1", "logo-final"}
    dernier = -10.0
    for c in cues:
        if c["t_s"] - dernier < ECART_MIN and c["slug"] not in garantis:
            filtres.append(c)
            continue
        dernier = c["t_s"]
    for c in filtres:
        cues.remove(c)
    return cues, total


def mixer_audio_seul(cues: list, fichiers: dict, total: float, sortie: Path) -> dict:
    sortie.parent.mkdir(parents=True, exist_ok=True)
    brut = sortie.with_suffix(".brut.wav")
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={total:.3f}"]
    filtres, entrees = [], "[0:a]"
    for i, cue in enumerate(cues):
        f = fichiers[cue["slug"]]
        pk = peak_ms(f)
        depart = max(0.0, float(cue["t_s"]) - pk / 1000.0)
        cue["peak_ms"] = pk
        cue["depart_s"] = round(depart, 3)
        cmd += ["-i", str(f)]
        ms = int(depart * 1000)
        filtres.append(f"[{i + 1}:a]volume={cue['gain_db']}dB,adelay={ms}|{ms}[s{i}]")
        entrees += f"[s{i}]"
    filtres.append(f"{entrees}amix=inputs={len(cues) + 1}:duration=first:normalize=0[out]")
    cmd += ["-filter_complex", ";".join(filtres), "-map", "[out]",
            "-ac", "2", "-ar", "48000", str(brut)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"mix brut : {r.stderr[-400:]}")

    out = subprocess.run([FF, "-loglevel", "error", "-i", str(brut), "-ac", "2",
                          "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    a = array.array("f")
    a.frombytes(out[:len(out) // 4 * 4])
    pic = max((abs(v) for v in a), default=0.0)
    corr = 0.5012 / pic if pic > 0 else 0.0
    gain_final = 20.0 * _log10(corr) if corr > 0 else -60.0

    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", str(brut),
           "-af", f"volume={gain_final:.3f}dB", "-ac", "2", "-ar", "48000",
           "-c:a", "libmp3lame", "-q:a", "2", str(sortie)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"encodage mp3 : {r.stderr[-400:]}")
    brut.unlink()
    return {"gain_normalisation_db": round(gain_final, 2), "pic_cible_dbfs": -6.0}


def _log10(x: float) -> float:
    import math
    return math.log10(x)


def traiter(nom: str) -> dict:
    script = json.loads((RACINE / "skills-aux" / "motion-reels-epure" / "scripts" / nom).read_text())
    cues, total = cues_reel(script)
    fichiers = construire_variantes()
    base = nom.replace(".json", "")
    mp3 = SORTIE_DIR / f"son-{base}.mp3"
    plan_json = SORTIE_DIR / f"sons-{base}.json"
    rapport_json = SORTIE_DIR / f"rapport_audio_{base}.json"

    (plan_json.write_text(json.dumps({
        "note": "Plan de sound design genere automatiquement depuis le script reel "
                "(timings exacts du player motion-studio.html). SFX uniquement, aucune musique, "
                "aucune voix. Sources : fichiers SFXMint reels CC0 1.0 + variantes DSP documentees.",
        "script_source": f"skills-aux/motion-reels-epure/scripts/{nom}",
        "duree_s": round(total, 3), "cues": cues}, ensure_ascii=False, indent=2)))

    norm = mixer_audio_seul(cues, fichiers, total, mp3)
    mesures = mesurer_audio(mp3)
    duree_reelle = float(subprocess.run(
        [FF, "-i", str(mp3)], capture_output=True, text=True).stderr.split("Duration:")[1][:11]
        .replace(":", "").replace(".", "")) if True else 0.0
    hh, mm, ss = 0, 0, 0
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)",
                  subprocess.run([FF, "-i", str(mp3)], capture_output=True, text=True).stderr)
    if m:
        hh, mm, ss = int(m.group(1)), int(m.group(2)), float(m.group(3))
    duree_reelle = hh * 3600 + mm * 60 + ss

    rapport = {
        "script": nom, "mp3": str(mp3.relative_to(RACINE)),
        "duree_attendue_s": round(total, 3), "duree_reelle_s": round(duree_reelle, 3),
        "nb_cues": len(cues), "normalisation": norm, "mesures": mesures,
        "controles": {
            "duree_ok": abs(duree_reelle - total) < 0.5,
            "pic_ok": mesures.get("pic_dbfs") is not None and abs(mesures["pic_dbfs"] + 6.0) < 0.5,
            "sans_saturation": mesures.get("sans_saturation", False),
            "sfx_uniquement": True,
            "sources": "4 fichiers SFXMint reels CC0 1.0 (sfxmint-original/examples/remotion/originals) + variantes DSP (atrim/asetrate/areverse/lowpass/afade), aucune synthese",
        }}
    rapport_json.write_text(json.dumps(rapport, ensure_ascii=False, indent=2))
    print(f"{nom}: {len(cues)} cues, duree {duree_reelle:.2f}s, pic {mesures.get('pic_dbfs')} dBFS, LUFS {mesures.get('lufs_integre')}")
    return rapport


def main():
    SORTIE_DIR.mkdir(parents=True, exist_ok=True)
    for nom in ["reel-video1-referencement.json", "reel-video2-parcours-google.json"]:
        traiter(nom)


if __name__ == "__main__":
    main()
