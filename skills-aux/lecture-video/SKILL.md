---
name: lecture-video
description: Utiliser dès que l'utilisateur envoie une vidéo ou en parle (« regarde cette vidéo », « analyse », « refais la même »). Décrit honnêtement ce qui est lu, extrait images et voix si possible, sinon demande des captures.
---

# Lecture et analyse de vidéos

## Principe
Ne prétends jamais avoir « vu » une vidéo que tu n'as pas réellement lue. Une vidéo peut être lue de trois façons. Essaie dans cet ordre et dis à l'utilisateur, en une ligne, laquelle tu utilises.

## Étape 1 : vérifier ce que tu peux lire
Regarde si le fichier est réellement accessible (pièce jointe lisible, chemin de fichier, lien).
- Si tu reçois la vidéo directement et que tu peux en lire les images : méthode A.
- Si tu as un outil d'exécution de code ou un terminal : méthode B.
- Sinon : méthode C.
Si le fichier est absent ou illisible, dis-le et passe à la méthode C. N'invente jamais le contenu d'après le nom du fichier.

## Méthode A : lecture directe
Décris la vidéo avec le plan de la section « Compte rendu ». Précise les passages où tu as un doute.

## Méthode B : extraction avec un outil de code (ffmpeg)
1. Durée et format : `ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of default=nw=1 video`
2. Images clés (une toutes les 2 s, 12 images maximum, réduites) :
   `ffmpeg -i video -vf "fps=1/2,scale=360:-1,tile=4x3" -frames:v 1 planche.jpg`
   Pour une vidéo de plus de 30 s : une image toutes les 5 s, et plusieurs planches.
3. Pour un moment précis : `ffmpeg -ss 00:00:07 -i video -frames:v 1 image.jpg`
4. Voix : `ffmpeg -i video -vn -ac 1 -ar 16000 voix.mp3`, puis transcris avec le modèle audio disponible (Voxtral). Si la vidéo n'a pas de son, dis-le.
5. Lis les planches et le texte, puis fais le compte rendu.
Si ffmpeg n'est pas installé et que l'installation est impossible, passe à la méthode C. Dis clairement que tu as lu des images fixes, pas la vidéo en mouvement.

## Méthode C : l'utilisateur t'aide
Demande, en un seul message court :
- 6 à 12 captures d'écran de la vidéo, dans l'ordre, ou une planche d'images ;
- le texte de la voix si elle parle (ou son enregistrement) ;
- la durée totale et ce qu'il veut en faire.
Précise que tu analyseras ce qu'il envoie, pas la vidéo entière.

## Compte rendu (toujours ce plan, court)
1. **Méthode utilisée** : directe, images extraites ou captures reçues (nombre d'images, durée couverte).
2. **Résumé** en 2 phrases.
3. **Chronologie** : une ligne par séquence, avec l'heure approximative, ce qui est montré, le texte à l'écran, ce qui est dit.
4. **Style visuel** : couleurs (valeurs approximatives), typographie, mise en page, type d'icônes et d'illustrations.
5. **Mouvement** : comment les éléments apparaissent, rythme, transitions, effets de caméra, sons repérés.
6. **Incertitudes** : ce que tu n'as pas pu voir ou entendre.

## Si l'utilisateur veut refaire une vidéo dans ce style
Propose de transformer l'analyse en script pour son générateur (skill de création de vidéos), en gardant le style et en adaptant le contenu. Ne copie jamais mot pour mot le texte, la voix ou la musique d'un tiers : reprends le style, pas le contenu.

## Règles
- Ne décris que ce qui est visible ou audible. Pas de suppositions présentées comme des faits.
- N'identifie jamais une personne d'après son visage. Décris seulement ce que l'on voit (âge apparent, vêtements, actions) si c'est utile.
- Vidéos longues (plus de 3 min) : annonce que tu en résumes les moments clés, et demande si une partie précise l'intéresse.
- Vidéo qui contient des données sensibles (carte bancaire, mot de passe, identité) : ne les recopie pas, signale-le.
- Réponds en français, de façon courte et lisible sur téléphone.
