-- Couche STOCKAGE – script de création de la base TechStock.
-- Exécuté par database.initialiser_base() : la base se recrée toute seule.
-- IF NOT EXISTS : le script peut être relancé à chaque démarrage sans erreur
-- et sans effacer les données déjà présentes.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT NOT NULL UNIQUE,                    -- RG1 : pas de doublon, même par erreur de code
    nom TEXT NOT NULL,
    categorie TEXT NOT NULL,
    prix REAL NOT NULL CHECK (prix >= 0),              -- RG2 : filet de sécurité si Python laisse passer
    quantite INTEGER NOT NULL CHECK (quantite >= 0),   -- RG2 / RG4 : le stock ne devient jamais négatif
    seuil_alerte INTEGER NOT NULL DEFAULT 5 CHECK (seuil_alerte >= 0),  -- RG3, RG6
    fournisseur TEXT                                   -- RG3 : "Inconnu" fourni par la validation
);

CREATE TABLE IF NOT EXISTS ventes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL REFERENCES produits(id),  -- une vente concerne un produit existant (RG7)
    date_vente TEXT NOT NULL,                              -- format AAAA-MM-JJ
    quantite INTEGER NOT NULL CHECK (quantite > 0),        -- RG4 : on ne vend pas 0 article
    prix_unitaire REAL NOT NULL CHECK (prix_unitaire >= 0), -- RG10 : prix figé au moment de la vente
    -- RG12 : distingue les ventes du comptoir de l'historique importé (ventes.csv),
    -- pour que réimporter l'historique ne remplace que l'historique
    origine TEXT NOT NULL DEFAULT 'comptoir' CHECK (origine IN ('comptoir', 'historique'))
);
