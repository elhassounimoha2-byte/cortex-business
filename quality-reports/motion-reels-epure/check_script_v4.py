#!/usr/bin/env python3
# Valide un script v4 (ou tous les scripts de scripts-v2/) contre le lecteur
# reel motion-studio-2.html : kinds VIS, champs requis (exemples_visuels.json),
# icones (PH + PH_ALIAS + ICONS_STYLE), camera, voix, regles SKILL-v3/v4.
# Usage : python3 check_script_v4.py [fichier.json | dossier]   (defaut : scripts-v2/)
import json, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..", "..")
LECTEUR = os.path.join(RACINE, "skills-aux", "motion-reels-epure", "motion-studio-2.html")
CATALOGUE = os.path.join(RACINE, "skills-aux", "motion-reels-epure", "exemples_visuels.json")
DEFAUT = os.path.join(RACINE, "skills-aux", "motion-reels-epure", "scripts-v2")

CTA_EXACTE = {"type": "cta", "dur": 6, "pulse": True, "title": "Le Cortex Business",
              "siteLabel": "SITE WEB", "url": "le-cortex-business.netlify.app",
              "socialLabel": "INSTAGRAM", "handle": "@le_cortex_business", "badge": "IG"}
SC_OK = {"profile", "grid", "eye", "person", "followers", "audience", "slider", "card",
         "reels", "counter", "growth", "bars", "statement", "phone", "cta", "compose", "blank"}
TRANSITIONS = {"zoom", "swipe", "push", "circle", "fade"}
MAXC = {"S": 30, "M": 24, "L": 18, "XL": 13}
ENERGIES = {"dynamique", "calme"}


def _bloc(html, marqueur):
    """Contenu {...} equilibre apres `marqueur`."""
    i = html.find(marqueur)
    if i < 0:
        return ""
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
    return html[j:k + 1]


def extraire_lecteur(html):
    """kinds VIS, icones (PH + alias) et icones stylees ICONS_STYLE du lecteur."""
    vis = set(re.findall(r'([a-z_0-9]+)\(l,v\)', _bloc(html, "const VIS={")))
    vis |= set(re.findall(r'VIS\.([a-z_0-9]+)=', html))
    noms = set(re.findall(r'"([a-z0-9-]+)":\[', _bloc(html, "const PH={")))
    alias = dict(re.findall(r'"([a-z0-9-]+)":"([a-z0-9-]+)"', _bloc(html, "const PH_ALIAS={")))
    style = set(re.findall(r'"([a-z0-9-]+)":\{"cat":', _bloc(html, "const ICONS_STYLE={")))
    return vis, noms, alias, style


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
    for it in v.get("items", []) or []:
        if isinstance(it, str):
            if orbital:
                out.append(it)
        elif isinstance(it, dict):
            out.extend(icones_visual(it, orbital))
    return out


def nb_mots(txt):
    return len(re.findall(r"[\w'àâéèêîôûç]+", txt, re.I))


def valider(chemin, lecteur, catalogue):
    vis_ok, noms_ph, alias, style = lecteur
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
    en = cfg.get("energy")
    if en not in ENERGIES:
        err(f"energy '{en}' hors {sorted(ENERGIES)}")
    cam = cfg.get("camera")
    if cam is not None and not (isinstance(cam, (int, float)) and 0 <= cam <= 1):
        err(f"camera {cam} hors [0,1]")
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

    kinds, noms_icons, mots_voix = [], [], 0
    xl_total = 0
    for i, s in enumerate(scenes):
        # voix Tristan : obligatoire sur chaque scène
        v_voix = s.get("voix")
        if not isinstance(v_voix, str) or not v_voix.strip():
            err(f"s{i} : champ 'voix' manquant")
        else:
            n = nb_mots(v_voix)
            mots_voix += n
            if not (5 <= n <= 18):
                err(f"s{i} : voix {n} mots (5-18 attendus) : {v_voix!r}")
        if i == len(scenes) - 1:
            break  # CTA déjà vérifiée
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
        # champs requis du catalogue
        if isinstance(v, dict) and kind in catalogue:
            req = catalogue[kind]["champs"]["R"]
            for c in req:
                if v.get(c) in (None, "", []):
                    err(f"s{i} : {kind} : champ requis '{c}' manquant")
        if s.get("transition") and s["transition"] not in TRANSITIONS:
            err(f"s{i} : transition '{s['transition']}' inconnue")
        # textes
        textes = s.get("texts", [])
        if len(textes) > 5:
            err(f"s{i} : {len(textes)} textes (>5)")
        for tx in textes:
            sz = tx.get("size", "M")
            if sz not in MAXC:
                err(f"s{i} : taille '{sz}' inconnue")
                continue
            if len(tx.get("t", "")) > MAXC[sz]:
                err(f"s{i} : texte {sz} trop long ({len(tx['t'])}>{MAXC[sz]}) : {tx['t']!r}")
            if sz == "XL":
                xl_total += 1
                if not tx.get("hl"):
                    err(f"s{i} : XL non surligné : {tx['t']!r}")
        # layout
        lay = s.get("layout")
        if lay and lay not in ("top", "bottom", "center", "split"):
            err(f"s{i} : layout '{lay}' inconnu")
        if v and lay in (None, "center"):
            err(f"s{i} : visual sans layout 'top'/'bottom'/'split'")
        # visuel : limites internes + duree conseillee du catalogue
        if isinstance(v, dict):
            duree_cat = catalogue.get(kind, {}).get("duree", 3)
            if d < duree_cat - 0.5:
                err(f"s{i} : {kind} demande {duree_cat} s (dur {d})")
            for it in (v.get("items") or [])[:8]:
                if isinstance(it, str) and len(it) > 28 and kind in ("list", "pills"):
                    err(f"s{i} : élément list/pills trop long : {it!r}")
                if isinstance(it, dict):
                    lab = it.get("label", "") or it.get("text", "") or it.get("title", "")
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

    # total voix Tristan
    if not (40 <= mots_voix <= 90):
        err(f"voix totale {mots_voix} mots (40-90 attendus)")

    # icônes : connues du lecteur (Phosphor, alias ou stylees v4)
    for n in noms_icons:
        if n == "__shapes__":
            continue
        if n not in noms_ph and n not in alias and n not in style:
            err(f"icône inconnue du lecteur : '{n}'")

    # accroche : XL surligné dans la 1re scène
    prem = scenes[0].get("texts", [])
    if not any(tx.get("size") == "XL" and tx.get("hl") for tx in prem):
        err("accroche : pas de XL surligné dans la 1re scène")
    nm = nb_mots(" ".join(tx.get("t", "") for tx in prem))
    if not (4 <= nm <= 9):
        err(f"accroche : {nm} mots (4 à 9 attendus)")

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

    # pulse : 2 à 3 par vidéo (CTA tolérée jusqu'à 4)
    npulse = sum(1 for s in scenes[:-1] if s.get("pulse")) + (1 if scenes[-1].get("pulse") else 0)
    if not (2 <= npulse <= 4):
        err(f"pulse : {npulse} (2 à 3 attendus)")

    return erreurs


def main():
    cible = sys.argv[1] if len(sys.argv) > 1 else DEFAUT
    if os.path.isdir(cible):
        fichiers = sorted(os.path.join(cible, f) for f in os.listdir(cible) if f.endswith(".json"))
    else:
        fichiers = [cible]
    with open(LECTEUR, encoding="utf-8") as f:
        lecteur = extraire_lecteur(f.read())
    catalogue = {k: v for k, v in json.load(open(CATALOGUE, encoding="utf-8")).items() if k != "_lisez_moi"}
    total_err = 0
    for fic in fichiers:
        errs = valider(fic, lecteur, catalogue)
        if errs:
            total_err += len(errs)
            print(f"✗ {os.path.basename(fic)}")
            for e in errs:
                print(f"   - {e}")
        else:
            print(f"✓ {os.path.basename(fic)} VALIDE")
    print(f"\n{len(fichiers)} script(s), {total_err} erreur(s)")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
