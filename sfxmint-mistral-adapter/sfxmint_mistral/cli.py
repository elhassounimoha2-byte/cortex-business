"""CLI SFXMint — recherches réelles, préécoute, téléchargement.

    python -m sfxmint_mistral.cli search "whoosh transition" --limit 3
    python -m sfxmint_mistral.cli role notification
    python -m sfxmint_mistral.cli sets
    python -m sfxmint_mistral.cli sound <slug>
    python -m sfxmint_mistral.cli download <slug> --dest sons/ --format wav
    python -m sfxmint_mistral.cli listen plan_sonore.json   (page d'écoute pour l'humain)
    python -m sfxmint_mistral.cli connect <connect_id>      (récupère la clé après connexion)
"""
from __future__ import annotations

import argparse
import json
import sys

from . import client
from .sound_design import chercher_candidats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sfxmint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=3)
    s.add_argument("--max-duration-ms", type=int)
    s.add_argument("--categorie", dest="category")
    r = sub.add_parser("role"); r.add_argument("name"); r.add_argument("--style")
    sub.add_parser("sets")
    o = sub.add_parser("sound"); o.add_argument("slug")
    d = sub.add_parser("download"); d.add_argument("slug"); d.add_argument("--dest", default="sons")
    d.add_argument("--format", default="wav", choices=["wav", "mp3"])
    l = sub.add_parser("listen"); l.add_argument("plan", type=str)
    c = sub.add_parser("connect"); c.add_argument("connect_id")
    e = sub.add_parser("event"); e.add_argument("type"); e.add_argument("--limit", type=int, default=3)
    a = ap.parse_args(argv)

    try:
        if a.cmd == "search":
            out = client.search(a.query, limit=a.limit, max_duration_ms=a.max_duration_ms, category=a.category)
        elif a.cmd == "role":
            out = client.role(a.name, a.style)
        elif a.cmd == "sets":
            out = client.sets()
        elif a.cmd == "sound":
            out = client.sound(a.slug)
        elif a.cmd == "event":
            out = chercher_candidats(a.type, a.limit)
        elif a.cmd == "download":
            out = client.download(a.slug, a.dest, a.format)
        elif a.cmd == "listen":
            donnees = json.load(open(a.plan, encoding="utf-8"))
            evs = [{"event": f"{p['type']}_{p['t_s']}s", "sounds": [p["slug"]] + p.get("alternatives", [])[:2],
                    "recommended": p["slug"]} for p in donnees.get("plan", []) if p.get("slug")]
            out = client.listen_page(donnees.get("titre", "Sound design"), evs)
        elif a.cmd == "connect":
            out = client.check_connect(a.connect_id)
    except client.SfxmintError as ex:
        print(json.dumps({"erreur": ex.code, "corps": ex.body}, ensure_ascii=False, indent=1))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
