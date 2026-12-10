#!/usr/bin/env python3
# Construit les 9 scripts v2 (format motion-studio-2.html) avec contrôle strict
# des limites de caractères et du vocabulaire du lecteur v2.
import json, os, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "..", "skills-aux", "motion-reels-epure", "scripts-v2")

MAXC = {"S": 30, "M": 24, "L": 18, "XL": 13}

def verif_texte(t, ctx):
    s = t["size"]
    lim = MAXC[s]
    n = len(t["t"])
    if n > lim:
        raise SystemExit(f"[{ctx}] texte {s} trop long ({n}>{lim}) : {t['t']!r}")

def scene(type, dur, **kw):
    s = {"type": type, "dur": dur}
    s.update(kw)
    return s

def compose(dur, texts, visual=None, layout=None, **kw):
    for t in texts:
        verif_texte(t, kw.get("_nom", ""))
    s = scene("compose", dur, texts=texts)
    if visual: s["visual"] = visual
    if layout: s["layout"] = layout
    for k, v in kw.items():
        if not k.startswith("_"): s[k] = v
    return s

# Blocs réutilisables -------------------------------------------------------

def cta():
    return {"type": "cta", "dur": 6, "pulse": True, "title": "Le Cortex Business",
            "siteLabel": "SITE WEB", "url": "le-cortex-business.netlify.app",
            "socialLabel": "INSTAGRAM", "handle": "@le_cortex_business", "badge": "IG"}

FORMATION = {
    "seo": compose(3.6, [
        {"t": "Formation", "size": "M"},
        {"t": "Référencer", "size": "L"},
        {"t": "son site", "size": "L"},
        {"t": "sur Google", "size": "XL", "hl": True},
        {"t": "de A à Z · 7 modules", "size": "S"},
    ], visual={"kind": "icon", "name": "trophy"}, layout="top"),
    "biz": compose(3.6, [
        {"t": "Formation", "size": "M"},
        {"t": "Développer", "size": "L"},
        {"t": "son business", "size": "L"},
        {"t": "sans publicité", "size": "L", "hl": True},
        {"t": "vidéo · contenu · communauté", "size": "S"},
    ], visual={"kind": "icon", "name": "rocket-launch"}, layout="top"),
    "excel": compose(3.6, [
        {"t": "Formation", "size": "M"},
        {"t": "Maîtriser Excel", "size": "L", "hl": "Excel"},
        {"t": "de A à Z", "size": "L"},
        {"t": "20 chapitres · corrigés", "size": "S"},
    ], visual={"kind": "icon", "name": "medal"}, layout="top"),
}

def racine(scenes, mood="energique"):
    return {
        "brand": {"word1": "CORTEX", "word2": "BUSINESS"},
        "colors": {"dark": "#0B121F", "accent": "#9AE6DC"},
        "energy": "dynamique",
        "sound": {"mood": mood, "music": False, "sfx": True},
        "scenes": scenes + [cta()],
    }

PUBS = {}

# ---- SEO 1 : invisible sur Google -> la méthode --------------------------
PUBS["pub-seo-1"] = racine([
    compose(3, [
        {"t": "Ton site est en ligne,", "size": "M"},
        {"t": "et invisible.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "eye-slash"}, layout="top", pulse=True),
    compose(3, [
        {"t": "On cherche ton métier,", "size": "M"},
        {"t": "mais on trouve", "size": "M"},
        {"t": "tes rivaux.", "size": "XL", "hl": True},
    ], visual={"kind": "crowd", "highlight": True}, layout="top"),
    compose(4, [
        {"t": "Des sites moins bons,", "size": "M"},
        {"t": "mais mieux placés.", "size": "L", "hl": "mieux placés"},
    ], visual={"kind": "compare",
              "left": {"icon": "x-circle", "title": "Eux", "sub": "page 1"},
              "right": {"icon": "check-circle", "title": "Toi", "sub": "page 9"}}, layout="top"),
    compose(4, [
        {"t": "Alors tu paies la pub,", "size": "M"},
        {"t": "chaque mois.", "size": "L", "hl": "chaque mois"},
    ], visual={"kind": "bars", "highlight": 1, "items": [
        {"label": "Pub", "value": 0.95, "display": "300 €"},
        {"label": "Google", "value": 0.06}]}, layout="top"),
    compose(4, [
        {"t": "La méthode en 4 étapes :", "size": "M"},
    ], visual={"kind": "list", "items": [
        "Les mots-clés", "Les pages", "La technique", "Search Console"]}, layout="top"),
    compose(4, [
        {"t": "30 mots-clés rattachés", "size": "M"},
        {"t": "à tes pages.", "size": "L", "hl": "tes pages"},
    ], visual={"kind": "counter", "from": 0, "to": 30, "label": "mots-clés ciblés",
               "icon": "magnifying-glass"}, layout="top"),
    compose(3, [
        {"t": "Ta visibilité progresse,", "size": "M"},
        {"t": "sans dépenser 1 €.", "size": "L", "hl": "sans dépenser"},
    ], visual={"kind": "curve", "labels": ["jour 1", "jour 90"], "tag": "SANS PUB"}, layout="top",
        transition="circle"),
    FORMATION["seo"],
])

# ---- SEO 2 : plan 90 jours ------------------------------------------------
PUBS["pub-seo-2"] = racine([
    compose(4, [
        {"t": "Un site visible,", "size": "M"},
        {"t": "en 90 jours.", "size": "XL", "hl": "90 jours"},
    ], visual={"kind": "flow", "items": [
        {"icon": "magnifying-glass", "label": "Jour 15"},
        {"icon": "pencil-simple", "label": "Jour 30"},
        {"icon": "gear", "label": "Jour 60"},
        {"icon": "chart-line-up", "label": "Jour 90"}]}, layout="top", pulse=True),
    compose(4, [
        {"t": "Jour 15 : le diagnostic.", "size": "M"},
    ], visual={"kind": "list", "items": [
        "Audit de départ", "Tes mots-clés", "Pages à corriger"]}, layout="top"),
    compose(3, [
        {"t": "Jour 30 : tes pages", "size": "M"},
        {"t": "parlent à Google.", "size": "L", "hl": "Google"},
    ], visual={"kind": "grid", "cols": 3, "rows": 3, "highlight": 4}, layout="top"),
    compose(3, [
        {"t": "Jour 60 : la technique.", "size": "M"},
        {"t": "indexation · vitesse · mobile", "size": "S"},
    ], visual={"kind": "icon", "name": "gear"}, layout="top"),
    compose(4, [
        {"t": "Jour 75 : tu publies", "size": "M"},
        {"t": "ce que les clients tapent.", "size": "S", "hl": "tapent"},
    ], visual={"kind": "counter", "from": 1, "to": 9, "label": "contenus publiés",
               "icon": "pencil-simple"}, layout="top"),
    compose(3, [
        {"t": "Jour 90 : les données", "size": "M"},
        {"t": "confirment.", "size": "XL", "hl": True},
    ], visual={"kind": "curve", "labels": ["départ", "Google"], "tag": "impressions · clics"},
        layout="top", pulse=True),
    FORMATION["seo"],
])

# ---- SEO 3 : la recherche locale ------------------------------------------
PUBS["pub-seo-3"] = racine([
    compose(3, [
        {"t": "Un client tape :", "size": "M"},
        {"t": "« cordonnier", "size": "XL", "hl": True},
        {"t": "près de chez moi »", "size": "M"},
    ], visual={"kind": "icon", "name": "map-pin"}, layout="bottom", pulse=True, rings=True),
    compose(4, [
        {"t": "Google répond sans toi.", "size": "M"},
    ], visual={"kind": "list", "items": [
        "3 concurrents", "des avis", "des horaires"]}, layout="top"),
    compose(3, [
        {"t": "Ton site ?", "size": "M"},
        {"t": "Absent.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "x-circle"}, layout="bottom"),
    compose(4, [
        {"t": "Pourtant, ton métier", "size": "M"},
        {"t": "répond mieux.", "size": "L", "hl": "mieux"},
    ], visual={"kind": "compare",
              "left": {"icon": "x-circle", "title": "Eux", "sub": "génériques"},
              "right": {"icon": "check-circle", "title": "Toi", "sub": "la vraie réponse"}},
        layout="top"),
    compose(3, [
        {"t": "Réponds aux vraies", "size": "M"},
        {"t": "questions.", "size": "XL", "hl": True},
    ], visual={"kind": "pills", "items": [
        "questions réelles", "réponses utiles", "mots-clés justes"]}, layout="top"),
    compose(3, [
        {"t": "Et Google finit", "size": "M"},
        {"t": "par te montrer.", "size": "L", "hl": "te montrer"},
    ], visual={"kind": "grid", "cols": 3, "rows": 3, "highlight": 0}, layout="top",
        transition="circle"),
    FORMATION["seo"],
])

# ---- BIZ 1 : 300 € de pub --------------------------------------------------
PUBS["pub-biz-1"] = racine([
    compose(4, [
        {"t": "300 € de pub ce mois.", "size": "M"},
        {"t": "Et ensuite ?", "size": "XL", "hl": True},
    ], visual={"kind": "counter", "from": 0, "to": 300, "suffix": " €",
               "label": "budget publicité", "icon": "credit-card"}, layout="top", pulse=True),
    compose(4, [
        {"t": "Côté clients :", "size": "M"},
    ], visual={"kind": "bars", "highlight": 1, "items": [
        {"label": "Dépensé", "value": 0.95, "display": "300 €"},
        {"label": "Revenu", "value": 0.07}]}, layout="top"),
    compose(3, [
        {"t": "Le contenu organique", "size": "M"},
        {"t": "ne coûte rien.", "size": "L", "hl": "rien"},
    ], visual={"kind": "icon", "name": "coins"}, layout="top"),
    compose(3, [
        {"t": "3 plateformes, 0 € :", "size": "M"},
    ], visual={"kind": "pills", "items": ["TikTok", "Reels", "Shorts"]}, layout="top"),
    compose(4, [
        {"t": "Ce n'est pas du hasard :", "size": "M"},
        {"t": "une stratégie.", "size": "L", "hl": "stratégie"},
    ], visual={"kind": "counter", "from": 0, "to": 30, "suffix": " jours",
               "label": "de contenu planifié", "icon": "calendar-check"}, layout="top"),
    compose(3, [
        {"t": "La pub s'arrête.", "size": "M"},
        {"t": "L'audience reste.", "size": "L", "hl": "reste"},
    ], visual={"kind": "curve", "labels": ["pub coupée", "clients"],
               "tag": "trafic organique"}, layout="top", pulse=True),
    FORMATION["biz"],
])

# ---- BIZ 2 : une vidéo par semaine -----------------------------------------
PUBS["pub-biz-2"] = racine([
    compose(3, [
        {"t": "Une vidéo par semaine,", "size": "M"},
        {"t": "impossible ?", "size": "XL", "hl": True},
    ], pulse=True),
    compose(3, [
        {"t": "D'abord l'idée.", "size": "L", "hl": "l'idée"},
    ], visual={"kind": "icon", "name": "lightbulb"}, layout="bottom"),
    compose(4, [
        {"t": "Puis le script :", "size": "M"},
    ], visual={"kind": "flow", "items": [
        {"icon": "lightning", "label": "Accroche"},
        {"icon": "chats-circle", "label": "Histoire"},
        {"icon": "eye", "label": "Démo"},
        {"icon": "paper-plane-tilt", "label": "CTA"}]}, layout="top"),
    compose(3, [
        {"t": "La vidéo, sans", "size": "M"},
        {"t": "matériel pro.", "size": "L", "hl": "matériel pro"},
    ], visual={"kind": "icon", "name": "camera"}, layout="top"),
    compose(4, [
        {"t": "Ce n'est pas du talent :", "size": "M"},
        {"t": "un système.", "size": "XL", "hl": True},
    ], visual={"kind": "counter", "from": 1, "to": 3, "label": "vidéos par idée",
               "icon": "copy"}, layout="top"),
    compose(3, [
        {"t": "Tout est prêt :", "size": "M"},
    ], visual={"kind": "list", "items": [
        "10 scripts prêts", "Un calendrier 30 jours"]}, layout="top"),
    compose(3, [
        {"t": "Et ton audience", "size": "M"},
        {"t": "arrive.", "size": "XL", "hl": True},
    ], visual={"kind": "crowd", "highlight": True}, layout="top", pulse=True),
    FORMATION["biz"],
])

# ---- BIZ 3 : pas de budget, des gens ---------------------------------------
PUBS["pub-biz-3"] = racine([
    compose(3, [
        {"t": "Tu n'as pas besoin", "size": "M"},
        {"t": "de budget.", "size": "XL", "hl": "budget"},
    ], visual={"kind": "icon", "name": "heart"}, layout="top", pulse=True),
    compose(3, [
        {"t": "Tu as besoin", "size": "M"},
        {"t": "d'audience.", "size": "XL", "hl": True},
    ], visual={"kind": "crowd", "highlight": True}, layout="top"),
    compose(3, [
        {"t": "Des vidéos qui parlent", "size": "M"},
        {"t": "vrai.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "chats-circle"}, layout="top"),
    compose(4, [
        {"t": "Un contenu utile attire,", "size": "M"},
        {"t": "sans forcer.", "size": "L", "hl": "sans forcer"},
    ], visual={"kind": "flow", "items": [
        {"icon": "magnet", "label": "Attirer"},
        {"icon": "heart", "label": "Fidéliser"}]}, layout="top"),
    compose(3, [
        {"t": "La pub ne fait pas ça :", "size": "M"},
    ], visual={"kind": "pills", "items": [
        "Ta voix", "Ton histoire", "Tes clients"]}, layout="top"),
    compose(3, [
        {"t": "Ça commence à zéro,", "size": "M"},
        {"t": "comme tout le monde.", "size": "S"},
    ], visual={"kind": "icons", "items": [
        {"icon": "user-plus", "label": "+1 abonné"},
        {"icon": "chats-circle", "label": "Commentaire"},
        {"icon": "share-network", "label": "3 partages"}]}, layout="top", pulse=True),
    FORMATION["biz"],
])

# ---- EXCEL 1 : des heures pour rien ----------------------------------------
PUBS["pub-excel-1"] = racine([
    compose(3, [
        {"t": "Des heures sur Excel,", "size": "M"},
        {"t": "pour rien.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "hourglass-medium"}, layout="top", pulse=True),
    compose(4, [
        {"t": "Un #REF! apparaît :", "size": "M"},
        {"t": "tout casse.", "size": "XL", "hl": True},
    ], visual={"kind": "list", "negative": True, "items": [
        "#REF!", "Liens cassés", "Tout à refaire"]}, layout="top"),
    compose(3, [
        {"t": "Excel, ça s'apprend", "size": "M"},
        {"t": "par la pratique.", "size": "L", "hl": "pratique"},
    ], visual={"kind": "icon", "name": "mouse-simple"}, layout="top"),
    compose(4, [
        {"t": "20 minutes", "size": "XL", "hl": True},
        {"t": "par jour.", "size": "L"},
    ], visual={"kind": "counter", "from": 0, "to": 20, "label": "minutes par jour",
               "icon": "timer"}, layout="top"),
    compose(4, [
        {"t": "D'abord les bases :", "size": "M"},
    ], visual={"kind": "list", "items": [
        "Formules fiables", "Tableaux propres", "Recherches auto"]}, layout="top"),
    compose(3, [
        {"t": "Ensuite, les TCD,", "size": "M"},
        {"t": "les graphiques.", "size": "L", "hl": "graphiques"},
    ], visual={"kind": "grid", "cols": 3, "rows": 3, "highlight": 4}, layout="top"),
    compose(4, [
        {"t": "Et enfin, le tableau", "size": "M"},
        {"t": "de bord complet.", "size": "L", "hl": "de bord"},
    ], visual={"kind": "bars", "highlight": 2, "items": [
        {"label": "Budget", "value": 0.8, "display": "OK"},
        {"label": "Stock", "value": 0.4, "display": "−30 %"},
        {"label": "Ventes", "value": 0.9, "display": "+42 %"}]}, layout="top", pulse=True),
    FORMATION["excel"],
])

# ---- EXCEL 2 : 4 projets réels ---------------------------------------------
PUBS["pub-excel-2"] = racine([
    compose(3, [
        {"t": "Ton budget, enfin", "size": "M"},
        {"t": "maîtrisé.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "wallet"}, layout="top", pulse=True),
    compose(3, [
        {"t": "Ton stock sous contrôle.", "size": "M"},
    ], visual={"kind": "grid", "cols": 3, "rows": 3, "highlight": 4}, layout="top"),
    compose(3, [
        {"t": "Tes ventes suivies.", "size": "M"},
    ], visual={"kind": "icon", "name": "chart-line-up"}, layout="top"),
    compose(3, [
        {"t": "4 projets réels,", "size": "M"},
        {"t": "pas à pas.", "size": "L", "hl": "pas à pas"},
    ], visual={"kind": "pills", "items": [
        "Budget", "Stock", "Ventes", "Contacts"]}, layout="top"),
    compose(4, [
        {"t": "Chaque exercice", "size": "M"},
        {"t": "est corrigé.", "size": "L", "hl": "corrigé"},
    ], visual={"kind": "card", "icon": "check-circle", "fill": "accent", "lines": [
        {"t": "Chaque exercice", "size": "M"},
        {"t": "corrigé", "size": "L", "hl": True}]}, layout="top"),
    compose(3, [
        {"t": "De zéro à", "size": "M"},
        {"t": "l'autonomie.", "size": "XL", "hl": True},
    ], visual={"kind": "slider", "value": 100, "suffix": "%"}, layout="top", pulse=True),
    FORMATION["excel"],
])

# ---- EXCEL 3 : le parcours en 4 parties -------------------------------------
PUBS["pub-excel-3"] = racine([
    compose(3, [
        {"t": "Excel,", "size": "M"},
        {"t": "en 4 parties.", "size": "XL", "hl": True},
    ], visual={"kind": "icon", "name": "book-open"}, layout="bottom", pulse=True),
    compose(4, [
        {"t": "Un parcours complet :", "size": "M"},
    ], visual={"kind": "list", "items": [
        "Les bases", "Calculer", "Analyser", "Projets"]}, layout="top"),
    compose(3, [
        {"t": "Formules, logique,", "size": "M"},
        {"t": "conditions, dates.", "size": "L", "hl": "dates"},
    ], visual={"kind": "icon", "name": "math-operations"}, layout="top"),
    compose(3, [
        {"t": "Tri, filtres, TCD,", "size": "M"},
        {"t": "tableaux de bord.", "size": "L", "hl": "de bord"},
    ], visual={"kind": "grid", "cols": 3, "rows": 3, "highlight": 4}, layout="top",
        transition="circle"),
    compose(4, [
        {"t": "Et tes propres", "size": "M"},
        {"t": "projets.", "size": "XL", "hl": True},
    ], visual={"kind": "card", "icon": "medal", "fill": "white", "lines": [
        {"t": "De zéro", "size": "M"},
        {"t": "à ton projet", "size": "L", "hl": True}]}, layout="top"),
    compose(4, [
        {"t": "Un plan sur 30 jours.", "size": "M"},
        {"t": "20 à 30 min par séance.", "size": "S"},
    ], visual={"kind": "counter", "from": 0, "to": 30, "suffix": " jours",
               "label": "vers l'autonomie", "icon": "calendar-check"}, layout="top", pulse=True),
    FORMATION["excel"],
])

# Écriture --------------------------------------------------------------------
os.makedirs(SORTIE, exist_ok=True)
for nom, cfg in PUBS.items():
    chemin = os.path.join(SORTIE, nom + ".json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    total = sum(s["dur"] for s in cfg["scenes"])
    print(f"{nom}: {total:.1f} s, {len(cfg['scenes'])} scènes -> {chemin}")
print("OK")
