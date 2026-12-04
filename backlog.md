# Backlog TechStock - Équipe Honoré, Elisa, Soufiane

Légende de l'état : `[ ]` à faire, `[~]` partiel, `[x]` fait.

| US | Titre | Utilisateur | Fonctionnalité | Priorité | État |
|---|---|---|---|---|---|
| US1 | Importer les produits | Gérant | F1 | Must | [ ] |
| US2 | Rechercher un produit | Vendeur | F3 | Must | [ ] |
| US3 | Conserver les produits importés | Gérant | F2 | Must | [ ] |
| US4 | Enregistrer une vente | Vendeur | F4 | Must | [ ] |
| US5 | Voir les produits à recommander | Responsable des achats | F5 | Must | [ ] |
| US6 | Consulter les chiffres clés | Gérant | F6 | Must | [ ] |
| US7 | Analyser l'historique des ventes | Gérant | F7, F8 | Should | [ ] |
| US8 | Gérer le catalogue | Gérant | F9 | Could | [ ] |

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
- [ ] Fait

## US2 - Rechercher un produit (Must)
En tant que vendeur, je veux lister les produits et en rechercher un par son nom ou sa catégorie afin de savoir tout de suite s'il est disponible et à quel prix.
Fonctionnalité : F3.
Critères d'acceptation :
- Étant donné les 24 produits importés, quand je demande la liste, alors les 24 produits s'affichent avec référence, nom, catégorie, prix et quantité en stock.
- Étant donné les produits importés, quand je recherche « écran », « ÉCRAN » ou « Écran », alors j'obtiens exactement REF003, REF004 et REF022 dans les trois cas.
- Étant donné les produits importés, quand je recherche un mot qui n'existe pas (ex. « grille-pain »), alors un message indique qu'aucun produit ne correspond.
- [ ] Fait

## US3 - Conserver les produits importés (Must)
En tant que gérant, je veux que les produits valides soient enregistrés durablement afin de les retrouver d'une utilisation à l'autre sans réimporter le fichier.
Fonctionnalité : F2. Règles : RG1, RG2.
Critères d'acceptation :
- Étant donné un import réussi, quand je ferme puis relance l'application, alors les 24 produits sont toujours là.
- Étant donné un premier import, quand je réimporte le même fichier, alors il y a toujours 24 produits (aucun doublon).
- Étant donné le fichier `produits.csv` absent ou renommé, quand je lance l'import, alors un message clair indique que le fichier est introuvable et les 24 produits déjà enregistrés restent intacts.
- Étant donné les produits enregistrés, quand on tente d'enregistrer un produit avec un prix négatif, alors il est refusé.
- [ ] Fait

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
- [ ] Fait

## US5 - Voir les produits à recommander (Must)
En tant que responsable des achats, je veux voir la liste des produits en alerte de stock afin de savoir quoi recommander avant la rupture.
Fonctionnalité : F5. Règle : RG6.
Critères d'acceptation :
- Étant donné les 24 produits juste après l'import, quand j'affiche les alertes, alors exactement 3 produits apparaissent : REF004, REF011 et REF022.
- Étant donné REF003 avec 8 en stock et un seuil de 3, quand je vends 5 unités, alors son stock vaut 3 et REF003 apparaît dans les alertes.
- Étant donné la vente de 5 × REF001 (stock 40, seuil 10), quand j'affiche les alertes, alors REF001 n'apparaît pas.
- [ ] Fait

## US6 - Consulter les chiffres clés (Must)
En tant que gérant, je veux voir le nombre de produits, la valeur du stock et le chiffre d'affaires afin de piloter la boutique avec des chiffres fiables.
Fonctionnalité : F6.
Critères d'acceptation :
- Étant donné les 24 produits juste après l'import et aucune vente, quand j'affiche les statistiques, alors j'obtiens 24 produits, une valeur du stock de 21 918,48 € et un chiffre d'affaires de 0 € (affiché comme 0, pas vide).
- Étant donné la vente de 5 × REF001 juste après l'import, quand j'affiche les statistiques, alors le chiffre d'affaires vaut 99,50 € et la valeur du stock 21 818,98 €.
- Étant donné la vente de 1 × REF004 juste après l'import, quand j'affiche les statistiques, alors le chiffre d'affaires vaut 329,99 € et la valeur du stock 21 588,49 €.
- [ ] Fait

## US7 - Analyser l'historique des ventes (Should)
En tant que gérant, je veux importer l'historique des ventes du mois et voir le chiffre d'affaires par catégorie et le top 5 des produits afin de savoir ce qui se vend le mieux.
Fonctionnalités : F7, F8. Règles : RG8, RG9.
Critères d'acceptation :
- Étant donné le fichier `ventes.csv` du client (28 lignes), quand je l'importe, alors 23 ventes sont importées et 5 rejetées avec leur ligne et leur raison (ligne 11 REF999 inconnu, ligne 14 date invalide, ligne 17 quantité « deux », ligne 21 quantité 0, ligne 26 REF008 inconnu).
- Étant donné le stock juste après l'import des produits, quand j'importe l'historique, alors aucune quantité en stock ne change.
- Étant donné l'historique importé, quand j'affiche les statistiques, alors le CA total vaut 2 916,39 € et la somme des CA par catégorie est égale à ce total (ex. Écran 776,99 €, Composant 632,60 €).
- Étant donné l'historique importé, quand j'affiche le top 5, alors 5 produits au plus s'affichent, classés par quantité vendue, de la plus grande à la plus petite.
- [ ] Fait

## US8 - Gérer le catalogue (Could)
En tant que gérant, je veux ajouter un produit, modifier son prix ou le supprimer afin de garder le catalogue à jour sans repasser par le tableur.
Fonctionnalité : F9. Règles : RG1, RG2, RG7, RG10.
Critères d'acceptation :
- Étant donné REF001 déjà vendu, quand je demande sa suppression, alors elle est refusée avec un message expliquant que le produit a un historique de ventes.
- Étant donné REF030 jamais vendu, quand je demande sa suppression, alors il est supprimé et il reste 23 produits.
- Étant donné que REF001 existe, quand j'ajoute un nouveau produit avec la référence REF001, alors l'ajout est refusé (référence déjà utilisée).
- Étant donné une vente de REF001 à 19,90 €, quand je change ensuite son prix, alors la vente déjà enregistrée garde son prix de 19,90 €.
- [ ] Fait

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
