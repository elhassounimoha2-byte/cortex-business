#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit typographique et de placement des scripts motion-reels-epure.

Contrôle pour chaque scène :
  1. rétrécissement excessif d'un texte (largeur > zone) -> trop petit pour sa zone
  2. surligneur (hl) dont la sous-chaîne est introuvable dans le texte
  3. chevauchement approximatif bloc texte / boîte du visuel
  4. débordement horizontal du bloc texte hors cadre
  5. CTA : titre / url / handle vs leur boîte
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills-aux/motion-reels-epure/scripts"))
from moteur_rendu import Canvas, SIZES, stack_lines, fmt  # noqa: E402

BG_DARK, ACC = "#0B121F", "#9AE6DC"


def probe():
    return Canvas(BG_DARK, ACC)


def text_w(s, size, weight):
    return probe().textlength(s, size, weight)


def shrink(t, size, weight, mx):
    tw = text_w(t, size, weight)
    return 1.0 if tw <= mx else mx / tw


def vis_bbox(v):
    """Boîte approximative (x0,y0,x1,y1) du visuel en coordonnées locales."""
    k = v.get("kind")
    if k == "icon":
        return (-260, -260, 260, 260)
    if k == "grid":
        c, r = min(v.get("cols", 3), 4), min(v.get("rows", 3), 3)
        s = 190 if c > 3 else 216
        e = (c * s + (c - 1) * 34) / 2
        ey = (r * s + (r - 1) * 34) / 2
        return (-e, -ey, e, ey)
    if k == "crowd":
        return (-420, -320, 420, 420)
    if k == "counter":
        return (-460, -80, 460, 370)
    if k == "bars":
        return (-460, -290, 460, 400)
    if k == "curve":
        return (-310, -310, 310, 440)
    if k == "slider":
        return (-380, -70, 380, 70)
    if k == "card":
        return (-320, -350, 320, 370)
    if k == "list":
        n = min(len(v.get("items") or []), 4)
        e = (n * 170 - 30) / 2 + 5
        return (-430, -e, 430, e)
    if k == "pills":
        n = min(len(v.get("items") or []), 4)
        e = (n * 150 - 40) / 2 + 5
        return (-390, -e, 390, e)
    if k == "compare":
        return (-460, -280, 460, 280)
    if k == "bars3d":
        return (-460, -290, 460, 400)
    if k == "podium":
        return (-460, -340, 460, 400)
    if k == "donut":
        return (-240, -240, 440, 340)
    if k == "timeline":
        return (-460, -120, 460, 120)
    if k == "funnel":
        return (-300, -310, 300, 330)
    if k == "rank":
        n = min(len(v.get("items") or []), 4)
        e = (n * 170 - 115) / 2 + 10
        return (-430, -e, 430, e)
    if k == "browser3d":
        return (-380, -300, 380, 400)
    if k == "phone":
        return (-330, -345, 450, 345)
    if k == "ring":
        return (-300, -300, 300, 340)
    if k == "gauge":
        return (-310, -170, 310, 340)
    if k == "network":
        return (-380, -310, 380, 300)
    if k == "notif":
        return (-430, -260, 450, 300)
    if k == "map":
        return (-380, -300, 380, 400)
    if k == "dashboard":
        return (-440, -260, 440, 340)
    if k == "calendar30":
        return (-440, -300, 440, 370)
    if k == "stairs":
        return (-440, -260, 460, 310)
    if k == "wave":
        return (-440, -140, 440, 400)
    if k == "chat":
        return (-550, -260, 550, 310)
    return None


def scene_layout(s):
    T = (s.get("texts") or [])[:5]
    v = s.get("visual")
    lay = (s.get("layout") or "top") if v else "center"
    return T, v, lay


def group_extent(lst, cy):
    ys = stack_lines(lst, cy)
    top = ys[0] - SIZES[lst[0].get("size", "M")][0] / 2 - 10
    bot = ys[-1] + SIZES[lst[-1].get("size", "M")][0] / 2 + 10
    return top, bot


def size_sum(a):
    n = 0
    for i, x in enumerate(a):
        if i:
            n += SIZES[a[i - 1].get("size", "M")][0] * 0.55 + SIZES[x.get("size", "M")][0] * 0.7
    return n


def audit_vis(tag, v, issues):
    """Audit des textes internes de chaque visuel (zones réelles du moteur)."""
    k = v.get("kind")
    if k == "counter":
        n = len((v.get("prefix") or "") + fmt(v.get("to", 100)) + (v.get("suffix") or ""))
        f = shrink("0" * max(n, 3), 150, 800, 900)
        if f < 0.82:
            issues.append(f"{tag}: compteur réduit x{f:.2f}")
        lab = v.get("label")
        if lab:
            tw = text_w(lab, 46, 700)
            bw = min(900, max(460, tw + 100))
            f = shrink(lab, 46, 700, bw - 60)
            if f < 0.82:
                issues.append(f"{tag}: label compteur réduit x{f:.2f} « {lab} »")
    elif k == "bars":
        it = (v.get("items") or [])[:4]
        gap = 220 if len(it) > 2 else 280
        for d in it:
            f = shrink(d.get("label", ""), 46, 700, gap - 30)
            if f < 0.82:
                issues.append(f"{tag}: label barre réduit x{f:.2f} « {d.get('label','')} »")
            if d.get("display"):
                f = shrink(d["display"], 46, 800, gap - 30)
                if f < 0.82:
                    issues.append(f"{tag}: valeur barre réduite x{f:.2f} « {d['display']} »")
    elif k == "curve":
        m = v.get("labels") or []
        for t in m[:2]:
            f = shrink(t, 72, 800, 470)
            if f < 0.82:
                issues.append(f"{tag}: label courbe réduit x{f:.2f} « {t} »")
        if v.get("tag"):
            f = shrink(v["tag"], 76, 800, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag courbe réduit x{f:.2f} « {v['tag']} »")
    elif k == "list":
        for t in (v.get("items") or [])[:4]:
            f = shrink(t, 46, 700, 650)
            if f < 0.82:
                issues.append(f"{tag}: item liste réduit x{f:.2f} « {t} »")
    elif k == "pills":
        for t in (v.get("items") or [])[:4]:
            f = shrink(t, 46, 700, 680)
            if f < 0.82:
                issues.append(f"{tag}: pilule réduite x{f:.2f} « {t} »")
    elif k == "compare":
        for key in ("left", "right"):
            d = v.get(key)
            if not d:
                continue
            f = shrink(d.get("title", ""), 66, 800, 380)
            if f < 0.82:
                issues.append(f"{tag}: titre {key} réduit x{f:.2f} « {d.get('title','')} »")
            f = shrink(d.get("sub", ""), 36, 600, 390)
            if f < 0.82:
                issues.append(f"{tag}: sous-titre {key} réduit x{f:.2f} « {d.get('sub','')} »")
    elif k == "card":
        L = (v.get("lines") or [])[:4]
        for x in L:
            sz, wt = SIZES[x.get("size", "M")]
            f = shrink(x.get("t", ""), sz, wt, 540)
            if f < 0.82:
                issues.append(f"{tag}: ligne carte réduite x{f:.2f} « {x.get('t','')} »")
    elif k == "bars3d":
        it = (v.get("items") or [])[:4]
        gap = 230 if len(it) > 2 else 300
        for d in it:
            f = shrink(d.get("label", ""), 46, 700, gap - 40)
            if f < 0.82:
                issues.append(f"{tag}: label barre3d réduit x{f:.2f} « {d.get('label','')} »")
            if d.get("display"):
                f = shrink(d["display"], 44, 800, gap - 40)
                if f < 0.82:
                    issues.append(f"{tag}: valeur barre3d réduite x{f:.2f} « {d['display']} »")
    elif k == "podium":
        for t in (v.get("labels") or [])[:3]:
            if len(str(t)) > 3:
                issues.append(f"{tag}: label podium trop long « {t} »")
    elif k == "donut":
        if v.get("label"):
            f = shrink(v["label"], 44, 700, 300)
            if f < 0.82:
                issues.append(f"{tag}: label donut réduit x{f:.2f} « {v['label']} »")
        for t in (v.get("legend") or [])[:2]:
            f = shrink(t, 38, 700, 200)
            if f < 0.82:
                issues.append(f"{tag}: légende donut réduite x{f:.2f} « {t} »")
    elif k == "timeline":
        n = min(len(v.get("items") or []), 4)
        span = 880 / max(n - 1, 1)
        for d in (v.get("items") or [])[:4]:
            f = shrink(d.get("t", ""), 40, 700, span * 0.92)
            if f < 0.82:
                issues.append(f"{tag}: jalon frise réduit x{f:.2f} « {d.get('t','')} »")
    elif k == "funnel":
        for i, d in enumerate((v.get("items") or [])[:3]):
            bw = 470 - i * 90
            f = shrink(d.get("t", ""), 46, 700, bw - 80)
            if f < 0.82:
                issues.append(f"{tag}: étage entonnoir réduit x{f:.2f} « {d.get('t','')} »")
            if d.get("display"):
                f = shrink(d["display"], 36, 700, bw - 80)
                if f < 0.82:
                    issues.append(f"{tag}: valeur entonnoir réduite x{f:.2f} « {d['display']} »")
    elif k == "rank":
        for d in (v.get("items") or [])[:4]:
            f = shrink(d.get("t", ""), 46, 700, 600)
            if f < 0.82:
                issues.append(f"{tag}: ligne classement réduite x{f:.2f} « {d.get('t','')} »")
        for d in (v.get("items") or [])[:4]:
            if d.get("badge"):
                f = shrink(d["badge"], 32, 800, 110)
                if f < 0.82:
                    issues.append(f"{tag}: badge classement réduit x{f:.2f} « {d['badge']} »")
    elif k == "browser3d":
        if v.get("url"):
            f = shrink(v["url"], 30, 600, 500)
            if f < 0.82:
                issues.append(f"{tag}: url navigateur réduite x{f:.2f} « {v['url']} »")
        if v.get("tag"):
            f = shrink(v["tag"], 64, 800, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag navigateur réduit x{f:.2f} « {v['tag']} »")
    elif k == "phone":
        for d in (v.get("items") or [])[:3]:
            f = shrink(d.get("t", ""), 38, 700, 280)
            if f < 0.82:
                issues.append(f"{tag}: titre notif téléphone réduit x{f:.2f} « {d.get('t','')} »")
            if d.get("s"):
                f = shrink(d["s"], 30, 600, 280)
                if f < 0.82:
                    issues.append(f"{tag}: sous-titre notif téléphone réduit x{f:.2f} « {d['s']} »")
    elif k == "ring":
        n = len((v.get("prefix") or "") + fmt(v.get("value", 100)) + (v.get("suffix") or "%"))
        f = shrink("0" * max(n, 3), 130, 800, 380)
        if f < 0.82:
            issues.append(f"{tag}: valeur jauge anneau réduite x{f:.2f}")
        if v.get("label"):
            f = shrink(v["label"], 44, 700, 380)
            if f < 0.82:
                issues.append(f"{tag}: label anneau réduit x{f:.2f} « {v['label']} »")
    elif k == "gauge":
        n = len((v.get("prefix") or "") + fmt(v.get("value", 80)) + (v.get("suffix") or ""))
        f = shrink("0" * max(n, 3), 96, 800, 560)
        if f < 0.82:
            issues.append(f"{tag}: valeur compteur réduite x{f:.2f}")
        if v.get("label"):
            f = shrink(v["label"], 44, 700, 560)
            if f < 0.82:
                issues.append(f"{tag}: label compteur réduit x{f:.2f} « {v['label']} »")
    elif k == "network":
        for t in (v.get("labels") or [])[:4]:
            f = shrink(t, 36, 700, 230)
            if f < 0.82:
                issues.append(f"{tag}: label nœud réduit x{f:.2f} « {t} »")
    elif k == "notif":
        for d in (v.get("items") or [])[:3]:
            f = shrink(d.get("t", ""), 42, 700, 340)
            if f < 0.82:
                issues.append(f"{tag}: titre notif réduit x{f:.2f} « {d.get('t','')} »")
            if d.get("s"):
                f = shrink(d["s"], 34, 600, 340)
                if f < 0.82:
                    issues.append(f"{tag}: sous-titre notif réduit x{f:.2f} « {d['s']} »")
    elif k == "map":
        if v.get("tag"):
            f = shrink(v["tag"], 64, 700, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag carte réduit x{f:.2f} « {v['tag']} »")
    elif k == "dashboard":
        for d in (v.get("tiles") or [])[:3]:
            f = shrink(d.get("label", ""), 34, 600, 210)
            if f < 0.82:
                issues.append(f"{tag}: label tuile réduit x{f:.2f} « {d.get('label','')} »")
            if d.get("value"):
                f = shrink(d["value"], 72, 800, 210)
                if f < 0.82:
                    issues.append(f"{tag}: valeur tuile réduite x{f:.2f} « {d['value']} »")
            if d.get("display"):
                f = shrink(d["display"], 32, 600, 210)
                if f < 0.82:
                    issues.append(f"{tag}: détail tuile réduit x{f:.2f} « {d['display']} »")
        if v.get("tag"):
            f = shrink(v["tag"], 62, 700, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag tableau de bord réduit x{f:.2f} « {v['tag']} »")
    elif k == "calendar30":
        f = shrink(v.get("title", "Plan 30 jours"), 40, 700, 700)
        if f < 0.82:
            issues.append(f"{tag}: titre calendrier réduit x{f:.2f} « {v.get('title','')} »")
        if v.get("tag"):
            f = shrink(v["tag"], 58, 700, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag calendrier réduit x{f:.2f} « {v['tag']} »")
    elif k == "stairs":
        n = min(v.get("steps", 4), 5)
        mx = 780 / n - 60
        for t in (v.get("labels") or [])[:n]:
            f = shrink(t, 34, 700, mx)
            if f < 0.82:
                issues.append(f"{tag}: label marche réduit x{f:.2f} « {t} »")
    elif k == "wave":
        if v.get("tag"):
            f = shrink(v["tag"], 66, 700, 980)
            if f < 0.82:
                issues.append(f"{tag}: tag onde réduit x{f:.2f} « {v['tag']} »")
    elif k == "chat":
        for d in (v.get("items") or [])[:3]:
            f = shrink(d.get("t", ""), 40, 700, 520)
            if f < 0.82:
                issues.append(f"{tag}: message chat réduit x{f:.2f} « {d.get('t','')} »")
            if d.get("s"):
                f = shrink(d["s"], 32, 600, 520)
                if f < 0.82:
                    issues.append(f"{tag}: sous-texte chat réduit x{f:.2f} « {d['s']} »")


def audit(path):
    cfg = json.load(open(path))
    issues = []
    for si, s in enumerate(cfg["scenes"]):
        tag = f"{Path(path).stem} scène {si}"
        if s.get("type") == "cta":
            title = s.get("title", "")
            f = shrink(title, 93, 700, 800)
            if f < 0.85:
                issues.append(f"{tag}: CTA titre réduit x{f:.2f} « {title} »")
            url = s.get("url", "")
            f = shrink(url, 40, 700, 830)
            if f < 0.85:
                issues.append(f"{tag}: CTA url réduit x{f:.2f} « {url} »")
            handle = s.get("handle", "")
            f = shrink(handle, 46, 700, 540)
            if f < 0.85:
                issues.append(f"{tag}: CTA handle réduit x{f:.2f} « {handle} »")
            continue
        T, v, lay = scene_layout(s)
        if v:
            audit_vis(tag, v, issues)
        cut = s.get("split", (len(T) + 1) // 2) if lay == "split" else len(T)
        if lay == "center":
            if v:
                groups = [(T, 1330 - size_sum(T) / 2)]
                vy, vk = 600, 1
            else:
                groups = [(T, 940 - size_sum(T) / 2)]
                vy, vk = 960, 1
        elif lay == "top":
            groups = [(T, 330)]
            end = 330 + size_sum(T) + 90
            vk = min(1, (1720 - end) / 700)
            vy = end + 360 * vk
            vy = max(vy, min(1250, 1720 - 360 * vk))
        elif lay == "bottom":
            vy = 720
            groups = [(T, 1190)]
            vk = 0.8 if (1720 - 1190 - size_sum(T)) < 0 else 1
        else:
            a, b = T[:cut], T[cut:]
            groups = [(a, 560 - size_sum(a) / 2), (b, 1520 - size_sum(b) / 2)]
            vy, vk = 1040, 0.8
        for gi, (lst, y) in enumerate(groups):
            for x in lst:
                sz, wt = SIZES[x.get("size", "M")]
                f = shrink(x.get("t", ""), sz, wt, 980)
                if f < 0.8:
                    issues.append(
                        f"{tag}: texte réduit x{f:.2f} (trop petit) « {x['t']} »")
                hl = x.get("hl")
                if hl and hl is not True and str(hl) not in x.get("t", ""):
                    issues.append(f"{tag}: surligneur raté « {hl} » / « {x['t']} »")
            top, bot = group_extent(lst, y)
            if top < 120:
                issues.append(f"{tag}: groupe texte haut ({top:.0f}) touche le logo")
            if bot > 1840:
                issues.append(f"{tag}: groupe texte bas ({bot:.0f}) hors cadre")
            bb = vis_bbox(v) if v else None
            if bb and gi == 0 and lay != "split":
                vx0 = 540 + bb[0] * vk
                vx1 = 540 + bb[2] * vk
                vy0 = vy + bb[1] * vk
                vy1 = vy + bb[3] * vk
                if bot > vy0 - 20 and top < vy1 + 20:
                    issues.append(
                        f"{tag}: chevauchement texte ({top:.0f}-{bot:.0f}) "
                        f"/ visuel ({vy0:.0f}-{vy1:.0f})")
        if lay == "split" and v:
            bb = vis_bbox(v)
            vx0, vy0 = 540 + bb[0] * vk, vy + bb[1] * vk
            vx1, vy1 = 540 + bb[2] * vk, vy + bb[3] * vk
            top, bot = group_extent(T[:cut], 560 - size_sum(T[:cut]) / 2)
            if bot > vy0 - 20:
                issues.append(f"{tag}: chevauchement texte haut / visuel")
            top, bot = group_extent(T[cut:], 1520 - size_sum(T[cut:]) / 2)
            if top < vy1 + 20:
                issues.append(f"{tag}: chevauchement texte bas / visuel")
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
    print(f"\n{total} problème(s) sur {len(scripts)} scripts")
