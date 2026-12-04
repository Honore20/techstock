"""Tests automatisés – étape 9. Lancer : .venv/Scripts/python.exe -m pytest -v

Ce fichier garde les 3 exemples fournis et les 5 tests proposés par le kit.
Les autres tests sont rangés par thème :
- test_csv.py        : CSV-01 à CSV-08 (lecture, fichiers de test, exports) ;
- test_validation.py : DON-01 à DON-14, DON-18, FON-01 à FON-04 ;
- test_base.py       : BDD-01 à BDD-10, transaction (rollback) ;
- test_metier.py     : MET-01 à MET-04, MET-11, MET-14, MET-15, LIM-01 à LIM-08 ;
- test_bonus.py      : DON-15 à DON-17, BDD-03, MET-05 à MET-10, MET-12, MET-13, CSV-07.
Tous utilisent la base en mémoire (fixture `connexion` de conftest.py), jamais techstock.db.
"""
import pytest

import database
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


# --- Les 5 tests du socle proposés par le kit -----------------------------------
def _stock_en_base(connexion, reference):
    """Relit le stock dans la base (et non la valeur retournée par la fonction testée)."""
    return database.trouver_par_reference(connexion, reference)["quantite"]


def _nb_ventes(connexion):
    return connexion.execute("SELECT COUNT(*) FROM ventes").fetchone()[0]


def test_vente_decremente_stock(connexion):
    """MET-01 : 5 x REF001 -> 99,50 EUR, stock 45 -> 40 EN BASE, une ligne dans ventes."""
    metier.importer_produits(connexion)
    montant, nouveau_stock, alerte = metier.enregistrer_vente(connexion, "REF001", 5)
    assert montant == pytest.approx(99.50)
    assert nouveau_stock == 40
    assert alerte is False  # 40 > seuil 10
    assert _stock_en_base(connexion, "REF001") == 40
    vente = connexion.execute("SELECT quantite, prix_unitaire FROM ventes").fetchall()
    assert len(vente) == 1
    assert vente[0]["quantite"] == 5
    assert vente[0]["prix_unitaire"] == pytest.approx(19.90)  # RG10 : prix figé


def test_vente_superieure_au_stock(connexion):
    """MET-02 : 1 x REF011 (stock 0) -> refus « stock insuffisant », base inchangée."""
    metier.importer_produits(connexion)
    with pytest.raises(metier.ErreurMetier) as erreur:
        metier.enregistrer_vente(connexion, "REF011", 1)
    assert "stock insuffisant" in str(erreur.value).lower()
    assert _stock_en_base(connexion, "REF011") == 0
    assert _nb_ventes(connexion) == 0


def test_vente_quantite_nulle(connexion):
    """LIM-01 : quantité 0 -> refus avec message clair, stock et ventes inchangés."""
    metier.importer_produits(connexion)
    with pytest.raises(metier.ErreurMetier) as erreur:
        metier.enregistrer_vente(connexion, "REF001", 0)
    assert "quantité" in str(erreur.value)
    assert _stock_en_base(connexion, "REF001") == 45
    assert _nb_ventes(connexion) == 0


def test_alerte_quantite_egale_seuil(connexion):
    """LIM-03 (metier.est_en_alerte) : 5 x REF003, stock 8 -> 3 = seuil 3 -> alerte vraie."""
    metier.importer_produits(connexion)
    _, nouveau_stock, alerte = metier.enregistrer_vente(connexion, "REF003", 5)
    assert nouveau_stock == 3
    assert alerte is True  # RG6 : <= et non <
    assert metier.est_en_alerte(5, 5) is True
    assert metier.est_en_alerte(6, 5) is False


def test_recherche_avec_accents(connexion):
    """FON-05 : "écran", "ÉCRAN", "Écran" -> les 3 mêmes produits REF003, REF004, REF022."""
    metier.importer_produits(connexion)
    for mot_cle in ["écran", "ÉCRAN", "Écran"]:
        references = sorted(p["reference"] for p in database.rechercher_produits(connexion, mot_cle))
        assert references == ["REF003", "REF004", "REF022"], mot_cle
