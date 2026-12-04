---
description: Contrôle complet du projet TechStock avant la remise (tests, chiffres, architecture, dépôt), sans rien modifier
disable-model-invocation: true
---

Délègue à l'agent `testeur-qa` la mission « Commande /verifier » décrite dans son fichier, avec les
valeurs de référence de `CLAUDE.md` et la check-list de remise du support :

- l'application se lance et toutes les fonctionnalités du socle fonctionnent ;
- `.venv/Scripts/python.exe -m pytest -v` : au moins 8 tests, tous verts ;
- le dépôt contient README, requirements, schema.sql, tests, .gitignore ; l'historique montre au moins
  8 commits avec des messages explicites ;
- le journal de bord IA est rempli pour chaque étape faite ;
- `techstock.db` et `.venv` ne sont pas suivis par git ;
- un remote `origin` existe et `git status` est propre.

Ne modifie aucun fichier. Termine par le tableau `Contrôle | Attendu | Obtenu | OK / KO` et la liste
des corrections à faire, dans l'ordre de priorité.
