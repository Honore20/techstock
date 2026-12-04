"""Tests des bonus réalisés : DON-15 à DON-17, BDD-03, MET-05 à MET-10, MET-12, MET-13,
CSV-07, top 5, RG9, RG12 et RG13."""
import pytest

import csv_service
import database
import metier
from validation import ErreurValidation, valider_date

CA_PAR_CATEGORIE_ATTENDU = {
    "Écran": 776.99, "Composant": 632.60, "Périphérique": 358.80, "Câble": 267.00,
    "Réseau": 218.00, "Impression": 199.00, "Stockage": 179.80, "Audio": 139.90,
    "Énergie": 99.60, "Accessoire": 44.70,
}


@pytest.fixture
def base(connexion):
    metier.importer_produits(connexion)
    return connexion


@pytest.fixture
def base_avec_ventes(base):
    """Produits + historique des ventes ; retourne (connexion, {ligne: erreur})."""
    _, rejets = metier.importer_ventes(base)
    return base, {rejet["ligne"]: rejet["erreur"] for rejet in rejets}


def _nb_ventes(connexion):
    return connexion.execute("SELECT COUNT(*) FROM ventes").fetchone()[0]


def _stocks(connexion):
    return {p["reference"]: p["quantite"] for p in database.lister_produits(connexion)}


def produit_saisi(**modifs):
    donnees = {"reference": "REF100", "nom": "Souris ergonomique", "categorie": "Périphérique",
               "prix": "34.90", "quantite": "15", "seuil_alerte": "4", "fournisseur": "InfoDistrib"}
    donnees.update(modifs)
    return donnees


# --- Import de l'historique des ventes -----------------------------------------------
def test_bdd03_23_ventes_importees(base):
    nb, rejets = metier.importer_ventes(base)
    assert (nb, len(rejets)) == (23, 5)
    assert _nb_ventes(base) == 23


def test_don15_vente_date_invalide(base_avec_ventes):
    _, rejets = base_avec_ventes
    with pytest.raises(ErreurValidation, match="date invalide"):
        valider_date("2026-13-10")
    assert "date invalide" in rejets[14]


def test_don16_vente_quantite_texte(base_avec_ventes):
    _, rejets = base_avec_ventes
    assert "quantite" in rejets[17]  # "deux"
    assert "quantite" in rejets[21]  # REF015, quantité 0


def test_don17_vente_produit_inconnu(base_avec_ventes):
    _, rejets = base_avec_ventes
    assert "produit inconnu" in rejets[11]  # REF999
    assert "produit inconnu" in rejets[26]  # REF008, rejeté à l'import des produits
    assert sorted(rejets) == [11, 14, 17, 21, 26]


def test_rg9_historique_ne_touche_pas_au_stock(base):
    avant = _stocks(base)
    metier.importer_ventes(base)
    assert _stocks(base) == avant


def test_rg12_reimport_historique_sans_doublon_et_comptoir_garde(base):
    metier.enregistrer_vente(base, "REF001", 5)  # vente du comptoir
    metier.importer_ventes(base)
    metier.importer_ventes(base)
    assert _nb_ventes(base) == 24  # 23 historiques + 1 comptoir
    assert database.chiffre_affaires_total(base) == pytest.approx(2916.39 + 99.50)


# --- Statistiques bonus --------------------------------------------------------------
def test_met12_ca_total_apres_import_des_ventes(base_avec_ventes):
    connexion, _ = base_avec_ventes
    assert database.chiffre_affaires_total(connexion) == pytest.approx(2916.39)


def test_met13_somme_ca_par_categorie_egale_ca_total(base_avec_ventes):
    connexion, _ = base_avec_ventes
    lignes = database.ca_par_categorie(connexion)
    detail = {ligne["categorie"]: ligne["ca"] for ligne in lignes}
    assert detail == pytest.approx(CA_PAR_CATEGORIE_ATTENDU)
    total = sum(detail.values())
    assert total == pytest.approx(database.chiffre_affaires_total(connexion))
    assert [l["ca"] for l in lignes] == sorted(detail.values(), reverse=True)


def test_top5_produits_les_plus_vendus(base_avec_ventes):
    connexion, _ = base_avec_ventes
    top = database.top_produits(connexion)
    # REF016 : 10 + 15 ; REF001 : 3 + 2 + 4 ; égalité REF019 / REF027 (4) départagée par référence
    assert [p["reference"] for p in top] == ["REF016", "REF001", "REF006", "REF005", "REF019"]
    assert [p["quantite_vendue"] for p in top] == [25, 9, 6, 5, 4]
    assert metier.statistiques(connexion)["top_produits"][0]["reference"] == "REF016"


def test_csv07_export_des_3_rapports(base_avec_ventes, exports_temporaires):
    connexion, _ = base_avec_ventes
    chemins = metier.exporter_rapports(connexion)
    assert sorted(c.name for c in chemins) == ["alertes_stock.csv", "ca_par_categorie.csv",
                                               "top_produits.csv"]
    assert all(c.parent == exports_temporaires for c in chemins)
    premiere = (exports_temporaires / "alertes_stock.csv").read_text(encoding="utf-8").splitlines()[0]
    assert premiere == "reference;nom;categorie;quantite;seuil_alerte;fournisseur"
    alertes = csv_service.lire_csv(exports_temporaires / "alertes_stock.csv")
    assert [a["reference"] for a in alertes] == ["REF011", "REF004", "REF022"]
    assert len(csv_service.lire_csv(exports_temporaires / "top_produits.csv")) == 5
    assert len(csv_service.lire_csv(exports_temporaires / "ca_par_categorie.csv")) == 10


# --- Gestion du catalogue ------------------------------------------------------------
def test_met05_prix_de_vente_fige(base):
    metier.enregistrer_vente(base, "REF001", 5)
    metier.changer_prix(base, "REF001", "25.00")
    prix_vente = base.execute("SELECT prix_unitaire FROM ventes").fetchone()[0]
    assert prix_vente == pytest.approx(19.90)
    assert database.chiffre_affaires_total(base) == pytest.approx(99.50)


def test_met06_ajout_produit_valide(base):
    metier.ajouter_produit(base, produit_saisi(reference="ref100"))  # RG13 : minuscules acceptées
    produit = database.trouver_par_reference(base, "REF100")
    assert produit is not None
    assert (produit["prix"], produit["quantite"], produit["seuil_alerte"]) == (34.9, 15, 4)
    assert len(database.lister_produits(base)) == 25


def test_met07_ajout_doublon_refuse(base):
    with pytest.raises(metier.ErreurMetier, match="REF001"):
        metier.ajouter_produit(base, produit_saisi(reference="REF001"))
    assert len(database.lister_produits(base)) == 24
    assert database.trouver_par_reference(base, "REF001")["nom"] == "Souris sans fil"


@pytest.mark.parametrize("modif", [{"categorie": "Jouets"}, {"prix": "abc"}, {"prix": "-1"},
                                   {"quantite": "-3"}, {"nom": "  "}])
def test_rg13_ajout_invalide_refuse_rien_enregistre(base, modif):
    with pytest.raises(ErreurValidation):
        metier.ajouter_produit(base, produit_saisi(**modif))
    assert database.trouver_par_reference(base, "REF100") is None


def test_met08_modification_de_prix(base):
    assert metier.changer_prix(base, "REF002", "74,90") == 74.9
    assert database.trouver_par_reference(base, "REF002")["prix"] == 74.9


@pytest.mark.parametrize("prix", ["", "abc", "-1", "nan", "inf"])
def test_met08_prix_invalide_refuse(base, prix):
    with pytest.raises(ErreurValidation):
        metier.changer_prix(base, "REF002", prix)
    assert database.trouver_par_reference(base, "REF002")["prix"] == 79.9


def test_met08_changer_prix_produit_inconnu(base):
    with pytest.raises(metier.ErreurMetier, match="introuvable"):
        metier.changer_prix(base, "REF999", "10")


def test_met09_suppression_produit_vendu_refusee(base):
    metier.enregistrer_vente(base, "REF001", 1)
    with pytest.raises(metier.ErreurMetier, match="RG7"):
        metier.supprimer_produit(base, "REF001")
    assert database.trouver_par_reference(base, "REF001") is not None
    assert _nb_ventes(base) == 1


def test_met10_suppression_produit_jamais_vendu(base):
    metier.supprimer_produit(base, "REF030")
    assert database.trouver_par_reference(base, "REF030") is None
    assert len(database.lister_produits(base)) == 23
