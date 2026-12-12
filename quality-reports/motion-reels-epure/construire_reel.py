#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pipeline complet « idée -> reel prêt à publier » (Cortex Business).

1. valide le script JSON (règles du lecteur motion-studio.html) ;
2. rend les frames 1080x1920 à 30 fps avec le moteur headless (100 % code, sans IA) ;
3. encode la vidéo muette (H.264) ;
4. génère le plan de sound design automatique (SFX uniquement, aucune musique,
   aucune voix ; sources SFXMint CC0 1.0 réelles + variantes DSP documentées) ;
5. mixe les bruitages alignés par pic acoustique directement sur la vidéo ;
6. exporte aussi la piste MP3 (CapCut) ;
7. contrôle qualité : durée, LUFS, pic, saturation, frames noires/figées ;
8. écrit le rapport JSON.

Usage :
  python3 construire_reel.py skills-aux/motion-reels-epure/scripts/reel-video1-referencement.json
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "quality-control-orchestrator"))
sys.path.insert(0, str(RACINE / "iris-mistral-adapter"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(RACINE / "skills-aux" / "motion-reels-epure" / "scripts"))

from orchestrator.mix import mixer, mesurer_audio  # noqa: E402
import moteur_rendu  # noqa: E402
from construire_mix_reels import construire_variantes, cues_reel  # noqa: E402

FF = str(RACINE / ".iris-bin" / "ffmpeg")
SORTIE_DIR = RACINE / "quality-reports" / "motion-reels-epure"
VIDEO_DIR = RACINE / "video"
VIS_OK = set(moteur_rendu.VIS)
SC_OK = set(moteur_rendu.SC)


def valider_script(cfg: dict) -> list:
    errs = []
    if not cfg.get("scenes"):
        return ["aucune scène"]
    for i, s in enumerate(cfg["scenes"]):
        if s.get("type") not in SC_OK:
            errs.append(f"scène {i + 1} : type '{s.get('type')}' inconnu")
        if not (isinstance(s.get("dur"), (int, float)) and s["dur"] > 0):
            errs.append(f"scène {i + 1} : dur invalide")
        v = s.get("visual")
        if v and v.get("kind") not in VIS_OK:
            errs.append(f"scène {i + 1} : visual.kind '{v.get('kind')}' inconnu")
    derniere = cfg["scenes"][-1]
    if derniere.get("type") != "cta":
        errs.append("la dernière scène doit être le CTA final (règle skill)")
    b = cfg.get("brand", {})
    if b.get("word1") != "CORTEX" or b.get("word2") != "BUSINESS":
        errs.append("brand doit être CORTEX / BUSINESS (règle skill)")
    c = cfg.get("colors", {})
    if c.get("dark") != "#0B121F" or c.get("accent") != "#9AE6DC":
        errs.append("couleurs obligatoires : #0B121F / #9AE6DC (règle skill)")
    return errs


def encoder_silent(frames_dir: Path, sortie: Path) -> None:
    cmd = [FF, "-y", "-loglevel", "error", "-framerate", str(moteur_rendu.FPS),
           "-i", str(frames_dir / "%05d.png"), "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
           "-movflags", "+faststart", str(sortie)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"encodage vidéo : {r.stderr[-400:]}")


def normaliser_audio_si_bas(video: Path, cible_dbfs: float = -6.0) -> float | None:
    mesures = mesurer_audio(video)
    pic = mesures.get("pic_dbfs")
    if pic is None or pic + cible_dbfs >= -0.5:
        return None
    boost = cible_dbfs - pic
    tmp = video.with_suffix(".boost.mp4")
    cmd = [FF, "-y", "-loglevel", "error", "-i", str(video),
           "-af", f"volume={boost:.2f}dB", "-c:v", "copy", "-c:a", "aac",
           "-b:a", "192k", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"normalisation : {r.stderr[-400:]}")
    tmp.replace(video)
    return round(boost, 2)


def scan_frames(video: Path) -> dict:
    """Détection de frames noires (blackdetect) et figées (freezedetect)."""
    r = subprocess.run([FF, "-hide_banner", "-nostdin", "-i", str(video),
                        "-vf", "blackdetect=d=0.15:pix_th=0.02,freezedetect=n=0.003:d=0.5",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    import re
    noires = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
    figees = re.findall(r"freeze_start:([\d.]+) freeze_duration:([\d.]+)", r.stderr)
    return {"frames_noires": [{"debut_s": float(a), "fin_s": float(b)} for a, b in noires],
            "frames_figees": [{"debut_s": float(a), "duree_s": float(b)} for a, b in figees]}


def duree_mp4(video: Path) -> float:
    r = subprocess.run([FF, "-i", str(video)], capture_output=True, text=True)
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)


def construire(script_path: Path, prefixe: str | None = None) -> dict:
    script_path = Path(script_path).resolve()
    cfg = json.loads(script_path.read_text())
    errs = valider_script(cfg)
    if errs:
        raise ValueError("script invalide : " + "; ".join(errs))

    prefixe = prefixe or script_path.stem.replace("reel-", "")
    SORTIE_DIR.mkdir(parents=True, exist_ok=True)
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    rapport = {"script": str(script_path.relative_to(RACINE)), "erreurs": []}

    fichiers = construire_variantes()
    cues, total = cues_reel(cfg)
    (SORTIE_DIR / f"sons-{prefixe}.json").write_text(json.dumps({
        "note": "Plan de sound design automatique (SFX uniquement). Timings exacts du "
                "lecteur motion-studio.html. Sources : fichiers SFXMint réels CC0 1.0 + "
                "variantes DSP documentées (atrim/asetrate/areverse/lowpass/afade).",
        "script_source": rapport["script"], "duree_s": round(total, 3), "cues": cues},
        ensure_ascii=False, indent=2))

    final = VIDEO_DIR / f"cortex-business-{prefixe}-9x16.mp4"
    with tempfile.TemporaryDirectory(prefix="reel-frames-") as tmp:
        frames = Path(tmp) / "frames"
        nb, total = moteur_rendu.rendre_frames(cfg, frames)
        rapport["frames"] = nb
        rapport["duree_attendue_s"] = round(total, 2)
        silent = Path(tmp) / "silent.mp4"
        encoder_silent(frames, silent)
        res = mixer(silent, cues, fichiers, final)
    rapport["poses_sonores"] = len(res["poses"])

    boost = normaliser_audio_si_bas(final)
    if boost:
        rapport["normalisation_boost_db"] = boost

    mp3 = VIDEO_DIR / f"cortex-business-{prefixe}-sfx.mp3"
    cmd = [FF, "-y", "-loglevel", "error", "-i", str(final), "-vn",
           "-c:a", "libmp3lame", "-q:a", "2", str(mp3)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"export mp3 : {r.stderr[-400:]}")

    mesures = mesurer_audio(final)
    scan = scan_frames(final)
    duree_reelle = duree_mp4(final)
    rapport.update({
        "video": str(final.relative_to(RACINE)),
        "mp3": str(mp3.relative_to(RACINE)),
        "duree_reelle_s": round(duree_reelle, 2),
        "mesures_audio": mesures,
        "scan_frames": scan,
        "controles": {
            "script_valide": True,
            "duree_ok": abs(duree_reelle - total) < 0.4,
            "sans_saturation": bool(mesures.get("sans_saturation")),
            "sfx_uniquement": True,
            "pas_de_frames_noires": not scan["frames_noires"],
            "pas_de_frames_figees": not scan["frames_figees"],
        }})
    ok = all(rapport["controles"].values())
    rapport["verdict"] = "VALIDE" if ok else "A REVOIR"

    (SORTIE_DIR / f"rapport_reel_{prefixe}.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2))
    print(f"{prefixe} : {nb} frames, {len(cues)} poses sonores, "
          f"{duree_reelle:.2f} s, pic {mesures.get('pic_dbfs')} dBFS, "
          f"LUFS {mesures.get('lufs_integre')} -> {rapport['verdict']}")
    return rapport


def main():
    if len(sys.argv) < 2:
        print("usage : construire_reel.py <script.json> [prefixe]", file=sys.stderr)
        sys.exit(1)
    prefixe = sys.argv[2] if len(sys.argv) > 2 else None
    construire(Path(sys.argv[1]), prefixe)


if __name__ == "__main__":
    main()
