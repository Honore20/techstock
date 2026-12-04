---
description: Lance une étape du TD TechStock avec le bon agent, vérifie le checkpoint, commite et met à jour le journal IA
argument-hint: "[0-10 | tout | rapport] [bonus]"
disable-model-invocation: true
---

Exécute « $ARGUMENTS » du projet TechStock en suivant exactement `CLAUDE.md` : tableau « Déroulé »,
boucle de travail en 8 points, valeurs de référence.

Lecture des arguments :
- un numéro de 0 à 10 : uniquement cette étape, socle seulement ;
- un numéro suivi de `bonus` (ex. `6 bonus`) : le socle de l'étape s'il n'est pas déjà fait, puis ses
  bonus, chacun vérifié avant le commit ;
- `tout` : les étapes 0 à 10 dans l'ordre, socle seulement ;
- `tout bonus` : les étapes 0 à 10 dans l'ordre, avec les bonus de chaque étape une fois son socle vert ;
- `rapport` : l'étape R (brouillon `rapport.md`).

Avant de commencer :
1. Vérifie l'état du projet (`git log --oneline`, fichiers présents, `NotImplementedError` restants)
   pour savoir quelles étapes sont déjà faites. Si une étape antérieure manque, dis-le et fais-la d'abord.
2. Annonce en une ligne ce que tu vas faire et avec quels agents.

Pendant :
- Délègue chaque tâche à l'agent prévu (`product-owner`, `tech-lead`, `developpeur`, `testeur-qa`) en
  lui donnant le numéro d'étape et le contexte utile.
- Vérifie toi-même chaque checkpoint par une commande réelle avant de commiter.
- Arrête-toi à la première étape dont le checkpoint reste rouge après 3 tentatives de correction, et
  explique le blocage.
- `git push` uniquement si un remote `origin` existe.

À la fin, affiche un récapitulatif : étapes faites, tableau `Checkpoint | Attendu | Obtenu`, commits
créés, entrées ajoutées au journal, ce qui reste à faire.
