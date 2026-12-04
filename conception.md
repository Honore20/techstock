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
| RG7 (bonus) pas de suppression d'un produit vendu | `metier.supprimer_produit` (avec `trouver_par_reference`, `database.compter_ventes_produit` puis `database.supprimer_produit`) | `metier.py`, `database.py` | Si le nombre de ventes > 0 → `ErreurMetier`. **Filet SQL** : `FOREIGN KEY (produit_id) REFERENCES produits(id)` + `PRAGMA foreign_keys = ON` refuse la suppression d'un produit référencé. |
| RG8 lignes invalides → fichier de rejets avec raison | `importer_produits` (+ bonus `importer_ventes`) avec `valider_produit` / `valider_vente` et `csv_service.ecrire_csv` | `metier.py`, `validation.py`, `csv_service.py` | `try / except ErreurValidation` par ligne : la ligne est ajoutée aux rejets avec `ligne` (numéro dans le fichier, en-tête = 1) et `erreur` ; `exports/rejets_produits.csv` toujours réécrit, même vide. |
| RG9 (bonus) ventes historiques sans impact sur le stock | `importer_ventes` → `_importer_lignes_ventes` → `database.inserer_vente_historique` | `metier.py` → `database.py` | Appelle uniquement `inserer_vente_historique`, jamais `modifier_quantite`. |
| RG10 prix figé dans la vente | `enregistrer_vente` → `inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire)` | `metier.py` → `database.py` | `prix_unitaire` = prix du produit lu au moment de la vente, recopié dans `ventes` ; un `changer_prix` ultérieur ne modifie pas les ventes passées. **Filet SQL** : `prix_unitaire REAL NOT NULL`. |
| RG11 (PO, bonus) vente historique au prix actuel | `importer_ventes` → `_importer_lignes_ventes` | `metier.py` | `ventes.csv` n'a pas de prix : `prix_unitaire = produit["prix"]` (produit trouvé par `_preparer_vente` / `trouver_par_reference`). |
| RG12 (PO, bonus) réimport des ventes = remplacement de l'historique, comptoir intact | `importer_ventes` → `database.supprimer_ventes_historiques`, `database.inserer_vente_historique` | `metier.py` → `database.py` | `lire_csv_verifie` d'abord, puis DELETE `WHERE origine = 'historique'`, insertions, rejets, un seul `commit()`, `rollback()` + `raise` sinon. `enregistrer_vente` garde `inserer_vente` (origine `'comptoir'` par défaut). **Filet SQL** : colonne `ventes.origine` avec `CHECK`. 2 imports → 23 ventes historiques, 2 916,39 €. |
| RG13 (PO, bonus) `ajouter_produit` = mêmes règles que l'import | `ajouter_produit` (avec `valider_produit` + `database.trouver_par_reference`) | `metier.py` | `valider_produit` applique RG2 / RG3 / catégories ; référence déjà en base → `ErreurMetier` (RG1) ; puis `inserer_produit` et `commit()`. |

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
| origine | TEXT | NOT NULL, DEFAULT 'comptoir', CHECK (origine IN ('comptoir', 'historique')) | RG12 |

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
4. **Base créée avant l'ajout de la colonne `origine` (RG12)** : supprimer `techstock.db`, qui sera
   recréée au lancement (`CREATE TABLE IF NOT EXISTS` ne migre pas une table existante).

## 7. Validation : tableau de décision et cas de test

Section rédigée par la QA (Jordan) à l'étape 4, à partir des docstrings de `validation.py` et `metier.py`,
de `config.py` et de `data/produits.csv`. Principe (RG8) : on **corrige** quand la correction est
certaine et sans perte d'information, on **rejette** sinon, avec une raison lisible par le gérant.
Les identifiants `VAL-xx` seront repris (ou rattachés aux identifiants DON / FON / CSV de la partie 7)
dans la suite pytest de l'étape 9.

### 7.1 Tableau de décision

| Valeur rencontrée | Corriger ou rejeter ? | Comment / pourquoi (règle, fonction du kit) |
|---|---|---|
| `  Webcam HD 1080p  ` (espaces autour du nom, REF010) | Corriger | `nettoyer_texte` retire les espaces superflus → `Webcam HD 1080p`. Le sens du nom ne change pas. |
| `7,50` (virgule décimale, REF006) | Corriger | `convertir_prix` remplace `,` par `.` avant `float()` → 7.5 (RG2, exemple de la docstring). |
| prix vide (REF008, ligne 9) | Rejeter | On ne peut pas deviner un prix : `convertir_prix("")` lève `ErreurValidation("prix manquant")` (docstring), RG2 + RG8. |
| prix `abc` (REF017, ligne 19) | Rejeter | `float("abc")` lève `ValueError`, transformée par `convertir_prix` en `ErreurValidation` (« prix non numérique »), RG2. |
| prix `-59.00` (REF025, ligne 27) | Rejeter | Prix négatif interdit (RG2) : `convertir_prix` lève `ErreurValidation`. Corriger en 59.00 serait une supposition. |
| quantité `-4` (REF009, ligne 10) | Rejeter | RG2 quantité entier ≥ 0 : `convertir_entier(valeur, "quantite", minimum=0)` lève `ErreurValidation`. |
| catégorie `cable` (REF006) ; idem `audio` (REF012), `ecran` | Corriger | `normaliser_categorie` compare sans accents ni casse grâce à `validation.sans_accents` (NFD + retrait des accents + minuscules) avec les clés de `config.CATEGORIES` → `Câble`, `Audio`, `Écran`. La correspondance est sûre car listée dans la config. |
| seuil d'alerte vide (REF028) | Corriger (valeur par défaut) | RG3 : `convertir_entier(valeur, "seuil_alerte", defaut=config.SEUIL_ALERTE_DEFAUT)` → 5. |
| fournisseur vide (REF030) | Corriger (valeur par défaut) | RG3 : dans `valider_produit`, `nettoyer_texte(...)` vide → `config.FOURNISSEUR_DEFAUT` = `Inconnu`. |
| référence déjà vue (REF005, ligne 18) | Rejeter la 2e occurrence | RG1 : `importer_produits` garde un `set` des références acceptées ; la 1re occurrence est importée, la 2e part dans les rejets (« référence en double »). Ce n'est pas `valider_produit` (une ligne seule ne connaît pas les autres). |
| ligne avec 4 colonnes au lieu de 7 (REF031, ligne 33) | Rejeter | `csv.DictReader` met `None` (et non `""`) dans les colonnes manquantes (vérifié à l'étape 3). Premier contrôle de `valider_produit` : la fonction privée `validation._verifier_ligne_complete` lève `ErreurValidation(« ligne incomplète : 4 colonnes au lieu de 7 (manquantes : quantite, seuil_alerte, fournisseur) »)` dès qu'une colonne attendue vaut `None`. Docstring de `valider_produit` : « une ligne incomplète contient des valeurs None ». |
| prix `nan` / `inf` (piège du support) | Rejeter | `float("nan")` et `float("inf")` ne lèvent pas d'erreur ; `convertir_prix` doit tester `math.isfinite(prix)` et lever `ErreurValidation` (docstring). Aucun cas dans le fichier, mais testé en unitaire. |
| référence vide (Onduleur, ligne 28) | Rejeter | Sans référence, le produit n'est pas identifiable (RG1) : `valider_produit` lève `ErreurValidation("référence manquante")`. |
| nom vide (REF013, ligne 14) | Rejeter | `valider_produit` lève `ErreurValidation("nom manquant")`. |
| colonne `prix` absente de l'en-tête | Rejeter le fichier entier | `lire_csv_verifie` lève `ErreurMetier` en nommant la colonne manquante ; on n'importe rien (base intacte). |

### 7.2 Résultat attendu de l'import de `data/produits.csv`

Vérifié par la QA avec un script Python en lecture seule (`csv.DictReader`, `encoding="utf-8"`,
`enumerate(lignes, start=2)`) : **32 lignes de données, 24 valides, 8 rejets**.

Rejets attendus dans `exports/rejets_produits.csv` (numéro de ligne du fichier, en-tête = ligne 1) :

| Ligne | Référence | Raison attendue | Fonction qui rejette |
|---|---|---|---|
| 9 | REF008 | prix manquant | `convertir_prix` |
| 10 | REF009 | quantité négative (-4) | `convertir_entier` |
| 14 | REF013 | nom manquant | `valider_produit` |
| 18 | REF005 | référence en double (2e occurrence) | `importer_produits` (set) |
| 19 | REF017 | prix non numérique (`abc`) | `convertir_prix` |
| 27 | REF025 | prix négatif (-59.00) | `convertir_prix` |
| 28 | (vide) | référence manquante (Onduleur 1000 VA) | `valider_produit` |
| 33 | REF031 | ligne incomplète : 4 colonnes au lieu de 7 (manquantes : quantite, seuil_alerte, fournisseur) | `_verifier_ligne_complete` via `valider_produit` |

Corrections attendues (lignes importées, pas rejetées) :

| Référence | Valeur brute | Valeur attendue après validation |
|---|---|---|
| REF006 | prix `7,50`, catégorie `cable` | prix 7.5, catégorie `Câble` |
| REF010 | nom `  Webcam HD 1080p  ` | `Webcam HD 1080p` |
| REF012 | catégorie `audio` | `Audio` |
| REF028 | seuil vide | seuil 5 |
| REF030 | fournisseur vide | `Inconnu` |

Catégories rencontrées : Périphérique, Écran, Câble, Stockage, Audio, Réseau, Composant, Accessoire,
Impression, Énergie, plus les variantes `cable`, `audio` et `ecran` (cette dernière sur la ligne 33,
rejetée pour une autre raison). `config.CATEGORIES` doit aussi contenir les variantes sans accent des
catégories accentuées (`peripherique`, `reseau`, `energie`, `ecran`, `cable`).

### 7.3 Cas de test unitaires

Notation : « Erreur » = lève `ErreurValidation` (le message doit être compréhensible). Les cas marqués
**limite** sont des cas aux bornes ou des pièges.

`nettoyer_texte`

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-01 | `None` ne plante pas (**limite**) | `None` | `""` |
| VAL-02 | espaces autour supprimés | `"  Webcam HD 1080p  "` | `"Webcam HD 1080p"` |
| VAL-03 | chaîne d'espaces seulement (**limite**) | `"   "` | `""` |
| VAL-04 | espaces internes gardés (décision D1) | `"  Webcam   HD  "` | `"Webcam   HD"` |

`convertir_prix` (RG2)

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-10 | prix nominal | `"19.90"` | `19.9` |
| VAL-11 | virgule décimale corrigée | `"7,50"` | `7.5` |
| VAL-12 | espaces autour | `" 12.5 "` | `12.5` |
| VAL-13 | prix nul accepté, borne RG2 (**limite**) | `"0"` | `0.0` |
| VAL-14 | arrondi au centime (**limite**) | `"19.999"` | `20.0` |
| VAL-15 | prix vide | `""` | Erreur « prix manquant » |
| VAL-16 | `None` (colonne absente) (**limite**) | `None` | Erreur « prix manquant » (pas de `AttributeError`) |
| VAL-17 | texte non numérique | `"abc"` | Erreur |
| VAL-18 | prix négatif | `"-59"` et `"-59.00"` | Erreur |
| VAL-19 | piège `nan` (**limite**) | `"nan"` (et `"NaN"`) | Erreur |
| VAL-20 | piège `inf` (**limite**) | `"inf"` et `"-inf"` | Erreur |

`convertir_entier(valeur, champ, defaut=None, minimum=0)` (RG2, RG3)

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-30 | entier nominal | `("45", "quantite")` | `45` |
| VAL-31 | borne minimum incluse (**limite**) | `("0", "quantite")` | `0` |
| VAL-32 | sous le minimum | `("-4", "quantite")` | Erreur, message contenant `quantite` |
| VAL-33 | vide avec défaut (RG3) | `("", "seuil_alerte", defaut=5)` | `5` |
| VAL-34 | vide sans défaut | `("", "quantite")` | Erreur (valeur manquante) |
| VAL-35 | `None` sans défaut (ligne incomplète) (**limite**) | `(None, "quantite")` | Erreur, pas de `TypeError` / `AttributeError` |
| VAL-36 | texte non entier | `("abc", "quantite")` et `("2.5", "quantite")` | Erreur |
| VAL-37 | minimum paramétré (servira aux ventes) (**limite**) | `("0", "quantite", minimum=1)` | Erreur |
| VAL-38 | espaces autour | `(" 7 ", "quantite")` | `7` |

`normaliser_categorie`

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-40 | variante sans accent + espaces | `" ecran "` | `"Écran"` |
| VAL-41 | variante minuscule sans accent | `"cable"` | `"Câble"` |
| VAL-42 | casse différente | `"AUDIO"` | `"Audio"` |
| VAL-46 | casse et accents mélangés (`sans_accents`) | `"ÉCRAN"`, `"Ecran"`, `"RESEAU"` | `"Écran"`, `"Écran"`, `"Réseau"` |
| VAL-47 | `sans_accents` seule | `"  Écran "` | `"ecran"` |
| VAL-43 | forme officielle inchangée | `"Périphérique"` | `"Périphérique"` |
| VAL-44 | catégorie inconnue (docstring : « Catégorie inconnue -> ErreurValidation ») | `"Jouets"` | Erreur |
| VAL-45 | vide / `None` (**limite**) | `""` et `None` | Erreur |

`valider_produit` (ligne = dictionnaire de 7 clés, valeurs `str` ou `None`)

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-50 | ligne valide typée | ligne REF001 (`"19.90"`, `"45"`, …) | dict de 7 clés exactement, `prix` float 19.9, `quantite` int 45, `seuil_alerte` int |
| VAL-51 | corrections cumulées | ligne REF006 (`"7,50"`, `"cable"`) | `prix` 7.5, `categorie` `"Câble"` |
| VAL-52 | référence en majuscules | référence `" ref001 "` | `reference` = `"REF001"` |
| VAL-53 | RG3 seuil | `seuil_alerte` = `""` | `seuil_alerte` = 5 |
| VAL-54 | RG3 fournisseur | `fournisseur` = `""` | `fournisseur` = `"Inconnu"` |
| VAL-55 | nom vide | `nom` = `""` | Erreur « nom manquant » |
| VAL-56 | référence vide | `reference` = `""` | Erreur « référence manquante » |
| VAL-57 | ligne incomplète (**limite**) | ligne REF031 : `quantite`, `seuil_alerte`, `fournisseur` = `None` | Erreur « ligne incomplète : 4 colonnes au lieu de 7 (manquantes : quantite, seuil_alerte, fournisseur) », levée par `_verifier_ligne_complete`, jamais de `TypeError` / `AttributeError` |
| VAL-59 | ordre des contrôles (décision D2) | référence vide **et** prix `abc` | Erreur « référence manquante » (la référence est contrôlée avant le prix) |
| VAL-58 | nouveau dictionnaire (**limite**) | ligne REF010 avec espaces | ligne d'origine inchangée (`"  Webcam HD 1080p  "`), objet retourné différent |

`metier.lire_csv_verifie` et `metier.importer_produits` (avec `tmp_path` à l'étape 9)

| ID | Objectif | Entrée | Résultat attendu |
|---|---|---|---|
| VAL-60 | colonne manquante | CSV sans colonne `prix` | `ErreurMetier` dont le message contient `prix` |
| VAL-61 | en-tête seul (**limite**) | CSV avec en-tête seulement | 0 produit importé, 0 rejet, `rejets_produits.csv` écrit avec son en-tête |
| VAL-62 | fichier réel | `data/produits.csv` | `(24, rejets)` avec `len(rejets) == 8`, lignes 9, 10, 14, 18, 19, 27, 28, 33 |
| VAL-63 | doublon | 2 lignes valides `REF005` | 1 importée, la 2e rejetée « référence en double » |

### 7.4 Décisions prises (anciennes questions ouvertes)

- **D1 (ex-Q1) – espaces internes** : tranché par la session principale. `nettoyer_texte` fait
  seulement `strip()` : les espaces autour sont retirés, les espaces internes sont gardés
  (`"  Webcam   HD  "` → `"Webcam   HD"`). Cas VAL-02 et VAL-04.
- **D2 (ex-Q2) – ordre des contrôles dans `valider_produit`** : d'abord
  `_verifier_ligne_complete` (une colonne attendue à `None` → « ligne incomplète »), puis référence,
  nom, catégorie, prix, quantité, seuil, fournisseur. Première erreur rencontrée = raison du rejet.
  Cas VAL-57 et VAL-59.
- **Catégories** : `normaliser_categorie` compare sans accents ni casse avec la nouvelle fonction
  `validation.sans_accents`. Cas VAL-40 à VAL-47.

## 8. Pseudo-code de enregistrer_vente

Signature du kit : `enregistrer_vente(connexion, reference, quantite)` → `(montant, nouveau_stock, alerte)`.
Toutes les vérifications sont faites **avant** la première écriture : un refus ne laisse donc rien à annuler.

```
FONCTION enregistrer_vente(connexion, reference, quantite)

    # --- 1. Vérifications sans base (les moins chères d'abord) ---
    reference_propre <- reference nettoyée (strip) puis mise en MAJUSCULES   # « ref001 » -> « REF001 » (§6 point 1)
    SI reference_propre est vide
        LEVER ErreurMetier("référence manquante")
    SI quantite n'est pas un int (bool exclu : True est un int) OU quantite <= 0   # RG4 : 0, -2, 2.5, True refusés
        LEVER ErreurMetier("quantité invalide ({quantite}) : un entier supérieur à 0 est attendu")

    # --- 2. Le produit existe-t-il ? (lecture seule) ---
    produit <- database.trouver_par_reference(connexion, reference_propre)
    SI produit est None                                                       # REF999
        LEVER ErreurMetier("produit introuvable : {reference_propre}")
    # Pourquoi avant le stock : sans produit, il n'y a pas de stock à comparer
    # (produit["quantite"] planterait sur None au lieu d'un message clair).

    # --- 3. Le stock suffit-il ? (RG4) ---
    SI quantite > produit["quantite"]                                         # REF011 (stock 0), 1 000 000
        LEVER ErreurMetier("Stock insuffisant : {stock} en stock, {quantite} demandé(s)")   # commence par le libellé PO (US4)
    # quantite == stock est accepté : le stock tombe à 0 (REF004, 2 sur 2).

    # --- 4. Calculs (en mémoire, rien n'est encore écrit) ---
    prix_unitaire <- produit["prix"]                                          # RG10 : prix actuel, figé dans la vente
    montant       <- arrondi(prix_unitaire × quantite, 2 décimales)           # au centime : 19,90 × 5 = 99,50
    nouveau_stock <- produit["quantite"] - quantite                           # RG5
    date_vente    <- date du jour au format AAAA-MM-JJ                        # calculée ici (§6 point 2)

    # --- 5. Transaction : 2 écritures, 1 seul commit ---
    # La transaction commence implicitement au premier INSERT (sqlite3).
    ESSAYER
        database.inserer_vente(connexion, produit["id"], date_vente, quantite, prix_unitaire)
        database.modifier_quantite(connexion, produit["id"], nouveau_stock)
        connexion.commit()                                                    # fin de la transaction : tout est validé
    SI sqlite3.Error
        connexion.rollback()                    # annule l'INSERT si l'UPDATE a échoué : pas de vente sans baisse de stock
        RELANCER l'erreur                       # main.py l'attrape et affiche un message (docstring : « relancer »)

    # --- 6. Alerte et retour ---
    alerte <- nouveau_stock <= produit["seuil_alerte"]                        # RG6 : <= et non <
    RETOURNER (montant, nouveau_stock, alerte)
```

Pourquoi cet ordre : du moins coûteux au plus coûteux (texte → lecture en base → comparaison), et
**aucune écriture tant qu'un refus est possible**. Ainsi un refus (REF011, REF999, 0, -2, 1 000 000)
laisse la base strictement inchangée sans même avoir besoin de `rollback()`. Le `rollback()` ne sert
qu'au cas rare d'une erreur SQLite entre les deux écritures (ex. `CHECK` violé, base verrouillée).

Valeurs connues après l'import (24 produits) : REF001 prix 19,90, stock 45, seuil 10 (40 > 10 → pas d'alerte) ;
REF004 prix 329,99, stock 2, seuil 3 ; REF011 prix 59,00, stock 0, seuil 5 (lu dans `data/produits.csv`).

| Cas (base fraîchement importée) | Résultat attendu |
|---|---|
| 5 × REF001 | accepté : montant 99,50 €, stock 45 → 40, pas d'alerte, 1 ligne dans `ventes` |
| 1 × REF011 (stock 0) | refus `ErreurMetier` « Stock insuffisant », base inchangée |
| 0 × REF001 | refus `ErreurMetier` (quantité doit être > 0), stock reste 45 |
| -2 × REF001 | refus `ErreurMetier` (quantité doit être > 0), stock reste 45 |
| 1 × REF999 | refus `ErreurMetier` « produit introuvable », base inchangée |
| 1 000 000 × REF001 | refus `ErreurMetier` « Stock insuffisant », stock reste 45 |
| 2 × REF004 (stock 2) | accepté : montant 659,98 €, stock 0, alerte vraie |
| 1 × REF004 (stock 2) | accepté : montant 329,99 €, stock 1, alerte vraie |
| 1 × « ref001 » (minuscules) | REF001 trouvé, vente acceptée (19,90 €, stock 44) |
| référence vide (« » ou espaces) | refus `ErreurMetier` « référence manquante », base inchangée |
| 2.5 ou True × REF001 | refus `ErreurMetier` (entier > 0 attendu), stock reste 45 |

Décisions du Tech Lead (revue du pseudo-code, étape 6) :
- **Q1** : contrôle défensif du type fusionné avec celui de la quantité (`int` exigé, `bool` exclu).
- **Q2** : l'erreur `sqlite3` est relancée telle quelle après `rollback()` ; `main.py` l'attrape.
- Messages construits avec les valeurs réelles ; le refus de stock commence par « Stock insuffisant » (US4).
