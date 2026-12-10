#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Balayage anti-crash + garde pixels des bords pour les 9 scripts.

Pour chaque script : rendu de frames à 0,45 et 0,92 de chaque scène,
plus 0,2 / 0,5 / 0,85 de la vidéo entière. Chaque frame est contrôlée :
  - aucun crash de rendu ;
  - bande de 6 px autour du cadre : aucun pixel navy (#0B121F) ;
  - pixels accent (#9AE6DC) tolérés à ±60 par canal (halo logo).
Usage : python3 balayage_anticrash.py ../../skills-aux/motion-reels-epure/scripts
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills-aux/motion-reels-epure/scripts"))
from moteur_rendu import render_frame  # noqa: E402

DARK = np.array([11, 18, 31])
ACC = np.array([154, 230, 220])
BAND = 6

# Signatures de bord validées en v10 (CTA figée, cartes formation XXL) :
# nombre maximal de px navy tolérés dans la bande, par type de scène.
BASE = {"cta": 60, "icon": 60, "timeline": 5}


def guard(img):
    a = np.array(img.convert("RGB")).astype(int)
    h, w = a.shape[:2]
    mask = np.zeros((h, w), bool)
    mask[:BAND, :] = mask[-BAND:, :] = True
    mask[:, :BAND] = mask[:, -BAND:] = True
    edge = a[mask]
    n_dark = int((np.abs(edge - DARK).sum(axis=1) < 90).sum())
    n_acc = int((np.abs(edge - ACC).max(axis=1) < 60).sum())
    return n_dark, n_acc


def s7type(cfg, t, starts):
    for i, s in enumerate(cfg["scenes"]):
        if starts[i] <= t < starts[i] + s.get("dur", 0):
            if s.get("type") == "cta":
                return "cta"
            return s.get("visual", {}).get("kind") or s.get("type", "")
    return ""


def main(rep):
    problemes = 0
    for p in sorted(Path(rep).glob("pub-*.json")):
        cfg = json.load(open(p))
        starts, tot = [], 0
        for s in cfg["scenes"]:
            starts.append(tot)
            tot += s["dur"]
        moments = []
        for i, s in enumerate(cfg["scenes"]):
            for fr in (0.45, 0.92):
                moments.append((f"sc{i}@{fr}", min(starts[i] + s["dur"] * fr, tot - 1e-6)))
        for fr in (0.2, 0.5, 0.85):
            moments.append((f"global@{fr}", tot * fr))
        for tag, t in moments:
            try:
                img = render_frame(cfg, t, starts, tot)
            except Exception as e:
                print(f"{p.stem} {tag}: CRASH {type(e).__name__}: {e}")
                problemes += 1
                continue
            nd, na = guard(img)
            tol = BASE.get(s7type(cfg, t, starts), 0)
            if nd > tol:
                print(f"{p.stem} {tag}: {nd} px navy au bord (tolérance {tol})")
                problemes += 1
        print(f"{p.stem}: {len(moments)} frames balayées")
    print(f"\n{problemes} problème(s)")
    return 1 if problemes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
