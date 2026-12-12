#!/usr/bin/env python3
"""Genere 30 nouvelles pubs v3 (10 par formation), avec voix Tristan et music:false."""
import json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "..", "skills-aux", "motion-reels-epure", "scripts-v2")

MAXC = {"S": 30, "M": 24, "L": 18, "XL": 13}


def T(t, size, hl=None):
    if len(t) > MAXC[size]:
        sys.exit(f"LIMITE {size} {len(t)}>{MAXC[size]} : {t!r}")
    d = {"t": t, "size": size}
    if hl is not None:
        d["hl"] = hl
    return d


def icon(name, anim=None):
    d = {"kind": "icon", "name": name}
    if anim:
        d["anim"] = anim
    return d


def icons(items):
    return {"kind": "icons", "items": [{"icon": i, "label": l} for i, l in items]}


def flow(items):
    return {"kind": "flow", "items": [{"icon": i, "label": l} for i, l in items]}


def listv(items, negative=False):
    d = {"kind": "list", "items": items}
    if negative:
        d["negative"] = True
    return d


def pills(items):
    return {"kind": "pills", "items": items}


def compare(l, r):
    return {"kind": "compare",
            "left": {"icon": "x-circle", "title": l[0], "sub": l[1]},
            "right": {"icon": "check-circle", "title": r[0], "sub": r[1]}}


def curve(labels, tag):
    return {"kind": "curve", "labels": labels, "tag": tag}


def sc(dur, voix, layout, texts, visual=None, pulse=False, rings=False):
    d = {"type": "compose", "dur": dur, "voix": voix, "layout": layout, "texts": texts}
    if visual:
        d["visual"] = visual
    if pulse:
        d["pulse"] = True
    if rings:
        d["rings"] = True
    return d


SEO_FORM = sc(3.6, "La formation Référencer son site sur Google de A à Z te montre tout.", "top",
              [T("Formation", "M"), T("Référencer", "L"), T("son site", "L"),
               T("sur Google", "XL", True), T("de A à Z · 7 modules", "S")],
              icon("trophy"))
BIZ_FORM = sc(3.6, "La formation Développer son business sans publicité te guide, pas à pas.", "top",
              [T("Formation", "M"), T("Développer", "L"), T("son business", "L"),
               T("sans publicité", "L", True), T("vidéo · contenu · communauté", "S")],
              icon("rocket-launch"))
EXC_FORM = sc(3.6, "La formation Maîtriser Excel de A à Z t'apprend, par la pratique.", "top",
              [T("Formation", "M"), T("Maîtriser Excel", "L", "Excel"), T("de A a Z", "L"),
               T("20 chapitres · corrigés", "S")],
              icon("medal"))
CTA = {"type": "cta", "dur": 6, "voix": "Le lien est à l'écran.", "pulse": True,
       "title": "Le Cortex Business", "siteLabel": "SITE WEB",
       "url": "le-cortex-business.netlify.app", "socialLabel": "INSTAGRAM",
       "handle": "@le_cortex_business", "badge": "IG"}

# ---------------- SEO generique (10) ----------------
V = {}

V["pub-seo-14"] = [
    sc(3, "Ton site est en ligne. Mais Google, lui, ne le voit pas.", "bottom",
       [T("Ton site existe.", "M"), T("Google", "L"), T("l'ignore.", "XL", True)],
       icon("globe-hemisphere-west"), True, True),
    sc(4, "Publié, mis à jour, soigné. Pourtant jamais montré aux clients.", "top",
       [T("Publié, mais", "M"), T("jamais montré.", "L", "jamais")],
       icons([("globe-hemisphere-west", "Ton site"), ("magnifying-glass", "Google"), ("eye", "Invisible")])),
    sc(4, "Aucune visite, aucun appel, aucune vente depuis ton site.", "top",
       [T("Et le silence", "M"), T("dure.", "XL", True)],
       listv(["Aucune visite", "Aucun appel", "Aucune vente du site"], True)),
    sc(3, "Tout commence par une simple recherche.", "top",
       [T("Tout part d'une", "M"), T("recherche.", "L", "recherche")], icon("magnifying-glass")),
    sc(4, "Les bons mots, des pages claires, des positions qui montent.", "top",
       [T("Mots, pages,", "M"), T("positions.", "L", "positions")],
       flow([("magnifying-glass", "Mots-clés"), ("pencil-simple", "Pages"), ("chart-line-up", "Positions")])),
    sc(3, "Et ton site sort enfin du silence.", "top",
       [T("Ton site sort", "M"), T("du silence.", "L", "silence")],
       curve(["jour 1", "jour 90"], "VISIBILITÉ"), True),
    SEO_FORM,
]

V["pub-seo-15"] = [
    sc(3, "Ce que tes clients tapent, tu ne l'écris nulle part.", "bottom",
       [T("Personne ne", "M"), T("te trouve.", "XL", True)], icon("magnifying-glass"), True, True),
    sc(4, "Ils ne tapent pas ton nom. Ils tapent leurs besoins.", "top",
       [T("Ils tapent des", "M"), T("besoins.", "L", "besoins")],
       pills(["site rapide", "bon prix", "proche de moi"])),
    sc(4, "Alors Google passe son chemin, vers un autre site.", "top",
       [T("Et Google passe", "M"), T("son chemin.", "L", "chemin")],
       listv(["Des mots trop vagues", "Des pages génériques", "Le bon client passe"], True)),
    sc(3, "Écris leurs mots exacts, sur chaque page.", "top",
       [T("Écris leurs", "M"), T("mots exacts.", "L", "mots")], icon("pencil-simple")),
    sc(4, "Trente mots-clés, trente portes d'entrée vers toi.", "top",
       [T("30 mots-clés,", "M"), T("30 portes.", "L", "portes")],
       {"kind": "counter", "from": 0, "to": 30, "label": "mots-clés à viser", "icon": "magnifying-glass"}),
    sc(3, "Et le bon client te trouve, tout simplement.", "top",
       [T("Le bon client", "M"), T("arrive.", "L", "arrive")],
       curve(["inconnu", "trouvé"], "CLIENTS"), True),
    SEO_FORM,
]

V["pub-seo-16"] = [
    sc(3, "En page 1, on te choisit. En page 5, on t'oublie.", "bottom",
       [T("La page 1", "M"), T("change tout.", "XL", True)], icon("chart-line-up"), True, True),
    sc(4, "Deux pages, deux vies pour le même site.", "top",
       [T("Deux pages, deux", "M"), T("destinées.", "L", "destinées")],
       compare(("Page 5", "oublié"), ("Page 1", "choisi"))),
    sc(4, "Presque tous les clics vont à la première page.", "top",
       [T("L'attention", "M"), T("se joue là.", "L", "là")],
       listv(["90 % des clics", "Toute l'attention", "Zéro clic en page 5"])),
    sc(3, "Monter, ça ne se paie pas. Ça s'apprend.", "top",
       [T("Monter, ça", "M"), T("s'apprend.", "L", "s'apprend")], icon("trophy")),
    sc(4, "Choisir les mots, soigner les pages, mesurer.", "top",
       [T("Une méthode,", "M"), T("trois gestes.", "L", "gestes")],
       flow([("magnifying-glass", "Choisir"), ("pencil-simple", "Optimiser"), ("chart-line-up", "Monter")])),
    sc(3, "Et ta montée commence dès aujourd'hui.", "top",
       [T("Ta montée", "M"), T("commence.", "L", "commence")],
       curve(["page 5", "page 1"], "POSITION"), True),
    SEO_FORM,
]

V["pub-seo-17"] = [
    sc(3, "Trois secondes d'attente, et ton visiteur est parti.", "bottom",
       [T("Ton site est", "M"), T("trop lent.", "XL", True)], icon("gauge"), True, True),
    sc(4, "Sur téléphone, c'est encore pire : la moitié te quitte.", "top",
       [T("Sur téléphone,", "M"), T("c'est pire.", "L", "pire")],
       icons([("gauge", "Lenteur"), ("device-mobile", "Mobile"), ("x-circle", "Départ")])),
    sc(4, "Trois défauts, un même effet : personne ne reste.", "top",
       [T("Trois défauts,", "M"), T("un même effet.", "L", "effet")],
       listv(["Images trop lourdes", "Textes mal placés", "Bouton contact caché"], True)),
    sc(4, "Corrigé, ton site charge et retient enfin.", "top",
       [T("Un site fluide", "M"), T("retient.", "L", "retient")],
       compare(("Avant", "lent"), ("Après", "fluide"))),
    sc(4, "Google mesure la vitesse, et il récompense.", "top",
       [T("Google adore", "M"), T("la vitesse.", "L", "vitesse")],
       flow([("gear", "Vitesse"), ("device-mobile", "Mobile"), ("chart-line-up", "Visites")])),
    sc(3, "Et ton site devient rapide, pour tous les écrans.", "top",
       [T("Ton site devient", "M"), T("rapide.", "L", "rapide")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    SEO_FORM,
]

V["pub-seo-18"] = [
    sc(3, "Chaque article que tu publies devient une porte d'entrée.", "bottom",
       [T("Un article, une", "M"), T("porte.", "XL", True)], icon("pencil-simple"), True, True),
    sc(4, "Tes clients posent des questions. Tu y réponds, une par une.", "top",
       [T("Ils demandent,", "M"), T("tu réponds.", "L", "réponds")],
       icons([("question", "Une question"), ("pencil-simple", "Une réponse"), ("magnifying-glass", "Un visiteur")])),
    sc(4, "Une question, une réponse, un article publié.", "top",
       [T("Une question,", "M"), T("un article.", "XL", True)],
       listv(["Choisir la question", "Répondre clairement", "Publier chaque semaine"])),
    sc(3, "Ce qu'ils cherchent, tu l'écris avant les autres.", "top",
       [T("Ce qu'ils", "M"), T("cherchent.", "L", "cherchent")],
       pills(["comment faire", "combien ça coûte", "quel choix"])),
    sc(4, "Le rythme fait le reste : le trafic suit.", "top",
       [T("Le rythme fait", "M"), T("le reste.", "L", "reste")],
       flow([("calendar-check", "Chaque semaine"), ("pencil-simple", "Un article"), ("chart-line-up", "Du trafic")])),
    sc(3, "Et chaque article t'apporte du monde, pour des années.", "top",
       [T("Trente portes,", "M"), T("puis cent.", "L", "cent")],
       curve(["1 article", "50 articles"], "CONTENU"), True),
    SEO_FORM,
]

V["pub-seo-19"] = [
    sc(3, "Tu es bon. Mais en ligne, tes concurrents passent devant.", "bottom",
       [T("Eux sortent", "M"), T("avant toi.", "XL", True)], icon("users-three"), True, True),
    sc(4, "Ils ne sont pas meilleurs. Ils sont mieux organisés.", "top",
       [T("Pas plus forts,", "M"), T("mieux organisés.", "L", "organisés")],
       icons([("users-three", "Concurrents"), ("chart-line-up", "Positions"), ("x-circle", "Toi ?")])),
    sc(4, "La différence, ce n'est pas le talent. C'est la méthode.", "top",
       [T("La différence :", "M"), T("la méthode.", "L", "méthode")],
       compare(("Toi", "invisible"), ("Eux", "visibles"))),
    sc(3, "Regarde ce qu'ils font déjà, et fais-le mieux.", "top",
       [T("Ce qu'ils", "M"), T("font déjà.", "L", "déjà")], icon("eye")),
    sc(4, "Observe, adapte, puis dépasse-les, page après page.", "top",
       [T("Observe, adapte,", "M"), T("dépasse.", "L", "dépasse")],
       flow([("eye", "Observer"), ("pencil-simple", "Adapter"), ("chart-line-up", "Dépasser")])),
    sc(3, "Et bientôt, c'est toi qu'on voit en premier.", "top",
       [T("Bientôt, c'est", "M"), T("toi devant.", "L", "devant")],
       curve(["derrière", "devant"], "CONCURRENTS"), True),
    SEO_FORM,
]

V["pub-seo-20"] = [
    sc(3, "Ton site ne remontera pas en un week-end. Mais en 90 jours, oui.", "bottom",
       [T("90 jours pour", "M"), T("remonter.", "XL", True)], icon("calendar-check"), True, True),
    sc(4, "Un plan clair, découpé en trois temps.", "top",
       [T("Un plan en", "M"), T("trois temps.", "L", "trois")],
       icons([("calendar-check", "Mois 1"), ("gear", "Mois 2"), ("chart-line-up", "Mois 3")])),
    sc(4, "D'abord les fondations, puis les pages, puis la croissance.", "top",
       [T("Fondations, pages,", "M"), T("croissance.", "L", "croissance")],
       listv(["Mois 1 : les fondations", "Mois 2 : les pages", "Mois 3 : la croissance"])),
    sc(3, "Chaque semaine, une étape simple à faire.", "top",
       [T("Chaque semaine,", "M"), T("une étape.", "L", "étape")], icon("flag")),
    sc(4, "Quatre-vingt-dix jours, zéro hasard.", "top",
       [T("90 jours,", "M"), T("zéro hasard.", "L", "zéro")],
       {"kind": "counter", "from": 0, "to": 90, "label": "jours de méthode", "icon": "calendar-check"}),
    sc(3, "Et le résultat arrive, jour après jour.", "top",
       [T("Le résultat", "M"), T("arrive.", "L", "arrive")],
       curve(["jour 1", "jour 90"], "TRAFIC"), True),
    SEO_FORM,
]

V["pub-seo-21"] = [
    sc(3, "Sur Google, ton site se juge sur deux lignes de texte.", "bottom",
       [T("Google te juge", "M"), T("en 2 lignes.", "XL", True)], icon("eye"), True, True),
    sc(4, "Ton titre et ta description décident du clic.", "top",
       [T("Ton titre, ta", "M"), T("description.", "L", "description")],
       icons([("eye", "Le titre"), ("chats-circle", "Description")])),
    sc(4, "Mal écrites, elles te coûtent le clic, à chaque recherche.", "top",
       [T("Mal écrites,", "M"), T("tu perds le clic.", "L", "clic")],
       listv(["Trop vague", "Trop long", "Sans mots-clés"], True)),
    sc(3, "Écris-les pour convaincre, pas pour remplir.", "top",
       [T("Écris pour", "M"), T("convaincre.", "L", "convaincre")], icon("pencil-simple")),
    sc(4, "Deux lignes retravaillées, et tes clics décollent.", "top",
       [T("Deux lignes,", "M"), T("plus de clics.", "L", "clics")],
       compare(("Vague", "personne clique"), ("Net", "tout le monde"))),
    sc(3, "Le même site, mais plus de visites, enfin.", "top",
       [T("Le même site,", "M"), T("plus de visites.", "L", "visites")],
       curve(["10 %", "25 %"], "CLICS"), True),
    SEO_FORM,
]

V["pub-seo-22"] = [
    sc(3, "Imagine : ils tapent leur besoin, et c'est ton site qui sort.", "bottom",
       [T("Ils tapent,", "M"), T("tu apparais.", "XL", True)], icon("magnifying-glass"), True, True),
    sc(4, "Le bon mot, au bon moment, devant la bonne personne.", "top",
       [T("Le bon mot,", "M"), T("au bon moment.", "L", "moment")],
       icons([("magnifying-glass", "La recherche"), ("globe-hemisphere-west", "Ton site"), ("person", "Le client")])),
    sc(4, "Trois secondes de recherche, un nouveau client.", "top",
       [T("Trois secondes,", "M"), T("un nouveau client.", "L", "client")],
       listv(["Une recherche", "Une visite", "Un premier contact"])),
    sc(3, "Et ta sonnette se met à sonner, toute seule.", "top",
       [T("Ta sonnette", "M"), T("sonne.", "L", "sonne")], icon("bell")),
    sc(4, "Ils cherchent, ils te trouvent, ils t'écrivent.", "top",
       [T("Le cercle", "M"), T("se boucle.", "L", "boucle")],
       flow([("magnifying-glass", "Ils cherchent"), ("globe-hemisphere-west", "Ils te trouvent"), ("person", "Ils t'écrivent")])),
    sc(3, "Et ton site vit enfin, sans un euro de pub.", "top",
       [T("Ton site vit,", "M"), T("enfin.", "L", "enfin")],
       curve(["avant", "aujourd'hui"], "SITE"), True),
    SEO_FORM,
]

V["pub-seo-23"] = [
    sc(3, "Être visible sur Google, ça s'apprend, pas à pas.", "bottom",
       [T("Ta visibilité,", "M"), T("pas à pas.", "XL", True)], icon("map-pin"), True, True),
    sc(4, "Trois gestes, toujours dans le même ordre.", "top",
       [T("Trois gestes,", "M"), T("dans l'ordre.", "L", "ordre")],
       icons([("magnifying-glass", "1. Mots-clés"), ("pencil-simple", "2. Pages"), ("chart-line-up", "3. Suivi")])),
    sc(4, "Comprendre Google, écrire les bonnes pages, mesurer.", "top",
       [T("Comprendre,", "M"), T("écrire, mesurer.", "L", "mesurer")],
       listv(["Comprendre Google", "Écrire les bonnes pages", "Mesurer et ajuster"])),
    sc(3, "Chaque mois, ton site monte d'un cran.", "top",
       [T("Chaque mois,", "M"), T("un cran.", "L", "cran")], icon("chart-line-up")),
    sc(4, "La méthode complète, du premier mot au premier client.", "top",
       [T("La méthode", "M"), T("complète.", "L", "complète")],
       flow([("magnifying-glass", "Mots"), ("pencil-simple", "Pages"), ("chart-line-up", "Résultats")])),
    sc(3, "Et ta visibilité passe sous ton contrôle.", "top",
       [T("Ta visibilité,", "M"), T("sous contrôle.", "L", "contrôle")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    SEO_FORM,
]
# ---------------- BIZ generique (10) ----------------
V["pub-biz-15"] = [
    sc(3, "Pas un euro de pub, et toujours pas de clients ?", "bottom",
       [T("Zéro pub, zéro", "M"), T("client ?", "XL", True)], icon("money"), True, True),
    sc(4, "La pub n'est pas la seule porte d'entrée.", "top",
       [T("La pub n'est pas", "M"), T("la seule voie.", "L", "seule")],
       icons([("money", "Budget zéro"), ("instagram-logo", "Contenu"), ("users-three", "Clients")])),
    sc(4, "Le vrai mur, ce n'est pas le budget. C'est le flou.", "top",
       [T("Le vrai mur,", "M"), T("c'est le flou.", "L", "flou")],
       listv(["Publier sans plan", "Parler à personne", "Abandonner vite"], True)),
    sc(3, "Une cible, un message, un rythme.", "top",
       [T("Une cible,", "M"), T("un message.", "L", "message")], icon("target")),
    sc(4, "Du contenu qui travaille pour toi, jour et nuit.", "top",
       [T("Du contenu qui", "M"), T("travaille.", "L", "travaille")],
       flow([("target", "Cibler"), ("instagram-logo", "Publier"), ("users-three", "Attirer")])),
    sc(3, "Et les premiers clients arrivent, sans une pub.", "top",
       [T("Les clients", "M"), T("arrivent.", "L", "arrivent")],
       curve(["0 client", "premiers clients"], "CLIENTS"), True),
    BIZ_FORM,
]

V["pub-biz-16"] = [
    sc(3, "Tu produis du contenu. Mais personne ne le voit.", "bottom",
       [T("Tout ton contenu,", "M"), T("invisible.", "XL", True)], icon("eye"), True, True),
    sc(4, "Publié dans le vide, sans heure, sans sujet, sans plan.", "top",
       [T("Publié à", "M"), T("l'aveugle.", "L", "l'aveugle")],
       icons([("camera", "Créer"), ("clock", "Mardi 23 h"), ("eye", "Personne")])),
    sc(4, "Sans cadre, ton travail reste à jamais invisible.", "top",
       [T("Sans cadre,", "M"), T("pas de portée.", "L", "portée")],
       listv(["Aucun moment fixe", "Aucun sujet clair", "Aucun appel à l'action"], True)),
    sc(3, "Un créneau fixe, deux sujets qui aident vraiment.", "top",
       [T("Un créneau", "M"), T("fixe.", "L", "fixe")], icon("calendar-check")),
    sc(4, "Le plan fait la visibilité, semaine après semaine.", "top",
       [T("Le plan fait", "M"), T("la visibilité.", "L", "visibilité")],
       flow([("calendar-check", "Rituel"), ("target", "Sujets utiles"), ("users-three", "Visibilité")])),
    sc(3, "Et tes posts sont enfin vus, par les bonnes personnes.", "top",
       [T("Tes posts, enfin", "M"), T("vus.", "L", "vus")],
       curve(["3 vues", "3 000 vues"], "PORTÉE"), True),
    BIZ_FORM,
]

V["pub-biz-17"] = [
    sc(3, "Ta page ressemble aux autres. C'est pour ça qu'elle ne vend pas.", "bottom",
       [T("Ta page ne", "M"), T("vend rien.", "XL", True)], icon("person"), True, True),
    sc(4, "On te juge en trois secondes, comme partout.", "top",
       [T("Trois secondes", "M"), T("pour convaincre.", "L", "convaincre")],
       icons([("person", "Profil"), ("star", "Preuves"), ("question", "Offre")])),
    sc(4, "Trois détails coûtent cher : flou, vide, silence.", "top",
       [T("Trois détails", "M"), T("qui coûtent cher.", "L", "cher")],
       listv(["Photo floue", "Description vide", "Aucun avis"], True)),
    sc(3, "Un profil clair rassure avant même d'écrire.", "top",
       [T("Un profil", "M"), T("qui rassure.", "L", "rassure")], icon("user-check")),
    sc(4, "Photos nettes, preuves, offre claire : tout devient évident.", "top",
       [T("Tout devient", "M"), T("évident.", "L", "évident")],
       flow([("camera", "Photos nettes"), ("star", "Preuves"), ("target", "Offre claire")])),
    sc(3, "Et ta page vend enfin, pendant que tu travailles.", "top",
       [T("Ta page", "M"), T("vend enfin.", "L", "enfin")],
       curve(["visiteurs", "clients"], "PAGE"), True),
    BIZ_FORM,
]

V["pub-biz-18"] = [
    sc(3, "Tu attends le bon moment depuis des mois. Il ne viendra pas.", "bottom",
       [T("30 jours pour", "M"), T("te lancer.", "XL", True)], icon("flag"), True, True),
    sc(4, "Le bon moment n'existe pas. Un plan, si.", "top",
       [T("Le bon moment,", "M"), T("c'est un plan.", "L", "plan")],
       icons([("clock", "Attente"), ("calendar-check", "30 jours"), ("flag", "Lancement")])),
    sc(4, "Quatre semaines, quatre étapes, un vrai lancement.", "top",
       [T("Quatre semaines,", "M"), T("quatre étapes.", "L", "étapes")],
       listv(["Semaine 1 : poser les bases", "Semaine 2 : montrer", "Semaine 3 : parler"])),
    sc(4, "Un jour, une action. Rien de plus.", "top",
       [T("Un jour,", "M"), T("une action.", "L", "action")],
       {"kind": "counter", "from": 0, "to": 30, "label": "jours pour se lancer", "icon": "calendar-check"}),
    sc(4, "Tu commences aujourd'hui, comme tout le monde.", "top",
       [T("Tu commences", "M"), T("aujourd'hui.", "L", "aujourd'hui")],
       flow([("calendar-check", "Jour 1"), ("camera", "Jour 15"), ("flag", "Jour 30")])),
    sc(3, "Et au jour 30, c'est parti pour de vrai.", "top",
       [T("Jour 30 :", "M"), T("c'est parti.", "L", "parti")],
       curve(["jour 0", "jour 30"], "LANCEMENT"), True),
    BIZ_FORM,
]

V["pub-biz-19"] = [
    sc(3, "Tu publies, tu espères, et il ne se passe rien.", "bottom",
       [T("Tu publies tout,", "M"), T("silence.", "XL", True)], icon("chat-circle"), True, True),
    sc(4, "Parler dans le vide, ce n'est pas échanger.", "top",
       [T("Parler, ce n'est", "M"), T("pas échanger.", "L", "échanger")],
       icons([("chat-circle", "Messages"), ("eye", "Vues"), ("heart", "Réactions")])),
    sc(4, "La règle est simple : donne d'abord, parle ensuite.", "top",
       [T("La règle est", "M"), T("simple.", "L", "simple")],
       listv(["Publier et disparaître", "Ne jamais répondre", "Attendre en silence"], True)),
    sc(3, "Réponds à chacun, pose des questions.", "top",
       [T("Réponds à", "M"), T("chacun.", "L", "chacun")], icon("heart")),
    sc(4, "Le dialogue crée l'envie, puis la confiance.", "top",
       [T("Le dialogue", "M"), T("crée l'envie.", "L", "envie")],
       flow([("heart", "Donner"), ("chat-circle", "Échanger"), ("users-three", "Communauté")])),
    sc(3, "Et ta communauté commence à répondre, vraiment.", "top",
       [T("Ta communauté", "M"), T("répond.", "L", "répond")],
       {"kind": "crowd", "highlight": True}, True),
    BIZ_FORM,
]

V["pub-biz-20"] = [
    sc(3, "Tu travailles énormément. Mais rien ne grandit vraiment.", "bottom",
       [T("Tu travailles trop,", "M"), T("pour rien.", "XL", True)], icon("hourglass"), True, True),
    sc(4, "Être occupé n'est pas être productif.", "top",
       [T("Occupé n'est pas", "M"), T("productif.", "L", "productif")],
       icons([("hourglass", "Temps perdu"), ("calendar-check", "Tâches"), ("chart-line-up", "Résultats")])),
    sc(4, "Les détails te bouffent le temps des vraies tâches.", "top",
       [T("Le détail te", "M"), T("bouffe le temps.", "L", "temps")],
       listv(["Peaufiner sans fin", "Changer de thème", "Regarder les autres"], True)),
    sc(3, "Une priorité par jour, pas dix.", "top",
       [T("Une priorité,", "M"), T("par jour.", "L", "jour")], icon("target")),
    sc(4, "Choisir, bloquer du temps, mesurer. Fais moins, finis tout.", "top",
       [T("Fais moins,", "M"), T("finis tout.", "L", "tout")],
       flow([("target", "Choisir"), ("calendar-check", "Bloquer"), ("chart-line-up", "Mesurer")])),
    sc(3, "Et ton business avance enfin, dans le bon sens.", "top",
       [T("Ton business", "M"), T("avance enfin.", "L", "enfin")],
       curve(["dispersé", "aligné"], "FOCUS"), True),
    BIZ_FORM,
]

V["pub-biz-21"] = [
    sc(3, "Mille abonnés, zéro vente. Le problème n'est pas le nombre.", "bottom",
       [T("Des abonnés,", "M"), T("zéro vente.", "XL", True)], icon("users-three"), True, True),
    sc(4, "Tu as des curieux, pas encore des clients.", "top",
       [T("Des curieux,", "M"), T("pas des clients.", "L", "clients")],
       icons([("users-three", "Abonnés"), ("heart", "J'aime"), ("money", "Ventes")])),
    sc(4, "On regarde, on aime, puis on repart sans acheter.", "top",
       [T("On regarde,", "M"), T("puis on repart.", "L", "repart")],
       listv(["On aime, on repart", "Ton offre reste cachée", "Aucune offre visible"], True)),
    sc(3, "Montre ce que tu vends, simplement et souvent.", "top",
       [T("Montre ce que", "M"), T("tu vends.", "L", "vends")], icon("tag")),
    sc(4, "Offre visible, preuve, achat : le chemin se trace.", "top",
       [T("Regarder devient", "M"), T("acheter.", "L", "acheter")],
       flow([("tag", "L'offre"), ("star", "La preuve"), ("money", "L'achat")])),
    sc(3, "Et tes abonnés passent à l'achat.", "top",
       [T("Tes abonnés", "M"), T("passent à l'achat.", "L", "achat")],
       curve(["spectateur", "client"], "VENTES"), True),
    BIZ_FORM,
]

V["pub-biz-22"] = [
    sc(3, "Ton entourage te connaît. Mais ton entourage est petit.", "bottom",
       [T("Le bouche à oreille,", "M"), T("ses limites.", "XL", True)], icon("chats-circle"), True, True),
    sc(4, "Ton cercle est déjà saturé : il faut sortir de la salle.", "top",
       [T("Ton cercle est", "M"), T("déjà saturé.", "L", "saturé")],
       icons([("chats-circle", "Le cercle"), ("users-three", "Limite"), ("instagram-logo", "Ouverture")])),
    sc(4, "Le plafond arrive vite, dès les premières semaines.", "top",
       [T("Le plafond", "M"), T("arrive vite.", "L", "vite")],
       listv(["Les mêmes visages", "Les mêmes recommandations", "Un plafond rapide"])),
    sc(3, "Montre ton travail là où on ne te connaît pas.", "top",
       [T("Montre ton", "M"), T("travail.", "L", "travail")], icon("instagram-logo")),
    sc(4, "Montrer, régulièrement, attire des têtes nouvelles.", "top",
       [T("De nouvelles", "M"), T("têtes arrivent.", "L", "têtes")],
       flow([("camera", "Montrer"), ("calendar-check", "Régulièrement"), ("users-three", "Nouvelles têtes")])),
    sc(3, "Et ton business grandit au-delà de ton cercle.", "top",
       [T("Au-delà du", "M"), T("cercle.", "L", "cercle")],
       curve(["10 connus", "1 000 inconnus"], "PORTÉE"), True),
    BIZ_FORM,
]

V["pub-biz-23"] = [
    sc(3, "Ta journée déborde, et le contenu reste toujours le dernier.", "bottom",
       [T("Ta journée déborde,", "M"), T("encore.", "XL", True)], icon("clock"), True, True),
    sc(4, "Le contenu passe toujours après, puis jamais.", "top",
       [T("Le contenu passe", "M"), T("toujours après.", "L", "après")],
       icons([("clock", "Temps"), ("camera", "Contenu"), ("x-circle", "Jamais")])),
    sc(4, "Ce n'est pas le temps qui manque, c'est la place.", "top",
       [T("Ce n'est pas", "M"), T("le temps.", "L", "temps")],
       listv(["Pas de créneau", "Pas de préparation", "Pas de rituel"], True)),
    sc(3, "Bloque trois minutes, au même endroit chaque jour.", "top",
       [T("Bloque trois", "M"), T("minutes.", "L", "minutes")], icon("calendar-check")),
    sc(4, "Le rituel fait le travail, même les jours pleins.", "top",
       [T("Le rituel fait", "M"), T("le travail.", "L", "rituel")],
       flow([("calendar-check", "Un créneau"), ("camera", "Un geste"), ("check-circle", "C'est fait")])),
    sc(3, "Et ta journée respire enfin, contenu compris.", "top",
       [T("Ta journée", "M"), T("respire.", "L", "respire")],
       curve(["chaos", "rituel"], "JOURNÉE"), True),
    BIZ_FORM,
]

V["pub-biz-24"] = [
    sc(3, "Une communauté fidèle vaut mieux que mille passants.", "bottom",
       [T("Ta communauté,", "M"), T("ton moteur.", "XL", True)], icon("users-three"), True, True),
    sc(4, "On les rassemble, puis surtout, on les garde.", "top",
       [T("On les rassemble,", "M"), T("on les garde.", "L", "garde")],
       icons([("heart", "Attention"), ("chats-circle", "Échanges"), ("users-three", "Fidélité")])),
    sc(4, "Utile, réel, régulier : les trois seuls mots qui comptent.", "top",
       [T("Utile, réel,", "M"), T("régulier.", "L", "régulier")],
       listv(["Du contenu utile", "Des réponses réelles", "Une présence régulière"])),
    sc(3, "Donne avant de demander, toujours.", "top",
       [T("Donne avant", "M"), T("de demander.", "L", "demander")], icon("heart")),
    sc(4, "Donner, écouter : la vente devient presque naturelle.", "top",
       [T("La vente devient", "M"), T("naturelle.", "L", "naturelle")],
       flow([("heart", "Donner"), ("chats-circle", "Écouter"), ("money", "Vendre")])),
    sc(3, "Et ton moteur tourne, sans un euro de pub.", "top",
       [T("Ton moteur", "M"), T("tourne.", "L", "tourne")],
       curve(["1 client", "une communauté"], "MOTEUR"), True),
    BIZ_FORM,
]

# ---------------- Excel (10) ----------------
V["pub-excel-14"] = [
    sc(3, "Tes tableaux te parlent vraiment ?", "bottom",
       [T("Tes tableaux", "M"), T("te parlent ?", "XL", True)], icon("table"), True, True),
    sc(4, "Des chiffres partout, mais aucun sens qui ressort.", "top",
       [T("Des chiffres,", "M"), T("aucun sens.", "XL", True)],
       icons([("table", "Données"), ("chart-pie", "Formules"), ("question", "Sens ?")])),
    sc(3, "Une formule résume tout, en une ligne.", "top",
       [T("Une formule", "M"), T("résume tout.", "L", "tout")], icon("lightning")),
    sc(4, "Tes données deviennent enfin une décision claire.", "top",
       [T("Une décision", "M"), T("enfin claire.", "L", "claire")],
       flow([("table", "Données brutes"), ("lightning", "Formule clé"), ("check-circle", "Décision")])),
    sc(4, "Ton fichier passe de brouillard à clarté.", "top",
       [T("De brouillard", "M"), T("à clarté.", "L", "clarté")],
       {"kind": "counter", "from": 0, "to": 100, "label": "% de clarté", "icon": "gauge"}),
    sc(3, "Et tes tableaux te parlent, enfin.", "top",
       [T("Tes tableaux", "M"), T("te parlent.", "L", "parlent")],
       curve(["brouillard", "clair"], "SENS"), True),
    EXC_FORM,
]

V["pub-excel-15"] = [
    sc(3, "Tu recopies tout, à la main ?", "bottom",
       [T("Tu recopies", "M"), T("à la main.", "XL", True)], icon("copy"), True, True),
    sc(4, "Chaque copie manuelle est une erreur en attente.", "top",
       [T("Chaque copie,", "M"), T("une erreur.", "XL", True)],
       flow([("copy", "Source"), ("lightning", "Formule"), ("check-circle", "Résultat")])),
    sc(3, "Une formule fait le travail, sans faute.", "top",
       [T("Une formule", "M"), T("fait le travail.", "L", "travail")], icon("lightning")),
    sc(4, "Les erreurs de copie disparaissent complètement.", "top",
       [T("Les erreurs", "M"), T("disparaissent.", "L", "disparaissent")],
       listv(["Nom copié deux fois", "Montant décalé", "Onglet oublié"], True)),
    sc(4, "Tu gagnes du temps et de la fiabilité.", "top",
       [T("Du temps", "M"), T("et fiabilité.", "L", "fiabilité")],
       icons([("clock", "Temps gagné"), ("check-circle", "Zéro faute"), ("person", "Serein")])),
    sc(3, "Ton fichier devient fiable, définitivement.", "top",
       [T("Ton fichier", "M"), T("devient fiable.", "L", "fiable")],
       curve(["heures perdues", "5 minutes"], "FIABILITÉ"), True),
    EXC_FORM,
]

V["pub-excel-16"] = [
    sc(3, "Ton fichier casse, toujours ?", "bottom",
       [T("Ton fichier", "M"), T("casse,", "L"), T("toujours.", "XL", True)], icon("warning"), True, True),
    sc(4, "Une formule effacée, et tout s'écroule.", "top",
       [T("Tout", "M"), T("s'écroule.", "XL", True)],
       listv(["Formules effacées", "Feuilles modifiées", "Références cassées"], True)),
    sc(3, "Il existe une protection simple et durable.", "top",
       [T("Une protection", "M"), T("existe.", "L", "existe")], icon("lock-key")),
    sc(4, "Ton fichier verrouillé reste stable, quoi qu'il arrive.", "top",
       [T("Ton fichier", "M"), T("reste stable.", "L", "stable")],
       flow([("table", "Fichier"), ("lock-key", "Protégé"), ("check-circle", "Stable")])),
    sc(4, "Tu ne perds plus jamais un fichier.", "top",
       [T("Tu ne perds", "M"), T("plus jamais.", "L", "jamais")],
       compare(("Avant", "casse vite"), ("Après", "tient bon"))),
    sc(3, "Et tes fichiers tiennent, semaine après semaine.", "top",
       [T("Tes fichiers", "M"), T("tiennent.", "L", "tiennent")],
       curve(["pannes", "stabilité"], "FICHIER"), True),
    EXC_FORM,
]

V["pub-excel-17"] = [
    sc(3, "Deux clics, un graphique ?", "bottom",
       [T("Deux clics,", "M"), T("un graphique.", "XL", True)], icon("chart-pie"), True, True),
    sc(4, "Des nombres bruts, personne ne les lit.", "top",
       [T("Des nombres", "M"), T("illisibles.", "XL", True)],
       compare(("Nombres", "illisibles"), ("Clair", "d'un regard"))),
    sc(3, "Deux clics suffisent pour le créer.", "top",
       [T("Deux clics,", "M"), T("un graphique.", "L", "graphique")], icon("chart-bar")),
    sc(4, "Ton lecteur comprend ta donnée en une seconde.", "top",
       [T("Ta donnée", "M"), T("comprise.", "L", "comprise")],
       flow([("table", "Tableau"), ("chart-pie", "Graphique"), ("person", "Décideur")])),
    sc(4, "Tu choisis le graphique qui raconte ton chiffre.", "top",
       [T("Le graphique", "M"), T("qui raconte.", "L", "raconte")],
       icons([("chart-pie", "Parts"), ("chart-bar", "Volumes"), ("chart-line-up", "Tendance")])),
    sc(3, "Et tes décisions gagnent en clarté.", "top",
       [T("Tes décisions", "M"), T("en clarté.", "L", "clarté")],
       curve(["tableaux", "graphiques"], "CLARTÉ"), True),
    EXC_FORM,
]

V["pub-excel-18"] = [
    sc(3, "Tu cherches, tu perds ?", "bottom",
       [T("Tu cherches,", "M"), T("tu perds.", "XL", True)], icon("magnifying-glass"), True, True),
    sc(4, "Tu passes des minutes à chercher une valeur.", "top",
       [T("Des minutes", "M"), T("pour une valeur.", "L", "valeur")],
       listv(["Ctrl+F sans fin", "Lignes manquées", "Croisements impossibles"], True)),
    sc(3, "Une formule trouve tout, instantanément.", "top",
       [T("Une formule", "M"), T("trouve tout.", "L", "tout")], icon("lightning")),
    sc(4, "Ta recherche devient un réflexe automatique.", "top",
       [T("Un réflexe", "M"), T("automatique.", "L", "automatique")],
       flow([("magnifying-glass", "Chercher"), ("lightning", "Formule"), ("check-circle", "Trouvé")])),
    sc(4, "Des minutes de recherche, réduites à des secondes.", "top",
       [T("Des minutes,", "M"), T("des secondes.", "L", "secondes")],
       {"kind": "counter", "from": 0, "to": 10, "label": "secondes par recherche", "icon": "clock"}),
    sc(3, "Et tu ne perds plus jamais ton temps.", "top",
       [T("Tu ne perds", "M"), T("plus ton temps.", "L", "temps")],
       curve(["minutes", "secondes"], "RECHERCHE"), True),
    EXC_FORM,
]

V["pub-excel-19"] = [
    sc(3, "Trie, filtre, décide vite.", "bottom",
       [T("Trie, filtre,", "M"), T("décide vite.", "XL", True)], icon("funnel"), True, True),
    sc(4, "Un tas de lignes ne raconte rien.", "top",
       [T("Un tas", "M"), T("de lignes.", "XL", True)],
       compare(("Le tas", "écrasant"), ("Le tri", "limpide"))),
    sc(3, "Un filtre bien réglé change tout.", "top",
       [T("Un filtre", "M"), T("change tout.", "L", "tout")], icon("funnel")),
    sc(4, "Tu filtres, tu visualises, tu décides, vite.", "top",
       [T("Tu filtres,", "M"), T("tu décides.", "L", "décides")],
       flow([("funnel", "Filtrer"), ("chart-bar", "Visualiser"), ("target", "Décider")])),
    sc(4, "Ton fichier devient un vrai outil de pilotage.", "top",
       [T("Un vrai outil", "M"), T("de pilotage.", "L", "pilotage")],
       icons([("funnel", "Filtres"), ("chart-pie", "Résumés"), ("gauge", "Pilotage")])),
    sc(3, "Et tes décisions reposent enfin sur des preuves.", "top",
       [T("Des preuves,", "M"), T("pas d'instinct.", "L", "preuves")],
       curve(["instinct", "preuves"], "DÉCISIONS"), True),
    EXC_FORM,
]

V["pub-excel-20"] = [
    sc(3, "Ton tableau de bord, en 30 jours ?", "bottom",
       [T("Ton tableau", "M"), T("de bord,", "L"), T("30 jours.", "XL", True)], icon("gauge"), True, True),
    sc(4, "En trois semaines, ton pilotage se construit.", "top",
       [T("Ton pilotage", "M"), T("se construit.", "L", "construit")],
       icons([("table", "Semaine 1"), ("gear", "Semaine 2"), ("gauge", "Semaine 3")])),
    sc(3, "Chaque jour, une étape, rien de plus.", "top",
       [T("Chaque jour,", "M"), T("une étape.", "L", "étape")], icon("calendar-check")),
    sc(4, "Tes données se transforment en tableau de bord.", "top",
       [T("Un tableau", "M"), T("de bord.", "L", "bord")],
       flow([("table", "Données"), ("lightning", "Formules"), ("gauge", "Pilotage")])),
    sc(4, "Trente jours pour piloter ton activité, vraiment.", "top",
       [T("Trente jours", "M"), T("pour piloter.", "L", "piloter")],
       {"kind": "counter", "from": 0, "to": 30, "label": "jours vers le pilotage", "icon": "calendar-check"}),
    sc(3, "Et tu pilotes, enfin, au quotidien.", "top",
       [T("Tu pilotes,", "M"), T("au quotidien.", "L", "quotidien")],
       curve(["jour 1", "jour 30"], "PILOTAGE"), True),
    EXC_FORM,
]

V["pub-excel-21"] = [
    sc(3, "Une faute de saisie, un désastre ?", "bottom",
       [T("Une faute", "M"), T("de saisie,", "L"), T("un désastre.", "XL", True)], icon("warning"), True, True),
    sc(4, "Un chiffre inversé, et tout le fichier ment.", "top",
       [T("Tout le fichier", "M"), T("ment.", "XL", True)],
       listv(["Montants inversés", "Doublons oubliés", "Dates impossibles"], True)),
    sc(3, "Des contrôles automatiques vérifient, à ta place.", "top",
       [T("Des contrôles", "M"), T("automatiques.", "L", "auto")], icon("gear")),
    sc(4, "Chaque erreur est signalée avant de coûter cher.", "top",
       [T("Chaque erreur", "M"), T("signalée.", "L", "signalée")],
       flow([("gear", "Contrôle"), ("warning", "Alerte"), ("check-circle", "Fichier sain")])),
    sc(4, "Tu valides tes chiffres, avec certitude.", "top",
       [T("Tu valides", "M"), T("avec certitude.", "L", "certitude")],
       compare(("Avant", "doute"), ("Après", "certitude"))),
    sc(3, "Et tes fichiers deviennent dignes de confiance.", "top",
       [T("Tes fichiers", "M"), T("dignes de foi.", "L", "confiance")],
       curve(["erreurs", "fiabilité"], "FIABLE"), True),
    EXC_FORM,
]

V["pub-excel-22"] = [
    sc(3, "Tu connais 5 % d'Excel ?", "bottom",
       [T("Tu connais", "M"), T("5 % d'Excel.", "XL", True)], icon("lightbulb"), True, True),
    sc(4, "Le reste te ferait gagner des heures chaque semaine.", "top",
       [T("Des heures", "M"), T("gagnées.", "XL", True)],
       icons([("lightbulb", "Fonctions"), ("clock", "Raccourcis"), ("rocket-launch", "Rapidité")])),
    sc(3, "Formules clés, tableaux croisés, raccourcis.", "top",
       [T("Formules clés,", "M"), T("tableaux croisés.", "L", "croisés")], icon("lightning")),
    sc(4, "Tu apprends en pratiquant, chapitre après chapitre.", "top",
       [T("Tu apprends", "M"), T("en pratiquant.", "L", "pratiquant")],
       flow([("lightbulb", "Découvrir"), ("pencil-simple", "Pratiquer"), ("rocket-launch", "Maîtriser")])),
    sc(4, "Vingt chapitres pour passer de 5 à 95 %.", "top",
       [T("De 5 %", "M"), T("à 95 %.", "XL", True)],
       {"kind": "counter", "from": 0, "to": 95, "label": "de ta maîtrise visée", "icon": "chart-line-up"}),
    sc(3, "Et Excel devient ton meilleur outil.", "top",
       [T("Ton meilleur", "M"), T("outil.", "L", "outil")],
       curve(["5 %", "95 %"], "MAÎTRISE"), True),
    EXC_FORM,
]

V["pub-excel-23"] = [
    sc(3, "Excel, enfin ton allié ?", "bottom",
       [T("Excel, enfin", "M"), T("ton allié.", "XL", True)], icon("medal"), True, True),
    sc(4, "Vingt chapitres guidés, du début à la maîtrise.", "top",
       [T("Vingt chapitres", "M"), T("guidés.", "XL", True)],
       icons([("graduation-cap", "Apprendre"), ("pencil-simple", "Pratiquer"), ("check-circle", "Réussir")])),
    sc(3, "Des exercices corrigés, des fichiers prêts.", "top",
       [T("Exercices", "M"), T("corrigés.", "L", "corrigés")], icon("pencil-simple")),
    sc(4, "Tu progresses à ton rythme, sans jargon.", "top",
       [T("Tu progresses", "M"), T("sans jargon.", "L", "jargon")],
       flow([("lightbulb", "Comprendre"), ("pencil-simple", "S'exercer"), ("chart-line-up", "Progresser")])),
    sc(4, "Un parcours complet, pensé pour les autodidactes.", "top",
       [T("Un parcours", "M"), T("complet.", "XL", True)],
       listv(["20 chapitres guidés", "Exercices corrigés", "Fichiers prêts à l'emploi"])),
    sc(3, "Et Excel devient enfin ton allié.", "top",
       [T("Excel devient", "M"), T("ton allié.", "L", "allié")],
       curve(["débutant", "maître"], "EXCEL"), True),
    EXC_FORM,
]

# ---------------- Ecriture ----------------
os.makedirs(OUT, exist_ok=True)
written = []
for name, scenes in sorted(V.items()):
    for s in scenes:
        if s["type"] == "compose" and "visual" in s:
            k = s["visual"]["kind"]
            if k in ("flow", "icons", "orbit") and s["dur"] < 4:
                sys.exit(f"{name}: {k} 4 s")
            if k == "list" and len(s["visual"]["items"]) >= 3 and s["dur"] < 4:
                sys.exit(f"{name}: list 4 s")
            if k in ("counter", "card", "compare") and s["dur"] < 4:
                sys.exit(f"{name}: dur 4 s")
    total = sum(s["dur"] for s in scenes) + 6
    if not (20 <= total <= 45):
        sys.exit(f"{name}: total {total}")
    kinds = [s.get("visual", {}).get("kind", "texte") for s in scenes[:-1]]
    if len(set(k for k in kinds if k != "texte")) < 5:
        sys.exit(f"{name}: visuels distincts")
    for a, b in zip(kinds, kinds[1:]):
        if a == b:
            sys.exit(f"{name}: consecutifs {a}")
    npulse = sum(1 for s in scenes[:-1] if s.get("pulse"))
    if not (2 <= npulse <= 3):
        sys.exit(f"{name}: pulse {npulse}")
    nv = sum(len(s.get("voix", "").split()) for s in scenes + [CTA])
    if not (40 <= nv <= 90):
        sys.exit(f"{name}: voix {nv} mots")
    cfg = {"brand": {"word1": "CORTEX", "word2": "BUSINESS"},
           "colors": {"dark": "#0B121F", "accent": "#9AE6DC"},
           "energy": "dynamique",
           "sound": {"mood": "energique", "music": False, "sfx": True},
           "scenes": scenes + [CTA]}
    json.dump(cfg, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    written.append((name, total))
print(f"{len(written)} scripts ecrits")
for n, t in written:
    print(f"  {n}: {t:.1f} s")
