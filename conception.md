# Conception TechStock

Document de conception de l'étape 2, rédigé par le Tech Lead (Sam) à partir des docstrings du kit,
du support (sections 1.6, 2.6, 3.5) et du backlog validé (`backlog.md`, socle = US1 à US6).
Il sert de plan pour tout le développement. Si une docstring du kit contredit le support, la docstring gagne.

## 1. Rôle de chaque fichier

```
                main.py                PRÉSENTATION  (menu, saisies, affichage)
                   |
                metier.py              MÉTIER        (RG1 à RG10, commit / rollback)
          /        |          \
csv_service.py  validation.py  database.py           DONNÉES
     |                              |
data/*.csv, exports/   config.py    techstock.db (créée par schema.sql)
```

| Fichier | Rôle (une phrase) | Il ne doit PAS |
|---|---|---|
| `config.py` | Regroupe les constantes : chemins, séparateur `;`, colonnes attendues, valeurs par défaut (seuil 5, « Inconnu »), dictionnaire `CATEGORIES`. | contenir de logique (on ne complète que `CATEGORIES`). |
| `csv_service.py` | Lit un CSV en liste de dictionnaires (`lire_csv`) et écrit une liste de dictionnaires en CSV (`ecrire_csv`). | connaître une règle métier (il ne sait pas ce qu'est un prix valide). |
| `validation.py` | Nettoie et convertit une ligne brute en dictionnaire propre et typé, ou lève `ErreurValidation` avec une raison lisible. | lire un fichier ni accéder à la base. |
| `database.py` | Ouvre la connexion SQLite (`foreign_keys = ON`) et expose une fonction par requête SQL paramétrée `?`. | faire `commit()`, ni décider si une vente est autorisée. |
| `metier.py` | Applique RG1 à RG10 et orchestre CSV → validation → base ; seul endroit où l'on fait `commit()` / `rollback()`. | faire `print()` ni `input()` (il retourne un résultat ou lève `ErreurMetier`). |
| `main.py` | Affiche le menu, lit les saisies, appelle `metier` (et les lectures de `database`), affiche résultats et erreurs sans jamais planter. | contenir du SQL ni une règle de gestion. |
| `schema.sql` | Script de création des tables `produits` et `ventes` avec leurs contraintes, exécuté par `initialiser_base`. | contenir des données. |
| `tests/` | Tests pytest sur une base `:memory:` et un dossier d'exports temporaire (`conftest.py`). | dépendre de la vraie base `techstock.db`. |

## 2. Règles de gestion → fonction → fichier

Les noms sont ceux des squelettes du kit. « Filet SQL » = contrainte de `schema.sql` (étape 5) qui
défend la même règle au niveau de la base, en second rempart.

| Règle | Fonction(s) principale(s) | Fichier | Comment elle est appliquée |
|---|---|---|---|
| RG1 référence unique | `importer_produits` (+ bonus `ajouter_produit`) | `metier.py` | `set` des références déjà vues pendant l'import : la 2e occurrence (ligne 18, REF005) part dans les rejets. Bonus : `ajouter_produit` vérifie avec `trouver_par_reference`. **Filet SQL** : `reference TEXT NOT NULL UNIQUE`. |
| RG2 prix ≥ 0, quantité entier ≥ 0 | `convertir_prix`, `convertir_entier` (appelées par `valider_produit`) ; bonus `changer_prix` | `validation.py` (+ `metier.py`) | Conversion `"7,50"` → 7.5, refus du vide, de `abc`, du négatif, de `nan` / `inf` (`math.isfinite`) ; `convertir_entier(..., minimum=0)` pour la quantité. **Filet SQL** : `CHECK (prix >= 0)`, `CHECK (quantite >= 0)`. |
| RG3 seuil absent → 5, fournisseur absent → « Inconnu » | `valider_produit` (via `convertir_entier(valeur, "seuil_alerte", defaut=config.SEUIL_ALERTE_DEFAUT)`) | `validation.py` | Valeurs par défaut lues dans `config.py` (REF028 → 5, REF030 → « Inconnu »). **Filet SQL** : `seuil_alerte ... DEFAULT 5`. |
| RG4 vente : 0 < quantité ≤ stock | `enregistrer_vente` | `metier.py` | Contrôles dans l'ordre : quantité > 0, produit existant (`trouver_par_reference`), stock suffisant, sinon `ErreurMetier`. **Filet SQL** : `CHECK (quantite > 0)` sur `ventes`, et `CHECK (quantite >= 0)` sur `produits` qui empêche un stock négatif. |
| RG5 une vente diminue le stock | `enregistrer_vente` → `modifier_quantite` | `metier.py` → `database.py` | Nouveau stock = stock − quantité, écrit par `modifier_quantite` dans la même transaction que `inserer_vente`, puis un seul `commit()`. |
| RG6 alerte si `quantite <= seuil_alerte` | `produits_en_alerte` ; `enregistrer_vente` (booléen `alerte` retourné) ; `statistiques` (clé `alertes`) | `database.py`, `metier.py` | `WHERE quantite <= seuil_alerte` trié par stock croissant ; après une vente, `alerte = nouveau_stock <= seuil_alerte`. |
| RG7 (bonus) pas de suppression d'un produit vendu | `metier.supprimer_produit` (avec `database.compter_ventes_produit` puis `database.supprimer_produit`) | `metier.py`, `database.py` | Si le nombre de ventes > 0 → `ErreurMetier`. **Filet SQL** : `FOREIGN KEY (produit_id) REFERENCES produits(id)` + `PRAGMA foreign_keys = ON` refuse la suppression d'un produit référencé. |
| RG8 lignes invalides → fichier de rejets avec raison | `importer_produits` (+ bonus `importer_ventes`) avec `valider_produit` / `valider_vente` et `csv_service.ecrire_csv` | `metier.py`, `validation.py`, `csv_service.py` | `try / except ErreurValidation` par ligne : la ligne est ajoutée aux rejets avec `ligne` (numéro dans le fichier, en-tête = 1) et `erreur` ; `exports/rejets_produits.csv` toujours réécrit, même vide. |
| RG9 (bonus) ventes historiques sans impact sur le stock | `importer_ventes` | `metier.py` | Appelle uniquement `inserer_vente`, jamais `modifier_quantite`. |
| RG10 prix figé dans la vente | `enregistrer_vente` → `inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire)` | `metier.py` → `database.py` | `prix_unitaire` = prix du produit lu au moment de la vente, recopié dans `ventes` ; un `changer_prix` ultérieur ne modifie pas les ventes passées. **Filet SQL** : `prix_unitaire REAL NOT NULL`. |

## 3. Parcours d'une ligne CSV jusqu'à la base

Chaîne d'appels (choix 1 du menu) :

```
main.main()  (choix "1")
  └─ metier.reinitialiser_et_importer(connexion)
       ├─ metier.lire_csv_verifie(CSV_PRODUITS, COLONNES_PRODUITS)   <- AVANT de vider : fichier absent
       │     └─ csv_service.lire_csv(chemin)                             ou mal formé => base intacte
       ├─ database.vider_tables(connexion)        (ventes puis produits, à cause de la clé étrangère)
       └─ metier.importer_produits(connexion)
             pour chaque ligne (numéro = index + 2, l'en-tête étant la ligne 1) :
               validation.valider_produit(ligne)
                 ├─ nettoyer_texte, convertir_prix, convertir_entier, normaliser_categorie
                 └─ ErreurValidation ? ──oui──> liste des rejets (ligne + colonnes + erreur)
               référence déjà dans le set ? ──oui──> rejets ("référence en double")
               sinon : set.add(reference) ; database.inserer_produit(connexion, produit)
             csv_service.ecrire_csv(EXPORT_DIR / "rejets_produits.csv", rejets, colonnes)
             connexion.commit()   <- UN SEUL commit, à la fin de importer_produits
       en cas d'exception : connexion.rollback()  (dans reinitialiser_et_importer)
  └─ main affiche le bilan : 24 importés / 8 rejetés
```

Le commit est dans `importer_produits` (docstring du kit), et pourtant « vider + importer » reste une
seule transaction : avec `sqlite3`, le `DELETE` de `vider_tables` ouvre une transaction implicite qui ne
se termine qu'au `commit()` de fin de `importer_produits` ; si une exception survient avant,
`reinitialiser_et_importer` fait `rollback()` et la base retrouve son état d'avant.

```
produits.csv ─> lire_csv() ─> valider_produit() ─┬─ OK ─> inserer_produit() ─> commit() (fin de importer_produits) ─> techstock.db
                                                 └─ ErreurValidation ─> exports/rejets_produits.csv
```

Trois cas concrets :

| Cas | Ligne brute | Ce qui se passe | Résultat |
|---|---|---|---|
| Ligne valide | REF001, prix 19.90, quantité 45 | `valider_produit` retourne un dict typé, référence absente du set | `inserer_produit` : 1 ligne dans `produits` |
| Ligne corrigée | REF006, prix « 7,50 », catégorie « cable » | `convertir_prix` remplace la virgule → 7.5 ; `normaliser_categorie` passe par `config.CATEGORIES` → « Câble » | importée, pas rejetée |
| Ligne rejetée | ligne 19, REF017, prix « abc » | `convertir_prix` lève `ErreurValidation` ; `importer_produits` l'attrape | ajoutée à `rejets_produits.csv` avec `ligne=19` et la raison ; rien en base |

## 4. Brouillon des deux tables

Relation : **1 produit → 0..N ventes** (une vente concerne exactement un produit ; un produit peut
n'avoir jamais été vendu).

```
produits (1) ────────────< (0..N) ventes
   id  <──────────────────────── produit_id
```

Table `produits` :

| Colonne | Type | Contraintes | Règle |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | |
| reference | TEXT | NOT NULL, UNIQUE | RG1 |
| nom | TEXT | NOT NULL | |
| categorie | TEXT | NOT NULL | |
| prix | REAL | NOT NULL, CHECK (prix >= 0) | RG2 |
| quantite | INTEGER | NOT NULL, CHECK (quantite >= 0) | RG2 (et filet RG4) |
| seuil_alerte | INTEGER | NOT NULL, DEFAULT 5 (CHECK >= 0 conseillé) | RG3, RG6 |
| fournisseur | TEXT | facultatif (en pratique toujours rempli, « Inconnu » par défaut) | RG3 |

Table `ventes` :

| Colonne | Type | Contraintes | Règle |
|---|---|---|---|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | |
| produit_id | INTEGER | NOT NULL, FOREIGN KEY REFERENCES produits(id) | vente → produit existant, RG7 |
| date_vente | TEXT | NOT NULL, format AAAA-MM-JJ | |
| quantite | INTEGER | NOT NULL, CHECK (quantite > 0) | RG4 |
| prix_unitaire | REAL | NOT NULL (CHECK >= 0 conseillé) | RG10 |

La clé étrangère n'est vérifiée par SQLite que si `PRAGMA foreign_keys = ON` est exécuté à chaque
connexion (dans `get_connexion`). Le `schema.sql` lui-même sera écrit par le développeur à l'étape 5.

## 5. Réponses aux questions de l'étape 2

- **Pourquoi « stock suffisant » est dans `metier.py` et pas dans `database.py` ?** C'est une décision
  métier (RG4) : `database.py` exécute des requêtes sans juger. En la plaçant dans `metier.py`, la règle
  est testable, lisible à un seul endroit et produit un message clair (`ErreurMetier`).
- **Pourquoi `modifier_quantite` et `inserer_vente` ne font pas `commit()` ?** Une vente = deux écritures
  qui doivent réussir ou échouer ensemble. Si chacune validait seule, une panne entre les deux laisserait
  une vente sans baisse de stock. `enregistrer_vente` fait un seul `commit()` à la fin, `rollback()` sinon.
- **Pourquoi stocker `prix_unitaire` dans `ventes` ?** RG10 : le prix d'un produit peut changer ; le chiffre
  d'affaires passé doit rester celui encaissé. On fige donc le prix au moment de la vente.
- **Quelles contraintes ?** RG1 : `UNIQUE` sur `produits.reference`. Vente → produit existant :
  `FOREIGN KEY (produit_id) REFERENCES produits(id)` avec `PRAGMA foreign_keys = ON`.

## 6. Points d'attention / questions

1. **Référence saisie en minuscules (US4, « ref001 »)** : la docstring de `enregistrer_vente` ne précise pas
   la normalisation, et `trouver_par_reference` fait une simple recherche. Proposition technique : faire
   `strip().upper()` dans `enregistrer_vente` avant `trouver_par_reference` (le métier normalise, la base
   cherche une valeur exacte). Même logique pour `valider_produit` (« reference (majuscules) »).
2. **Date d'une vente du jour** : `enregistrer_vente(connexion, reference, quantite)` n'a pas de paramètre
   date, alors que `inserer_vente` exige `date_vente`. Proposition : la date du jour au format AAAA-MM-JJ
   (`datetime.date.today().isoformat()`) calculée dans `metier.py`. Le libellé exact du refus (« Stock
   insuffisant », backlog US4) est fixé par la PO : le reprendre tel quel.
3. **RG3 doublé entre code et base** : le support (3.5) dit `fournisseur` « facultatif » et `seuil_alerte`
   « 5 par défaut » en SQL, mais la docstring de `valider_produit` impose que ce soit le code qui applique
   les défauts (docstring gagne). Le `DEFAULT 5` reste un filet ; la colonne `fournisseur` peut rester
   nullable mais ne recevra jamais `NULL` depuis l'import. À garder en tête pour le bonus `ajouter_produit`.

## 7. Validation : tableau de décision et cas de test

(étape 4, à compléter par le QA)

## 8. Pseudo-code de enregistrer_vente

(étape 6, à compléter par le développeur)
