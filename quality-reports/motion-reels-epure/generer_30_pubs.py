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

V = {}

# ---------------- SEO (10) ----------------
V["pub-seo-4"] = [
    sc(3, "Tu fais les meilleurs croissants du quartier, mais qui le sait ?", "bottom",
       [T("Les meilleurs", "M"), T("croissants,", "XL", True), T("inconnus.", "L")], icon("bread"), True, True),
    sc(4, "Chaque matin, pareil : tu pétris, tu cuis, tu vends.", "top",
       [T("Chaque matin, pareil.", "M")], icons([("bread", "Pétrir"), ("fire", "Cuire"), ("storefront", "Vendre")])),
    sc(4, "Et sur Google, quand on cherche une boulangerie ? Rien.", "top",
       [T("Sur Google ?", "M"), T("Rien.", "XL", True)],
       listv(["Personne ne cherche ton nom", "Aucun avis", "Concurrents devant"], True)),
    sc(3, "Pourtant, ils tapent leurs envies, juste là.", "top",
       [T("Tes clients tapent", "M"), T("leurs envies.", "L", "envies")], icon("magnifying-glass")),
    sc(4, "La méthode : les bons mots, des pages propres, des positions.", "top",
       [T("La méthode :", "M"), T("être trouvé.", "L", "trouvé")],
       flow([("magnifying-glass", "Mots-clés"), ("pencil-simple", "Pages"), ("chart-line-up", "Positions")])),
    sc(3, "Et un matin, ton nom sort avant les autres.", "top",
       [T("Ton nom sort", "M"), T("en premier.", "L", "premier")], curve(["jour 1", "jour 90"], "BOULANGERIE"), True),
    SEO_FORM,
]

V["pub-seo-5"] = [
    sc(3, "Tu vends de beaux biens. Alors pourquoi si lentement ?", "bottom",
       [T("Tes biens, vendus", "M"), T("vite.", "XL", True)], icon("house"), True, True),
    sc(4, "Le problème, ce ne sont pas tes biens.", "top",
       [T("Le problème n'est", "M"), T("pas tes biens.", "L", "biens")],
       icons([("house", "Biens"), ("camera", "Photos"), ("chats-circle", "Visites")])),
    sc(4, "Personne ne te trouve : ton annonce dort au fond des portails.", "top",
       [T("Personne ne te", "M"), T("trouve.", "XL", True)],
       listv(["Sans visites en ligne", "Pas de description", "Portail saturé"], True)),
    sc(3, "L'acheteur tape son quartier sur Google, avant tout.", "top",
       [T("L'acheteur tape", "M"), T("son quartier.", "L", "quartier")], icon("magnifying-glass")),
    sc(4, "Deux mondes : invisible, ou en tête des résultats.", "top",
       [T("Deux mondes.", "M")],
       compare(("Sans", "invisible"), ("Toi", "en tête"))),
    sc(3, "Des visites qui viennent de Google, sans payer le portail.", "top",
       [T("Des visites,", "M"), T("sans payer.", "L", "sans payer")],
       curve(["portails", "Google"], "LOCAL"), True),
    SEO_FORM,
]

V["pub-seo-6"] = [
    sc(3, "Ta cuisine vaut le détour. Mais ton client, lui, voit quoi ?", "bottom",
       [T("Ta cuisine vaut", "M"), T("le détour.", "XL", True)], icon("fork-knife"), True, True),
    sc(4, "Ce que voit ton client : trois concurrents, des avis, pas toi.", "top",
       [T("Ce que voit ton", "M"), T("client :", "L")],
       icons([("fork-knife", "Menu"), ("star", "Avis"), ("map-pin", "Adresse")])),
    sc(4, "Et toi ? Absent de la liste.", "top",
       [T("Et toi ?", "M"), T("Absent.", "XL", True)],
       listv(["Pas de menu en ligne", "Aucune photo", "Horaires introuvables"], True)),
    sc(3, "Montre tes plats : en photo, en vidéo, sur ta page.", "top",
       [T("Tes plats, filmés", "M"), T("et publiés.", "L", "publiés")], icon("camera")),
    sc(4, "Fiche complète, avis répondus, photos fraîches chaque semaine.", "top",
       [T("Ta fiche Google,", "M"), T("au complet.", "L", "complet")],
       flow([("map-pin", "Fiche"), ("star", "Avis"), ("instagram-logo", "Posts")])),
    sc(3, "Et la salle se remplit, sans un euro de pub.", "top",
       [T("La salle se remplit", "M"), T("elle-même.", "L", "elle-même")],
       {"kind": "crowd", "highlight": True}, True),
    SEO_FORM,
]

V["pub-seo-7"] = [
    sc(3, "Sous le capot, tu excelles. Sur Google, c'est autre chose.", "bottom",
       [T("Sous le capot, tu", "M"), T("excelles.", "XL", True)], icon("wrench"), True, True),
    sc(4, "En face, le concurrent affiche avis, photos, horaires.", "top",
       [T("Tandis qu'en face :", "M")],
       icons([("wrench", "Atelier"), ("car", "Voitures"), ("thumbs-up", "Confiance")])),
    sc(4, "Lui, page 1. Toi, page 8. La comparaison fait mal.", "top",
       [T("La comparaison", "M"), T("fait mal.", "L", "mal")],
       compare(("Lui", "page 1"), ("Toi", "page 8"))),
    sc(3, "Être visible, ça s'apprend, comme ton métier.", "top",
       [T("Être visible,", "M"), T("ça s'apprend.", "XL", True)], icon("eye")),
    sc(4, "Trois chantiers, dans l'ordre : mots, technique, trafic.", "top",
       [T("Trois chantiers,", "M"), T("dans l'ordre.", "L", "ordre")],
       flow([("magnifying-glass", "Mots-clés"), ("gear", "Technique"), ("chart-line-up", "Trafic")])),
    sc(3, "Et le comptoir se remplit, tout seul.", "top",
       [T("Le comptoir se", "M"), T("remplit.", "L", "remplit")],
       curve(["avant", "3 mois"], "ATELIER"), True),
    SEO_FORM,
]

V["pub-seo-8"] = [
    sc(3, "Tes photos sont superbes. Mais ton portfolio, qui le voit ?", "bottom",
       [T("Tes photos, vues", "M"), T("nulle part.", "XL", True)], icon("camera"), True, True),
    sc(4, "Éparpillé partout, donc invisible pour Google.", "top",
       [T("Éparpillé partout,", "M"), T("donc invisible.", "L", "invisible")],
       icons([("camera", "Portfolio"), ("instagram-logo", "Réseaux"), ("globe-hemisphere-west", "Site")])),
    sc(3, "Ce que les futurs mariés tapent : photographe mariage, leur ville.", "top",
       [T("Ce qu'on tape :", "M")], pills(["portfolio", "mariage", "grossesse", "tarifs"])),
    sc(3, "Écris exactement ce qu'ils tapent, sur chaque page.", "top",
       [T("Écris ce qu'ils", "M"), T("tapent.", "XL", True)], icon("pencil-simple")),
    sc(4, "Une page par spécialité, par ville, avec tes plus belles images.", "top",
       [T("Une page par", "M"), T("spécialité.", "L", "spécialité")],
       flow([("pencil-simple", "Une page"), ("camera", "Des photos"), ("map-pin", "Ta ville")])),
    sc(3, "Et ton portfolio remonte, là où on te cherche.", "top",
       [T("Ton portfolio", "M"), T("remonte.", "L", "remonte")],
       curve(["page 9", "page 1"], "PORTFOLIO"), True),
    SEO_FORM,
]

V["pub-seo-9"] = [
    sc(3, "Ton site, sur mobile, est-il vraiment utilisable ?", "bottom",
       [T("Ton site, sur", "M"), T("mobile ?", "XL", True)], icon("device-mobile"), True, True),
    sc(4, "Trois erreurs tuent tes inscriptions.", "top",
       [T("Trois erreurs tuent", "M"), T("tes inscriptions.", "L", "inscriptions")],
       listv(["Pages lourdes", "Textes illisibles", "Bouton contact invisible"], True)),
    sc(3, "Un site lent fait fuir, avant même la première salle.", "top",
       [T("Chargement :", "M"), T("trop long.", "L", "trop long")], icon("timer")),
    sc(4, "Corrigé, ton site charge vite et se lit au pouce.", "top",
       [T("Sur mobile aussi.", "M")],
       compare(("Avant", "lourd"), ("Après", "léger"))),
    sc(4, "Un site pensé pour le téléphone, lu par Google.", "top",
       [T("Un site pensé", "M"), T("pour le téléphone.", "L", "téléphone")],
       flow([("device-mobile", "Mobile"), ("gear", "Vitesse"), ("map-pin", "Google local")])),
    sc(3, "Et la salle se remplit, depuis les poches de tes futurs membres.", "top",
       [T("Plein écran,", "M"), T("pleine salle.", "L", "pleine salle")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    SEO_FORM,
]

V["pub-seo-10"] = [
    sc(3, "Hors saison, ton site dort. Et si tu le réveillais ?", "bottom",
       [T("Hors saison, ton", "M"), T("site dort.", "XL", True)], icon("airplane-tilt"), True, True),
    sc(4, "L'été se prépare en hiver, sur ton site.", "top",
       [T("L'été se prépare", "M"), T("en hiver.", "L", "hiver")],
       icons([("airplane-tilt", "Vols"), ("suitcase-rolling", "Séjours"), ("sun", "Été")])),
    sc(3, "Ils rêvent déjà : week-ends, roadtrips, plages.", "top",
       [T("Ce qu'ils rêvent :", "M")], pills(["week-end en Grèce", "roadtrip Écosse"])),
    sc(3, "Écris leurs rêves en articles, avant l'été.", "top",
       [T("Écris leurs rêves", "M"), T("en articles.", "XL", True)], icon("pencil-simple")),
    sc(4, "Un article par semaine : neuf contenus au printemps.", "top",
       [T("Un rythme simple,", "M"), T("qui dure.", "L", "dure")],
       flow([("pencil-simple", "1 article"), ("calendar-check", "Chaque semaine"), ("chart-line-up", "9 contenus")])),
    sc(3, "Et les réservations arrivent dès le printemps.", "top",
       [T("Les réservations", "M"), T("arrivent tôt.", "L", "tôt")],
       curve(["janvier", "juillet"], "RÉSERVATIONS"), True),
    SEO_FORM,
]

V["pub-seo-11"] = [
    sc(3, "Tes produits sont bons. Mais Google les cache en page 9.", "bottom",
       [T("Tes produits, en", "M"), T("page 9.", "XL", True)], icon("shopping-cart"), True, True),
    sc(4, "La faute à tes fiches : trop vides pour Google.", "top",
       [T("La faute à tes", "M"), T("fiches produits.", "L", "fiches")],
       listv(["Titre générique", "Description absente", "Aucun avis"], True)),
    sc(3, "Chaque produit mérite sa propre phrase, ses propres mots.", "top",
       [T("Chaque produit,", "M"), T("sa phrase.", "XL", True)], icon("pencil-simple")),
    sc(4, "Trois étapes par fiche : titre, mots, avis.", "top",
       [T("Trois étapes, par", "M"), T("fiche.", "L", "fiche")],
       flow([("pencil-simple", "Titre"), ("star", "Avis"), ("tag", "Mots-clés")])),
    sc(4, "Trente requêtes ciblées, trente portes d'entrée.", "top",
       [T("30 requêtes,", "M"), T("30 portes.", "L", "portes")],
       {"kind": "counter", "from": 0, "to": 30, "label": "requêtes ciblées", "icon": "magnifying-glass"}),
    sc(3, "Et le panier moyen grandit, semaine après semaine.", "top",
       [T("Le panier moyen", "M"), T("grandit.", "L", "grandit")],
       curve(["semaine 1", "semaine 12"], "BOUTIQUE"), True),
    SEO_FORM,
]

V["pub-seo-12"] = [
    sc(3, "Tu apaises. Mais ceux qui cherchent de l'aide te trouvent-ils ?", "bottom",
       [T("Tu apaises.", "M"), T("Qui le sait ?", "XL", True)], icon("heartbeat"), True, True),
    sc(4, "Ton cabinet ne dit rien en ligne : ni pratique, ni approche.", "top",
       [T("Ton cabinet ne", "M"), T("dit rien en ligne.", "L", "ligne")],
       icons([("heartbeat", "Séances"), ("chats-circle", "Écoute"), ("lock-key", "Confiance")])),
    sc(3, "Ce qu'ils tapent, souvent la nuit : leurs maux, pas ton nom.", "top",
       [T("Ce qu'ils tapent", "M"), T("la nuit.", "L", "nuit")],
       pills(["hypnose proche", "thérapie douce", "anxiété"])),
    sc(3, "Réponds avec tes mots, simplement, page après page.", "top",
       [T("Réponds avec", "M"), T("tes mots.", "XL", True)], icon("pencil-simple")),
    sc(4, "Chaque page rassure et t'apporte la bonne personne.", "top",
       [T("Chaque page", "M"), T("rassure.", "L", "rassure")],
       flow([("heart", "Une page"), ("question", "Une réponse"), ("map-pin", "Ta ville")])),
    sc(3, "Et la bonne personne prend rendez-vous, sans pub.", "top",
       [T("Le bon patient", "M"), T("prend rendez-vous.", "L", "rendez-vous")],
       curve(["aujourd'hui", "3 mois"], "CABINET"), True),
    SEO_FORM,
]

V["pub-seo-13"] = [
    sc(3, "Ton carnet de devis est vide, en ce moment.", "bottom",
       [T("Ton carnet de", "M"), T("devis : vide.", "XL", True)], icon("hammer"), True, True),
    sc(4, "Les appels qui dénichent les chantiers, c'est fini.", "top",
       [T("Les appels,", "M"), T("c'est fini.", "L", "fini")],
       icons([("hammer", "Chantiers"), ("receipt", "Devis"), ("phone-call", "Appels")])),
    sc(4, "Mythe : le hasard. Réalité : la méthode.", "top",
       [T("Le mythe, la", "M"), T("réalité.", "L", "réalité")],
       compare(("Mythe", "le hasard"), ("Réalité", "la méthode"))),
    sc(3, "Ta zone, tes chantiers : écris-les, montre-les.", "bottom",
       [T("Ta zone, tes", "M"), T("chantiers.", "XL", True)], icon("map-pin")),
    sc(4, "Chaque chantier fini devient une page qui vend.", "top",
       [T("Chaque chantier", "M"), T("devient une page.", "L", "page")],
       flow([("camera", "Photos"), ("pencil-simple", "Pages"), ("chart-line-up", "Devis")])),
    sc(3, "Et au printemps, le carnet se remplit.", "top",
       [T("Le carnet se", "M"), T("remplit.", "L", "remplit")],
       curve(["hiver", "printemps"], "DEVIS"), True),
    SEO_FORM,
]
# ---------------- BIZ (10) ----------------
V["pub-biz-5"] = [
    sc(3, "Tu t'entraînes sérieusement, mais tu restes invisible.", "bottom",
       [T("Tu t'entraînes,", "M"), T("en cachette.", "XL", True)], icon("barbell"), True, True),
    sc(4, "Le problème n'est pas tes séances. C'est la caméra.", "top",
       [T("Ton vrai frein :", "M"), T("la caméra.", "L", "caméra")],
       icons([("barbell", "Coaching"), ("chats-circle", "Clients"), ("instagram-logo", "Reels")])),
    sc(4, "Sans contenu, personne ne découvre ton coaching.", "top",
       [T("En ligne,", "M"), T("tu n'existes.", "XL", True)],
       listv(["Personne ne te voit", "Zéro nouveau client", "Bouche à oreille lent"], True)),
    sc(3, "Montre simplement ce que tu sais faire.", "top",
       [T("Montre ce que tu", "M"), T("sais faire.", "L", "faire")], icon("video-camera")),
    sc(4, "Une vidéo par semaine suffit pour créer ta communauté.", "top",
       [T("Un rythme simple,", "M"), T("qui fidélise.", "L", "fidélise")],
       flow([("video-camera", "1 vidéo"), ("calendar-check", "Chaque semaine"), ("users-three", "Communauté")])),
    sc(3, "Et tes futurs clients viennent vers toi, sans pub.", "top",
       [T("Tes clients viennent", "M"), T("vers toi.", "L", "vers toi")],
       curve(["semaine 1", "semaine 12"], "COACH"), True),
    BIZ_FORM,
]

V["pub-biz-6"] = [
    sc(3, "Tes gâteaux sont magnifiques. Mais en ligne, personne ne les voit.", "bottom",
       [T("Tes gâteaux, encore", "M"), T("invisibles.", "XL", True)], icon("cake"), True, True),
    sc(4, "Ton excuse : je n'ai jamais rien à publier.", "top",
       [T("Le souci :", "M"), T("rien à publier.", "L", "rien")],
       icons([("cake", "Créations"), ("camera", "Photos"), ("instagram-logo", "Instagram")])),
    sc(3, "Pourtant, chaque commande cache trois idées de contenus.", "top",
       [T("Trois idées,", "M"), T("chaque jour.", "L", "jour")],
       pills(["gâteau du jour", "coulisses", "commande urgente"])),
    sc(3, "Filme tes mains au travail : c'est tout.", "top",
       [T("Filme tes mains,", "M"), T("travailler.", "L", "travailler")], icon("camera")),
    sc(4, "Un rituel simple qui attire les commandes.", "top",
       [T("Un rituel simple,", "M"), T("qui attire.", "L", "attire")],
       flow([("camera", "Filmer"), ("pencil-simple", "Légende"), ("users-three", "Fidéliser")])),
    sc(3, "Et les commandes arrivent sans une pub.", "top",
       [T("Les commandes", "M"), T("arrivent seules.", "L", "seules")],
       curve(["octobre", "décembre"], "COMMANDES"), True),
    BIZ_FORM,
]

V["pub-biz-7"] = [
    sc(3, "Ton salon est plein le samedi. Ta page, elle, est morte.", "bottom",
       [T("Tes posts, zéro", "M"), T("like.", "XL", True)], icon("scissors"), True, True),
    sc(4, "Le souci : tu publies sans raconter.", "top",
       [T("Ta page ne dit", "M"), T("rien.", "L", "rien")],
       icons([("scissors", "Salon"), ("heart", "J'aime"), ("chat-circle", "Commentaires")])),
    sc(4, "Un avant-après vaut mille conseils.", "top",
       [T("Un avant-après", "M"), T("raconte tout.", "L", "tout")],
       compare(("Avant", "ternes"), ("Après", "éclat"))),
    sc(3, "Le client aime voir la transformation.", "top",
       [T("Montre la", "M"), T("transformation.", "L", "transformation")], icon("sparkle")),
    sc(4, "Réponds, montre, recommence : la communauté suit.", "top",
       [T("Ta communauté", "M"), T("grandit.", "L", "grandit")],
       flow([("camera", "Toujours filmer"), ("users-three", "Répondre"), ("heart", "Fidéliser")])),
    sc(3, "Et la prochaine cliente réserve depuis ton profil.", "top",
       [T("Et le prochain", "M"), T("prend rendez-vous.", "L", "rendez-vous")],
       curve(["100", "1 000"], "ABONNÉS"), True),
    BIZ_FORM,
]

V["pub-biz-8"] = [
    sc(3, "Tu dresses les chiens. Mais ton compte, lui, n'obéit pas.", "bottom",
       [T("Tu publies,", "M"), T("au hasard.", "XL", True)], icon("paw-print"), True, True),
    sc(4, "Publier au hasard, c'est crier dans le vide.", "top",
       [T("Au hasard, ça ne", "M"), T("mène nulle part.", "L", "nulle part")],
       icons([("paw-print", "Éducation"), ("calendar-check", "Au hasard"), ("question", "Zéro plan")])),
    sc(4, "Trente jours, trente idées toutes prêtes.", "top",
       [T("Trente jours,", "M"), T("trente idées.", "XL", True)],
       listv(["Un sujet par jour", "Une question du client", "Un exercice filmé"])),
    sc(4, "Un calendrier simple tient ta promesse.", "top",
       [T("Un calendrier,", "M"), T("un rythme.", "L", "rythme")],
       {"kind": "counter", "from": 0, "to": 30, "label": "jours de contenu", "icon": "calendar-check"}),
    sc(4, "Les propriétaires s'abonnent, puis réservent.", "top",
       [T("Les propriétaires", "M"), T("s'abonnent.", "L", "s'abonnent")],
       flow([("paw-print", "Un conseil"), ("camera", "Une vidéo"), ("users-three", "Des clients")])),
    sc(3, "Et ton compte obéit enfin, comme tes chiens.", "top",
       [T("Ton compte", "M"), T("obéit enfin.", "L", "enfin")],
       curve(["jour 1", "jour 30"], "CONTENU"), True),
    BIZ_FORM,
]

V["pub-biz-9"] = [
    sc(3, "Tes vêtements sont beaux. Tes posts, eux, sont plats.", "bottom",
       [T("Tes tenues, sans", "M"), T("vie.", "XL", True)], icon("t-shirt"), True, True),
    sc(4, "Ta cliente voit une photo. Pas une envie.", "top",
       [T("Ce que voit ta", "M"), T("cliente :", "L")],
       icons([("t-shirt", "Vêtements"), ("camera", "Photos"), ("heart", "Envie")])),
    sc(4, "Une simple photo ne raconte rien.", "top",
       [T("Une photo ne", "M"), T("vend pas.", "L", "vend")],
       listv(["Photo figée", "Aucune idée tenue", "Aucun conseil"], True)),
    sc(3, "Habille chaque tenue d'une histoire.", "top",
       [T("Habille une", "M"), T("histoire.", "L", "histoire")], icon("sparkle")),
    sc(4, "Le bon angle, la bonne légende : tout change.", "top",
       [T("Le bon angle", "M"), T("change tout.", "L", "tout")],
       flow([("t-shirt", "La tenue"), ("chat-circle", "Le conseil"), ("heart", "L'envie")])),
    sc(3, "Et ta boutique en ligne suit le mouvement.", "top",
       [T("Ta boutique suit,", "M"), T("en ligne.", "L", "en ligne")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    BIZ_FORM,
]

V["pub-biz-10"] = [
    sc(3, "Tout le monde commence. Semaine trois, presque plus personne.", "bottom",
       [T("Semaine 3, tu", "M"), T("arrêtes.", "XL", True)], icon("tree"), True, True),
    sc(4, "Ce n'est pas ta motivation qui manque.", "top",
       [T("Le problème n'est", "M"), T("pas ton énergie.", "L", "énergie")],
       icons([("tree", "Jardins"), ("camera", "Photos"), ("instagram-logo", "Posts")])),
    sc(4, "C'est le plan qui manque, pas l'envie.", "top",
       [T("L'envie reste,", "M"), T("le plan manque.", "L", "plan")],
       listv(["Publier trop souvent", "Puis plus rien", "Aucun retour"], True)),
    sc(3, "Un rythme tenable vaut mieux qu'un sprint.", "top",
       [T("Un rythme", "M"), T("tenable.", "L", "tenable")], icon("calendar-check")),
    sc(4, "Un jardin se transforme en semaines, pas en coups d'éclat.", "top",
       [T("Semaine après", "M"), T("semaine.", "L", "semaine")],
       flow([("camera", "Photo"), ("pencil-simple", "Légende"), ("calendar-check", "Rituel")])),
    sc(3, "Et en juillet, tes demandes de devis affluent.", "top",
       [T("Et les demandes", "M"), T("affluent.", "L", "affluent")],
       curve(["mars", "juillet"], "CHANTIERS"), True),
    BIZ_FORM,
]

V["pub-biz-11"] = [
    sc(3, "Tu crées du contenu. Mais personne ne sait ce que tu vends.", "bottom",
       [T("Ton offre reste", "M"), T("floue.", "XL", True)], icon("lightbulb"), True, True),
    sc(4, "Beaucoup de posts, aucune offre claire derrière.", "top",
       [T("Beaucoup de posts,", "M"), T("aucune offre.", "L", "aucune")],
       icons([("lightbulb", "Idées"), ("instagram-logo", "Posts"), ("question", "Offre")])),
    sc(4, "Et si une seule phrase changeait tout ?", "top",
       [T("Et si une phrase", "M"), T("changeait tout ?", "L", "tout")],
       listv(["Personne ne comprend", "Personne n'achète", "Toi, épuisé"], True)),
    sc(3, "Une promesse, une personne, un résultat.", "top",
       [T("Une promesse,", "M"), T("un client.", "L", "client")], icon("target")),
    sc(4, "Vouloir plaire à tout le monde ne vend à personne.", "top",
       [T("Dire non, c'est", "M"), T("vendre mieux.", "L", "vendre")],
       compare(("Flou", "tout plaire"), ("Net", "un besoin"))),
    sc(3, "Et ton offre devient évidente, pour les bonnes personnes.", "top",
       [T("Ton offre devient", "M"), T("évidente.", "L", "évidente")],
       curve(["flou", "clair"], "OFFRE"), True),
    BIZ_FORM,
]

V["pub-biz-12"] = [
    sc(3, "Tu formes de bons conducteurs. Ton profil, lui, ne rassure pas.", "bottom",
       [T("Ton profil paraît", "M"), T("peu fiable.", "XL", True)], icon("car"), True, True),
    sc(4, "Avant de t'appeler, l'élève vérifie qui tu es.", "top",
       [T("Un élève cherche", "M"), T("la confiance.", "L", "confiance")],
       icons([("car", "Conduite"), ("user-check", "Confiance"), ("star", "Avis")])),
    sc(4, "Trois détails suffisent à faire fuir un élève.", "top",
       [T("Trois détails qui", "M"), T("font fuir.", "L", "fuir")],
       listv(["Pas de photo", "Aucun avis", "Horaires flous"], True)),
    sc(3, "Montre ton visage, ta méthode, ta pédagogie.", "top",
       [T("Montre ton", "M"), T("vrai visage.", "L", "visage")], icon("user-check")),
    sc(4, "Un profil complet rassure avant la première leçon.", "top",
       [T("Un profil qui", "M"), T("rassure.", "L", "rassure")],
       flow([("camera", "Photos réelles"), ("star", "Avis élèves"), ("calendar-check", "Horaires clairs")])),
    sc(3, "Et ton planning se remplit, semaine après semaine.", "top",
       [T("Le planning se", "M"), T("remplit.", "L", "remplit")],
       curve(["2 élèves", "complet"], "INSCRIPTIONS"), True),
    BIZ_FORM,
]

V["pub-biz-13"] = [
    sc(3, "Ta journée est remplie. Ton Instagram, lui, est vide.", "bottom",
       [T("Ta journée, au", "M"), T("cordeau.", "XL", True)], icon("sparkle"), True, True),
    sc(4, "Tu n'as pas le temps de créer du contenu.", "top",
       [T("Pas le temps", "M"), T("de publier ?", "L", "temps")],
       icons([("sparkle", "Soins"), ("clock", "Temps"), ("instagram-logo", "Compte")])),
    sc(4, "Trois minutes par jour suffisent, vraiment.", "top",
       [T("Trois minutes", "M"), T("suffisent.", "L", "suffisent")],
       listv(["Trois minutes", "Pendant la journée", "Direct depuis l'atelier"])),
    sc(3, "Filme pendant tes soins, sans mise en scène.", "top",
       [T("Filme pendant", "M"), T("les soins.", "L", "soins")], icon("camera")),
    sc(4, "Un rituel court, et ton compte vit enfin.", "top",
       [T("Ton compte vit,", "M"), T("sans effort.", "L", "effort")],
       flow([("camera", "Filmer"), ("clock", "3 minutes"), ("users-three", "Fidéliser")])),
    sc(3, "Et la semaine suivante se remplit toute seule.", "top",
       [T("Et la semaine", "M"), T("se remplit.", "L", "remplit")],
       curve(["lundi", "vendredi"], "RÉSERVATIONS"), True),
    BIZ_FORM,
]

V["pub-biz-14"] = [
    sc(3, "Tu maîtrises ton sujet. Mais ta formation ne se vend pas.", "bottom",
       [T("Ton savoir, sans", "M"), T("élèves.", "XL", True)], icon("graduation-cap"), True, True),
    sc(4, "Et toujours la même objection : pourquoi toi ?", "top",
       [T("L'objection arrive", "M"), T("toujours :", "L")],
       icons([("graduation-cap", "Formation"), ("chats-circle", "Questions"), ("money", "Ventes")])),
    sc(4, "La preuve vaut mieux que le plus beau discours.", "top",
       [T("La preuve bat", "M"), T("le discours.", "L", "preuve")],
       compare(("Discours", "des mots"), ("Preuve", "des résultats"))),
    sc(3, "Montre tes résultats, un par un.", "top",
       [T("Montre tes", "M"), T("résultats.", "L", "résultats")], icon("pencil-simple")),
    sc(4, "Un témoignage, un avis : la confiance se construit.", "top",
       [T("La confiance", "M"), T("se construit.", "L", "construit")],
       flow([("camera", "Témoignages"), ("star", "Avis"), ("money", "Ventes")])),
    sc(3, "Et les premiers élèves arrivent, en confiance.", "top",
       [T("Et les élèves", "M"), T("arrivent.", "L", "arrivent")],
       curve(["0", "10"], "ÉLÈVES"), True),
    BIZ_FORM,
]
# ---------------- EXCEL (10) ----------------
V["pub-excel-4"] = [
    sc(3, "Ton stock, tu le connais vraiment ?", "bottom",
       [T("Ton stock, en", "M"), T("vrai ?", "XL", True)], icon("package"), True, True),
    sc(4, "Trois fichiers, trois versions, aucune vérité.", "top",
       [T("Trois fichiers,", "M"), T("zéro vérité.", "XL", True)],
       icons([("package", "Stock"), ("receipt", "Ventes"), ("warning", "Écarts")])),
    sc(4, "Les écarts de stock coûtent chaque mois.", "top",
       [T("Les écarts", "M"), T("coûtent cher.", "L", "cher")],
       listv(["Stock fantôme", "Ruptures tardives", "Comptages interminables"], True)),
    sc(3, "Une seule feuille, mise à jour en direct.", "top",
       [T("Une seule feuille,", "M"), T("tout dedans.", "L", "tout")], icon("table")),
    sc(4, "L'alerte arrive avant la rupture, pas après.", "top",
       [T("L'alerte sort", "M"), T("avant la panne.", "L", "avant")],
       flow([("package", "Stock"), ("x-circle", "Écart"), ("chart-line-up", "Alerte")])),
    sc(3, "Et ton stock devient fiable, définitivement.", "top",
       [T("Ton stock devient", "M"), T("fiable.", "L", "fiable")],
       curve(["avant", "3 mois"], "ÉCARTS"), True),
    EXC_FORM,
]

V["pub-excel-5"] = [
    sc(3, "Ton rapport du lundi te coûte trois heures. Chaque semaine.", "bottom",
       [T("Ton rapport, des", "M"), T("heures.", "XL", True)], icon("clock"), True, True),
    sc(4, "Copier, coller, recoller, prier pour ne pas se tromper.", "top",
       [T("Copier, coller,", "M"), T("revérifier.", "L", "revérifier")],
       icons([("clock", "Heures"), ("copy", "Coller"), ("warning", "Erreurs")])),
    sc(4, "Le même rapport, produit en cinq minutes.", "top",
       [T("Le même rapport,", "M"), T("en 5 minutes.", "L", "5 minutes")],
       compare(("Lundi", "3 heures"), ("Après", "5 minutes"))),
    sc(3, "Une formule bien posée remplace des heures.", "top",
       [T("Une formule,", "M"), T("pas des heures.", "L", "formule")], icon("lightning")),
    sc(4, "L'outil travaille, toi tu vérifies.", "top",
       [T("L'outil travaille,", "M"), T("tu vérifies.", "L", "tu")],
       flow([("database", "Données"), ("lightning", "Formule"), ("chart-line-up", "Rapport")])),
    sc(3, "Et ton lundi te revient, entièrement.", "top",
       [T("Ton lundi te", "M"), T("revient.", "L", "revient")],
       curve(["avant", "aujourd'hui"], "RAPPORT"), True),
    EXC_FORM,
]

V["pub-excel-6"] = [
    sc(3, "Ton inventaire, c'est encore du papier et du stress.", "bottom",
       [T("Ton inventaire,", "M"), T("sur papier ?", "XL", True)], icon("clipboard-text"), True, True),
    sc(4, "Papier, stylo, calculs refaits trois fois.", "top",
       [T("Papier, stylo,", "M"), T("doublons.", "L", "doublons")],
       icons([("clipboard-text", "Papier"), ("pencil-simple", "Comptage"), ("warning", "Écarts")])),
    sc(4, "Le même bilan, en vingt minutes chrono.", "top",
       [T("Le même bilan,", "M"), T("en 20 minutes.", "L", "20 minutes")],
       compare(("Papier", "2 heures"), ("Feuille", "20 minutes"))),
    sc(3, "Chaque cellule calcule, additionne, alerte.", "top",
       [T("Chaque cellule", "M"), T("calcule.", "L", "calcule")], icon("calculator")),
    sc(4, "Tu vois enfin ta vraie marge par plat.", "top",
       [T("Ta marge devient", "M"), T("lisible.", "L", "lisible")],
       flow([("package", "Entrées"), ("receipt", "Sorties"), ("chart-line-up", "Marge")])),
    sc(3, "Et l'inventaire devient une formalité.", "top",
       [T("L'inventaire, enfin", "M"), T("maîtrisé.", "L", "maîtrisé")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    EXC_FORM,
]

V["pub-excel-7"] = [
    sc(3, "Excel n'est pas ton truc ? C'est exactement pour toi.", "bottom",
       [T("Excel, c'est pas", "M"), T("ton truc ?", "XL", True)], icon("house"), True, True),
    sc(4, "Tes annonces, tes visites, tout dort dans des tableaux.", "top",
       [T("Tes dossiers dorment", "M"), T("dans des tableaux.", "L", "tableaux")],
       icons([("house", "Biens"), ("table", "Données"), ("chart-pie", "Analyse")])),
    sc(4, "Mythe : Excel réservé aux comptables. Réalité : fait pour toi.", "top",
       [T("Le mythe, la", "M"), T("réalité.", "L", "réalité")],
       compare(("Mythe", "pour comptables"), ("Réalité", "pour toi"))),
    sc(3, "Deux clics, et tes données parlent.", "top",
       [T("Deux clics,", "M"), T("un tableau.", "L", "tableau")], icon("chart-pie")),
    sc(4, "Tu compares, tu ajustes, tu décides plus vite.", "top",
       [T("Tes prix se", "M"), T("calibrent.", "L", "calibrent")],
       flow([("table", "Saisir"), ("lightning", "Résumer"), ("chart-line-up", "Décider")])),
    sc(3, "Et ton portefeuille grandit, sans y passer tes soirées.", "top",
       [T("Ton portefeuille", "M"), T("suit.", "L", "suit")],
       curve(["1 bien", "10 biens"], "PORTEFEUILLE"), True),
    EXC_FORM,
]

V["pub-excel-8"] = [
    sc(3, "Tes ventes, tes clients, tes marges : trois fichiers séparés.", "bottom",
       [T("Tes ventes, dans", "M"), T("3 fichiers.", "XL", True)], icon("shopping-cart"), True, True),
    sc(4, "Trois fichiers séparés, aucune vue d'ensemble.", "top",
       [T("Aucune vue", "M"), T("d'ensemble.", "XL", True)],
       icons([("shopping-cart", "Ventes"), ("users-three", "Clients"), ("tag", "Marges")])),
    sc(4, "Le mode d'emploi tient en trois étapes.", "top",
       [T("Le mode d'emploi,", "M"), T("en 3 étapes.", "L", "3 étapes")],
       listv(["Clients éclatés", "Marges invisibles", "Décisions à l'aveugle"], True)),
    sc(3, "Une seule feuille de base, tout dedans.", "top",
       [T("Une seule base,", "M"), T("tout dedans.", "L", "tout")], icon("database")),
    sc(4, "Des formules, puis un vrai tableau de bord.", "top",
       [T("Ton tableau de", "M"), T("bord.", "L", "bord")],
       flow([("database", "Base"), ("lightning", "Formules"), ("chart-line-up", "Tableau de bord")])),
    sc(3, "Et chaque décision devient claire, chiffrée.", "top",
       [T("Chaque décision", "M"), T("devient claire.", "L", "claire")],
       curve(["semaine 1", "semaine 8"], "MARGES"), True),
    EXC_FORM,
]

V["pub-excel-9"] = [
    sc(3, "Lundi, ta réunion s'ouvre sur des chiffres faux.", "bottom",
       [T("Ta réunion de", "M"), T("lundi ment.", "XL", True)], icon("presentation-chart"), True, True),
    sc(4, "Trois erreurs classiques, toujours les mêmes.", "top",
       [T("Trois erreurs", "M"), T("classiques.", "L", "classiques")],
       icons([("chart-bar", "Chiffres"), ("copy", "Versions"), ("warning", "Écarts")])),
    sc(4, "Et personne ne sait qui a raison.", "top",
       [T("Personne ne sait", "M"), T("qui a raison.", "L", "raison")],
       listv(["Fichiers disparates", "Formules cassées", "Chiffres recopiés"], True)),
    sc(3, "Une seule source, partagée, protégée.", "top",
       [T("Une seule source,", "M"), T("partagée.", "L", "source")], icon("link")),
    sc(4, "Les formules vérifient, les chiffres s'accordent.", "top",
       [T("Les chiffres", "M"), T("s'accordent.", "L", "s'accordent")],
       flow([("database", "Source unique"), ("gear", "Contrôles"), ("chart-line-up", "Chiffres justes")])),
    sc(3, "Et lundi, ta réunion devient crédible.", "top",
       [T("Ta réunion, enfin", "M"), T("crédible.", "L", "crédible")],
       {"kind": "slider", "value": 100, "suffix": "%"}, True),
    EXC_FORM,
]

V["pub-excel-10"] = [
    sc(3, "Tes factures dorment dans trois fichiers et ta tête.", "bottom",
       [T("Tes factures, dans", "M"), T("le flou.", "XL", True)], icon("receipt"), True, True),
    sc(4, "Qui a payé ? Qui attend ? Tu vérifies à la main.", "top",
       [T("Qui a payé ?", "M"), T("Qui attend ?", "L", "attend")],
       icons([("receipt", "Factures"), ("clock", "Relances"), ("money", "Impayés")])),
    sc(4, "Le vrai risque, c'est ton temps perdu.", "top",
       [T("Le risque, c'est", "M"), T("ton énergie.", "L", "énergie")],
       listv(["Factures manuelles", "Relances oubliées", "TVA approximative"], True)),
    sc(3, "Une ligne remplie, une facture prête.", "top",
       [T("Une ligne,", "M"), T("une facture.", "L", "facture")], icon("lightning")),
    sc(4, "Facturée, relancée, encaissée : rien ne se perd.", "top",
       [T("Rien ne se", "M"), T("perd plus.", "L", "plus")],
       flow([("receipt", "Facture"), ("clock", "Relance"), ("money", "Encaissé")])),
    sc(3, "Et ta trésorerie devient lisible d'un coup d'œil.", "top",
       [T("Ta trésorerie", "M"), T("parle.", "L", "parle")],
       curve(["janvier", "mars"], "TRÉSORERIE"), True),
    EXC_FORM,
]

V["pub-excel-11"] = [
    sc(3, "Tes clients, tes séances, tes paiements : tout éparpillé.", "bottom",
       [T("Tes clients, tout", "M"), T("éparpillés.", "XL", True)], icon("folder-open"), True, True),
    sc(4, "Trois classeurs, aucun suivi fiable.", "top",
       [T("Trois classeurs,", "M"), T("aucun suivi.", "XL", True)],
       icons([("folder-open", "Fichiers"), ("users-three", "Clients"), ("warning", "Doublons")])),
    sc(4, "Trente jours pour tout ranger, une étape par jour.", "top",
       [T("Trente jours", "M"), T("pour tout ranger.", "L", "ranger")],
       listv(["Doublons de suivi", "Paiements perdus", "Séances non comptées"], True)),
    sc(4, "Une étape par jour, rien de plus.", "top",
       [T("Une étape,", "M"), T("un jour.", "L", "jour")],
       {"kind": "counter", "from": 0, "to": 30, "label": "jours pour tout ranger", "icon": "calendar-check"}),
    sc(4, "Ton suivi se met à jour tout seul.", "top",
       [T("Ton suivi devient", "M"), T("automatique.", "L", "auto")],
       flow([("folder-open", "Fiches"), ("lightning", "Formules"), ("chart-line-up", "Suivi")])),
    sc(3, "Et ton activité entière tient dans un fichier.", "top",
       [T("Ton activité tient", "M"), T("dans un fichier.", "L", "fichier")],
       curve(["jour 1", "jour 30"], "SUIVI"), True),
    EXC_FORM,
]

V["pub-excel-12"] = [
    sc(3, "Et si tu vendais à perte sans le savoir ?", "bottom",
       [T("Tes marges, à", "M"), T("l'aveugle ?", "XL", True)], icon("tag"), True, True),
    sc(4, "Prix d'un côté, coûts de l'autre, aucun lien entre les deux.", "top",
       [T("Prix, coûts,", "M"), T("aucun lien.", "XL", True)],
       icons([("tag", "Prix"), ("package", "Coûts"), ("question", "Marge")])),
    sc(3, "Une formule simple révèle tout, produit par produit.", "top",
       [T("Une formule", "M"), T("révèle tout.", "L", "tout")], icon("lightning")),
    sc(4, "La sensation n'est pas un chiffre.", "top",
       [T("La sensation n'est", "M"), T("pas un chiffre.", "L", "chiffre")],
       compare(("Flair", "ça va"), ("Chiffres", "ça casse"))),
    sc(4, "Tu fixes tes prix juste, du premier coup.", "top",
       [T("Tu fixes juste,", "M"), T("du premier coup.", "L", "juste")],
       flow([("tag", "Prix"), ("package", "Coût"), ("chart-line-up", "Marge nette")])),
    sc(3, "Et tes marges deviennent enfin nettes.", "top",
       [T("Tes marges", "M"), T("deviennent nettes.", "L", "nettes")],
       curve(["avant", "3 mois"], "MARGE"), True),
    EXC_FORM,
]

V["pub-excel-13"] = [
    sc(3, "Tu décides à l'instinct. L'instinct, ça ne se partage pas.", "bottom",
       [T("Tu décides, à", "M"), T("l'instinct.", "XL", True)], icon("compass"), True, True),
    sc(4, "Ton équipe exécute une intuition, pas un plan.", "top",
       [T("Ton équipe suit", "M"), T("une intuition.", "L", "intuition")],
       icons([("compass", "Décisions"), ("chart-bar", "Données"), ("users-three", "Équipe")])),
    sc(3, "Pourtant, les chiffres existaient déjà dans tes fichiers.", "top",
       [T("Les chiffres", "M"), T("existaient déjà.", "L", "déjà")], icon("chart-bar")),
    sc(4, "Une feuille bien bâtie contient toute la vérité.", "top",
       [T("Une feuille,", "M"), T("toute la vérité.", "L", "vérité")],
       flow([("database", "Données"), ("lightning", "Synthèse"), ("compass", "Décision")])),
    sc(4, "Piloter, ce n'est pas deviner.", "top",
       [T("Piloter, ce n'est", "M"), T("pas deviner.", "L", "piloter")],
       {"kind": "counter", "from": 0, "to": 90, "label": "jours de pilotage", "icon": "calendar-check"}),
    sc(3, "Et tu décides désormais avec des preuves.", "top",
       [T("Tu décides,", "M"), T("avec preuves.", "L", "preuves")],
       curve(["instinct", "données"], "PILOTAGE"), True),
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
