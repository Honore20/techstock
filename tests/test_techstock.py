"""Tests automatisés – à compléter (étape 9). Lancer : python -m pytest -v

Ces 3 exemples échouent tant que le code n'est pas écrit (NotImplementedError) : normal.
"""
import pytest

import metier
from validation import ErreurValidation, convertir_prix


# --- Exemple fourni : un test de validation (passe après l'étape 4) -------------
def test_prix_avec_virgule():
    assert convertir_prix("7,50") == 7.5


# --- Exemple fourni : un test qui attend une exception (passe après l'étape 4) --
def test_prix_vide_refuse():
    with pytest.raises(ErreurValidation):
        convertir_prix("")


# --- Exemple fourni : un test qui utilise la base en mémoire (fixture) ----------
# Passe seulement quand les étapes 3, 4 et 5 sont terminées ET que le dictionnaire
# CATEGORIES de config.py est complet (sinon des produits valides sont rejetés).
def test_import_produits(connexion):
    nb, rejets = metier.importer_produits(connexion)
    assert nb == 24
    assert len(rejets) == 8


# --- À VOUS : au moins 5 tests du socle (voir partie 7 du support) --------------
# test_vente_decremente_stock        (MET-01) : relisez aussi le stock EN BASE
# test_vente_superieure_au_stock     (MET-02)
# test_vente_quantite_nulle          (LIM-01)
# test_alerte_quantite_egale_seuil   (LIM-03)
# test_recherche_avec_accents        (FON-05)
