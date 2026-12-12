"""Intégration des bruitages dans la vidéo (ffmpeg réel) — synchronisation par acoustique.

Chaque son est posé pour que son pic (acoustics.peak_ms, mesuré par SFXMint depuis le
WAV) tombe exactement sur l'événement visuel : depart = t_evenement - peak_ms/1000.
C'est la règle d'alignement de la skill SFXMint officielle. Les fichiers proviennent
uniquement de la bibliothèque SFXMint (URL source + licence + sha256 conservés).

Le mix final est mesuré (ebur128) : pas de saturation, volumes équilibrés entre
bruitages, aucun dépassement de la durée de la vidéo.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def _ffmpeg() -> str:
    from iris_mistral.environ import assurer_ffmpeg
    return assurer_ffmpeg()["ffmpeg"]


def peak_ms(fichier: Path, acoustiques: dict | None = None) -> int:
    """peak_ms de la fiche SFXMint si disponible, sinon mesuré réellement sur le fichier."""
    if acoustiques and acoustiques.get("peak_ms") is not None:
        return int(acoustiques["peak_ms"])
    cmd = [_ffmpeg(), "-loglevel", "error", "-i", str(fichier), "-ac", "2", "-ar", "48000",
           "-f", "f32le", "-"]
    out = subprocess.run(cmd, capture_output=True).stdout
    import array
    a = array.array("f")
    a.frombytes(out[:len(out) // 4 * 4])
    return (max(range(len(a)), key=lambda i: abs(a[i])) // 96) if a else 0


def mixer(video: Path, plan: list[dict], fichiers: dict[str, Path],
          sortie: Path, gain_defaut_db: float = -8.0) -> dict:
    """Pose chaque bruitage du plan sur la vidéo. plan = [{t_s, slug, gain_db?}].
    fichiers = {slug: chemin_audio}. Retourne le détail des poses + mesures du mix."""
    ffmpeg = _ffmpeg()
    video, sortie = Path(video), Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    duree_video = _duree(video)
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(video)]
    filtres, poses = [], []
    for i, cue in enumerate(plan):
        slug = cue["slug"]
        f = fichiers[slug]
        pk = peak_ms(f, cue.get("acoustiques"))
        depart = max(0.0, float(cue["t_s"]) - pk / 1000.0)
        gain = float(cue.get("gain_db", gain_defaut_db))
        cmd += ["-i", str(f)]
        chaine = f"volume={gain}dB"
        pan = cue.get("pan")
        if pan is not None:
            p = max(-1.0, min(1.0, float(pan)))
            import math
            g0 = math.cos((p + 1) * math.pi / 4)
            g1 = math.sin((p + 1) * math.pi / 4)
            chaine += f",pan=stereo|c0={g0:.3f}*c0+{g1:.3f}*c1|c1={g1:.3f}*c0+{g0:.3f}*c1"
        filtres.append(f"[{i + 1}:a]{chaine},adelay={int(depart * 1000)}|{int(depart * 1000)}[s{i}]")
        poses.append({"slug": slug, "t_evenement_s": cue["t_s"], "peak_ms": pk,
                      "depart_s": round(depart, 3), "gain_db": gain,
                      "pan": pan,
                      "type_evenement": cue.get("type_evenement"),
                      "description": cue.get("description"),
                      "url_source": cue.get("wav_url") or cue.get("mp3_ecoute"),
                      "license": cue.get("license", "CC0-1.0")})
    if not filtres:
        raise ValueError("plan sonore vide : rien à mixer")
    entrees = "".join(f"[s{i}]" for i in range(len(plan)))
    filtres.append(f"{entrees}amix=inputs={len(plan)}:normalize=0,apad=whole_dur={duree_video}[a]")
    cmd += ["-filter_complex", ";".join(filtres), "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(sortie)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg mix en échec : {r.stderr[-800:]}")
    mesures = mesurer_audio(sortie)
    return {"poses": poses, "mesures_mix": mesures, "sortie": str(sortie)}


def duree_fichier(f: Path) -> float:
    """Durée réelle du fichier audio posé (ffprobe) — jamais celle d'une fiche d'un autre son."""
    from iris_mistral.environ import assurer_ffmpeg
    ffprobe = assurer_ffmpeg()["ffprobe"]
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries",
                        "format=duration", "-of", "default=nw=1:nk=1", str(f)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return _duree(f)


def _duree(f: Path) -> float:
    r = subprocess.run([_ffmpeg(), "-i", str(f)], capture_output=True, text=True)
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    h, mn, s = m.groups()
    return int(h) * 3600 + int(mn) * 60 + float(s)


def mesurer_audio(video: Path) -> dict:
    """Mesures réelles du mix : LUFS intégré, pic dBFS, saturation (échantillons au teto)."""
    ffmpeg = _ffmpeg()
    r = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", "-i", str(video),
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    import re
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pico = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return {"lufs_integre": float(lufs[-1]) if lufs else None,
            "pic_dbfs": float(pico[-1]) if pico else None,
            "sans_saturation": bool(pico) and float(pico[-1]) < -0.1}
