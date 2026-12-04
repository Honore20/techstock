# TechStock – Gestion de stock et de ventes

Projet Back-End Python, TD EPSI Toulouse BAC+3 (M. Makhlouf), 2026 / 2027.

## Équipe

- Honoré AVEKOR – chef de projet technique (pilotage des agents Claude Code, vérification des checkpoints, Git / GitHub), référent `metier.py`, `database.py`, `schema.sql`
- Elisa JARD – Product Owner de l'équipe (backlog, règles de gestion, recette), référente `validation.py` et `csv_service.py`
- Soufiane Rafiq – responsable qualité (tests pytest, mutation, tickets QA-01 et QA-02), référent `main.py` et `tests/`

## Présentation

TechStock est une application en ligne de commande destinée au gestionnaire d'une petite boutique de
matériel informatique. Elle importe un catalogue `produits.csv` souvent mal saisi (prix « 7,50 »,
catégories sans accent, doublons, lignes incomplètes), corrige ce qui peut l'être, rejette le reste
avec la raison dans un fichier, puis stocke les produits dans une base SQLite. Elle enregistre les
ventes en contrôlant le stock, signale les produits à réapprovisionner et calcule le chiffre d'affaires
et la valeur du stock.

## Fonctionnalités

Socle (tout est fait) :

- [x] Import et validation de `produits.csv` (avec fichier de rejets)
- [x] Stockage des produits dans SQLite
- [x] Liste et recherche de produits (insensible à la casse et aux accents)
- [x] Enregistrement d'une vente (contrôle du stock)
- [x] Alertes de stock
- [x] Statistiques : CA total et valeur du stock
- [x] Menu en ligne de commande et tests pytest

Bonus réalisés :

- [x] Étape 6 : import de l'historique `ventes.csv` (avec rejets), ajout d'un produit, modification du prix, suppression d'un produit jamais vendu
- [x] Étape 7 : CA par catégorie, top 5 des produits vendus, export des rapports en CSV
- [ ] Étape 3 : `explorer.py` **non fait**

Limites connues :

- Pas de migration automatique du schéma : une ancienne `techstock.db` doit être supprimée à la main (voir Lancement).
- Le menu (`main.py`) n'est couvert par pytest que partiellement : seul `tests/test_menu.py` le lance (entrée avec BOM, QA-02) ; le reste a été testé à la main (saisies invalides, enchaînement complet).
- Dans les exports CSV, les montants sont écrits `632.6` et non `632.60` (la valeur est juste, seul le format diffère).

## Installation

Prérequis : Python 3.10 ou plus et Git. Aucune dépendance autre que `pytest`.

### Windows (PowerShell)

```powershell
git clone https://github.com/Honore20/techstock.git
cd techstock
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`py -m venv .venv` peut être remplacé par `python -m venv .venv` ; si `python` ouvre le Microsoft Store, utiliser `py`.

Variante avec activation du venv (on peut ensuite taper `python` et `pip` directement) :

```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

Si PowerShell refuse l'activation (« l'exécution de scripts est désactivée »), lancer une fois
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis réessayer.

### macOS / Linux

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
```

(Ensuite, remplacer `.venv\Scripts\python.exe` par `.venv/bin/python` dans les commandes ci-dessous.)

## Lancement

```powershell
.venv\Scripts\python.exe main.py
```

La base `techstock.db` se crée toute seule au lancement (`schema.sql`). **Faire le choix 1 en premier** :
il remplit la base à partir de `data/produits.csv`.

```
1. Importer le CSV des produits (réinitialise la base)
2. Lister les produits
3. Rechercher un produit
4. Enregistrer une vente
5. Alertes de stock
6. Statistiques
7. Importer l'historique des ventes
8. Ajouter un produit
9. Modifier le prix d'un produit
10. Supprimer un produit
11. Exporter les rapports (CSV)
0. Quitter
```

Exemple de session courte (import → vente de 1 × ref004 → statistiques) :

```
Votre choix : 1
Produits : 24 importés, 8 rejetés. -> détail dans exports/rejets_produits.csv
Votre choix : 4
Référence du produit : ref004
Quantité vendue : 1
Vente OK : 329.99 €. Stock restant : 1.
ATTENTION : stock sous le seuil d'alerte !
Votre choix : 6
Produits : 24 | Valeur du stock : 21588.49 € | CA : 329.99 € | Alertes : 3
```

Après une mise à jour du schéma (ajout de la colonne `ventes.origine`, RG12), **supprimer l'ancienne
`techstock.db`** : `CREATE TABLE IF NOT EXISTS` ne modifie pas une table déjà existante. Elle sera
recréée au lancement suivant (voir `conception.md` §6).

## Tests

```powershell
.venv\Scripts\python.exe -m pytest -v
```

Résultat attendu : `123 passed`.

| Fichier | Thème |
|---|---|
| `tests/test_csv.py` | lecture / écriture CSV, fichier absent, accents, BOM (CSV-01 à CSV-08, ROB-01) |
| `tests/test_validation.py` | nettoyage et conversion d'une ligne, prix / quantités invalides (DON-xx, FON-01 à FON-04) |
| `tests/test_base.py` | schéma SQLite, contraintes, requêtes, rollback d'une vente (BDD-xx) |
| `tests/test_metier.py` | ventes, stock, alertes, statistiques, cas limites (MET-xx, LIM-01 à LIM-08) |
| `tests/test_bonus.py` | historique des ventes, ajout, prix, suppression, CA par catégorie, top 5, exports (RG9, RG12, RG13) |
| `tests/test_techstock.py` | exemples et tests fournis par le kit |
| `tests/test_menu.py` | menu lancé par `subprocess` avec un BOM sur l'entrée (QA-02, ROB-03) |

`tests/conftest.py` (fourni par le kit, non modifié) donne à chaque test une base `:memory:` neuve et
redirige les exports vers un dossier temporaire : les tests ne touchent ni `techstock.db` ni `exports/`.

Test de mutation : remplacer `<=` par `<` dans `metier.est_en_alerte` fait échouer 1 test
(`test_alerte_quantite_egale_seuil`) ; la même mutation dans le SQL de `database.produits_en_alerte`
fait échouer 1 test (`test_lim03_alerte_sql_quantite_egale_seuil`). Le code a été restauré ensuite.

## Architecture

```
techstock/
├── config.py          constantes : chemins, séparateur, colonnes, défauts, CATEGORIES
├── csv_service.py     lire / écrire des CSV, aucune règle métier
├── validation.py      nettoyer et valider une ligne (ErreurValidation), ni disque ni base
├── database.py        connexion SQLite, une fonction = une requête paramétrée ?, jamais de commit()
├── metier.py          règles RG1 à RG13, orchestration, commit() / rollback(), ni print ni input
├── main.py            menu, saisies, affichage, ni SQL ni règle de gestion
├── schema.sql         création des tables produits et ventes
├── data/              produits.csv, ventes.csv (jamais modifiés)
├── exports/           rejets et rapports générés
└── tests/             conftest.py + 7 fichiers de tests
```

Parcours d'une ligne CSV (choix 1) :

```
produits.csv ─> lire_csv() ─> valider_produit() ─┬─ OK ─> inserer_produit() ─> commit() ─> techstock.db
                                                 └─ ErreurValidation ─> exports/rejets_produits.csv
```

Le fichier est lu et vérifié **avant** de vider la base : un CSV absent laisse les produits en place.
Un seul `commit()` à la fin de `importer_produits`, `rollback()` en cas d'erreur.

## Base de données

```
produits (1) ────────< (0..N) ventes
```

| Table | Colonnes et contraintes |
|---|---|
| `produits` | `id` INTEGER PK AUTOINCREMENT ; `reference` TEXT NOT NULL **UNIQUE** ; `nom`, `categorie` TEXT NOT NULL ; `prix` REAL NOT NULL CHECK (≥ 0) ; `quantite` INTEGER NOT NULL CHECK (≥ 0) ; `seuil_alerte` INTEGER NOT NULL DEFAULT 5 CHECK (≥ 0) ; `fournisseur` TEXT |
| `ventes` | `id` INTEGER PK AUTOINCREMENT ; `produit_id` INTEGER NOT NULL **REFERENCES produits(id)** ; `date_vente` TEXT NOT NULL (AAAA-MM-JJ) ; `quantite` INTEGER NOT NULL CHECK (> 0) ; `prix_unitaire` REAL NOT NULL CHECK (≥ 0) ; `origine` TEXT NOT NULL DEFAULT 'comptoir' CHECK (IN ('comptoir', 'historique')) |

`PRAGMA foreign_keys = ON` à chaque connexion. La colonne `origine` distingue les ventes du comptoir
(choix 4) de l'historique importé (choix 7) : réimporter `ventes.csv` ne remplace que l'historique (RG12).

## Règles de gestion

| Règle | Fonction qui l'applique |
|---|---|
| RG1 référence unique | `metier.importer_produits` (set des références vues) + `UNIQUE` en SQL |
| RG2 prix ≥ 0, quantité entière ≥ 0 | `validation.convertir_prix`, `validation.convertir_entier` + `CHECK` |
| RG3 seuil absent → 5, fournisseur absent → « Inconnu » | `validation.valider_produit` |
| RG4 vente : 0 < quantité ≤ stock | `metier.enregistrer_vente` |
| RG5 une vente diminue le stock | `metier.enregistrer_vente` → `database.modifier_quantite` |
| RG6 alerte si quantité ≤ seuil | `database.produits_en_alerte`, `metier.est_en_alerte` |
| RG7 pas de suppression d'un produit vendu | `metier.supprimer_produit` |
| RG8 lignes invalides → fichier de rejets avec raison | `metier.importer_produits`, `metier.importer_ventes` |
| RG9 ventes historiques sans effet sur le stock | `metier.importer_ventes` → `database.inserer_vente_historique` |
| RG10 prix figé dans la vente | `metier.enregistrer_vente` → `database.inserer_vente(..., prix_unitaire)` |
| RG11 vente historique au prix actuel du produit | `metier.importer_ventes` |
| RG12 réimport = remplacement de l'historique, comptoir intact | `metier.importer_ventes` → `database.supprimer_ventes_historiques` |
| RG13 ajout manuel = mêmes règles que l'import | `metier.ajouter_produit` (avec `valider_produit`) |

Détail : `conception.md` §2. RG11 à RG13 ont été fixées par la Product Owner (`backlog.md`).

## Utilisation de l'IA

Le projet a été piloté avec 4 agents Claude Code (définis dans `.claude/agents/`) : **Camille**
(Product Owner : backlog, règles RG11 à RG13, recette), **Sam** (Tech Lead : conception, relectures,
README), **Alex** (Développeur : tout le code Python et `schema.sql`) et **Jordan** (QA : cas de test,
suite pytest, tickets). Une session principale les orchestrait et vérifiait chaque checkpoint par des
commandes réellement exécutées (scripts Python, menu lancé par `subprocess`, pytest).

Le code de l'application et les tests ont été écrits par les agents (niveau d'aide 5, déclaré dans le
journal) ; notre travail a été de cadrer, trancher, vérifier et comprendre. Exemples de propositions
corrigées ou rejetées :

- **Commit au mauvais endroit** (étape 2) : le Tech Lead plaçait le `commit()` dans
  `reinitialiser_et_importer`, contraire à la docstring de `importer_produits` ; corrigé (commit dans
  `importer_produits`, rollback dans `reinitialiser_et_importer`).
- **Critère de backlog trop vague** (étape 1) : « quantité = seuil » ne correspondait à aucun produit du
  CSV ; remplacé par l'exemple REF003 (8 en stock, seuil 3, on vend 5).
- **BOM d'Excel** (étape 9, ticket QA-01) : un `produits.csv` enregistré par Excel était refusé
  (« colonne manquante : reference ») ; lecture passée en `utf-8-sig`, exports gardés en `utf-8`.
- Alternative écartée (étape 6) : `reinitialiser_et_importer(chemin_ventes)`, qui aurait effacé les
  ventes du comptoir (contraire à RG12) ; remplacée par la colonne `origine`.

Tout le détail, étape par étape : `journal_de_bord_IA.md`.

## Documents du projet

- [`backlog.md`](backlog.md) : User Stories, MoSCoW, critères d'acceptation, RG11 à RG13
- [`conception.md`](conception.md) : rôle des fichiers, RG → fonction, parcours CSV, tables, pseudo-code
- [`tickets_qa.md`](tickets_qa.md) : tickets de bug (QA-01 et QA-02, corrigés)
- [`journal_de_bord_IA.md`](journal_de_bord_IA.md) : usage de l'IA à chaque étape
