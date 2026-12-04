# Journal de bord IA – Équipe <nom>

> À remplir **au fil de l'eau**, après chaque interaction importante avec un agent. Ce journal alimente directement la partie 7 de votre rapport. 3 minutes par entrée suffisent.

| Heure | Étape | Agent | Prompt envoyé (résumé) | Réponse retenue | Ce que nous avons modifié / rejeté et pourquoi |
|---|---|---|---|---|---|
| 09h20 | 1 | PO | « Quelles fonctionnalités sont indispensables ? » | Priorisation MoSCoW | Nous avons gardé l'export CSV en Should car… |
| 04/12/2026 | 0 | Session principale Claude Code (aucun agent) | « Initialiser le projet : Python ≥ 3.10, .venv, git, remote GitHub » | Vérifications faites (Python 3.14.4, .venv présent, pytest se lance, commit b94ed70 sur origin/main) ; ajout de prepa_soutenance.md au .gitignore ; versionnement de CLAUDE.md et .claude/ (agents, commandes) | Niveau d'aide 4 (actions faites par l'IA, sans écriture de code). backlog.md laissé pour le commit de l'étape 1. Vérification : `pytest -q` → 2 failed, 1 error, tous en NotImplementedError (attendu) |
| 04/12/2026 | 0 | PO, Tech Lead, Dev, QA (les 4 agents) | « Présente-toi et rappelle ton rôle et tes limites » (test de la section 3.7 du support) | Les 4 agents décrivent leur rôle, les fichiers qu'ils écrivent et leurs limites, conformément à CLAUDE.md | Rien de rejeté. Aucun agent n'a proposé le code du projet de lui-même, donc les prompts sont bien configurés. Point 3 du checkpoint de l'étape 0 validé |
| 04/12/2026 | 1 | PO (Camille, agent product-owner) | « Compléter notre brouillon de backlog (US1, début US2) : 5 à 8 US, MoSCoW, critères Étant donné / Quand / Alors au moins pour F1 et F4 » | 8 US (6 Must = socle F1 à F6, 1 Should F7+F8, 1 Could F9, F10 en Won't), critères chiffrés pour les 8 stories, 6 questions de clarification | Niveau d'aide 5 (backlog rédigé par l'agent à partir de notre US1). Rejeté : critère US5 « quantité = seuil » trop général (aucun produit du CSV dans ce cas), remplacé par l'exemple REF003 (8 en stock, seuil 3, on vend 5). Précisé : top 5 classé par quantité vendue. Vérification : script Python → 8 US avec priorité, 3 à 8 critères chacune, chiffres contrôlés dans produits.csv (REF001 45/10, REF004 2/3, REF011 0/5, REF022 4/5) |
| 04/12/2026 | 2 | Tech Lead (Sam, agent tech-lead) | « Rédiger conception.md : rôle des fichiers, tableau RG1→RG10 → fonction → fichier, parcours d'une ligne CSV, brouillon des 2 tables » | Tableau RG → fonction (filets SQL UNIQUE, CHECK, FK, DEFAULT 5), parcours REF001 / REF006 / REF017, tables produits et ventes, réponses aux questions de l'étape, 3 points d'attention (ref en minuscules → upper(), date du jour dans metier, RG3 appliqué par le code) | Niveau d'aide 5 (document rédigé par l'agent). Rejeté : commit unique placé dans reinitialiser_et_importer, ce qui contredit la docstring de importer_produits (« Un seul commit() à la fin ») ; corrigé : commit dans importer_produits, rollback dans reinitialiser_et_importer. Vérification : script ast → les 10 RG pointent vers des fonctions qui existent dans le kit ; script sqlite3 → après DELETE sans commit, in_transaction=True et rollback restaure la table |
| 04/12/2026 | 3 | Développeur (Alex, agent developpeur) | « Écrire lire_csv et ecrire_csv dans csv_service.py (utf-8, newline='', FileNotFoundError claire, dossier créé, aucune règle métier) » | Code des 2 fonctions conservé tel quel (Path, is_file, DictReader / DictWriter, extrasaction='ignore', mkdir parents=True) ; pas de BOM détecté, donc utf-8 et non utf-8-sig | Niveau d'aide 5 (code écrit par l'agent). Rien de rejeté. Remarque retenue pour l'étape 4 : la ligne 33 incomplète donne None (et non '') dans les colonnes manquantes. Vérification : script → 32 produits, 28 ventes ; lire_csv('data/inexistant.csv') → FileNotFoundError « Fichier introuvable : data\inexistant.csv » ; écriture dans un sous-dossier inexistant de mkdtemp avec É, â, ç, œ puis relecture identique |
| 04/12/2026 | 4 | QA (Jordan, agent testeur-qa) | « Tableau de décision corriger / rejeter des 11 valeurs du support et cas de test de la validation, dans conception.md section 7 » | Tableau de décision (15 lignes, avec nan/inf), 8 rejets et 5 corrections attendus (24 / 8 vérifiés par son script en lecture seule), environ 40 cas VAL-xx | Niveau d'aide 5. Deux questions ouvertes tranchées par nous : D1 nettoyer_texte = strip() seul ; D2 ligne incomplète détectée en premier. Section 7 réalignée sur le code (REF031 rejetée par _verifier_ligne_complete et non par convertir_entier) |
| 04/12/2026 | 4 | Développeur (Alex, agent developpeur) | « CATEGORIES, nettoyer_texte, convertir_prix, convertir_entier, normaliser_categorie, valider_produit, lire_csv_verifie, importer_produits sans base » | Code retenu, avec 3 fonctions ajoutées : sans_accents (NFD + retrait des accents, pour comparer les catégories), _verifier_ligne_complete et _texte_obligatoire (pour garder valider_produit court) ; _creer_rejet dans metier | Niveau d'aide 5 (code écrit par l'agent). Accepté tel quel : message « quantite négative » sans accent (nom du champ, docstring). Limite connue : lire_csv_verifie ne voit pas une colonne manquante si le CSV n'a que l'en-tête. Vérification : script (exports dans mkdtemp) → 24 valides / 8 rejets, rejets_produits.csv = 8 lignes avec ligne + raison (9, 10, 14, 18, 19, 27, 28, 33) ; convertir_prix('7,50') = 7.5 ; '', 'abc', '-59', 'nan', 'inf' → ErreurValidation ; normaliser_categorie(' ecran ') = 'Écran' ; 5 corrections OK ; pytest : 2 passed, 1 error (get_connexion, étape 5) |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |

## Part du code écrite par l'équipe (auto-évaluation honnête)

| Fichier | Écrit par nous sans aide | Écrit avec indices de l'IA | Extrait fourni par l'IA puis adapté |
|---|---|---|---|
| config.py | % | % | % |
| csv_service.py | % | % | % |
| validation.py | % | % | % |
| database.py | % | % | % |
| metier.py | % | % | % |
| main.py | % | % | % |
| tests/ | % | % | % |
