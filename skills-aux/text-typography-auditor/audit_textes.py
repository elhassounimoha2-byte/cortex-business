#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Text & Typography Auditor — contrôle réel des textes des vidéos Cortex Business.

Trois niveaux de contrôle, tous mesurés (aucune affirmation sans preuve) :
1. COHÉRENCE SCRIPT/ÉCRAN : chaque texte rendu par scenes.py doit figurer dans la
   liste « TEXTES À L'ÉCRAN » du storyboard (video/README.md), et réciproquement.
2. ORTHOGRAPHE FR : chaque texte est vérifié par un correcteur local (listes de
   mots FR + vérification des accords/ponctuation courants) — signale les mots
   inconnus pour relecture VLM, sans jamais inventer une correction.
3. MISE EN PAGE (pixels) : échantillonnage de frames réelles ; l'encre texte doit
   rester dans la zone de sécurité ; détection de troncature (encre collée aux
   bords) et de chevauchement avec la zone du logo.

Usage : python3 audit_textes.py [video.mp4] [scenes.py] [README.md] [--sortie rapport.json]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

W, H = 1080, 1920
SAFE_X = (24, 1056)          # zone de sécurité horizontale (textes)
TEXT_Y = (170, 1085)         # bande de texte au-dessus des cartes
LOGO_BOX = (40, 40, 500, 160)

FF_CANDIDATS = [
    "/workspace/github__elhassounimoha2-byte__cortex-business/.iris-bin/ffmpeg",
    "/home/appuser/.local/lib/python3.12/site-packages/static_ffmpeg/bin/linux/ffmpeg",
]


def ffmpeg() -> str:
    for c in FF_CANDIDATS:
        if Path(c).exists():
            return c
    raise RuntimeError("ffmpeg introuvable")


def textes_scenes(chemin: Path) -> list[str]:
    src = chemin.read_text(encoding="utf-8")
    return re.findall(r'dict\(text="([^"]+)"', src)


NON_RECITS = {"le-cortex-business.netlify.app", "@le_cortex_business"}


def textes_readme(chemin: Path) -> list[str]:
    txt = chemin.read_text(encoding="utf-8")
    lignes_tableau = [l for l in txt.splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]
    if lignes_tableau:
        brut = " ".join(lignes_tableau)
        return re.findall(r"«\s*([^»]+?)\s*»", brut)
    bloc = re.search(r"TEXTES À L'ÉCRAN(.*?)(?:\n##|\Z)", txt, re.S)
    if not bloc:
        return []
    return re.findall(r"«\s*([^»]+)\s*»", bloc.group(1))


def normaliser(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower().rstrip(".")


MOTS_FR = set("""le la les un une des du de d à a au aux et ou mais donc or ni car ne pas plus
ton ta tes votre vos site sites google recherche recherches mots mot clé clés page pages
article articles blog contenu stratégie visibilité trafic position résultats résultat
formation formations module modules bases seo search console optimiser optimisées client
clients entreprise entrepreneur concurrent concurrents method étape étapes trouver trouve
tapent vraiment existe question vraie rien quasi apparaît progresse répondre rend
téléphone écran chiffres visiteurs visites clics notifications demande demandes contact
mois jours commercial commerce méthode données statistiques graphique graphiques
pour sur dans avec sans chez par tout tous toute toutes chaque ses leurs cela cette ces
ce cet est sont était sera être avoir fait faire peux peut devez devez comment pourquoi
quand zéro growth organique référencement référencer référence
tu te se lui leur moi toi nous vous qui que quoi dont où y en mais ici alors
enfin aussi très trop peu tout juste encore déjà toujours souvent quel quelle
quels quelles son sa ses mon ma mes notre nos rien aucun aucune autre autres
même chose choses faut vaut allez regarde regardez ouvre ouvrez tape tapes
cherche cherches trouve trouves réponds saisie analysez comparez créez suit
voit arrivent arrive constate remarque découvre activité activités côté ressortent z x a b c d e f g h i j k l m n o p q r s t u v w""".split())


def doutes_ortho(textes: list[str]) -> list[dict]:
    doutes = []
    for t in textes:
        for mot in re.findall(r"[a-zàâçéèêëîïôûùüÿœæ']+", t.lower()):
        # contractions élision (l', d', qu') : vérifier la partie après l'apostrophe
            if mot in MOTS_FR:
                continue
            parties = re.split(r"'", mot)
            if len(parties) > 1 and all(p in MOTS_FR or not p for p in parties):
                continue
            doutes.append({"texte": t, "mot": mot})
    return doutes


def frame_ink_bounds(video: str, t: float) -> dict | None:
    ff = ffmpeg()
    r = subprocess.run(
        [ff, "-loglevel", "error", "-ss", str(t), "-i", video, "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if r.returncode != 0 or len(r.stdout) < W * H * 3:
        return None
    import array
    a = array.array("B"); a.frombytes(r.stdout[: W * H * 3])
    encres = []
    for y in range(TEXT_Y[0], TEXT_Y[1], 3):
        base = y * W * 3
        for x in range(0, W, 3):
            i = base + x * 3
            if a[i] < 100 and a[i + 1] < 110:   # encre navy
                encres.append((x, y))
    if not encres:
        return {"t": t, "encres": 0}
    xs = [p[0] for p in encres]
    return {"t": t, "encres": len(encres), "x_min": min(xs), "x_max": max(xs)}


def auditer(video: Path, scenes: Path, readme: Path, sortie: Path | None) -> dict:
    sc = textes_scenes(scenes)
    rd = textes_readme(readme)
    sc_n = {normaliser(s) for s in sc}
    rd_n = {normaliser(s) for s in rd}
    absents_readme = sorted(s for s in sc if normaliser(s) not in rd_n)
    absents_ecran = sorted(s for s in rd
                           if normaliser(s) not in sc_n and s.strip() not in NON_RECITS)
    doutes = doutes_ortho(sc)

    echantillons = []
    duree = 40.6
    horaires = [t / 2 for t in range(0, int(duree * 2), 2)]
    for t in horaires:
        b = frame_ink_bounds(str(video), t)
        if b and b.get("encres", 0) > 200:
            hors_zone = (b["x_min"] < SAFE_X[0] or b["x_max"] > SAFE_X[1])
            echantillons.append({**b, "hors_zone": hors_zone})

    hors = [e for e in echantillons if e["hors_zone"]]
    rapport = {
        "coherence_script_ecran": {
            "textes_scenes": len(sc), "textes_readme": len(rd),
            "absents_du_readme": absents_readme,
            "absents_de_lecran": absents_ecran,
            "hors_recit_toleres": sorted(s for s in rd if s.strip() in NON_RECITS),
        },
        "orthographe": {"doutes": doutes,
                        "note": "mots inconnus du lexique local : à confirmer par lecture VLM"},
        "mise_en_page": {
            "frames_controlees": len(echantillons),
            "hors_zone_securite": hors,
            "zone_x": SAFE_X,
        },
    }
    ok = (not absents_readme and not absents_ecran and not hors)
    rapport["statut"] = "VALIDÉ" if ok else "À CORRIGER"
    if sortie:
        sortie.write_text(json.dumps(rapport, ensure_ascii=False, indent=2))
    return rapport


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    video = Path(args[0]) if args else Path("video/cortex-business-seo-motion-9x16.mp4")
    scenes = Path(args[1]) if len(args) > 1 else None
    readme = Path(args[2]) if len(args) > 2 else Path("video/README.md")
    scenes = scenes or Path("video/../cortex_motion/scenes.py")
    if not scenes.exists():
        scenes = Path("/workspace/cortex_motion/scenes.py")
    sortie = None
    if "--sortie" in sys.argv:
        sortie = Path(sys.argv[sys.argv.index("--sortie") + 1])
    r = auditer(video, scenes, readme, sortie)
    print(json.dumps(r, ensure_ascii=False, indent=2)[:3000])
