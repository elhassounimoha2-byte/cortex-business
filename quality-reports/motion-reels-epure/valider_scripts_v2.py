#!/usr/bin/env python3
# Valide les scripts v2 contre le lecteur réel motion-studio-2.html.
# Usage : python3 valider_scripts_v2.py [dossier-scripts]
import json, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..", "..")
LECTEUR = os.path.join(RACINE, "skills-aux", "motion-reels-epure", "motion-studio-2.html")
DEFAUT = os.path.join(RACINE, "skills-aux", "motion-reels-epure", "scripts-v2")

CTA_EXACTE = {"type": "cta", "dur": 6, "pulse": True, "title": "Le Cortex Business",
              "siteLabel": "SITE WEB", "url": "le-cortex-business.netlify.app",
              "socialLabel": "INSTAGRAM", "handle": "@le_cortex_business", "badge": "IG"}

SC_OK = {"profile", "grid", "eye", "person", "followers", "audience", "slider", "card",
         "reels", "counter", "growth", "bars", "statement", "phone", "cta", "compose", "blank"}
VIS_OK_LEGACY = {"icon", "grid", "crowd", "counter", "bars", "curve", "slider", "card", "list",
                 "pills", "compare", "profile", "orbit", "flow", "icons"}
TRANSITIONS = {"zoom", "swipe", "push", "circle", "fade"}
MAXC = {"S": 30, "M": 24, "L": 18, "XL": 13}
DUR_4 = {"counter", "list", "card", "compare"}


def extraire_ph(html):
    """Noms d'icônes Phosphor + alias du lecteur."""
    i = html.find("const PH={")
    d = 0
    j = i + len("const PH=")
    for k in range(j, len(html)):
        if html[k] == "{":
            d += 1
        elif html[k] == "}":
            d -= 1
            if d == 0:
                break
    noms = set(re.findall(r'"([a-z0-9-]+)":\[', html[j:k]))
    i = html.find("const PH_ALIAS={")
    d = 0
    j = i + len("const PH_ALIAS=")
    for k in range(j, len(html)):
        if html[k] == "{":
            d += 1
        elif html[k] == "}":
            d -= 1
            if d == 0:
                break
    alias = dict(re.findall(r'"([a-z0-9-]+)":"([a-z0-9-]+)"', html[j:k]))
    return noms, alias


def icones_visual(v, orbital=False):
    out = []
    if not isinstance(v, dict):
        return out
    for cle in ("name", "icon", "bg"):
        if isinstance(v.get(cle), str):
            out.append(v[cle])
    if isinstance(v.get("shapes"), (list, dict)):
        out.append("__shapes__")
    for sous in ("center", "left", "right"):
        d = v.get(sous)
        if isinstance(d, dict):
            out.extend(icones_visual(d, orbital))
    for cle in ("items",):
        for it in v.get(cle, []) or []:
            if isinstance(it, str):
                if orbital:
                    out.append(it)
            elif isinstance(it, dict):
                out.extend(icones_visual(it, orbital))
    return out


def valider(chemin, noms_ph, alias, vis_ok):
    erreurs = []
    with open(chemin, encoding="utf-8") as f:
        brut = f.read()
    try:
        cfg = json.loads(brut)
    except Exception as e:
        return [f"JSON invalide : {e}"]
    nom = os.path.basename(chemin)

    def err(m):
        erreurs.append(m)

    # Racine
    if cfg.get("brand", {}).get("word1") != "CORTEX" or cfg.get("brand", {}).get("word2") != "BUSINESS":
        err("brand incorrect")
    if cfg.get("colors") != {"dark": "#0B121F", "accent": "#9AE6DC"}:
        err("colors incorrectes")
    if cfg.get("energy") != "dynamique":
        err("energy doit être 'dynamique'")
    snd = cfg.get("sound", {})
    if snd.get("music") is not False:
        err("sound.music doit être false (règle : aucune musique)")
    if snd.get("sfx") is not True:
        err("sound.sfx doit être true")
    if snd.get("mood") not in ("energique", "inspirant", "calme"):
        err("sound.mood inconnu")

    scenes = cfg.get("scenes", [])
    if not scenes:
        return ["aucune scène"]
    total = sum(s.get("dur", 0) for s in scenes)
    if not (20 <= total <= 45):
        err(f"total {total:.1f} s hors 20-45 s")
    cta = {k: v for k, v in scenes[-1].items() if k != "voix"}
    if cta != CTA_EXACTE:
        err("dernière scène : CTA pas exacte à 100 %")

    kinds = []
    noms_icons = []
    xl_total = 0
    for i, s in enumerate(scenes[:-1]):
        t = s.get("type")
        if t not in SC_OK:
            err(f"s{i} : type '{t}' inconnu du lecteur")
            continue
        d = s.get("dur", 0)
        if not (isinstance(d, (int, float)) and d > 0):
            err(f"s{i} : dur invalide")
            continue
        if t == "cta":
            continue
        if not (2.5 <= d <= 4.05):
            err(f"s{i} : dur {d} hors 2,5-4 s")
        v = s.get("visual")
        kind = v.get("kind") if isinstance(v, dict) else None
        if v is not None and kind not in vis_ok:
            err(f"s{i} : visual.kind '{kind}' inconnu du lecteur")
        kinds.append(kind or "texte")
        if s.get("transition") and s["transition"] not in TRANSITIONS:
            err(f"s{i} : transition '{s['transition']}' inconnue")
        if s.get("pulse"):
            xl_total += 0  # pulse compté à part
        # textes
        textes = s.get("texts", [])
        if len(textes) > 5:
            err(f"s{i} : {len(textes)} textes (>5)")
        # contrôle grammatical : le bloc doit former une phrase complète
        # (sauf blocs-titres commençant par « Formation » ; les lignes de
        # mots-clés contenant « · » sont des sous-titres, pas des phrases)
        if textes and t == "compose":
            lignes = [tx.get("t", "").strip() for tx in textes]
            if lignes and lignes[0] == "Formation":
                pass
            else:
                core = list(lignes)
                while len(core) > 1 and "·" in core[-1]:
                    core.pop()
                joined = " ".join(core)
                if not joined:
                    err(f"s{i} : scène sans texte")
                elif joined[-1] not in ".!?:»":
                    err(f"s{i} : phrase incomplète (pas de ponctuation finale) : {joined!r}")
                for j in range(1, len(core)):
                    prec = core[j - 1]
                    suiv = core[j]
                    if prec and prec[-1] in ".!?" and suiv and suiv[0].islower():
                        err(f"s{i} : fragment après phrase finie : {prec!r} -> {suiv!r}")
        xl_scene = 0
        for tx in textes:
            sz = tx.get("size", "M")
            if sz not in MAXC:
                err(f"s{i} : taille '{sz}' inconnue")
                continue
            if len(tx.get("t", "")) > MAXC[sz]:
                err(f"s{i} : texte {sz} trop long ({len(tx['t'])}>{MAXC[sz]}) : {tx['t']!r}")
            if sz == "XL":
                xl_scene += 1
                if not tx.get("hl"):
                    err(f"s{i} : XL non surligné : {tx['t']!r}")
        if xl_scene > 1:
            err(f"s{i} : {xl_scene} XL dans la scène (1 max)")
        xl_total += xl_scene
        # layout
        lay = s.get("layout")
        if lay and lay not in ("top", "bottom", "center", "split"):
            err(f"s{i} : layout '{lay}' inconnu")
        if v and lay in (None, "center"):
            err(f"s{i} : visual sans layout 'top'/'bottom'/'split'")
        # visuel : limites internes
        if isinstance(v, dict):
            for it in (v.get("items") or [])[:8]:
                if isinstance(it, str) and len(it) > 28 and kind in ("list", "pills"):
                    err(f"s{i} : élément list/pills trop long : {it!r}")
                if isinstance(it, dict):
                    lab = it.get("label", "")
                    lim = {"flow": 18, "icons": 12, "orbit": 18}.get(kind, 28)
                    if len(lab) > lim:
                        err(f"s{i} : label {kind} trop long ({len(lab)}>{lim}) : {lab!r}")
            if kind == "flow" and not (2 <= len(v.get("items", [])) <= 4):
                err(f"s{i} : flow doit avoir 2 à 4 items")
            if kind == "icons" and not (2 <= len(v.get("items", [])) <= 6):
                err(f"s{i} : icons doit avoir 2 à 6 items")
            if kind == "orbit" and not (3 <= len(v.get("items", [])) <= 6):
                err(f"s{i} : orbit doit avoir 3 à 6 items")
            if kind == "bars" and not (2 <= len(v.get("items", [])) <= 4):
                err(f"s{i} : bars doit avoir 2 à 4 items")
            if kind in ("list", "pills") and not (2 <= len(v.get("items", [])) <= 4):
                err(f"s{i} : {kind} doit avoir 2 à 4 items")
            if kind == "compare":
                for cote in ("left", "right"):
                    d2 = v.get(cote) or {}
                    if len(d2.get("title", "")) > 8:
                        err(f"s{i} : compare {cote}.title trop long : {d2.get('title')!r}")
                    if len(d2.get("sub", "")) > 16:
                        err(f"s{i} : compare {cote}.sub trop long : {d2.get('sub')!r}")
            if kind == "counter" and len(v.get("label", "")) > 24:
                err(f"s{i} : counter.label trop long")
            noms_icons.extend(icones_visual(v, kind == "orbit"))
        if s.get("bg") and isinstance(s.get("bg"), str):
            noms_icons.append(s["bg"])

    # icônes : toutes connues du lecteur
    for n in noms_icons:
        if n == "__shapes__":
            continue
        if n not in noms_ph and n not in alias:
            err(f"icône inconnue du lecteur : '{n}'")

    # accroche : XL surligné dans la 1re scène
    prem = scenes[0].get("texts", [])
    if not any(tx.get("size") == "XL" and tx.get("hl") for tx in prem):
        err("accroche : pas de XL surligné dans la 1re scène")
    nb_mots = len(re.findall(r"[\w'àâéèêîôûç]+", " ".join(tx.get("t", "") for tx in prem), re.I))
    if not (4 <= nb_mots <= 9):
        err(f"accroche : {nb_mots} mots (4 à 7 attendus, tolérance 9)")

    # variété
    if len(set(k for k in kinds if k != "texte")) < 5:
        err(f"variété : {len(set(k for k in kinds if k != 'texte'))} visuels différents (<5)")
    for a, b in zip(kinds, kinds[1:]):
        if a == b and a != "texte":
            err(f"deux mêmes visuels consécutifs : {a}")
    if len({n for n in noms_icons if n != "__shapes__"}) < 3:
        err("moins de 3 icônes différentes propres au sujet")

    # tutoiement : pas de vouvoiement
    joined = json.dumps(cfg, ensure_ascii=False).lower()
    for mot in (" vous ", "votre", "vos ", " vous,", " vous.", "vous ?", "vous-"):
        if mot in joined:
            err(f"vouvoiement détecté : '{mot.strip()}'")

    # pulse : 2 à 3 par vidéo (scènes compose uniquement)
    npulse = sum(1 for s in scenes[:-1] if s.get("pulse")) + (1 if scenes[-1].get("pulse") else 0)
    if not (2 <= npulse <= 4):
        err(f"pulse : {npulse} (2 à 3 attendus)")

    # dur : 4 s pour counter/list 3-4/card/compare, sinon ~3
    for i, s in enumerate(scenes[:-1]):
        v = s.get("visual") or {}
        kind = v.get("kind")
        d = s.get("dur", 0)
        if kind in DUR_4 and d < 3.5:
            if not (kind == "list" and len(v.get("items", [])) <= 2):
                err(f"s{i} : {kind} avec dur {d} (<3,5 s)")

    return erreurs


def extraire_vis(html):
    """Kinds VIS du lecteur : anciens (dans const VIS={...}) + v4 (VIS.nom=)."""
    i = html.find("const VIS={")
    j = html.find("{", i)
    d = 0
    k = j
    while k < len(html):
        if html[k] == "{":
            d += 1
        elif html[k] == "}":
            d -= 1
            if d == 0:
                break
        k += 1
    vis = set(re.findall(r'([a-z_0-9]+)\(l,v\)', html[j:k]))
    vis |= set(re.findall(r'VIS\.([a-z_0-9]+)=', html))
    return vis | VIS_OK_LEGACY


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else DEFAUT
    with open(LECTEUR, encoding="utf-8") as f:
        html = f.read()
    noms_ph, alias = extraire_ph(html)
    vis_ok = extraire_vis(html)
    fichiers = sorted(f for f in os.listdir(dossier) if f.endswith(".json"))
    total_err = 0
    for fic in fichiers:
        errs = valider(os.path.join(dossier, fic), noms_ph, alias, vis_ok)
        if errs:
            total_err += len(errs)
            print(f"✗ {fic}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"✓ {fic} VALIDE")
    print(f"\n{len(fichiers)} scripts, {total_err} erreur(s)")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
