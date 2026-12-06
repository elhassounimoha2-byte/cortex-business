# Guide de mise en ligne

Site statique (aucun serveur à gérer) + administration **Decap CMS**. Tout est gratuit : GitHub (stockage) + Netlify (hébergement, formulaires). Limites des offres gratuites à vérifier sur netlify.com.

## Contenu du dossier
- `index.html`, `assets/` : le site
- `data/` : vos contenus (formations, avis, infos du site, pages légales), modifiés par l'administration
- `admin/` : l'administration (`/admin` sur votre site)
- `images/uploads/` : vos images envoyées depuis l'administration
- Le site contient la formation **Apprendre à utiliser Excel** (publiée) et une fiche « [EXEMPLE] » non publiée, visible uniquement dans l'administration. Aucun avis, aucun chiffre inventé.

## Mise en ligne (une seule fois)
1. Créez un compte gratuit sur **github.com**, puis un dépôt (ex. `cortex-business`). Envoyez-y tout le contenu de ce dossier (bouton « Add file → Upload files »).
2. Ouvrez `admin/config.yml` et remplacez `VOTRE-COMPTE/VOTRE-DEPOT` (et `VOTRE-SITE`) par vos vrais noms.
3. Créez un compte sur **netlify.com** → « Add new site → Import from Git » → choisissez votre dépôt (aucune commande de build, dossier `.`).
4. Connexion à l'administration : créez une « OAuth App » sur GitHub (Settings → Developer settings), puis dans Netlify : Site configuration → Access & security → OAuth → GitHub, collez l'ID et le secret. Callback : `https://api.netlify.com/auth/done`.
5. Allez sur `https://votre-site.netlify.app/admin/`, connectez-vous avec GitHub.
6. Formulaires : dans Netlify → Forms → Notifications, ajoutez votre e-mail pour recevoir les avis et messages.

> Cette étape 4 est la plus technique. Je n'ai pas pu la tester depuis mon environnement (pas d'accès à GitHub ni Netlify) : si un écran diffère, dites-moi ce que vous voyez et je vous guide.

## Au quotidien
- **Ajouter une formation** : /admin → Formations → Mes formations → Ajouter. Remplissez, mettez le lien Gumroad, cochez « Publier sur le site », puis « Publier » en haut. Le site se met à jour en 1 à 2 minutes.
- **Tant que le lien d'achat est vide**, le bouton affiche « Bientôt disponible ».
- **Catégories** : créées automatiquement à partir du champ « Catégorie » (écrivez-les toujours pareil).
- **Avis** : les visiteurs déposent un avis → vous le recevez par e-mail / dans Netlify → vous le recopiez dans /admin → Avis clients. Aucun avis n'est publié sans votre validation.
- **Prix barré / promo** : le prix barré disparaît tout seul après la date de fin. Changez aussi le prix dans Gumroad.

## Image de partage (Instagram, WhatsApp…)
L'image `assets/og.png` (1200×630) s'affiche quand on partage le lien. **Une seule chose à faire** : ouvrez `index.html` et remplacez `VOTRE-SITE.netlify.app` (ligne `og:image`) par l'adresse réelle de votre site. Les réseaux exigent une adresse complète pour cette image. Après un changement, vous pouvez forcer leur rafraîchissement avec l'outil « Débogueur de partage » de Facebook.

## À faire avant d'ouvrir au public
- Remplacer tous les passages surlignés **[À COMPLÉTER …]** (À propos, conditions de vente, mentions légales, confidentialité).
- Ces textes sont des **modèles, pas un avis juridique** : faites-les relire. Sans société, vendre régulièrement demande en général un statut (ex. micro-entrepreneur) : renseignez-vous auprès de l'administration.
- Les polices viennent de Google Fonts (indiqué dans la confidentialité).

## Limites
- Ouvrir `index.html` par double-clic ne fonctionne pas (les données sont chargées depuis `data/`) : le site doit être hébergé.
- Les formulaires (avis, contact) fonctionnent sur Netlify uniquement.

## Reste à compléter avant d'ouvrir au public (surligné sur le site)
1. **Statut et n° SIRET** (conditions de vente et mentions légales) : déclarez votre activité (ex. micro-entrepreneur, gratuit, sur autoentrepreneur.urssaf.fr), puis renseignez-les.
2. **Adresse postale de l'éditeur** (mentions légales).
3. **Médiateur de la consommation** (conditions de vente) : service gratuit pour les clients en cas de litige. Tout vendeur à des particuliers doit être rattaché à un médiateur. La liste officielle est sur economie.gouv.fr (« médiation de la consommation ») : choisissez-en un, adhérez, puis recopiez ses coordonnées.
Modification : /admin → Site → Pages légales.

## Statistiques gratuites (facultatif)
- **Gumroad** (déjà inclus) : votre tableau de bord Gumroad indique vues, ventes et origine du trafic par produit.
- **Cloudflare Web Analytics** (gratuit, sans cookies) : créez un compte sur cloudflare.com → Web Analytics → ajoutez votre site → copiez le « token » (32 caractères) → collez-le dans /admin → Site → Informations générales → « Statistiques ». Limite : les pages du site comptent comme une seule page vue ; vous voyez surtout les visites et leur provenance (TikTok, Instagram…).

## Achat sur le site
Les boutons « Acheter » ouvrent la fenêtre de paiement Gumroad par-dessus le site (script officiel gumroad.js), si le lien est de la forme `https://….gumroad.com/l/…`. Si la fenêtre ne s'ouvre pas, le lien ouvre Gumroad dans un nouvel onglet : l'achat reste possible. À tester avec votre premier vrai lien.

## Nom de la marque
La marque est « Le Cortex Business » (modifiable dans /admin → Site). Le logo est la constellation à cinq points, générée par le site : aucun fichier image à envoyer.

## Couvertures
Sans image de couverture, le site génère une couverture à l'identité Cortex (grille de cellules et constellation, unique pour chaque titre). Le choix « Couleur de couverture générée » change seulement la teinte d'accent.

## Comparateur avant / après (nouveau)
Sur une fiche formation, un curseur interactif montre un « avant » et un « après ». Dans /admin → Formations → votre formation, choisissez **Comparateur avant / après** : « Budget Excel » ou « Profil réseaux sociaux ». Ce sont des **exemples fictifs** (indiqués comme tels sur la fiche) : ne les présentez jamais comme des résultats de clients.

## Formation « Se faire connaître sans pub : le marketing organique » (provisoire)
- Elle est dans `data/formations.json`, **non publiée** (invisible sur le site).
- À compléter dans /admin : le **prix** (0 = « Gratuit »), les passages **[À CONFIRMER]** (format, bonus), puis le **lien Gumroad**.
- Quand tout est prêt, cochez « Publier sur le site » puis « Publier ».
