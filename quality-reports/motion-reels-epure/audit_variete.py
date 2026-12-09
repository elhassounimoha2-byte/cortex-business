#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit de variété des représentations animées (anti-répétition v10).

Pour chaque vidéo :
  - un même kind de visuel utilisé plus de 2 fois = alerte
  (tolérance « icon » jusqu'à 3 si les icônes sont toutes différentes)
  - une même icône (name/formes) utilisée plus de 2 fois = alerte
  - deux scènes consécutives avec le même kind = alerte
"""
import json
import sys
from pathlib import Path

MAX_KIND = 2
MAX_ICON = 2
MAX_ICONS_PAR_VIDEO = 4


def audit(path):
    cfg = json.load(open(path))
    issues = []
    name = Path(path).stem
    kinds, icons = [], []
    for si, s in enumerate(cfg["scenes"]):
        v = s.get("visual")
        if not v:
            continue
        k = v.get("kind")
        kinds.append((si, k))
        if k == "icon":
            ident = v.get("name") or (v.get("formes") or "")
            icons.append((si, ident))
    from collections import Counter
    ck = Counter(k for _, k in kinds)
    for k, n in ck.items():
        lim = MAX_ICONS_PAR_VIDEO if k == "icon" else MAX_KIND
        if n > lim:
            issues.append(f"{name}: kind « {k} » utilisé {n}x (max {lim})")
    ci = Counter(i for _, i in icons)
    for i, n in ci.items():
        if n > MAX_ICON:
            issues.append(f"{name}: icône « {i} » utilisée {n}x (max {MAX_ICON})")
    for a, b in zip(kinds, kinds[1:]):
        if a[1] == b[1] and b[0] - a[0] == 1 and a[1] != "icon":
            issues.append(f"{name}: « {a[1]} » sur 2 scènes consécutives "
                          f"({a[0]}-{b[0]})")
    return issues


if __name__ == "__main__":
    scripts = sorted(Path(sys.argv[1] if len(sys.argv) > 1 else
                          "../skills-aux/motion-reels-epure/scripts")
                     .glob("pub-*.json"))
    total = 0
    for p in scripts:
        iss = audit(p)
        total += len(iss)
        for i in iss:
            print("⚠ ", i)
    print(f"\n{total} problème(s) de variété sur {len(scripts)} scripts")
