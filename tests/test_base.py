"""Tests BDD-01 à BDD-10 (partie 7.4) et transaction de vente (rollback)."""
import sqlite3

import pytest

import database
import metier

PRODUIT_TEST = {"reference": "REF900", "nom": "Test", "categorie": "Audio", "prix": 1.0,
                "quantite": 1, "seuil_alerte": 0, "fournisseur": "X"}


def _compter(connexion, table):
    # Nom de table choisi par le test (pas une saisie) : seules 2 valeurs possibles
    requetes = {"produits": "SELECT COUNT(*) FROM produits",
                "ventes": "SELECT COUNT(*) FROM ventes"}
    return connexion.execute(requetes[table]).fetchone()[0]


@pytest.fixture
def base(connexion):
    """Base en mémoire avec les 24 produits de data/produits.csv."""
    metier.importer_produits(connexion)
    return connexion


def test_bdd01_tables_creees(connexion):
    tables = {ligne[0] for ligne in connexion.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert {"produits", "ventes"} <= tables
    assert connexion.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_bdd02_24_produits_importes(base):
    assert _compter(base, "produits") == 24


def test_bdd04_import_rejoue_sans_doublon(base):
    """BDD-04 (manuel dans le support) : choix 1 lancé 2 fois -> toujours 24 produits."""
    metier.reinitialiser_et_importer(base)
    metier.reinitialiser_et_importer(base)
    assert _compter(base, "produits") == 24


def test_bdd05_contrainte_unique(base):
    produit = dict(PRODUIT_TEST, reference="REF001")
    with pytest.raises(sqlite3.IntegrityError):
        database.inserer_produit(base, produit)


def test_bdd06_contrainte_check_prix_negatif(connexion):
    with pytest.raises(sqlite3.IntegrityError):
        database.inserer_produit(connexion, dict(PRODUIT_TEST, prix=-1.0))


def test_bdd07_cle_etrangere(connexion):
    with pytest.raises(sqlite3.IntegrityError):
        database.inserer_vente(connexion, 999, "2026-10-01", 1, 10.0)


def test_bdd08_injection_sql_sans_resultat(base):
    injection = "' OR '1'='1"
    assert database.rechercher_produits(base, injection) == []
    assert database.trouver_par_reference(base, injection) is None
    with pytest.raises(metier.ErreurMetier):
        metier.enregistrer_vente(base, injection, 1)
    assert _compter(base, "produits") == 24
    assert _compter(base, "ventes") == 0


def test_bdd09_persistance_apres_redemarrage(tmp_path):
    """BDD-09 (manuel dans le support) : une base FICHIER dans tmp_path, jamais techstock.db."""
    chemin = tmp_path / "test.db"
    cx = database.get_connexion(chemin)
    database.initialiser_base(cx)
    metier.importer_produits(cx)
    metier.enregistrer_vente(cx, "REF001", 5)
    cx.close()
    # « Redémarrage » : nouvelle connexion, le schéma est relancé (IF NOT EXISTS)
    cx = database.get_connexion(chemin)
    database.initialiser_base(cx)
    assert database.trouver_par_reference(cx, "REF001")["quantite"] == 40
    assert _compter(cx, "ventes") == 1
    cx.close()


def test_bdd10_reimport_csv_absent_garde_les_produits(base, tmp_path):
    metier.enregistrer_vente(base, "REF001", 5)
    with pytest.raises(FileNotFoundError):
        metier.reinitialiser_et_importer(base, tmp_path / "produits_renomme.csv")
    assert _compter(base, "produits") == 24
    assert _compter(base, "ventes") == 1
    assert database.trouver_par_reference(base, "REF001")["quantite"] == 40


def test_bdd10_reimport_csv_mal_forme_garde_les_produits(base, tmp_path):
    fichier = tmp_path / "sans_prix.csv"
    fichier.write_text("reference;nom\nREF001;Souris\n", encoding="utf-8")
    with pytest.raises(metier.ErreurMetier, match="prix"):
        metier.reinitialiser_et_importer(base, fichier)
    assert _compter(base, "produits") == 24


def test_rob02_rollback_si_erreur_sql_pendant_vente(base, monkeypatch):
    """Robustesse RG5 / RG10 : erreur SQL entre l'INSERT de la vente et l'UPDATE du stock
    -> rollback : ni vente fantôme, ni stock modifié."""
    def panne(*args):
        raise sqlite3.OperationalError("panne simulée")
    monkeypatch.setattr(database, "modifier_quantite", panne)
    with pytest.raises(sqlite3.OperationalError):
        metier.enregistrer_vente(base, "REF001", 5)
    assert _compter(base, "ventes") == 0
    assert database.trouver_par_reference(base, "REF001")["quantite"] == 45
