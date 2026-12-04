"""Couche DONNÉES – lecture et écriture de fichiers CSV.

Règle : ce module ne connaît AUCUNE règle métier. Il lit et écrit, c'est tout.
"""
import csv
from pathlib import Path

import config


def _verifier_existence(chemin):
    """Retourne le chemin en Path, ou lève FileNotFoundError s'il n'existe pas."""
    chemin = Path(chemin)  # accepte un str ou un Path
    if not chemin.is_file():
        # Message en français avec le chemin : l'utilisateur sait quel fichier manque
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")
    return chemin


def lire_entete(chemin):
    """Retourne la liste des noms de colonnes (1re ligne du CSV), sans lire les données.

    Fichier vide (0 octet) : liste vide. Lève FileNotFoundError si le fichier n'existe pas.
    """
    chemin = _verifier_existence(chemin)
    with open(chemin, encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=config.SEPARATEUR)
        # fieldnames lit seulement la 1re ligne ; None si le fichier est vide
        if lecteur.fieldnames is None:
            return []
        return list(lecteur.fieldnames)


def lire_csv(chemin):
    """Lit un fichier CSV (séparateur config.SEPARATEUR, encodage UTF-8).

    Retourne une liste de dictionnaires (une entrée par ligne, clés = noms de colonnes).
    Lève FileNotFoundError avec un message clair si le fichier n'existe pas.
    """
    chemin = _verifier_existence(chemin)
    # encoding explicite : sous Windows le défaut n'est pas UTF-8 (accents cassés).
    # newline="" : demandé par le module csv pour gérer correctement les fins de ligne.
    # Les fichiers du kit n'ont pas de BOM, donc "utf-8" suffit.
    with open(chemin, encoding="utf-8", newline="") as fichier:
        lecteur = csv.DictReader(fichier, delimiter=config.SEPARATEUR)
        return list(lecteur)


def ecrire_csv(chemin, lignes, colonnes):
    """Écrit une liste de dictionnaires dans un fichier CSV avec un en-tête.

    chemin  : Path du fichier à créer (le dossier parent est créé s'il n'existe pas)
    lignes  : liste de dictionnaires
    colonnes: liste des noms de colonnes, dans l'ordre souhaité
    Astuce : DictWriter(..., extrasaction="ignore") ignore les clés en trop.
    """
    chemin = Path(chemin)
    # Crée exports/ (ou tout autre dossier) au premier export, sans erreur s'il existe
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as fichier:
        # extrasaction="ignore" : une ligne peut contenir des clés en plus
        # (ex. numéro de ligne interne) sans faire planter l'écriture
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes,
                                  delimiter=config.SEPARATEUR,
                                  extrasaction="ignore")
        ecrivain.writeheader()  # en-tête écrit même si la liste est vide
        ecrivain.writerows(lignes)
