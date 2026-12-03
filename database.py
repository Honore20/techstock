"""Couche DONNÉES – accès à la base SQLite.

Règles :
- une fonction = une requête SQL (ou presque) ;
- requêtes TOUJOURS paramétrées avec ? (jamais de f-string dans du SQL) ;
- aucune règle métier ici (ce module ne décide pas si une vente est autorisée) ;
- AUCUNE fonction de ce module ne fait commit() : c'est metier.py qui décide quand une
  opération est terminée et la valide (commit) ou l'annule (rollback).
"""
import sqlite3

import config


def get_connexion(db_path=None):
    """Ouvre une connexion (config.DB_PATH par défaut, ":memory:" pour les tests).

    Active row_factory = sqlite3.Row et PRAGMA foreign_keys = ON. Retourne la connexion.
    """
    # TODO (étape 5)
    raise NotImplementedError


def initialiser_base(connexion):
    """Lit config.SCHEMA_PATH et exécute le script (executescript)."""
    # TODO (étape 5)
    raise NotImplementedError


def vider_tables(connexion):
    """Supprime toutes les ventes puis tous les produits (pourquoi dans cet ordre ?). Pas de commit()."""
    # TODO (étape 5)
    raise NotImplementedError


def inserer_produit(connexion, produit):
    """Insère un produit (dict propre issu de valider_produit). Retourne l'id créé. Pas de commit()."""
    # TODO (étape 5)
    raise NotImplementedError


def lister_produits(connexion):
    """Retourne tous les produits triés par référence."""
    # TODO (étape 5)
    raise NotImplementedError


def trouver_par_reference(connexion, reference):
    """Retourne le produit (sqlite3.Row) ou None."""
    # TODO (étape 5)
    raise NotImplementedError


def rechercher_produits(connexion, mot_cle):
    """Produits dont le nom OU la catégorie contient mot_cle, triés par nom.

    La recherche doit ignorer la casse, y COMPRIS pour les lettres accentuées :
    "écran", "ÉCRAN" et "Écran" doivent trouver les mêmes produits.
    Piège : LIKE de SQLite n'ignore la casse que pour les lettres sans accent.
    Piste : récupérer les produits puis filtrer en Python avec .casefold().
    """
    # TODO (étape 5)
    raise NotImplementedError


def modifier_quantite(connexion, produit_id, quantite):
    """Met à jour le stock d'un produit. Pas de commit()."""
    # TODO (étape 6)
    raise NotImplementedError


def inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente. Pas de commit()."""
    # TODO (étape 6)
    raise NotImplementedError


def produits_en_alerte(connexion):
    """Produits dont quantite <= seuil_alerte (RG6), du plus faible stock au plus élevé."""
    # TODO (étape 6)
    raise NotImplementedError


def chiffre_affaires_total(connexion):
    """Somme de quantite * prix_unitaire sur toutes les ventes (0 s'il n'y en a aucune)."""
    # TODO (étape 7)
    raise NotImplementedError


def valeur_stock(connexion):
    """Somme de prix * quantite sur tous les produits."""
    # TODO (étape 7)
    raise NotImplementedError


# ---------------------------------------------------------------- BONUS
def modifier_prix(connexion, reference, prix):
    """BONUS – Modifie le prix. Retourne le nombre de lignes modifiées (rowcount). Pas de commit()."""
    raise NotImplementedError


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit. Retourne le nombre de lignes supprimées. Pas de commit()."""
    raise NotImplementedError


def compter_ventes_produit(connexion, produit_id):
    """BONUS – Nombre de ventes d'un produit (utile pour RG7)."""
    raise NotImplementedError


def ca_par_categorie(connexion):
    """BONUS – CA et nombre d'articles par catégorie (JOIN + GROUP BY), CA décroissant."""
    raise NotImplementedError


def top_produits(connexion, limite=5):
    """BONUS – Les produits les plus vendus en quantité."""
    raise NotImplementedError
