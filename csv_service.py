"""Couche DONNÉES – lecture et écriture de fichiers CSV.

Règle : ce module ne connaît AUCUNE règle métier. Il lit et écrit, c'est tout.
"""
import csv

import config


def lire_csv(chemin):
    """Lit un fichier CSV (séparateur config.SEPARATEUR, encodage UTF-8).

    Retourne une liste de dictionnaires (une entrée par ligne, clés = noms de colonnes).
    Lève FileNotFoundError avec un message clair si le fichier n'existe pas.
    """
    # TODO (étape 3)
    raise NotImplementedError


def ecrire_csv(chemin, lignes, colonnes):
    """Écrit une liste de dictionnaires dans un fichier CSV avec un en-tête.

    chemin  : Path du fichier à créer (le dossier parent est créé s'il n'existe pas)
    lignes  : liste de dictionnaires
    colonnes: liste des noms de colonnes, dans l'ordre souhaité
    Astuce : DictWriter(..., extrasaction="ignore") ignore les clés en trop.
    """
    # TODO (étape 3)
    raise NotImplementedError
