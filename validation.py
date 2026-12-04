"""Couche DONNÉES – nettoyage et validation des lignes lues dans les CSV.

Règle : aucune lecture de fichier, aucun accès à la base ici.
Chaque fonction reçoit des chaînes de caractères brutes et retourne une valeur propre,
ou lève ErreurValidation avec un message compréhensible par le gérant.
"""
import math
import unicodedata
from datetime import datetime

import config


class ErreurValidation(Exception):
    """Levée quand une donnée ne respecte pas les règles de gestion."""


def nettoyer_texte(valeur):
    """Retourne la chaîne sans espaces superflus. None devient "" (chaîne vide)."""
    # DictReader met None dans les colonnes manquantes d'une ligne incomplète (REF031) :
    # on renvoie "" pour que les contrôles suivants disent « manquant » au lieu de planter.
    if valeur is None:
        return ""
    # Décision Q1 : seulement les espaces autour, les espaces internes sont gardés
    return valeur.strip()


def convertir_prix(valeur):
    """Convertit un prix texte en float arrondi au centime (RG2).

    "19.90" -> 19.9   |   "7,50" -> 7.5
    "" -> ErreurValidation("prix manquant")
    "abc" -> ErreurValidation   |   "-3" -> ErreurValidation
    Piège : float("nan") et float("inf") ne lèvent PAS d'erreur en Python, mais ce ne
    sont pas des prix (indice : math.isfinite).
    """
    # Virgule décimale française corrigée (REF006 : "7,50")
    texte = nettoyer_texte(valeur).replace(",", ".")
    if texte == "":
        raise ErreurValidation("prix manquant")
    try:
        prix = float(texte)
    except ValueError:
        raise ErreurValidation(f"prix non numérique ({texte})")
    # float("nan") et float("inf") passent sans erreur : ce ne sont pas des prix
    if not math.isfinite(prix):
        raise ErreurValidation(f"prix non numérique ({texte})")
    if prix < 0:
        raise ErreurValidation(f"prix négatif ({texte})")
    return round(prix, 2)  # RG2 : prix au centime


def convertir_entier(valeur, champ, defaut=None, minimum=0):
    """Convertit un texte en entier >= minimum.

    champ  : nom du champ, utilisé dans les messages d'erreur ("quantite", "seuil_alerte"…)
    defaut : valeur retournée si le texte est vide ; si defaut est None, une valeur vide est une erreur.
    """
    texte = nettoyer_texte(valeur)
    if texte == "":
        # RG3 : le seuil d'alerte vide prend la valeur par défaut
        if defaut is not None:
            return defaut
        raise ErreurValidation(f"{champ} manquante")
    try:
        # int("2.5") lève ValueError : un décimal est refusé, pas arrondi en silence
        nombre = int(texte)
    except ValueError:
        raise ErreurValidation(f"{champ} non entière ({texte})")
    if nombre < minimum:
        if minimum == 0:
            raise ErreurValidation(f"{champ} négative ({texte})")
        raise ErreurValidation(f"{champ} inférieure à {minimum} ({texte})")
    return nombre


def sans_accents(texte):
    """Retourne le texte nettoyé, en minuscules et sans accents ("  Écran " -> "ecran").

    Sert à comparer deux textes sans tenir compte de la casse ni des accents.
    """
    # NFD sépare la lettre de son accent ("É" -> "E" + accent) ;
    # les accents ont la catégorie Unicode "Mn", on les retire.
    decompose = unicodedata.normalize("NFD", nettoyer_texte(texte))
    lettres = [c for c in decompose if unicodedata.category(c) != "Mn"]
    return "".join(lettres).lower()


def normaliser_categorie(valeur):
    """Retourne la forme officielle de la catégorie grâce à config.CATEGORIES.

    "  ecran " -> "Écran". Catégorie inconnue -> ErreurValidation.
    """
    texte = nettoyer_texte(valeur)
    if texte == "":
        raise ErreurValidation("catégorie manquante")
    # Comparaison sans accents ni casse : "ECRAN", "écran", "Ecran" -> "Écran"
    cle_recherchee = sans_accents(texte)
    for cle, forme_officielle in config.CATEGORIES.items():
        if sans_accents(cle) == cle_recherchee:
            return forme_officielle
    raise ErreurValidation(f"catégorie inconnue ({texte})")


def _verifier_ligne_complete(ligne):
    """Lève ErreurValidation si des colonnes attendues valent None (ligne trop courte)."""
    manquantes = [col for col in config.COLONNES_PRODUITS if ligne.get(col) is None]
    if manquantes:
        nb_presentes = len(config.COLONNES_PRODUITS) - len(manquantes)
        raise ErreurValidation(
            f"ligne incomplète : {nb_presentes} colonnes au lieu de "
            f"{len(config.COLONNES_PRODUITS)} (manquantes : {', '.join(manquantes)})")


def _texte_obligatoire(ligne, champ, message):
    """Retourne le texte nettoyé du champ, ou lève ErreurValidation(message) s'il est vide."""
    texte = nettoyer_texte(ligne[champ])
    if texte == "":
        raise ErreurValidation(message)
    return texte


def valider_produit(ligne):
    """Transforme une ligne brute de produits.csv en NOUVEAU dictionnaire propre et typé.

    Clés retournées : reference (majuscules), nom, categorie, prix (float), quantite (int),
    seuil_alerte (int, défaut RG3), fournisseur (défaut RG3).
    Lève ErreurValidation au premier problème rencontré.
    Attention : une ligne incomplète contient des valeurs None (voir cours 2.4).
    """
    # Décision Q2 : la ligne incomplète est signalée en premier, c'est la vraie cause
    _verifier_ligne_complete(ligne)
    # On construit un NOUVEAU dict : la ligne lue dans le CSV n'est jamais modifiée
    return {
        "reference": _texte_obligatoire(ligne, "reference", "référence manquante").upper(),
        "nom": _texte_obligatoire(ligne, "nom", "nom manquant"),
        "categorie": normaliser_categorie(ligne["categorie"]),
        "prix": convertir_prix(ligne["prix"]),
        "quantite": convertir_entier(ligne["quantite"], "quantite"),
        # RG3 : seuil vide -> 5, fournisseur vide -> "Inconnu"
        "seuil_alerte": convertir_entier(ligne["seuil_alerte"], "seuil_alerte",
                                         defaut=config.SEUIL_ALERTE_DEFAUT),
        "fournisseur": nettoyer_texte(ligne["fournisseur"]) or config.FOURNISSEUR_DEFAUT,
    }


# ---------------------------------------------------------------- BONUS (étape 6)
def valider_date(valeur):
    """BONUS – Vérifie le format AAAA-MM-JJ (datetime.strptime). Retourne la date (str)."""
    texte = nettoyer_texte(valeur)
    if texte == "":
        raise ErreurValidation("date manquante")
    try:
        # strptime vérifie aussi le calendrier : le mois 13 ou le 30 février sont refusés
        datetime.strptime(texte, "%Y-%m-%d")
    except ValueError:
        raise ErreurValidation(f"date invalide ({texte}) : format AAAA-MM-JJ attendu")
    return texte


def valider_vente(ligne):
    """BONUS – Valide une ligne de ventes.csv -> {"date", "reference", "quantite" (int >= 1)}."""
    # NOUVEAU dict, comme valider_produit : la ligne lue n'est pas modifiée
    return {
        "date": valider_date(ligne.get("date")),
        "reference": _texte_obligatoire(ligne, "reference", "référence manquante").upper(),
        # minimum=1 : vendre 0 article n'a pas de sens (RG4)
        "quantite": convertir_entier(ligne.get("quantite"), "quantite", minimum=1),
    }
