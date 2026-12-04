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
from validation import sans_accents


def get_connexion(db_path=None):
    """Ouvre une connexion (config.DB_PATH par défaut, ":memory:" pour les tests).

    Active row_factory = sqlite3.Row et PRAGMA foreign_keys = ON. Retourne la connexion.
    """
    if db_path is None:
        db_path = config.DB_PATH
    connexion = sqlite3.connect(db_path)
    # sqlite3.Row : on lit les colonnes par leur nom (produit["prix"]) plutôt que par position
    connexion.row_factory = sqlite3.Row
    # SQLite ignore les clés étrangères par défaut : il faut l'activer à chaque connexion
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def initialiser_base(connexion):
    """Lit config.SCHEMA_PATH et exécute le script (executescript)."""
    # encoding explicite : sous Windows, l'encodage par défaut n'est pas UTF-8
    with open(config.SCHEMA_PATH, encoding="utf-8") as fichier:
        script = fichier.read()
    connexion.executescript(script)


def vider_tables(connexion):
    """Supprime toutes les ventes puis tous les produits (pourquoi dans cet ordre ?). Pas de commit()."""
    # Les ventes d'abord : elles référencent les produits (clé étrangère),
    # supprimer un produit encore vendu serait refusé par SQLite.
    connexion.execute("DELETE FROM ventes")
    connexion.execute("DELETE FROM produits")


def inserer_produit(connexion, produit):
    """Insère un produit (dict propre issu de valider_produit). Retourne l'id créé. Pas de commit()."""
    # Paramètres nommés (:reference...) : pris dans le dict, jamais concaténés (injection SQL)
    curseur = connexion.execute(
        "INSERT INTO produits (reference, nom, categorie, prix, quantite, seuil_alerte, fournisseur) "
        "VALUES (:reference, :nom, :categorie, :prix, :quantite, :seuil_alerte, :fournisseur)",
        produit,
    )
    return curseur.lastrowid


def lister_produits(connexion):
    """Retourne tous les produits triés par référence."""
    return connexion.execute("SELECT * FROM produits ORDER BY reference").fetchall()


def trouver_par_reference(connexion, reference):
    """Retourne le produit (sqlite3.Row) ou None."""
    curseur = connexion.execute("SELECT * FROM produits WHERE reference = ?", (reference,))
    return curseur.fetchone()  # None si aucune ligne


def rechercher_produits(connexion, mot_cle):
    """Produits dont le nom OU la catégorie contient mot_cle, triés par nom.

    La recherche doit ignorer la casse, y COMPRIS pour les lettres accentuées :
    "écran", "ÉCRAN" et "Écran" doivent trouver les mêmes produits.
    Piège : LIKE de SQLite n'ignore la casse que pour les lettres sans accent.
    Piste : récupérer les produits puis filtrer en Python avec .casefold().
    """
    produits = connexion.execute("SELECT * FROM produits ORDER BY nom").fetchall()
    # sans_accents (validation.py) en plus de casefold() : "ecran" trouve aussi "Écran",
    # et on réutilise la même normalisation que pour les catégories (pas de duplication).
    cle = _cle_recherche(mot_cle)
    return [p for p in produits
            if cle in _cle_recherche(p["nom"]) or cle in _cle_recherche(p["categorie"])]


def _cle_recherche(texte):
    """Texte comparable : sans accents, sans espaces autour, casse ignorée."""
    return sans_accents(texte).casefold()


def modifier_quantite(connexion, produit_id, quantite):
    """Met à jour le stock d'un produit. Pas de commit()."""
    # Le nouveau stock est calculé par metier.py : ici on ne fait qu'écrire (RG5)
    connexion.execute("UPDATE produits SET quantite = ? WHERE id = ?", (quantite, produit_id))


def inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente. Pas de commit()."""
    # prix_unitaire est recopié dans la vente : un changement de prix futur ne la modifie pas (RG10)
    connexion.execute(
        "INSERT INTO ventes (produit_id, date_vente, quantite, prix_unitaire) VALUES (?, ?, ?, ?)",
        (produit_id, date_vente, quantite, prix_unitaire),
    )


def inserer_vente_historique(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente de l'historique (ventes.csv), marquée origine = 'historique'. Pas de commit()."""
    # RG12 : le marquage permet de remplacer l'historique sans toucher aux ventes du comptoir
    connexion.execute(
        "INSERT INTO ventes (produit_id, date_vente, quantite, prix_unitaire, origine) "
        "VALUES (?, ?, ?, ?, 'historique')",
        (produit_id, date_vente, quantite, prix_unitaire),
    )


def supprimer_ventes_historiques(connexion):
    """Supprime les ventes importées depuis ventes.csv (origine 'historique'). Pas de commit()."""
    # RG12 : les ventes du comptoir (origine 'comptoir') sont conservées
    connexion.execute("DELETE FROM ventes WHERE origine = 'historique'")


def produits_en_alerte(connexion):
    """Produits dont quantite <= seuil_alerte (RG6), du plus faible stock au plus élevé."""
    # <= et non < : un stock égal au seuil doit déjà être recommandé (RG6).
    # Tri secondaire par référence : ordre stable en cas d'égalité de stock.
    return connexion.execute(
        "SELECT * FROM produits WHERE quantite <= seuil_alerte ORDER BY quantite, reference"
    ).fetchall()


def chiffre_affaires_total(connexion):
    """Somme de quantite * prix_unitaire sur toutes les ventes (0 s'il n'y en a aucune)."""
    # RG10 : prix_unitaire = prix figé au moment de la vente (pas produits.prix, qui peut changer).
    # ROUND en SQL plutôt que round() en Python : la base renvoie directement le montant au
    # centime (pas de 2916.3899999), et la même règle sert à chaque appelant.
    # SUM() sur zéro ligne renvoie NULL (None en Python) : COALESCE le remplace par 0.
    ligne = connexion.execute(
        "SELECT COALESCE(ROUND(SUM(quantite * prix_unitaire), 2), 0) AS ca FROM ventes"
    ).fetchone()
    return ligne["ca"]


def valeur_stock(connexion):
    """Somme de prix * quantite sur tous les produits."""
    # Même choix que le CA : arrondi au centime en SQL, et 0 (pas None) si la base est vide
    ligne = connexion.execute(
        "SELECT COALESCE(ROUND(SUM(prix * quantite), 2), 0) AS valeur FROM produits"
    ).fetchone()
    return ligne["valeur"]


# ---------------------------------------------------------------- BONUS
def modifier_prix(connexion, reference, prix):
    """BONUS – Modifie le prix. Retourne le nombre de lignes modifiées (rowcount). Pas de commit()."""
    curseur = connexion.execute("UPDATE produits SET prix = ? WHERE reference = ?",
                                (prix, reference))
    return curseur.rowcount  # 0 : aucune ligne modifiée, la référence n'existe pas


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit. Retourne le nombre de lignes supprimées. Pas de commit()."""
    curseur = connexion.execute("DELETE FROM produits WHERE reference = ?", (reference,))
    return curseur.rowcount


def compter_ventes_produit(connexion, produit_id):
    """BONUS – Nombre de ventes d'un produit (utile pour RG7)."""
    ligne = connexion.execute("SELECT COUNT(*) AS nb FROM ventes WHERE produit_id = ?",
                              (produit_id,)).fetchone()
    return ligne["nb"]  # COUNT(*) renvoie toujours une ligne, 0 si aucune vente


def ca_par_categorie(connexion):
    """BONUS – CA et nombre d'articles par catégorie (JOIN + GROUP BY), CA décroissant."""
    # La catégorie est dans produits, les montants dans ventes : il faut la jointure.
    # RG10 : CA calculé avec ventes.prix_unitaire (prix figé), pas produits.prix.
    # INNER JOIN : une catégorie sans vente n'apparaît pas (aucune ligne à 0).
    # Tri secondaire par catégorie : ordre stable si deux CA sont égaux.
    return connexion.execute(
        "SELECT p.categorie AS categorie, SUM(v.quantite) AS nb_articles, "
        "ROUND(SUM(v.quantite * v.prix_unitaire), 2) AS ca "
        "FROM ventes v JOIN produits p ON p.id = v.produit_id "
        "GROUP BY p.categorie ORDER BY ca DESC, p.categorie"
    ).fetchall()


def top_produits(connexion, limite=5):
    """BONUS – Les produits les plus vendus en quantité."""
    # Classement en QUANTITÉ vendue (US7), le CA est ajouté pour information (RG10).
    # Tri secondaire par référence : départage stable des égalités.
    # LIMIT ? : la limite est une valeur, donc paramétrée comme les autres.
    return connexion.execute(
        "SELECT p.reference AS reference, p.nom AS nom, "
        "SUM(v.quantite) AS quantite_vendue, "
        "ROUND(SUM(v.quantite * v.prix_unitaire), 2) AS ca "
        "FROM ventes v JOIN produits p ON p.id = v.produit_id "
        "GROUP BY p.id ORDER BY quantite_vendue DESC, p.reference LIMIT ?",
        (limite,),
    ).fetchall()
