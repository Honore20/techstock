"""Tests métier MET-01 à MET-04, MET-11, MET-14, MET-15 et cas limites LIM-01 à LIM-08.

MET-01, MET-02, LIM-01, LIM-03 (est_en_alerte) et FON-05 sont dans test_techstock.py.
Le stock est toujours relu EN BASE après une vente.
"""
import pytest

import database
import metier


@pytest.fixture
def base(connexion):
    """Base en mémoire avec les 24 produits de data/produits.csv."""
    metier.importer_produits(connexion)
    return connexion


def _stock(connexion, reference):
    return database.trouver_par_reference(connexion, reference)["quantite"]


def _nb_ventes(connexion):
    return connexion.execute("SELECT COUNT(*) FROM ventes").fetchone()[0]


def _refs_en_alerte(connexion):
    return [p["reference"] for p in database.produits_en_alerte(connexion)]


def test_met03_vente_du_stock_exact(base):
    montant, nouveau_stock, alerte = metier.enregistrer_vente(base, "REF004", 2)
    assert montant == pytest.approx(659.98)
    assert nouveau_stock == 0
    assert alerte is True
    assert _stock(base, "REF004") == 0


def test_met04_alerte_declenchee_sous_le_seuil(base):
    # REF002 : stock 12, seuil 5
    _, stock, alerte = metier.enregistrer_vente(base, "REF002", 5)
    assert (stock, alerte) == (7, False)
    _, stock, alerte = metier.enregistrer_vente(base, "REF002", 3)
    assert (stock, alerte) == (4, True)
    assert "REF002" in _refs_en_alerte(base)


def test_met11_alertes_apres_import(base):
    # Tri par stock croissant : REF011 (0), REF004 (2), REF022 (4)
    assert _refs_en_alerte(base) == ["REF011", "REF004", "REF022"]
    assert metier.statistiques(base)["alertes"] == 3


def test_met14_valeur_du_stock_apres_import(base):
    assert database.valeur_stock(base) == pytest.approx(21918.48)
    # Contre-calcul indépendant : somme prix x quantité en Python
    calcul_main = sum(p["prix"] * p["quantite"] for p in database.lister_produits(base))
    assert round(calcul_main, 2) == pytest.approx(21918.48)


def test_met15_ca_apres_une_vente(base):
    metier.enregistrer_vente(base, "REF001", 5)
    stats = metier.statistiques(base)
    assert stats["ca_total"] == pytest.approx(99.50)
    assert stats["valeur_stock"] == pytest.approx(21818.98)
    assert stats["nb_produits"] == 24


def test_met_exemple_1_4_vente_ref004(base):
    """Exemple 1.4 du support : 1 x REF004 -> 329,99 EUR, stock 1, alerte, stock 21 588,49 EUR."""
    montant, stock, alerte = metier.enregistrer_vente(base, "REF004", 1)
    assert (montant, stock, alerte) == (pytest.approx(329.99), 1, True)
    assert database.valeur_stock(base) == pytest.approx(21588.49)


def test_met_statistiques_apres_import(base):
    stats = metier.statistiques(base)
    assert stats["nb_produits"] == 24
    assert stats["valeur_stock"] == pytest.approx(21918.48)
    assert stats["ca_total"] == 0
    assert stats["alertes"] == 3


# --- Cas limites -------------------------------------------------------------------
@pytest.mark.parametrize("quantite", [0, -2, 2.5, "5", True])
def test_lim01_lim02_quantite_invalide_refusee(base, quantite):
    """LIM-01 (0), LIM-02 (-2) et autres types invalides : refus, base inchangée."""
    with pytest.raises(metier.ErreurMetier):
        metier.enregistrer_vente(base, "REF001", quantite)
    assert _stock(base, "REF001") == 45
    assert _nb_ventes(base) == 0


def test_lim03_alerte_sql_quantite_egale_seuil(base):
    """LIM-03 (database.produits_en_alerte) : 5 x REF003 -> stock 3 = seuil 3 -> en alerte."""
    assert "REF003" not in _refs_en_alerte(base)
    metier.enregistrer_vente(base, "REF003", 5)
    assert _stock(base, "REF003") == 3
    assert "REF003" in _refs_en_alerte(base)


def test_lim04_prix_zero_accepte(connexion):
    produit = metier.ajouter_produit(connexion, {
        "reference": "REF200", "nom": "Goodies", "categorie": "Accessoire", "prix": "0",
        "quantite": "10", "seuil_alerte": "", "fournisseur": ""})
    assert produit["prix"] == 0.0
    assert database.trouver_par_reference(connexion, "REF200")["prix"] == 0.0


def test_lim05_reference_en_minuscules_trouvee(base):
    montant, stock, _ = metier.enregistrer_vente(base, "ref001", 1)
    assert (montant, stock) == (pytest.approx(19.90), 44)
    assert _stock(base, "REF001") == 44
    metier.enregistrer_vente(base, "  Ref001 ", 1)  # espaces autour : même produit
    assert _stock(base, "REF001") == 43


def test_lim07_statistiques_sans_vente_valent_zero(connexion):
    # Base vide : SUM() renverrait NULL (None) sans COALESCE
    stats = metier.statistiques(connexion)
    assert stats["ca_total"] == 0 and stats["ca_total"] is not None
    assert stats["valeur_stock"] == 0 and stats["valeur_stock"] is not None
    assert (stats["nb_produits"], stats["alertes"]) == (0, 0)
    metier.importer_produits(connexion)
    assert database.chiffre_affaires_total(connexion) == 0


def test_lim08_quantite_un_million_refusee(base):
    with pytest.raises(metier.ErreurMetier, match="(?i)stock insuffisant"):
        metier.enregistrer_vente(base, "REF001", 1_000_000)
    assert _stock(base, "REF001") == 45
    assert _nb_ventes(base) == 0


@pytest.mark.parametrize("reference", ["REF999", "", "   ", None])
def test_rg4_reference_inconnue_ou_vide_refusee(base, reference):
    with pytest.raises(metier.ErreurMetier):
        metier.enregistrer_vente(base, reference, 1)
    assert _nb_ventes(base) == 0
