"""Couche MÉTIER – règles de gestion RG1 à RG10 de la boutique TechStock.

Règles :
- jamais de print() ni d'input() ici : on RETOURNE un résultat ou on LÈVE ErreurMetier ;
- on utilise csv_service, validation et database, jamais l'inverse ;
- c'est ICI (et seulement ici) que l'on valide en base avec connexion.commit(),
  ou que l'on annule avec connexion.rollback() en cas d'erreur.
"""
import sqlite3
from datetime import date

import config
import csv_service
import database
from validation import ErreurValidation, convertir_prix, valider_produit, valider_vente


# En-têtes des rapports exportés : noms des colonnes SQL, explicites pour le lecteur
COLONNES_ALERTES = ["reference", "nom", "categorie", "quantite", "seuil_alerte", "fournisseur"]
COLONNES_CA_CATEGORIE = ["categorie", "nb_articles", "ca"]
COLONNES_TOP_PRODUITS = ["reference", "nom", "quantite_vendue", "ca"]


class ErreurMetier(Exception):
    """Levée quand une opération viole une règle de gestion."""


def lire_csv_verifie(chemin, colonnes):
    """Lit un CSV (csv_service.lire_csv) et vérifie que toutes les `colonnes` attendues
    sont présentes dans l'en-tête. Sinon, lève ErreurMetier en nommant les colonnes
    manquantes. Retourne la liste des lignes.
    """
    # On lit l'en-tête à part : il est vérifié même si le fichier n'a aucune ligne de données
    entete = csv_service.lire_entete(chemin)
    manquantes = [colonne for colonne in colonnes if colonne not in entete]
    if manquantes:
        raise ErreurMetier(f"Fichier {chemin} : colonne(s) manquante(s) dans l'en-tête : "
                           f"{', '.join(manquantes)}")
    return csv_service.lire_csv(chemin)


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


def _creer_rejet(numero, ligne, erreur, colonnes=config.COLONNES_PRODUITS):
    """Construit la ligne du rapport de rejets : numéro, valeurs d'origine, raison.

    colonnes : colonnes d'origine à recopier (produits par défaut, ventes pour l'historique).
    """
    rejet = {"ligne": numero}
    for colonne in colonnes:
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
    # Toutes les vérifications AVANT la première écriture : un refus ne laisse rien à annuler
    produit = _verifier_vente(connexion, reference, quantite)
    prix_unitaire = produit["prix"]  # RG10 : prix actuel, figé dans la vente
    montant = round(prix_unitaire * quantite, 2)  # arrondi au centime (19.90 * 5 = 99.5)
    nouveau_stock = produit["quantite"] - quantite  # RG5
    date_vente = date.today().isoformat()  # AAAA-MM-JJ, la vente est datée du jour
    try:
        # Deux écritures dans la même transaction (ouverte implicitement par l'INSERT)
        database.inserer_vente(connexion, produit["id"], date_vente, quantite, prix_unitaire)
        database.modifier_quantite(connexion, produit["id"], nouveau_stock)
        connexion.commit()  # un seul commit : la vente et le stock sont validés ensemble
    except sqlite3.Error:
        # Pas de vente enregistrée sans baisse du stock : on annule tout, puis main.py affiche l'erreur
        connexion.rollback()
        raise
    alerte = est_en_alerte(nouveau_stock, produit["seuil_alerte"])
    return montant, nouveau_stock, alerte


def est_en_alerte(quantite, seuil_alerte):
    """RG6 : vrai si le stock a atteint ou passé le seuil (réutilisé par l'affichage du menu)."""
    return quantite <= seuil_alerte  # <= et non < : à 5 pour un seuil de 5, on recommande déjà


def _verifier_vente(connexion, reference, quantite):
    """Contrôles RG4 d'une vente ; retourne le produit (sqlite3.Row) ou lève ErreurMetier."""
    reference_propre = _normaliser_reference(reference)
    # bool exclu : True est un int pour Python, mais « vendre True unités » n'a pas de sens
    if not isinstance(quantite, int) or isinstance(quantite, bool) or quantite <= 0:
        raise ErreurMetier(f"quantité invalide ({quantite}) : un entier supérieur à 0 est attendu")
    # Produit avant stock : sans produit, il n'y a pas de stock à comparer
    produit = database.trouver_par_reference(connexion, reference_propre)
    if produit is None:
        raise ErreurMetier(f"produit introuvable : {reference_propre}")
    if quantite > produit["quantite"]:
        raise ErreurMetier(f"Stock insuffisant : {produit['quantite']} en stock, "
                           f"{quantite} demandé(s)")
    return produit


def _normaliser_reference(reference):
    """Retourne la référence sans espaces et en majuscules, ou lève ErreurMetier si vide."""
    # "ref001" doit trouver REF001 : on normalise avant de chercher (la base compare à l'identique)
    reference_propre = (reference or "").strip().upper()
    if not reference_propre:
        raise ErreurMetier("référence manquante")
    return reference_propre


def statistiques(connexion):
    """Retourne un dictionnaire d'indicateurs.

    Socle : {"nb_produits", "valeur_stock", "ca_total", "alertes"}
    Bonus : ajouter "ca_par_categorie" et "top_produits".
    """
    # Simple lecture : aucune écriture, donc ni commit() ni rollback()
    return {
        # len() de fonctions existantes : pas de requête en double à maintenir
        "nb_produits": len(database.lister_produits(connexion)),
        "valeur_stock": database.valeur_stock(connexion),
        "ca_total": database.chiffre_affaires_total(connexion),
        "alertes": len(database.produits_en_alerte(connexion)),  # RG6
        # Bonus : listes de dict (et non de sqlite3.Row) pour être lisibles partout
        "ca_par_categorie": _en_dicts(database.ca_par_categorie(connexion)),
        "top_produits": _en_dicts(database.top_produits(connexion)),
    }


def _en_dicts(lignes):
    """Convertit des sqlite3.Row en dictionnaires (clés = noms des colonnes SQL)."""
    return [dict(ligne) for ligne in lignes]


# ---------------------------------------------------------------- BONUS
def importer_ventes(connexion, chemin=config.CSV_VENTES):
    """BONUS – Importe l'historique des ventes (RG8, RG9 : le stock n'est PAS modifié).

    Lecture avec lire_csv_verifie(chemin, config.COLONNES_VENTES), un commit() à la fin,
    rejets dans exports/rejets_ventes.csv. Retourne (nombre_importees, rejets).
    """
    # Lecture AVANT toute écriture : fichier absent ou mal formé => l'historique reste intact
    lignes = lire_csv_verifie(chemin, config.COLONNES_VENTES)
    try:
        # RG12 : on remplace l'historique (jamais doublé), les ventes du comptoir restent
        database.supprimer_ventes_historiques(connexion)
        nb_importees, rejets = _importer_lignes_ventes(connexion, lignes)
        colonnes_rejets = ["ligne"] + config.COLONNES_VENTES + ["erreur"]
        # Toujours réécrit, même vide, comme pour les produits
        csv_service.ecrire_csv(config.EXPORT_DIR / "rejets_ventes.csv", rejets, colonnes_rejets)
        connexion.commit()  # un seul commit : suppression et nouvel historique ensemble
    except Exception:
        # Toute erreur (disque, SQL...) annule aussi la suppression de l'ancien historique
        connexion.rollback()
        raise
    return nb_importees, rejets


def _importer_lignes_ventes(connexion, lignes):
    """Valide et insère chaque vente historique (sans commit). Retourne (nombre, rejets)."""
    nb_importees = 0
    rejets = []
    for numero, ligne in enumerate(lignes, start=2):  # ligne 1 = en-tête
        try:
            vente, produit = _preparer_vente(connexion, ligne)
        except ErreurValidation as erreur:
            # RG8 : on note le rejet et on continue
            rejets.append(_creer_rejet(numero, ligne, erreur, config.COLONNES_VENTES))
            continue
        # RG11 : ventes.csv n'a pas de prix, on prend le prix actuel du produit.
        # RG9 : le stock n'est PAS modifié, ces ventes sont déjà passées.
        database.inserer_vente_historique(connexion, produit["id"], vente["date"],
                                          vente["quantite"], produit["prix"])
        nb_importees += 1
    return nb_importees, rejets


def _preparer_vente(connexion, ligne):
    """Retourne (vente validée, produit) ou lève ErreurValidation (ligne à rejeter)."""
    vente = valider_vente(ligne)
    produit = database.trouver_par_reference(connexion, vente["reference"])
    if produit is None:
        # Exemple : REF008, rejeté à l'import des produits, n'existe pas en base
        raise ErreurValidation(f"produit inconnu ({vente['reference']})")
    return vente, produit


def ajouter_produit(connexion, donnees):
    """BONUS – Ajoute un produit saisi au clavier (réutilise valider_produit, RG1), puis commit()."""
    # RG13 : mêmes règles qu'à l'import. Une ErreurValidation n'est pas convertie :
    # main.py l'attrape déjà avec ErreurMetier (une seule ligne, valable aussi pour changer_prix).
    produit = valider_produit(donnees)
    # RG1 : le set de l'import ne sert pas ici, c'est la base qui connaît les références
    if database.trouver_par_reference(connexion, produit["reference"]) is not None:
        raise ErreurMetier(f"la référence {produit['reference']} existe déjà (RG1)")
    database.inserer_produit(connexion, produit)
    connexion.commit()
    return produit


def changer_prix(connexion, reference, nouveau_prix):
    """BONUS – Modifie le prix d'un produit existant (RG2), puis commit()."""
    reference_propre = _normaliser_reference(reference)
    # RG2 : même contrôle qu'à l'import ("7,50" accepté ; vide, négatif, "abc" refusés)
    prix = convertir_prix(nouveau_prix)
    # RG10 : seul le catalogue change, les ventes passées gardent leur prix_unitaire
    if database.modifier_prix(connexion, reference_propre, prix) == 0:
        raise ErreurMetier(f"produit introuvable : {reference_propre}")
    connexion.commit()
    return prix


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit jamais vendu (RG7), puis commit()."""
    reference_propre = _normaliser_reference(reference)
    produit = database.trouver_par_reference(connexion, reference_propre)
    if produit is None:
        raise ErreurMetier(f"produit introuvable : {reference_propre}")
    nb_ventes = database.compter_ventes_produit(connexion, produit["id"])
    if nb_ventes > 0:
        # RG7 : effacer le produit ferait perdre l'historique des ventes (et le CA)
        raise ErreurMetier(f"suppression refusée : {reference_propre} a déjà {nb_ventes} "
                           f"vente(s), son historique doit être conservé (RG7)")
    database.supprimer_produit(connexion, reference_propre)
    connexion.commit()


def exporter_rapports(connexion):
    """BONUS – Écrit alertes_stock.csv (et les autres rapports) dans config.EXPORT_DIR."""
    # Simple lecture de la base : ni commit() ni rollback().
    # On retourne la liste des chemins écrits : main.py n'a qu'à les afficher,
    # et le nombre de rapports peut changer sans modifier l'appelant.
    rapports = [
        ("alertes_stock.csv", database.produits_en_alerte(connexion), COLONNES_ALERTES),
        ("ca_par_categorie.csv", database.ca_par_categorie(connexion), COLONNES_CA_CATEGORIE),
        ("top_produits.csv", database.top_produits(connexion), COLONNES_TOP_PRODUITS),
    ]
    chemins = []
    for nom_fichier, lignes, colonnes in rapports:
        chemin = config.EXPORT_DIR / nom_fichier
        # DictWriter attend des dict : on convertit les sqlite3.Row.
        # Liste vide -> fichier avec seulement l'en-tête (ecrire_csv l'écrit toujours).
        csv_service.ecrire_csv(chemin, _en_dicts(lignes), colonnes)
        chemins.append(chemin)
    return chemins
