#!/usr/bin/env python3
# Convertit les scripts v2 (lecteur motion-studio-2.html) vers le format du
# moteur de rendu Python (moteur_rendu.py) pour produire les MP4 + MP3 SFX.
import json, os, sys

ICI = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ICI, "..", "..", "skills-aux", "motion-reels-epure", "scripts-v2")
DEST = os.path.join(ICI, "..", "..", "skills-aux", "motion-reels-epure", "scripts")

ICONS_V2_V11 = {
    "eye-slash": "eyeoff", "magnifying-glass": "search", "x-circle": "cross",
    "check-circle": "check", "trophy": "trophy", "gear": "gear",
    "pencil-simple": "pen", "chart-line-up": "trend", "map-pin": "pin",
    "rocket-launch": "rocket", "credit-card": "receipt", "coins": "coins",
    "calendar-check": "calendar", "chats-circle": "chat", "camera": "camera",
    "copy": "video", "lightbulb": "bulb", "heart": "heart", "magnet": "magnet",
    "user-plus": "userplus", "share-network": "thumbsup",
    "hourglass-medium": "hourglass", "mouse-simple": "mouse",
    "timer": "stopwatch", "math-operations": "fx", "book-open": "book",
    "medal": "medal", "wallet": "wallet", "target": "target", "star": "star",
    "bolt": "bolt", "eye": "eye", "paper-plane-tilt": "paperplane",
    "video-camera": "video", "users": "users", "bulb": "bulb",
}


def traduire_icon(n):
    return ICONS_V2_V11.get(n, n)


def traduire_visual(v):
    kind = v.get("kind")
    if kind == "flow":
        return {"kind": "timeline",
                "items": [{"t": it.get("label", "")} for it in v.get("items", [])]}
    if kind == "icons":
        return {"kind": "notif",
                "items": [{"t": it.get("label", "")} for it in v.get("items", [])]}
    v = dict(v)
    for cle in ("name", "icon", "bg"):
        if isinstance(v.get(cle), str):
            v[cle] = traduire_icon(v[cle])
    for sous in ("center", "left", "right"):
        if isinstance(v.get(sous), dict):
            d = dict(v[sous])
            if isinstance(d.get("icon"), str):
                d["icon"] = traduire_icon(d["icon"])
            v[sous] = d
    if isinstance(v.get("items"), list):
        nv = []
        for it in v["items"]:
            if isinstance(it, dict) and isinstance(it.get("icon"), str):
                it = dict(it)
                it["icon"] = traduire_icon(it["icon"])
            nv.append(it)
        v["items"] = nv
    return v


def convertir(cfg):
    out = {"brand": cfg["brand"], "colors": cfg["colors"]}
    scenes = []
    for s in cfg["scenes"]:
        s = {k: val for k, val in s.items() if k not in ("transition",)}
        if isinstance(s.get("visual"), dict):
            s["visual"] = traduire_visual(s["visual"])
        scenes.append(s)
    out["scenes"] = scenes
    return out


def main():
    n = 0
    for fic in sorted(os.listdir(SOURCE)):
        if not fic.endswith(".json"):
            continue
        with open(os.path.join(SOURCE, fic), encoding="utf-8") as f:
            cfg = json.load(f)
        conv = convertir(cfg)
        cible = os.path.join(DEST, fic)
        with open(cible, "w", encoding="utf-8") as f:
            json.dump(conv, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"{fic} -> {cible}")
        n += 1
    print(f"{n} scripts convertis")


if __name__ == "__main__":
    sys.exit(main())
