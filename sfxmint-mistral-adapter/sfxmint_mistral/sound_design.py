"""Sound design Cortex Business — recherche et sélection de bruitages via la vraie API SFXMint.

Règles imposées (cahier des charges Cortex) :
- Aucune musique, aucune voix off : uniquement des sound effects (la bibliothèque
  SFXMint n'a de toute façon ni musique ni voix — documenté dans sa skill officielle).
- Sons cohérents avec les mouvements et événements visuels, jamais agressifs,
  pas de répétition systématique du même effet, silences respectés.
- Ne jamais inventer un son : si la bibliothèque n'a pas ce qu'il faut
  (library_fit faible, candidats non concluants), le signaler clairement.
"""
from __future__ import annotations

from . import client

# Événement visuel -> requêtes SFXMint (essayées dans l'ordre, première avec
# library_fit 'full' ou 'close' gagne). Durée max raisonnable pour un habillage.
EVENTS = {
    "transition":   (["whoosh transition soft", "short video whoosh"], 2500),
    "apparition":   (["pop appear soft", "ui pop"], 1200),
    "disparition":  (["reverse whoosh", "swoosh out"], 2000),
    "glissement":   (["swipe whoosh short", "swish"], 1200),
    "validation":   (["success chime soft", "positive feedback ding"], 2000),
    "notification": (["notification pop soft", "ding notification"], 1500),
    "clic":         (["ui click soft", "button click"], 800),
    "impact":       (["soft impact thud", "low impact"], 2000),
    "chargement":   (["digital loading blip", "technology blip"], 1500),
    "technologique": (["futuristic technology beep soft", "digital interface sound"], 2000),
    "ambiance":     (["soft ambient drone", "room tone ambience"], 8000),
}


def chercher_candidats(type_evenement: str, limit: int = 5) -> dict:
    """Cherche de VRAIS sons pour un type d'événement. Retourne les candidats réels
    + library_fit ; ne propose que des sons trouvés dans la bibliothèque."""
    if type_evenement not in EVENTS:
        raise ValueError(f"type d'événement inconnu : {type_evenement} (connus : {sorted(EVENTS)})")
    requetes, duree_max = EVENTS[type_evenement]
    tentative = None
    for q in requetes:
        r = client.search(q, limit=limit, max_duration_ms=duree_max)
        r = {"requete": q, **r}
        fit = r.get("library_fit")
        candidats = r.get("candidates") or []
        if candidats and fit in ("full", "close"):
            return r
        if candidats and tentative is None:
            tentative = r
    return tentative or {"requete": requetes[0], "candidates": [], "library_fit": "none"}


def plan_sonore(evenements: list[dict], alternes: bool = True) -> list[dict]:
    """Construit un plan sonore : pour chaque événement visuel (type + temps), cherche
    des candidats SFXMint et pré-sélectionne le meilleur (le plus court, pics calmes,
    jamais le même slug deux fois de suite). Retourne la planche à faire valider
    par l'humain (page d'écoute) — aucune pose automatique définitive."""
    plan, precedent, tours = [], None, {}
    for ev in evenements:
        r = chercher_candidats(ev["type"])
        cands = r.get("candidates") or []
        if not cands:
            plan.append({**ev, "statut": "SON_MANQUANT",
                         "note": f"aucun son SFXMint pour « {r.get('requete')} » (library_fit={r.get('library_fit')})"})
            continue
        cands = sorted(cands, key=lambda c: (c.get("duration_ms") or 9e9,
                                             -(c.get("acoustics") or {}).get("peak_dbfs", -99)))
        # rotation : ne jamais reprendre le son précédent, tourner parmi les candidats
        cands = [c for c in cands if c.get("slug") != precedent] or cands
        k = tours.get(ev["type"], 0)
        choix = cands[k % len(cands)]
        tours[ev["type"]] = k + 1
        precedent = choix.get("slug")
        plan.append({**ev, "statut": "PROPOSE", "slug": choix.get("slug"), "titre": choix.get("title"),
                     "duree_ms": choix.get("duration_ms"), "acoustiques": choix.get("acoustics"),
                     "mp3_ecoute": choix.get("mp3_url"), "wav_url": choix.get("wav_url"),
                     "license": choix.get("license", "CC0-1.0"),
                     "alternatives": [c.get("slug") for c in cands[1:3]] if alternes else []})
    return plan


def regles_respectees(plan: list[dict]) -> list[str]:
    """Vérifie les règles de sound design Cortex sur un plan. Retourne les violations."""
    v = []
    slugs = [p.get("slug") for p in plan if p.get("slug")]
    if slugs and len(set(slugs)) < len(slugs) * 0.6:
        v.append("trop de répétitions du même effet — varier les slugs")
    for p in plan:
        if p.get("statut") == "SON_MANQUANT":
            v.append(f"son manquant à {p.get('t_s')}s : {p.get('note')}")
        ac = p.get("acoustiques") or {}
        if ac.get("peak_dbfs") is not None and ac["peak_dbfs"] > -1:
            v.append(f"{p.get('slug')} : pic à {ac['peak_dbfs']} dBFS, son trop agressif pour l'habillage")
    return v
