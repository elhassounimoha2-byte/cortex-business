"""Mémoire ÍRIS (format original .iris/historico.json) + historique commun du système qualité.

Le format de l'historique ÍRIS est conservé tel quel (voir iris-original SKILL.md §5) :
{"licoes": [...], "videos": [...]}. L'historique commun ajoute les événements de
sound design et de synchronisation, consultables avant chaque nouvelle génération.
Aucune correction n'est enregistrée comme réussie sans vérification : le champ
'verifie' doit pointer vers le contrôle qui l'a prouvé.
"""
from __future__ import annotations

import json
from pathlib import Path

from .review import horodatage

RACINE = Path(__file__).resolve().parents[1].parent      # racine du dépôt
HISTORICO_IRIS = RACINE / ".iris" / "historico.json"
HISTORIQUE_COMMUN = RACINE / "quality-history" / "historique.json"

MAX_LIÇONS, MAX_VIDEOS = 40, 30


def _lire(f: Path, defaut: dict) -> dict:
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return defaut


def _ecrire(f: Path, d: dict) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


# ------------------------------------------------- mémoire ÍRIS (format original)

def memoriser_lesson(regra: str, tipo_assunto: str = "geral", alvo: str = "geracao") -> None:
    """Ajoute/incrémente une leçon dans .iris/historico.json (format ÍRIS original)."""
    h = _lire(HISTORICO_IRIS, {"licoes": [], "videos": []})
    for l in h["licoes"]:
        if l.get("regra", "").strip().lower() == regra.strip().lower():
            l["vezes"] = l.get("vezes", 1) + 1
            l["ultima"] = horodatage()[:10]
            break
    else:
        h["licoes"].append({"tipo_assunto": tipo_assunto, "alvo": alvo, "regra": regra,
                            "vezes": 1, "ultima": horodatage()[:10]})
    h["licoes"] = sorted(h["licoes"], key=lambda l: -l.get("vezes", 1))[:MAX_LIÇONS]
    _ecrire(HISTORICO_IRIS, h)


def memoriser_video(nom: str, nota: float, resumo: str, refazer: list) -> None:
    h = _lire(HISTORICO_IRIS, {"licoes": [], "videos": []})
    h["videos"] = [v for v in h["videos"] if v.get("video") != nom]
    h["videos"].append({"video": nom, "data": horodatage()[:10], "nota": nota,
                        "resumo": resumo, "refazer": refazer})
    h["videos"] = h["videos"][-MAX_VIDEOS:]
    _ecrire(HISTORICO_IRIS, h)


def lecons() -> list:
    return _lire(HISTORICO_IRIS, {"licoes": []}).get("licoes", [])


# ------------------------------------------------------------- historique commun

def enregistrer(categorie: str, evenement: dict) -> None:
    """Enregistre un événement dans l'historique commun.
    categorie : erreur_visuelle | synchronisation | sound_design | correction | validation.
    'verifie' doit citer le contrôle qui prouve l'événement (jamais 'à priori')."""
    h = _lire(HISTORIQUE_COMMUN, {"evenements": []})
    h["evenements"].append({"categorie": categorie, "date": horodatage(), **evenement})
    _ecrire(HISTORIQUE_COMMUN, h)


def recurs(categorie: str | None = None, motif: str | None = None) -> list[dict]:
    """Retourne l'historique filtré — à consulter AVANT chaque nouvelle génération
    pour ne pas reproduire les erreurs passées."""
    ev = _lire(HISTORIQUE_COMMUN, {"evenements": []}).get("evenements", [])
    if categorie:
        ev = [e for e in ev if e.get("categorie") == categorie]
    if motif:
        import re as _re
        ev = [e for e in ev if _re.search(motif, json.dumps(e, ensure_ascii=False), _re.I)]
    return ev


def recapitulatif() -> str:
    """Petit résumé des erreurs récurrentes (>=2 occurrences) pour préparer une génération."""
    from collections import Counter
    ev = recurs()
    c = Counter()
    for e in ev:
        cle = e.get("cle") or e.get("description") or e.get("regle") or ""
        c[(e.get("categorie"), str(cle)[:90])] += 1
    rec = [f"- [{cat}] x{n} : {cle}" for (cat, cle), n in c.most_common() if n >= 2]
    return "\n".join(rec) or "- aucune erreur récurrente enregistrée"
