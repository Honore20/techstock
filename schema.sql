-- Couche STOCKAGE – script de création de la base TechStock.
-- Exécuté par database.initialiser_base() : la base se recrée toute seule.
-- TODO (étape 5) : écrire les deux tables à partir du dictionnaire de données
-- (support, section 3.5). N'oubliez aucune contrainte : PRIMARY KEY, NOT NULL,
-- UNIQUE, CHECK, DEFAULT, REFERENCES.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT
    -- TODO : reference, nom, categorie, prix, quantite, seuil_alerte, fournisseur
);

CREATE TABLE IF NOT EXISTS ventes (
    id INTEGER PRIMARY KEY AUTOINCREMENT
    -- TODO : produit_id (clé étrangère), date_vente, quantite, prix_unitaire
);
