# TechStock : projet piloté par 4 agents Claude Code

Ce dossier est le kit `techstock/` du TD « Projet Back-End » (EPSI Toulouse, BAC+3, M. Makhlouf).
La session principale joue le **chef d'orchestre** : elle délègue chaque étape au bon agent, vérifie
elle-même le checkpoint, puis fait le commit et l'entrée du journal IA.
Les agents sont définis dans `.claude/agents/`. Les fichiers `agents/*.md` du kit (prompts pédagogiques
d'origine) ne sont pas utilisés par Claude Code : ne pas les modifier.

Toutes les réponses et tous les fichiers sont rédigés en français.

## Les 4 agents

| Agent | Nom Claude Code | Rôle | Fichiers qu'il écrit |
|---|---|---|---|
| Camille, Product Owner | `product-owner` | besoin, User Stories, MoSCoW, critères d'acceptation, règles RG11+, recette | `backlog.md` |
| Sam, Tech Lead | `tech-lead` | architecture, tableau RG → fonction, relecture du schéma et du code, README | `conception.md`, `README.md` |
| Alex, Développeur | `developpeur` | écrit le corps des fonctions du kit, corrige les bugs | `*.py`, `schema.sql`, `CATEGORIES` de `config.py` |
| Jordan, Testeur QA | `testeur-qa` | cas de test, suite pytest, audit, tickets de bug, contrôle des chiffres | `tests/test_*.py`, `tickets_qa.md` |

Les agents ne s'appellent pas entre eux : c'est la session principale qui enchaîne. Transmets à chaque
agent le contexte utile (numéro d'étape, sortie d'un autre agent, erreur complète, attendu / obtenu).

## Règles non négociables (issues du support)

1. Python 3.10+ et bibliothèque standard uniquement (csv, sqlite3, pathlib, datetime, math, unicodedata), plus pytest. Pas de pandas, pas d'ORM, pas de framework.
2. Le kit fait foi : on remplace chaque `raise NotImplementedError` par du code en gardant noms, paramètres et docstrings. Si une docstring du kit contredit ce fichier, **la docstring gagne**.
3. Ne jamais modifier `data/*.csv` (c'est le programme qui traite les erreurs) ni `tests/conftest.py`.
4. Séparation des couches :
   - `config.py` : constantes seulement (on ne complète que `CATEGORIES`).
   - `csv_service.py` : lire / écrire des CSV, aucune règle métier.
   - `validation.py` : nettoyer / valider une ligne, aucun accès disque ni base.
   - `database.py` : une fonction = une requête SQL, jamais de `commit()`, aucune décision métier.
   - `metier.py` : RG1 à RG10, orchestration, `commit()` / `rollback()`, jamais de `print()` ni `input()`.
   - `main.py` : menu, saisies, affichage, jamais de SQL ni de règle de gestion.
5. SQL toujours paramétré avec `?`, jamais de f-string dans une requête. `PRAGMA foreign_keys = ON` à chaque connexion.
6. Socle d'abord. Un bonus ne démarre que lorsque le checkpoint socle de l'étape est vert.
7. Code lisible par un étudiant BAC+3 : fonctions courtes (25 lignes environ au maximum), noms explicites, PEP 8, commentaires courts en français qui expliquent le pourquoi. L'étudiant doit pouvoir expliquer chaque ligne en soutenance.
8. **Le projet tourne sous Windows.** Python du projet : `.venv/Scripts/python.exe` (cette écriture avec `/` marche dans Git Bash comme dans PowerShell). Ne jamais compter sur `activate` d'une commande à l'autre. Pour créer le venv : `py -m venv .venv` (ou `python -m venv .venv` si `py` est absent ; si `python` ouvre le Microsoft Store, utiliser `py`). Sur macOS / Linux uniquement : `.venv/bin/python`.
9. Pièges Windows : toujours `encoding="utf-8"` (et `newline=""` pour le module csv) dans chaque `open()`, sans compter sur `PYTHONUTF8` ; chemins construits avec `pathlib` ; pas de `printf`, `/tmp` ni CLI `sqlite3` (souvent absent) : passer par de petits scripts Python. Pour tester le menu : `.venv/Scripts/python.exe -c "import subprocess, sys; r = subprocess.run([sys.executable, 'main.py'], input='1\n2\n0\n', capture_output=True, text=True, encoding='utf-8'); print(r.stdout, r.stderr)"`. Dossier temporaire : `tempfile.mkdtemp()` ou `$env:TEMP`.
10. Ne jamais inventer un résultat : un chiffre annoncé comme vérifié doit sortir d'une commande réellement exécutée.

## Boucle de travail pour CHAQUE étape

1. Relire la ligne de l'étape dans le tableau « Déroulé ».
2. Déléguer à l'agent indiqué (ou aux agents, dans l'ordre indiqué).
3. Vérifier soi-même le checkpoint avec une commande, sans croire l'agent sur parole.
4. Si un contrôle échoue : renvoyer au `developpeur` avec l'attendu et l'obtenu. Au bout de 3 allers-retours sans succès, s'arrêter et expliquer le blocage à l'utilisateur.
5. `git add` des fichiers de l'étape, puis `git commit -m "<message exact du tableau>"`. `git push` seulement si un remote `origin` existe.
6. Ajouter une entrée à `journal_de_bord_IA.md` (format plus bas).
7. Ajouter à `prepa_soutenance.md` les réponses courtes aux « Questions à se poser » de l'étape.
8. Résumer à l'utilisateur en 3 lignes : ce qui est fait, ce qui est vérifié (chiffres), la prochaine étape.

## Déroulé

| Étape | Agent(s) | Travail | Checkpoint à vérifier | Commit |
|---|---|---|---|---|
| 0 | session principale | Vérifier Python ≥ 3.10 (`py --version`) ; créer `.venv` si absent (`py -m venv .venv` puis `.venv/Scripts/python.exe -m pip install -r requirements.txt`) ; `git init` si besoin ; ajouter `prepa_soutenance.md` au `.gitignore` ; remote : demander l'URL du dépôt GitHub vide à l'utilisateur, ou, si `gh auth status` réussit, proposer `gh repo create techstock --private --source=. --remote=origin` et attendre son accord ; `git branch -M main` puis `git push -u origin main` (soumis à validation) | `.venv/Scripts/python.exe -m pytest` se lance (échecs `NotImplementedError` normaux) ; premier commit visible sur GitHub | `Initialisation du projet` |
| 1 | `product-owner` | `backlog.md` : 5 à 8 User Stories, priorité MoSCoW, critères Étant donné / Quand / Alors (au moins F1 et F4) | chaque US a utilisateur + action + bénéfice ; critères vérifiables par oui / non | `Ajout du backlog produit` |
| 2 | `tech-lead` | `conception.md` : tableau RG1→RG10 → fonction → fichier, parcours d'une ligne CSV jusqu'à la base, brouillon des 2 tables avec contraintes | les 10 RG sont rattachées à une fonction **qui existe dans le kit** | `Ajout du document de conception` |
| 3 | `developpeur` | `csv_service.lire_csv`, `csv_service.ecrire_csv` (bonus : `explorer.py`) | 32 lignes (produits), 28 lignes (ventes) ; fichier absent → `FileNotFoundError` au message clair ; écriture / relecture avec accents OK ; dossier créé si besoin | `Ajout du module d'import CSV` |
| 4 | `testeur-qa` puis `developpeur` | QA : tableau de décision corriger / rejeter et cas de test dans `conception.md`. Dev : `CATEGORIES`, `nettoyer_texte`, `convertir_prix`, `convertir_entier`, `normaliser_categorie`, `valider_produit`, `lire_csv_verifie`, `importer_produits` sans base | 24 valides / 8 rejets ; `rejets_produits.csv` = 8 lignes avec numéro de ligne et raison ; `convertir_prix("7,50")` = 7.5 ; `""`, `"abc"`, `"-59"`, `"nan"`, `"inf"` → `ErreurValidation` ; `normaliser_categorie(" ecran ")` = `"Écran"` | `Ajout de la validation des données` |
| 5 | `developpeur` puis `tech-lead` (relecture de `schema.sql`) puis `developpeur` (corrections) | `schema.sql` ; dans `database.py` : `get_connexion`, `initialiser_base`, `vider_tables`, `inserer_produit`, `lister_produits`, `trouver_par_reference`, `rechercher_produits` ; `importer_produits` avec base (un seul commit) ; `reinitialiser_et_importer` ; menu choix 1 et 2 | voir « Valeurs de référence » étape 5 | `Création de la base de données SQLite` |
| 6 | `developpeur` (pseudo-code dans `conception.md`) puis `tech-lead` (revue du pseudo-code) puis `developpeur` ; `product-owner` si une règle est ambiguë | `modifier_quantite`, `inserer_vente`, `produits_en_alerte` ; `enregistrer_vente` (RG4, RG5, RG6, RG10, une transaction, un commit) ; menu choix 3, 4, 5. Bonus : `importer_ventes`, `supprimer_produit`, `ajouter_produit`, `changer_prix` + entrées de menu | voir « Valeurs de référence » étape 6 | `Développement des fonctionnalités métier` |
| 7 | `developpeur` puis `testeur-qa` (cohérence) | `chiffre_affaires_total`, `valeur_stock`, `statistiques(connexion)` → `{nb_produits, valeur_stock, ca_total, alertes}` ; menu choix 6. Bonus : CA par catégorie, top 5, `exporter_rapports` | voir « Valeurs de référence » étape 7 | `Ajout des statistiques` |
| 8 | `developpeur` | `afficher_produits`, `saisir_entier`, tous les choix du menu | saisie `abc` comme quantité, choix `42`, référence vide : message clair et le menu continue ; enchaînement import → vente → alertes → stats cohérent (tester avec le script `subprocess` de la règle 9, saisies terminées par `0`) | `Ajout du menu en ligne de commande` |
| 9 | `testeur-qa`, puis `developpeur` pour chaque ticket, puis `testeur-qa` | suite pytest (tous les tests A du socle de la partie 7, plus les bonus réalisés) ; test de mutation `<=` → `<` ; tickets | `.venv/Scripts/python.exe -m pytest -v` tout vert, au moins 8 tests ; la mutation fait passer au moins 1 test au rouge puis le code est restauré | `Ajout des tests` |
| 10 | `tech-lead` (README) puis `product-owner` (recette) | `README.md` (installation, lancement, tests, architecture, base, usage de l'IA, fait / non fait) ; `backlog.md` coché ; recette ; clone propre | `git status` propre ; `techstock.db` et `.venv` non suivis ; un clone dans un dossier temporaire hors du projet (`$env:TEMP`) s'installe et passe pytest en suivant uniquement le README | `Documentation et finalisation` |
| R (sur demande) | `tech-lead` | brouillon `rapport.md` à partir de `rapport_modele.md`, du journal, du backlog, de `conception.md`, de `tickets_qa.md` et de la sortie pytest | les 10 sections présentes ; la section 9 « Bilan personnel » est laissée à compléter par l'étudiant (balises `[À COMPLÉTER]`) ; liste des captures à faire | pas de commit sauf demande |

Pour la recette de l'étape 10, c'est la session principale qui exécute les scénarios (menu, pytest) et transmet les sorties à la Product Owner, qui ne lit pas le code.

## Valeurs de référence (recalculées à partir des annexes A et B du support)

**Fichiers** : `produits.csv` = 32 lignes de données ; `ventes.csv` = 28 lignes.

**Étape 4, import produits** : 24 valides, 8 rejets. Les 8 rejets (numéro de ligne du fichier, en-tête = ligne 1) :

| Ligne | Référence | Raison |
|---|---|---|
| 9 | REF008 | prix manquant |
| 10 | REF009 | quantité négative (-4) |
| 14 | REF013 | nom manquant |
| 18 | REF005 | référence en double (2e occurrence) |
| 19 | REF017 | prix non numérique (abc) |
| 27 | REF025 | prix négatif (-59.00) |
| 28 | (vide) | référence manquante (Onduleur) |
| 33 | REF031 | ligne incomplète, 4 colonnes au lieu de 7 (quantité manquante) |

Corrections attendues : REF006 → prix 7.5 et catégorie `Câble` ; REF010 → nom `Webcam HD 1080p` sans espaces ; REF012 → `Audio` ; REF028 → seuil 5 ; REF030 → fournisseur `Inconnu`.
Catégories du fichier : Périphérique, Écran, Câble, Stockage, Audio, Réseau, Composant, Accessoire, Impression, Énergie (variantes rencontrées : `cable`, `audio`, `ecran`).

**Étape 5, base** : `SELECT COUNT(*) FROM produits` = 24 ; réimport sans doublon ; CSV renommé puis choix 1 → message clair et les 24 produits restent ; recherche `écran`, `ÉCRAN`, `Écran` → REF003, REF004, REF022 ; INSERT SQL d'un prix négatif refusé (`IntegrityError`).

**Étape 6, métier** :
- juste après l'import : 3 alertes, REF004, REF011, REF022 ;
- vente 5 × REF001 → montant 99,50 €, stock 45 → 40, une ligne dans `ventes` ;
- vente 1 × REF011 (stock 0) → refus « stock insuffisant », base inchangée ;
- vente 0, -2, référence inconnue, 1 000 000 → refus avec message clair ;
- vente 2 × REF004 (stock 2) → acceptée, stock 0, alerte vraie ;
- `ref001` en minuscules est trouvée (normalisée en majuscules) ;
- bonus `importer_ventes` : 23 valides, 5 rejets (ligne 11 REF999 produit inconnu, ligne 14 date 2026-13-10 invalide, ligne 17 quantité `deux`, ligne 21 REF015 quantité 0, ligne 26 REF008 produit inconnu car rejeté à l'import) ; les ventes historiques ne touchent pas au stock (RG9) ;
- bonus : supprimer REF001 (déjà vendu) refusé (RG7), supprimer REF030 (jamais vendu) accepté.

**Étape 7, statistiques** :
- juste après l'import : 24 produits, valeur du stock 21 918,48 €, CA 0 (pas `None`) ;
- après 5 × REF001 : CA 99,50 €, valeur du stock 21 818,98 € ;
- après 1 × REF004 (exemple 1.4) : 329,99 €, stock restant 1, alerte, valeur du stock 21 588,49 € ;
- bonus avec l'historique importé : CA total 2 916,39 € ; somme des CA par catégorie = CA total. Détail : Écran 776,99 ; Composant 632,60 ; Périphérique 358,80 ; Câble 267,00 ; Réseau 218,00 ; Impression 199,00 ; Stockage 179,80 ; Audio 139,90 ; Énergie 99,60 ; Accessoire 44,70.

## Journal de bord IA (`journal_de_bord_IA.md`)

Si le kit fournit un modèle, le respecter. Sinon, une entrée par étape :

```
## Étape N : <titre> (<date>)
- Agent(s) Claude Code : <product-owner / tech-lead / developpeur / testeur-qa>
- Demande : <ce qui a été demandé, en une phrase>
- Niveau d'aide (échelle de la partie 6) : <1 à 5 ; 5 = code écrit par l'agent>
- Retenu : <ce qui a été gardé>
- Modifié ou rejeté, et pourquoi : <corrections demandées, propositions écartées>
- Vérification : <commande lancée et résultat obtenu>
```

Le journal doit être honnête : il dit clairement quels fichiers ont été écrits par quel agent. Le support autorise ce niveau d'aide à condition de le déclarer et de comprendre le code rendu.

## Préparation de la soutenance (`prepa_soutenance.md`, non versionné)

Rempli au fil des étapes : réponses courtes aux « Questions à se poser », puis à l'étape 10 :
- pour chaque fichier, 2 ou 3 phrases sur son rôle et ses fonctions clés ;
- le plan des 3 minutes (30 s problème, 60 s démo import → vente → alerte → stats, 45 s choix technique + difficulté, 45 s usage de l'IA : un exemple utile, une réponse rejetée) ;
- 15 questions probables du jury (« Explique cette fonction », « Que se passe-t-il si… », « Ajoute un filtre ici ») avec une réponse courte et la ligne de code concernée.

## Si le kit est incomplet

Si un fichier du kit manque (squelettes, `conftest.py`, CSV), s'arrêter et demander à l'utilisateur de décompresser le kit complet dans ce dossier. Ne pas réinventer les squelettes sans son accord.
