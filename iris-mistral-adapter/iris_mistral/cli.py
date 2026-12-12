"""CLI ÍRIS-Mistral — inspection (moteur original) et validation de révision.

    python -m iris_mistral.cli inspect video.mp4 --roteiro roteiro.json --sortie .iris/video
    python -m iris_mistral.cli brief  .iris/video        (brief de révision pour l'agent)
    python -m iris_mistral.cli validate .iris/video      (valide revisao.json + écrit revisao.md)
    python -m iris_mistral.cli lecons                    (mémoire .iris/historico.json)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import environ, inspect as iris_inspect, review as iris_review, memory


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="iris-mistral")
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("inspect")
    i.add_argument("video", type=Path)
    i.add_argument("--roteiro", type=Path)
    i.add_argument("--sortie", type=Path, default=None)
    i.add_argument("--max-refazer", type=int, default=3)
    b = sub.add_parser("brief"); b.add_argument("passe", type=Path)
    v = sub.add_parser("validate"); v.add_argument("passe", type=Path)
    sub.add_parser("lecons")
    sub.add_parser("check-env")
    a = ap.parse_args(argv)

    if a.cmd == "check-env":
        print(json.dumps(environ.verifier(), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "inspect":
        res = iris_inspect.inspecter(a.video, a.sortie or Path(".iris") / a.video.stem, a.roteiro, a.max_refazer)
        print(json.dumps({"medidas": str(res["medidas"]),
                          "folhas": [str(f) for f in res["folhas"]]}, ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "brief":
        print(iris_review.brief(a.passe))
        return 0
    if a.cmd == "validate":
        m = json.loads((a.passe / "medidas.json").read_text(encoding="utf-8"))
        v = iris_review.valider(a.passe, m.get("max_refazer"))
        if v["ok"]:
            f = iris_review.revisao_markdown(a.passe)
            v["revisao_md"] = str(f)
        print(json.dumps(v, ensure_ascii=False, indent=1))
        return 0 if v["ok"] else 1
    if a.cmd == "lecons":
        print(json.dumps({"lecons": memory.lecons(), "recurrent":
                          memory.recapitulatif()}, ensure_ascii=False, indent=1))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
