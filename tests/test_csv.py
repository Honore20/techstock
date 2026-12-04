"""Tests CSV-01 à CSV-08 (partie 7.1) + robustesse ROB-01 (fichier avec BOM).

data/*.csv sont seulement LUS ; tout fichier créé pour un test va dans tmp_path.
"""
import pytest

import config
import csv_service
import database
import metier

ENTETE_PRODUITS = "reference;nom;categorie;prix;quantite;seuil_alerte;fournisseur\n"


def _nb_produits(connexion):
    return connexion.execute("SELECT COUNT(*) FROM produits").fetchone()[0]


def test_csv01_lecture_produits_32_lignes():
    assert len(csv_service.lire_csv(config.CSV_PRODUITS)) == 32


def test_csv02_lecture_ventes_28_lignes():
    assert len(csv_service.lire_csv(config.CSV_VENTES)) == 28


def test_csv03_fichier_absent_message_clair(tmp_path, connexion):
    absent = tmp_path / "absent.csv"
    with pytest.raises(FileNotFoundError) as erreur:
        csv_service.lire_csv(absent)
    assert "absent.csv" in str(erreur.value)  # le message dit QUEL fichier manque
    # Même comportement à travers la couche métier, base non touchée
    with pytest.raises(FileNotFoundError):
        metier.importer_produits(connexion, absent)
    assert _nb_produits(connexion) == 0


def test_csv04_fichier_entete_seul(tmp_path, connexion, exports_temporaires):
    fichier = tmp_path / "vide.csv"
    fichier.write_text(ENTETE_PRODUITS, encoding="utf-8")
    nb, rejets = metier.importer_produits(connexion, fichier)
    assert (nb, rejets) == (0, [])
    assert _nb_produits(connexion) == 0
    # Le rapport de rejets est réécrit même vide : en-tête seul
    lignes = csv_service.lire_csv(exports_temporaires / "rejets_produits.csv")
    assert lignes == []


def test_csv05_accents_conserves(tmp_path, connexion):
    """CSV-05 (manuel dans le support, automatisé ici) : accents intacts en base et à l'export."""
    metier.importer_produits(connexion)
    assert database.trouver_par_reference(connexion, "REF003")["nom"] == "Écran 24 pouces Full HD"
    assert database.trouver_par_reference(connexion, "REF018")["nom"] == "Processeur 8 cœurs"
    chemin = tmp_path / "sous_dossier" / "accents.csv"  # dossier créé par ecrire_csv
    csv_service.ecrire_csv(chemin, [{"nom": "Processeur 8 cœurs", "categorie": "Écran"}],
                           ["nom", "categorie"])
    assert csv_service.lire_csv(chemin) == [{"nom": "Processeur 8 cœurs", "categorie": "Écran"}]


def test_csv06_export_rejets_8_lignes(connexion, exports_temporaires):
    """CSV-06 (manuel dans le support, automatisé ici) : 8 lignes, numéro et raison renseignés."""
    metier.importer_produits(connexion)
    lignes = csv_service.lire_csv(exports_temporaires / "rejets_produits.csv")
    assert len(lignes) == 8
    assert [int(l["ligne"]) for l in lignes] == [9, 10, 14, 18, 19, 27, 28, 33]
    assert all(l["erreur"].strip() for l in lignes)


def test_csv08_colonne_prix_absente(tmp_path, connexion):
    fichier = tmp_path / "sans_prix.csv"
    fichier.write_text("reference;nom;categorie;quantite;seuil_alerte;fournisseur\n"
                       "REF001;Souris;Périphérique;45;10;InfoDistrib\n", encoding="utf-8")
    with pytest.raises(metier.ErreurMetier) as erreur:
        metier.importer_produits(connexion, fichier)
    assert "prix" in str(erreur.value)  # la colonne manquante est nommée
    assert _nb_produits(connexion) == 0


def test_rob01_csv_avec_bom_excel_importe(tmp_path, connexion):
    """ROB-01 : produits.csv réenregistré par Excel (« CSV UTF-8 ») commence par un BOM.

    Le fichier est identique à data/produits.csv, seul le BOM est ajouté : l'import doit
    donner les mêmes 24 produits (voir ticket QA-01).
    """
    contenu = config.CSV_PRODUITS.read_text(encoding="utf-8")
    fichier = tmp_path / "produits_excel.csv"
    fichier.write_text("\ufeff" + contenu, encoding="utf-8")
    nb, rejets = metier.importer_produits(connexion, fichier)
    assert nb == 24
    assert len(rejets) == 8
