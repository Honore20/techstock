# Tickets QA : TechStock (étape 9)

Rédigé par Jordan (agent `testeur-qa`). Un ticket = un test rouge qui révèle un vrai défaut de
l'application (pas une erreur de test). Le développeur corrige, puis QA relance pytest et passe
le ticket à « corrigé » avec le nom du test devenu vert.

Commande : `.venv/Scripts/python.exe -m pytest -v`
- 1er passage : 122 tests, **121 verts, 1 rouge** (QA-01).
- Revérification du 04/12/2026, après la correction de QA-01 : **122 passed in 1.36s**, aucun rouge.

## Tickets

| ID | Titre | Règle | Test concerné | Étapes pour reproduire | Attendu | Obtenu | Cause probable | Gravité | Statut |
|---|---|---|---|---|---|---|---|---|---|
| QA-01 | Un CSV enregistré par Excel (UTF-8 avec BOM) est refusé avec un message trompeur | RG8, CSV-08 (message clair) | `tests/test_csv.py::test_rob01_csv_avec_bom_excel_importe` | 1. Ouvrir `produits.csv` dans Excel, puis « Enregistrer sous » au format « CSV UTF-8 » (même contenu, un BOM `\ufeff` est ajouté en tête). Le test fait la même chose sur une copie dans `tmp_path`. 2. Lancer `metier.importer_produits(connexion, fichier)` (ou le choix 1 du menu). | 24 produits importés, 8 rejets, comme avec le fichier d'origine | `ErreurMetier : colonne(s) manquante(s) dans l'en-tête : reference`, alors que la colonne est bien là ; rien n'est importé | `csv_service.lire_entete` et `lire_csv` ouvrent le fichier avec `encoding="utf-8"` : le BOM reste collé au premier nom de colonne (`"\ufeffreference"`), donc `"reference"` n'est pas trouvé. Piste : `encoding="utf-8-sig"`, qui lit pareil les fichiers sans BOM. | Mineure (pas de plantage ni de perte de données, mais le gérant ne peut pas importer un fichier retouché sous Excel et le message l'oriente mal) | **corrigé** le 04/12/2026 |
| QA-02 | Saisies envoyées par un tube PowerShell 5.1 : la 1re saisie est refusée (BOM en tête de stdin) | Menu (main.py), robustesse des saisies, ROB-03 | `tests/test_menu.py::test_rob03_menu_stdin_avec_bom` | 1. Clone propre du dépôt (commit f3649d5). 2. Sous PowerShell 5.1 : `` "1`n4`nref004`n1`n6`n0`n" \| .venv\Scripts\python.exe main.py ``. Le test envoie à `main.main()` les octets `EF BB BF` + `1\n6\n0\n`, avec `config.DB_PATH` et `config.EXPORT_DIR` dans `tmp_path`. | « Produits : 24 importés, 8 rejetés », « Vente OK : 329.99 €. Stock restant : 1. », « Produits : 24 \| Valeur du stock : 21588.49 € \| CA : 329.99 € \| Alertes : 3 » (comme avec la commande subprocess de la règle 9) | « Choix invalide. », « Erreur : produit introuvable : REF004 », « Produits : 0 \| Valeur du stock : 0.00 € \| CA : 0.00 € \| Alertes : 0 » | PowerShell 5.1 ajoute un BOM UTF-8 en tête du flux ; `main.py` lit stdin en `utf-8`, donc la 1re saisie vaut `"\ufeff1"` et non `"1"`. Piste : `sys.stdin.reconfigure(encoding="utf-8-sig")`. | Mineure (saisie au clavier non concernée ; un script ou une démo par tube l'est) | **corrigé** le 04/12/2026 |

### Correction et revérification de QA-01 (04/12/2026)

- Correction appliquée par le développeur dans `csv_service.py` : `lire_csv` et `lire_entete` ouvrent maintenant le fichier en `utf-8-sig` (constante `ENCODAGE_LECTURE`), qui retire le BOM s'il est présent et lit aussi les fichiers sans BOM. `ecrire_csv` reste en `utf-8` (constante `ENCODAGE_ECRITURE`).
- Preuve : `tests/test_csv.py::test_rob01_csv_avec_bom_excel_importe PASSED` ; suite complète : `122 passed in 1.36s`, aucune régression.
- Contrôle des exports : les 4 fichiers écrits (`rejets_produits.csv`, `alertes_stock.csv`, `ca_par_categorie.csv`, `top_produits.csv`) ne commencent pas par les octets du BOM `EF BB BF` (vérifié par un script, dans un dossier temporaire).

### Correction et revérification de QA-02 (04/12/2026)

- Reproduction automatique : `tests/test_menu.py::test_rob03_menu_stdin_avec_bom` (sous-processus, base et exports dans `tmp_path`, la vraie `techstock.db` n'est pas utilisée).
- Le test **échoue** sur le code du commit f3649d5 (worktree temporaire hors du projet) : `1 failed` (`AssertionError`, « Choix invalide » présent).
- Correction du développeur dans `main.py` : `sys.stdin.reconfigure(encoding="utf-8-sig")`, qui retire le BOM s'il est présent et lit pareil un flux sans BOM.
- Preuve : `tests/test_menu.py::test_rob03_menu_stdin_avec_bom PASSED` ; suite complète : `123 passed in 1.51s`, aucune régression.
- revérifié : PowerShell 5.1 → 24 importés, Vente OK 329.99 €, Valeur du stock 21588.49 €

## Tests de mutation (RG6)

Le code a été modifié temporairement, pytest relancé, puis le fichier restauré avec `git checkout -- <fichier>`.
`git diff metier.py` et `git diff database.py` sont vides après restauration.

| Mutation | Tests passés au rouge (en plus de QA-01, déjà rouge) |
|---|---|
| `metier.est_en_alerte` : `quantite <= seuil_alerte` remplacé par `<` | `test_techstock.py::test_alerte_quantite_egale_seuil` (LIM-03, via `enregistrer_vente` 5 x REF003) |
| `database.produits_en_alerte` : SQL `quantite <= seuil_alerte` remplacé par `<` | `test_metier.py::test_lim03_alerte_sql_quantite_egale_seuil` (LIM-03, via la requête SQL) |

## Tests de robustesse tentés et trouvés conformes (pas de ticket)

- Injection `' OR '1'='1` dans la recherche, la référence et la vente : aucun résultat, aucune erreur (BDD-08).
- Référence avec espaces et minuscules (`"  Ref001 "`, `"ref001"`) : produit trouvé (LIM-05).
- Quantité 1 000 000, 0, -2, 2.5, `"5"` (texte), `True` : refus, base inchangée (LIM-01, LIM-02, LIM-08).
- Prix 0 accepté (LIM-04) ; prix `nan`, `NaN`, `inf`, `-inf`, `Infinity`, `1e400`, `None`, `"   "` refusés (DON-18).
- Seuil négatif `-1` refusé ; catégories `ÉCRAN`, `RESEAU`, `energie` normalisées ; `Jouets`, `Ecrans` refusées.
- Doublon écrit en minuscules (`ref001` après `REF001`) détecté.
- Erreur SQL simulée entre l'INSERT de la vente et l'UPDATE du stock : rollback, ni vente ni baisse de stock (ROB-02).
- Réimport avec CSV absent ou sans colonne `prix` : produits et ventes conservés (BDD-10).
- Base vide : CA et valeur du stock valent 0, pas `None` (LIM-07).
- Persistance dans une base fichier (`tmp_path`) après fermeture / réouverture (BDD-09).

Observations sans ticket (comportement accepté, à trancher par la PO si besoin) :
- `convertir_prix` accepte `"1e3"` (1000.0), `"1_000"` et `"-0"` (stocké `-0.0`), car `float()` les accepte.
- `metier.importer_produits` appelé seul sur une base déjà remplie lève `IntegrityError` sans rollback.
  Le menu n'est pas concerné : il passe par `reinitialiser_et_importer`, qui vide la base puis annule tout en cas d'erreur.
