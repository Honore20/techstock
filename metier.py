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
    lignes = csv_service.lire_csv(chemin)
    if not lignes:
        # En-tête seul (ou fichier vide) : rien à importer, donc rien à vérifier
        return lignes
    # DictReader donne à chaque ligne les clés de l'en-tête : la 1re ligne suffit
    entete = lignes[0].keys()
    manquantes = [colonne for colonne in colonnes if colonne not in entete]
    if manquantes:
        raise ErreurMetier(f"Fichier {chemin} : colonne(s) manquante(s) dans l'en-tête : "
                           f"{', '.join(manquantes)}")
    return lignes


def importer_produits(connexion, chemin=config.CSV_PRODUITS):
    """Importe produits.csv dans la base (RG1, RG8).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_PRODUITS). Pour chaque ligne :
    valider, refuser les références déjà vues (set), insérer. Un seul commit() à la fin.
    Le fichier config.EXPORT_DIR / "rejets_produits.csv" est TOUJOURS réécrit (même vide,
    avec son en-tête) : colonnes "ligne" (numéro dans le fichier) + colonnes d'origine + "erreur".
    Retourne (nombre_de_produits_importes, liste_des_rejets).
    """
    lignes = lire_csv_verifie(chemin, config.COLONNES_PRODUITS)
    nb_importes, rejets = _importer_lignes_produits(connexion, lignes)
    # Toujours réécrit, même vide : le gérant ne lit pas un ancien rapport par erreur
    colonnes_rejets = ["ligne"] + config.COLONNES_PRODUITS + ["erreur"]
    csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_produits.csv", rejets, colonnes_rejets)
    # Un seul commit : tous les produits valides sont enregistrés ensemble
    connexion.commit()
    return nb_importes, rejets


def _importer_lignes_produits(connexion, lignes):
    """Valide et insère chaque ligne (sans commit). Retourne (nombre_importes, rejets)."""
    references_vues = set()  # RG1 : une référence n'est importée qu'une fois
    nb_importes = 0
    rejets = []
    # start=2 : la ligne 1 du fichier est l'en-tête, le gérant retrouve la bonne ligne
    for numero, ligne in enumerate(lignes, start=2):
        try:
            produit = valider_produit(ligne)
            if produit["reference"] in references_vues:
                raise ErreurValidation(f"référence en double ({produit['reference']})")
        except ErreurValidation as erreur:
            # RG8 : on note le rejet et on continue, l'import ne s'arrête jamais
            rejets.append(_creer_rejet(numero, ligne, erreur))
            continue
        references_vues.add(produit["reference"])
        database.inserer_produit(connexion, produit)
        nb_importes += 1
    return nb_importes, rejets


def _creer_rejet(numero, ligne, erreur):
    """Construit la ligne du rapport de rejets : numéro, valeurs d'origine, raison."""
    rejet = {"ligne": numero}
    for colonne in config.COLONNES_PRODUITS:
        rejet[colonne] = ligne.get(colonne)  # valeur brute, telle que dans le fichier
    rejet["erreur"] = str(erreur)
    return rejet


def reinitialiser_et_importer(connexion, chemin_produits=config.CSV_PRODUITS):
    """Vide la base puis réimporte produits.csv (choix 1 du menu).

    Lisez et vérifiez le CSV AVANT de vider les tables : si le fichier est absent ou mal
    formé, la base ne doit PAS être touchée. Vider + importer = une seule transaction.
    Retourne le même résultat que importer_produits.
    BONUS : ajoutez un paramètre chemin_ventes=config.CSV_VENTES et réimportez aussi
    l'historique des ventes dans la même transaction.
    """
    # Lecture AVANT de vider : fichier absent ou mal formé => exception, base intacte
    lire_csv_verifie(chemin_produits, config.COLONNES_PRODUITS)
    try:
        # Le DELETE ouvre une transaction qui ne se termine qu'au commit() de importer_produits
        database.vider_tables(connexion)
        return importer_produits(connexion, chemin_produits)
    except Exception:
        # Toute erreur (disque, SQL...) annule aussi le vidage, puis on la remonte au menu
        connexion.rollback()
        raise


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
