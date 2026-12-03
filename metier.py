"""Couche MÉTIER – règles de gestion RG1 à RG10 de la boutique TechStock.

Règles :
- jamais de print() ni d'input() ici : on RETOURNE un résultat ou on LÈVE ErreurMetier ;
- on utilise csv_service, validation et database, jamais l'inverse ;
- c'est ICI (et seulement ici) que l'on valide en base avec connexion.commit(),
  ou que l'on annule avec connexion.rollback() en cas d'erreur.
"""
import config
import csv_service
import database
from validation import ErreurValidation, valider_produit


class ErreurMetier(Exception):
    """Levée quand une opération viole une règle de gestion."""


def lire_csv_verifie(chemin, colonnes):
    """Lit un CSV (csv_service.lire_csv) et vérifie que toutes les `colonnes` attendues
    sont présentes dans l'en-tête. Sinon, lève ErreurMetier en nommant les colonnes
    manquantes. Retourne la liste des lignes.
    """
    # TODO (étape 4)
    raise NotImplementedError


def importer_produits(connexion, chemin=config.CSV_PRODUITS):
    """Importe produits.csv dans la base (RG1, RG8).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_PRODUITS). Pour chaque ligne :
    valider, refuser les références déjà vues (set), insérer. Un seul commit() à la fin.
    Le fichier config.EXPORT_DIR / "rejets_produits.csv" est TOUJOURS réécrit (même vide,
    avec son en-tête) : colonnes "ligne" (numéro dans le fichier) + colonnes d'origine + "erreur".
    Retourne (nombre_de_produits_importes, liste_des_rejets).
    """
    # TODO (étapes 4 et 5)
    raise NotImplementedError


def reinitialiser_et_importer(connexion, chemin_produits=config.CSV_PRODUITS):
    """Vide la base puis réimporte produits.csv (choix 1 du menu).

    Lisez et vérifiez le CSV AVANT de vider les tables : si le fichier est absent ou mal
    formé, la base ne doit PAS être touchée. Vider + importer = une seule transaction.
    Retourne le même résultat que importer_produits.
    BONUS : ajoutez un paramètre chemin_ventes=config.CSV_VENTES et réimportez aussi
    l'historique des ventes dans la même transaction.
    """
    # TODO (étape 5)
    raise NotImplementedError


def enregistrer_vente(connexion, reference, quantite):
    """Enregistre une vente du jour (RG4, RG5, RG6, RG10).

    Vérifications : quantité > 0, produit existant, stock suffisant.
    Insère la vente ET met à jour le stock, puis UN SEUL commit().
    En cas d'erreur SQLite entre les deux écritures : rollback() puis relancer l'erreur.
    Retourne (montant, nouveau_stock, alerte) où alerte est un booléen (RG6).
    Lève ErreurMetier avec un message clair en cas de refus.
    """
    # TODO (étape 6) – écrivez d'abord le pseudo-code sur papier !
    raise NotImplementedError


def statistiques(connexion):
    """Retourne un dictionnaire d'indicateurs.

    Socle : {"nb_produits", "valeur_stock", "ca_total", "alertes"}
    Bonus : ajouter "ca_par_categorie" et "top_produits".
    """
    # TODO (étape 7)
    raise NotImplementedError


# ---------------------------------------------------------------- BONUS
def importer_ventes(connexion, chemin=config.CSV_VENTES):
    """BONUS – Importe l'historique des ventes (RG8, RG9 : le stock n'est PAS modifié).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_VENTES), un commit() à la fin,
    rejets dans exports/rejets_ventes.csv. Retourne (nombre_importees, rejets).
    """
    # TODO (étape 6, bonus)
    raise NotImplementedError


def ajouter_produit(connexion, donnees):
    """BONUS – Ajoute un produit saisi au clavier (réutilise valider_produit, RG1), puis commit()."""
    # TODO (étape 6, bonus)
    raise NotImplementedError


def changer_prix(connexion, reference, nouveau_prix):
    """BONUS – Modifie le prix d'un produit existant (RG2), puis commit()."""
    # TODO (étape 6, bonus)
    raise NotImplementedError


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit jamais vendu (RG7), puis commit()."""
    # TODO (étape 6, bonus)
    raise NotImplementedError


def exporter_rapports(connexion):
    """BONUS – Écrit alertes_stock.csv (et les autres rapports) dans config.EXPORT_DIR."""
    # TODO (étape 7, bonus)
    raise NotImplementedError
