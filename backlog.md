# Backlog TechStock - Équipe Honoré, Elisa, Soufiane

Légende de l'état : `[ ]` à faire, `[~]` partiel, `[x]` fait.

| US | Titre | Utilisateur | Fonctionnalité | Priorité | État |
|---|---|---|---|---|---|
| US1 | Importer les produits | Gérant | F1 | Must | [x] |
| US2 | Rechercher un produit | Vendeur | F3 | Must | [x] |
| US3 | Conserver les produits importés | Gérant | F2 | Must | [x] |
| US4 | Enregistrer une vente | Vendeur | F4 | Must | [x] |
| US5 | Voir les produits à recommander | Responsable des achats | F5 | Must | [x] |
| US6 | Consulter les chiffres clés | Gérant | F6 | Must | [x] |
| US7 | Analyser l'historique des ventes | Gérant | F7, F8 | Should | [x] |
| US8 | Gérer le catalogue | Gérant | F9 | Could | [x] |

F10 (exports CSV, filtres avancés) : Won't pour cette version, à reprendre si le temps le permet.

## US1 - Importer les produits (Must)
En tant que gérant, je veux importer le fichier des produits en écartant automatiquement les lignes erronées, avec la raison de chaque rejet, afin d'avoir enfin des chiffres fiables.
Fonctionnalité : F1. Règles : RG1, RG2, RG3, RG8.
Critères d'acceptation :
- Étant donné le fichier `produits.csv` du client (32 lignes), quand je lance l'import, alors 24 produits sont importés et 8 lignes sont rejetées.
- Étant donné cet import, quand j'ouvre le fichier de rejets, alors il contient 8 lignes, chacune avec son numéro de ligne et sa raison : ligne 9 REF008 prix manquant ; ligne 10 REF009 quantité négative ; ligne 14 REF013 nom manquant ; ligne 18 REF005 référence en double ; ligne 19 REF017 prix « abc » ; ligne 27 REF025 prix négatif ; ligne 28 référence manquante (Onduleur) ; ligne 33 REF031 ligne incomplète.
- Étant donné REF006 avec le prix « 7,50 » et la catégorie « cable », quand j'importe, alors REF006 est importé (pas rejeté) avec le prix 7,50 € et la catégorie « Câble ».
- Étant donné REF010 avec le nom «  Webcam HD 1080p  » entouré d'espaces, quand j'importe, alors son nom est « Webcam HD 1080p ».
- Étant donné REF028 sans seuil d'alerte, quand j'importe, alors son seuil vaut 5.
- Étant donné REF030 sans fournisseur, quand j'importe, alors son fournisseur est « Inconnu ».
- Étant donné REF005 présent deux fois, quand j'importe, alors seule la première occurrence est gardée et la seconde (ligne 18) est rejetée pour « référence en double ».
- [x] Fait

## US2 - Rechercher un produit (Must)
En tant que vendeur, je veux lister les produits et en rechercher un par son nom ou sa catégorie afin de savoir tout de suite s'il est disponible et à quel prix.
Fonctionnalité : F3.
Critères d'acceptation :
- Étant donné les 24 produits importés, quand je demande la liste, alors les 24 produits s'affichent avec référence, nom, catégorie, prix et quantité en stock.
- Étant donné les produits importés, quand je recherche « écran », « ÉCRAN » ou « Écran », alors j'obtiens exactement REF003, REF004 et REF022 dans les trois cas.
- Étant donné les produits importés, quand je recherche un mot qui n'existe pas (ex. « grille-pain »), alors un message indique qu'aucun produit ne correspond.
- [x] Fait

## US3 - Conserver les produits importés (Must)
En tant que gérant, je veux que les produits valides soient enregistrés durablement afin de les retrouver d'une utilisation à l'autre sans réimporter le fichier.
Fonctionnalité : F2. Règles : RG1, RG2.
Critères d'acceptation :
- Étant donné un import réussi, quand je ferme puis relance l'application, alors les 24 produits sont toujours là.
- Étant donné un premier import, quand je réimporte le même fichier, alors il y a toujours 24 produits (aucun doublon).
- Étant donné le fichier `produits.csv` absent ou renommé, quand je lance l'import, alors un message clair indique que le fichier est introuvable et les 24 produits déjà enregistrés restent intacts.
- Étant donné les produits enregistrés, quand on tente d'enregistrer un produit avec un prix négatif, alors il est refusé.
- [x] Fait

## US4 - Enregistrer une vente (Must)
En tant que vendeur, je veux enregistrer une vente afin de mettre le stock à jour immédiatement.
Fonctionnalité : F4. Règles : RG4, RG5, RG6, RG10.
Critères d'acceptation :
- Étant donné REF001 avec 45 en stock, quand je vends 5 unités, alors le stock passe à 40 et une vente de 99,50 € est enregistrée.
- Étant donné REF011 avec 0 en stock, quand je vends 1 unité, alors la vente est refusée avec le message « Stock insuffisant » et le stock reste à 0.
- Étant donné REF004 avec 2 en stock, quand je vends 2 unités, alors la vente est acceptée, le stock passe à 0 et l'application signale que le produit est en alerte.
- Étant donné REF004 avec 2 en stock, quand je vends 1 unité, alors une vente de 329,99 € est enregistrée, le stock passe à 1 et le produit est signalé en alerte.
- Étant donné REF001, quand je saisis une quantité de 0 ou de -2, alors la vente est refusée avec un message clair et le stock reste à 45.
- Étant donné REF001 avec 45 en stock, quand je saisis une quantité de 1 000 000, alors la vente est refusée avec le message « Stock insuffisant ».
- Étant donné la référence REF999 qui n'existe pas, quand je tente une vente, alors elle est refusée avec un message indiquant que le produit est introuvable.
- Étant donné que je saisis « ref001 » en minuscules, quand je vends 1 unité, alors le produit REF001 est bien trouvé et la vente est enregistrée.
- [x] Fait

## US5 - Voir les produits à recommander (Must)
En tant que responsable des achats, je veux voir la liste des produits en alerte de stock afin de savoir quoi recommander avant la rupture.
Fonctionnalité : F5. Règle : RG6.
Critères d'acceptation :
- Étant donné les 24 produits juste après l'import, quand j'affiche les alertes, alors exactement 3 produits apparaissent : REF004, REF011 et REF022.
- Étant donné REF003 avec 8 en stock et un seuil de 3, quand je vends 5 unités, alors son stock vaut 3 et REF003 apparaît dans les alertes.
- Étant donné la vente de 5 × REF001 (stock 40, seuil 10), quand j'affiche les alertes, alors REF001 n'apparaît pas.
- [x] Fait

## US6 - Consulter les chiffres clés (Must)
En tant que gérant, je veux voir le nombre de produits, la valeur du stock et le chiffre d'affaires afin de piloter la boutique avec des chiffres fiables.
Fonctionnalité : F6.
Critères d'acceptation :
- Étant donné les 24 produits juste après l'import et aucune vente, quand j'affiche les statistiques, alors j'obtiens 24 produits, une valeur du stock de 21 918,48 € et un chiffre d'affaires de 0 € (affiché comme 0, pas vide).
- Étant donné la vente de 5 × REF001 juste après l'import, quand j'affiche les statistiques, alors le chiffre d'affaires vaut 99,50 € et la valeur du stock 21 818,98 €.
- Étant donné la vente de 1 × REF004 juste après l'import, quand j'affiche les statistiques, alors le chiffre d'affaires vaut 329,99 € et la valeur du stock 21 588,49 €.
- [x] Fait

## US7 - Analyser l'historique des ventes (Should)
En tant que gérant, je veux importer l'historique des ventes du mois et voir le chiffre d'affaires par catégorie et le top 5 des produits afin de savoir ce qui se vend le mieux.
Fonctionnalités : F7, F8. Règles : RG8, RG9.
Critères d'acceptation :
- Étant donné le fichier `ventes.csv` du client (28 lignes), quand je l'importe, alors 23 ventes sont importées et 5 rejetées avec leur ligne et leur raison (ligne 11 REF999 inconnu, ligne 14 date invalide, ligne 17 quantité « deux », ligne 21 quantité 0, ligne 26 REF008 inconnu).
- Étant donné le stock juste après l'import des produits, quand j'importe l'historique, alors aucune quantité en stock ne change.
- Étant donné l'historique importé, quand j'affiche les statistiques, alors le CA total vaut 2 916,39 € et la somme des CA par catégorie est égale à ce total (ex. Écran 776,99 €, Composant 632,60 €).
- Étant donné l'historique importé, quand j'affiche le top 5, alors 5 produits au plus s'affichent, classés par quantité vendue, de la plus grande à la plus petite.
- [x] Fait

## US8 - Gérer le catalogue (Could)
En tant que gérant, je veux ajouter un produit, modifier son prix ou le supprimer afin de garder le catalogue à jour sans repasser par le tableur.
Fonctionnalité : F9. Règles : RG1, RG2, RG7, RG10.
Critères d'acceptation :
- Étant donné REF001 déjà vendu, quand je demande sa suppression, alors elle est refusée avec un message expliquant que le produit a un historique de ventes.
- Étant donné REF030 jamais vendu, quand je demande sa suppression, alors il est supprimé et il reste 23 produits.
- Étant donné que REF001 existe, quand j'ajoute un nouveau produit avec la référence REF001, alors l'ajout est refusé (référence déjà utilisée).
- Étant donné une vente de REF001 à 19,90 €, quand je change ensuite son prix, alors la vente déjà enregistrée garde son prix de 19,90 €.
- [x] Fait

## Questions de clarification

| Question de l'équipe | Réponse de Camille |
|---|---|
| Une ligne avec un prix « 7,50 » est-elle corrigée ou rejetée ? | Corrigée : c'est 7,50 €. Seuls les prix vides, non numériques ou négatifs sont rejetés. |
| Une catégorie mal écrite (« cable », « ecran ») est-elle rejetée ? | Non, elle est corrigée vers la bonne catégorie (« Câble », « Écran »). |
| Référence en double : laquelle garde-t-on ? | La première rencontrée ; la suivante va dans les rejets. |
| Le vendeur peut-il taper la référence en minuscules ? | Oui, « ref001 » doit trouver REF001. |
| Réimporter le fichier produits efface-t-il ce qui existe ? | Oui, l'import repart de zéro avec le contenu du fichier, mais si le fichier est introuvable on ne touche à rien. |
| Une vente de l'historique sur un produit rejeté (REF008) est-elle gardée ? | Non, elle est rejetée comme « produit inconnu ». |

## Règles ajoutées

| Règle | Décision de Camille | Story |
|---|---|---|
| RG11 | Une vente de l'historique (`ventes.csv`, sans prix) est valorisée au prix actuel du produit dans le catalogue importé. Elle n'est pas rejetée pour absence de prix. Avec le fichier du mois, le CA total vaut 2 916,39 €. | US7 |
| RG12 | Importer l'historique des ventes remplace l'historique déjà importé : réimporter le même `ventes.csv` deux fois de suite donne toujours 23 ventes historiques et un CA de 2 916,39 € (jamais doublé). Les ventes saisies au comptoir ne sont pas touchées par cet import. En revanche, « Importer le CSV des produits » reste une remise à zéro complète : catalogue, ventes du comptoir et historique sont effacés. | US7 |
| RG13 | Un produit ajouté au clavier suit exactement les mêmes règles qu'à l'import : référence obligatoire et unique (saisie en minuscules acceptée, enregistrée en majuscules), nom obligatoire, prix ≥ 0 (« 7,50 » accepté), quantité entière ≥ 0, catégorie de la liste officielle (variantes comme « ecran » corrigées, catégorie inconnue refusée), seuil 5 et fournisseur « Inconnu » si non renseignés. Tout refus affiche un message clair et rien n'est enregistré. | US8 |

## Recette du 04/12/2026

Recette faite par Camille à partir des sessions du menu exécutées par l'équipe et des vérifications complémentaires qu'elle a transmises (lecture en base, tests automatiques). Je n'ai pas lu le code.

### Détail par critère

| Story | Critère | Attendu | Obtenu | Décision |
|---|---|---|---|---|
| US1 | Import du fichier | 24 importés, 8 rejetés | « 24 importés, 8 rejetés » | Accepté |
| US1 | Fichier de rejets | 8 lignes (9, 10, 14, 18, 19, 27, 28, 33) avec raison | 8 lignes, bons numéros, bonnes raisons | Accepté |
| US1 | REF006 corrigé | 7,50 €, « Câble » | 7.50, Câble | Accepté |
| US1 | REF010 nettoyé | « Webcam HD 1080p » | Webcam HD 1080p | Accepté |
| US1 | REF028 seuil | 5 | 5 à l'écran | Accepté |
| US1 | REF030 fournisseur | « Inconnu » | « Inconnu » (relu en base par l'équipe) | Accepté |
| US1 | REF005 en double | 1re gardée, ligne 18 rejetée | REF005 présent une fois, ligne 18 « référence en double » | Accepté |
| US2 | Liste complète | 24 produits avec réf., nom, catégorie, prix, quantité | 24 produits, toutes les colonnes | Accepté |
| US2 | Recherche écran / ÉCRAN / Écran | REF003, REF004, REF022 dans les 3 cas | REF022, REF003, REF004 dans les 3 cas | Accepté |
| US2 | Recherche « grille-pain » | Message « aucun produit » | « Aucun produit ne correspond à « grille-pain » » | Accepté |
| US3 | Relance de l'application | 24 produits toujours là | 24 produits listés sans réimport | Accepté |
| US3 | Réimport | Toujours 24 produits | 24 produits | Accepté |
| US3 | Fichier introuvable | Message clair, 24 produits intacts | « Fichier introuvable : … », puis 24 produits | Accepté |
| US3 | Prix négatif | Refusé | Refusé (test automatique de l'équipe) | Accepté |
| US4 | 5 × REF001 | 99,50 €, stock 40 | « Vente OK : 99.50 €. Stock restant : 40. » | Accepté |
| US4 | 1 × REF011 (stock 0) | « Stock insuffisant », stock 0 | « Stock insuffisant : 0 en stock », REF011 toujours à 0 | Accepté |
| US4 | 2 × REF004 (stock 2) | Acceptée, stock 0, alerte | 659,98 €, stock 0, « ATTENTION » | Accepté |
| US4 | 1 × REF004 | 329,99 €, stock 1, alerte | 329,99 €, stock 1, « ATTENTION » | Accepté |
| US4 | Quantité 0 et -2 | Refus clair, stock inchangé | « quantité invalide (0) / (-2) » ; stock resté à 40 (le scénario avait déjà vendu 5 unités, d'où 40 et non 45) | Accepté |
| US4 | 1 000 000 | « Stock insuffisant » | « Stock insuffisant : 40 en stock, 1000000 demandé(s) » | Accepté |
| US4 | REF999 | Produit introuvable | « produit introuvable : REF999 » | Accepté |
| US4 | « ref001 » en minuscules | Trouvé, vente enregistrée | « Vente OK : 19.90 € », stock 39 | Accepté |
| US5 | Alertes après import | REF004, REF011, REF022 | Exactement ces 3 | Accepté |
| US5 | 5 × REF003 | Stock 3, REF003 en alerte | Stock 3, REF003 dans les alertes | Accepté |
| US5 | REF001 après vente | Absent des alertes | Absent | Accepté |
| US6 | Après import | 24, 21 918,48 €, CA 0 | 24, 21918.48 €, CA 0.00 € | Accepté |
| US6 | Après 5 × REF001 | CA 99,50 €, stock 21 818,98 € | Session dédiée : « Valeur du stock : 21818.98 € \| CA : 99.50 € » juste après la vente | Accepté |
| US6 | Après 1 × REF004 | CA 329,99 €, stock 21 588,49 € | 329.99 €, 21588.49 € | Accepté |
| US7 | Import historique | 23 importées, 5 rejetées (lignes 11, 14, 17, 21, 26) | 23 / 5, bonnes lignes et raisons ; 2e import identique, CA non doublé (RG12) | Accepté |
| US7 | Stock intact | Aucune quantité modifiée | Valeur du stock toujours 21 918,48 € | Accepté |
| US7 | CA total et par catégorie | 2 916,39 €, somme = total | 2916.39 € ; somme des 10 catégories = 2 916,39 € ; Écran 776,99, Composant 632,60 | Accepté |
| US7 | Top 5 | 5 produits au plus, classés par quantité | 5 produits : REF016 (25), REF001 (9), REF006 (6), REF005 (5), REF019 (4), du plus vendu au moins vendu | Accepté |
| F10 (bonus) | Export des rapports (choix 11) | Fichiers d'alertes, de CA par catégorie et de top produits, cohérents avec l'écran | 3 fichiers écrits ; alertes = REF011, REF004, REF022 ; CA par catégorie identique à l'écran (somme 2 916,39 €) ; top produits identique au top 5 affiché | Accepté |
| US8 | Supprimer REF001 vendu | Refus avec explication | « suppression refusée : REF001 a déjà 1 vente(s) » | Accepté |
| US8 | Supprimer REF030 | Supprimé, 23 produits | « REF030 supprimé », 23 produits | Accepté |
| US8 | Ajouter REF001 | Refus, référence déjà utilisée | « la référence REF001 existe déjà » | Accepté |
| US8 | Changement de prix | La vente garde 19,90 € | Prix passé à 24,90 €, CA toujours 19,90 € | Accepté |

### Verdict par story

| US | Verdict | Remarque |
|---|---|---|
| US1 | [x] Fait | 7/7 critères acceptés. |
| US2 | [x] Fait | 3/3 critères acceptés. |
| US3 | [x] Fait | 4/4 ; le prix négatif est confirmé par l'équipe, pas visible dans le menu. |
| US4 | [x] Fait | 8/8 ; messages clairs. |
| US5 | [x] Fait | 3/3. |
| US6 | [x] Fait | 3/3 ; le cas 5 × REF001 est désormais vu directement à l'écran. |
| US7 | [x] Fait | 4/4 ; top 5 correct. Le 1er refus du top 5 venait de la mise en forme de la sortie transmise par l'équipe (lignes du classement effacées), pas de l'application : le classement s'affichait bien. |
| US8 | [x] Fait | 4/4 ; l'ajout au clavier respecte RG13 (« ref100 », « ecran », « 7,50 » corrigés). |

### Remarque d'ergonomie (référence vide au choix « Enregistrer une vente »)

- Décision : **non bloquant**. La vente est bien refusée avec « Erreur : référence manquante » et rien n'est enregistré : la règle est respectée.
- À reprendre : **oui, en amélioration de confort (Could)**, pas pour cette livraison. Le vendeur devrait être prévenu dès la référence, sans avoir à saisir la quantité pour rien.
- Même niveau : le message « stock sous le seuil d'alerte » s'affiche aussi quand le stock est égal au seuil (REF003 à 3 pour un seuil de 3). Le comportement est juste (RG6), seule la formulation est à revoir (« au seuil ou en dessous »). Non bloquant.

### Ce qui reste non fait

- F10 filtres avancés : reste **Won't**.
- F10 exports CSV : livrés en bonus (choix 11). **Je change leur statut de Won't à Could réalisé** : recettés et acceptés, les 3 fichiers correspondent aux chiffres de l'écran.
- Amélioration d'ergonomie : contrôle de la référence avant la quantité (Could, prochaine version).

### Verdict de la cliente

- Le socle (US1 à US6) est entièrement accepté : import fiable, ventes contrôlées, alertes et chiffres justes au centime.
- Les bonus US7, US8 et les exports F10 sont acceptés eux aussi.
- J'accepte la livraison, avec une seule reprise de confort demandée : contrôler la référence avant la quantité dans la vente.
