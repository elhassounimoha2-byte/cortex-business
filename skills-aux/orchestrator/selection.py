#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cortex Skill Orchestrator — sélection exécutable des compétences.

Lit l'inventaire réel des skills (quality-history/skills_inventory.json, généré
depuis mistral_mcp_list_skills) et décide quels skills mobiliser selon le type
de demande. Trois régimes :
  - creation          : mobilisation large, par phases
  - amelioration      : compétences concernées par le changement
  - correction_locale : mobilisation minimale

Usage :
  python3 selection.py creation "vidéo promo SEO 9:16"
  python3 selection.py amelioration "graphique de la scène 7"
  python3 selection.py correction "transition entre s4 et s5"
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
INVENTAIRE = REPO / "quality-history" / "skills_inventory.json"

# compétences spéciales hors inventory MCP (moteur et référence Remotion)
CONDITIONNELS = {"remotion-agent-skills"}

def charger_inventaire() -> set[str]:
    if INVENTAIRE.exists():
        data = json.loads(INVENTAIRE.read_text())
        return {s["name"] for s in data["skills"]}
    return set()

# --- table de ciblage : mots-clés de la demande -> compétences -------------
CIBLES = [
    ({"transition", "halo", "enchaînement", "enchainement", "raccord"},
     {"mobiliser": ["motion-design-director", "motion-design-skills", "gsap-skills"],
      "verification": ["continuity-supervisor", "iris-video-inspector"]}),
    ({"graphique", "courbe", "charte", "compteur", "statistique", "chiffre", "barres", "infographie", "données", "donnees"},
     {"mobiliser": ["data-animation-skills", "opus-motion-library", "motion-design-director"],
      "verification": ["continuity-supervisor", "text-typography-auditor"]}),
    ({"texte", "titre", "typo", "mot-clé", "mot-clé dominant", "surligneur", "orthographe", "faute"},
     {"mobiliser": ["kinetic-typography-skills", "text-typography-auditor"],
      "verification": ["text-typography-auditor"]}),
    ({"son", "bruitage", "sfx", "sound", "mix", "audio"},
     {"mobiliser": ["sfxmint-sound-designer"],
      "verification": ["sfxmint-sound-designer"]}),
    ({"incohérence", "incoherence", "continuité", "continuite", "logo", "couleur", "palette", "proportion"},
     {"mobiliser": ["continuity-supervisor"],
      "verification": ["continuity-supervisor"]}),
    ({"défaut", "defaut", "bug", "anomalie", "saut", "artefact", "technique"},
     {"mobiliser": ["iris-video-inspector"],
      "verification": ["iris-video-inspector"]}),
    ({"fluide", "fluidité", "fluidite", "easing", "raide", "mécanique", "mecanique", "vitesse", "rythme"},
     {"mobiliser": ["gsap-skills", "motion-design-skills", "motion-design-director"],
      "verification": ["iris-video-inspector"]}),
    ({"direction artistique", "identité", "identite", "charte", "style global", "relooking"},
     {"mobiliser": ["cortex-motion-identity", "motion-design-director", "motion-design-skills"],
      "verification": ["continuity-supervisor", "text-typography-auditor", "iris-video-inspector"]}),
    ({"lente", "lent", "rapide", "accélérer", "accelerer", "dynamique", "dynamiser", "accroche",
      "captivant", "punch", "sens", "message", "commercial", "vendre", "vend", "poussé", "pousse"},
     {"mobiliser": ["kinetic-typography-skills", "motion-design-director", "motion-design-skills", "gsap-skills"],
      "verification": ["continuity-supervisor", "text-typography-auditor", "iris-video-inspector"]}),
    ({"reel", "reels", "short", "épuré", "epure", "motion-studio", "script json"},
     {"mobiliser": ["motion-reels-epure"],
      "verification": []}),
]

def plan(type_demande: str, detail: str, inventaire: set[str] | None = None) -> dict:
    inventaire = inventaire if inventaire is not None else charger_inventaire()
    detail_low = detail.lower()

    if type_demande == "creation":
        phases = [
            {"phase": "conception", "skills": ["cortex-motion-identity", "motion-design-director",
                                               "motion-design-skills", "opus-motion-library"],
             "role": "DA validée, storyboard, choix des mouvements et références d'animation"},
            {"phase": "production_animations", "skills": ["kinetic-typography-skills",
                                                          "data-animation-skills"],
             "role": "textes animés et graphiques selon grammaire Cortex ; gsap-skills en référence de séquençage"},
            {"phase": "production_son", "skills": ["sfxmint-sound-designer"],
             "role": "SFX uniquement (aucune musique, aucune voix), poses alignées sur les événements visuels"},
            {"phase": "controle", "skills": ["iris-video-inspector", "text-typography-auditor",
                                             "continuity-supervisor"],
             "role": "inspection ÍRIS + audits mesurés avant validation finale"},
        ]
        mobilises = sorted({s for ph in phases for s in ph["skills"]} | {"gsap-skills"})
        if pipeline_remotion():
            phases[1]["skills"].append("remotion-agent-skills")
            mobilises.append("remotion-agent-skills")
        return {"type": "creation", "detail": detail, "phases": phases,
                "skills_mobilises": sorted(set(mobilises) & (inventaire or set(mobilises))),
                "hors_inventory_conditionnels": sorted(CONDITIONNELS)}

    # amelioration / correction_locale : ciblage minimal
    mobiliser, verification = [], []
    cibles_trouvees = []
    for mots, regle in CIBLES:
        if any(m in detail_low for m in mots):
            cibles_trouvees.append(sorted(mots & set(detail_low.split()))[:3])
            mobiliser += regle["mobiliser"]
            verification += regle["verification"]
    if not cibles_trouvees:
        return {"type": type_demande, "detail": detail, "erreur":
                "aucune cible reconnue — demander précision ou mobiliser motion-design-director pour trier",
                "fallback": ["motion-design-director"]}
    mobiliser, verification = dedup(mobiliser), dedup(verification)
    verif = [v for v in verification if v not in mobiliser]
    dispo = inventaire or set(mobiliser)
    return {"type": type_demande, "detail": detail,
            "skills_mobilises": sorted(set(mobiliser) & dispo),
            "verification_apres": sorted(set(verif) & dispo),
            "principe": "uniquement les compétences concernées ; rien de re-généré au-delà de la cible",
            "cibles_detectees": cibles_trouvees}

def dedup(seq):
    vu, out = set(), []
    for x in seq:
        if x not in vu:
            vu.add(x); out.append(x)
    return out

def pipeline_remotion() -> bool:
    return False   # moteur Cortex = PIL pur ; basculer à True si adoption réelle de Remotion

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("creation", "amelioration", "correction"):
        print(__doc__); sys.exit(1)
    print(json.dumps(plan(sys.argv[1], " ".join(sys.argv[2:])), ensure_ascii=False, indent=2))
