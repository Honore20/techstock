"""Tests DON-01 à DON-14, DON-18 (partie 7.2) et FON-01 à FON-04 (partie 7.3).

Les messages exacts peuvent évoluer : on vérifie une partie stable ("prix manquant"...).
"""
import copy

import pytest

import database
import metier
from validation import (ErreurValidation, convertir_entier, convertir_prix,
                        nettoyer_texte, normaliser_categorie, valider_produit)


def ligne_valide(**modifs):
    """Ligne brute de produits.csv (REF001), avec des colonnes modifiables."""
    ligne = {"reference": "REF001", "nom": "Souris sans fil", "categorie": "Périphérique",
             "prix": "19.90", "quantite": "45", "seuil_alerte": "10",
             "fournisseur": "InfoDistrib"}
    ligne.update(modifs)
    return ligne


@pytest.fixture
def rejets_import(connexion):
    """Import réel de data/produits.csv -> {numéro de ligne: message d'erreur}."""
    _, rejets = metier.importer_produits(connexion)
    return {rejet["ligne"]: rejet["erreur"] for rejet in rejets}


def _produit(connexion, reference):
    return database.trouver_par_reference(connexion, reference)


# --- Prix (RG2) ------------------------------------------------------------------
def test_don01_prix_avec_virgule(connexion):
    assert convertir_prix("7,50") == 7.5
    metier.importer_produits(connexion)
    assert _produit(connexion, "REF006")["prix"] == 7.5


def test_don02_prix_manquant(rejets_import):
    with pytest.raises(ErreurValidation, match="prix manquant"):
        convertir_prix("")
    assert "prix manquant" in rejets_import[9]  # REF008


def test_don03_prix_non_numerique(rejets_import):
    with pytest.raises(ErreurValidation, match="prix non numérique"):
        convertir_prix("abc")
    assert "prix non numérique" in rejets_import[19]  # REF017


def test_don04_prix_negatif(rejets_import):
    with pytest.raises(ErreurValidation, match="négatif"):
        convertir_prix("-59.00")
    assert "négatif" in rejets_import[27]  # REF025


# Défi bonus : toute la famille des prix invalides en un seul test
@pytest.mark.parametrize("valeur", ["", "   ", None, "abc", "12a", "-59.00", "-0.01",
                                    "nan", "NaN", "inf", "-inf", "1e400"])
def test_don_prix_invalides_refuses(valeur):
    """DON-02 / DON-03 / DON-04 / DON-18 : chaque prix invalide lève ErreurValidation."""
    with pytest.raises(ErreurValidation):
        convertir_prix(valeur)


@pytest.mark.parametrize("valeur", ["nan", "inf", "-inf", "Infinity"])
def test_don18_prix_non_fini(valeur):
    with pytest.raises(ErreurValidation, match="prix non numérique"):
        convertir_prix(valeur)


# --- Quantité, nom, référence ------------------------------------------------------
def test_don05_quantite_negative(rejets_import):
    with pytest.raises(ErreurValidation, match="quantite"):
        convertir_entier("-4", "quantite")
    assert "négative" in rejets_import[10]  # REF009


@pytest.mark.parametrize("nom", ["", "   "])
def test_don06_nom_vide_ou_espaces(nom):
    with pytest.raises(ErreurValidation, match="nom manquant"):
        valider_produit(ligne_valide(nom=nom))


def test_don06_nom_manquant_a_l_import(rejets_import):
    assert "nom manquant" in rejets_import[14]  # REF013


def test_don07_reference_vide(rejets_import):
    with pytest.raises(ErreurValidation, match="référence manquante"):
        valider_produit(ligne_valide(reference="  "))
    assert "référence manquante" in rejets_import[28]  # ligne Onduleur


def test_don08_reference_en_double(rejets_import, connexion):
    assert "référence en double" in rejets_import[18]  # 2e REF005
    # La 1re occurrence reste importée, une seule fois
    nb = connexion.execute("SELECT COUNT(*) FROM produits WHERE reference = 'REF005'").fetchone()[0]
    assert nb == 1


def test_don08_doublon_detecte_meme_en_minuscules(tmp_path, connexion):
    fichier = tmp_path / "doublon.csv"
    fichier.write_text("reference;nom;categorie;prix;quantite;seuil_alerte;fournisseur\n"
                       "REF001;Souris;Périphérique;19.90;45;10;X\n"
                       "ref001;Souris bis;Périphérique;19.90;45;10;X\n", encoding="utf-8")
    nb, rejets = metier.importer_produits(connexion, fichier)
    assert nb == 1
    assert "référence en double" in rejets[0]["erreur"]


def test_don09_colonnes_manquantes(rejets_import):
    # DictReader met None dans les colonnes absentes d'une ligne trop courte (REF031)
    ligne = ligne_valide(quantite=None, seuil_alerte=None, fournisseur=None)
    with pytest.raises(ErreurValidation, match="incomplète"):
        valider_produit(ligne)
    assert "incomplète" in rejets_import[33]  # REF031, 4 colonnes au lieu de 7


# --- Catégories --------------------------------------------------------------------
@pytest.mark.parametrize("brute, officielle", [
    ("cable", "Câble"), ("audio", "Audio"), ("ecran", "Écran"), (" ecran ", "Écran"),
    ("ÉCRAN", "Écran"), ("RESEAU", "Réseau"), ("energie", "Énergie"),
])
def test_don10_categorie_mal_ecrite_normalisee(brute, officielle):
    assert normaliser_categorie(brute) == officielle


def test_don10_categories_corrigees_a_l_import(connexion):
    metier.importer_produits(connexion)
    assert _produit(connexion, "REF006")["categorie"] == "Câble"
    assert _produit(connexion, "REF012")["categorie"] == "Audio"


@pytest.mark.parametrize("categorie", ["Jouets", "Ecrans", "Cab le"])
def test_don11_categorie_inconnue(categorie):
    with pytest.raises(ErreurValidation, match="catégorie inconnue"):
        normaliser_categorie(categorie)


# --- Valeurs par défaut et nettoyage (RG3) -----------------------------------------
def test_don12_seuil_absent_vaut_5(connexion):
    assert valider_produit(ligne_valide(seuil_alerte=""))["seuil_alerte"] == 5
    metier.importer_produits(connexion)
    assert _produit(connexion, "REF028")["seuil_alerte"] == 5


def test_don13_fournisseur_absent_vaut_inconnu(connexion):
    assert valider_produit(ligne_valide(fournisseur="  "))["fournisseur"] == "Inconnu"
    metier.importer_produits(connexion)
    assert _produit(connexion, "REF030")["fournisseur"] == "Inconnu"


def test_don14_espaces_autour_du_nom(connexion):
    metier.importer_produits(connexion)
    assert _produit(connexion, "REF010")["nom"] == "Webcam HD 1080p"


def test_seuil_negatif_refuse():
    """Robustesse : un seuil d'alerte négatif n'est pas un stock minimum valable."""
    with pytest.raises(ErreurValidation, match="seuil_alerte"):
        valider_produit(ligne_valide(seuil_alerte="-1"))


# --- Fonctions Python (FON) --------------------------------------------------------
def test_fon01_nettoyer_texte_none():
    assert nettoyer_texte(None) == ""


def test_fon02_convertir_entier_defaut():
    assert convertir_entier("", "seuil_alerte", defaut=5) == 5
    with pytest.raises(ErreurValidation):
        convertir_entier("", "quantite")  # sans défaut, vide = erreur


def test_fon03_valider_produit_ne_modifie_pas_l_entree():
    ligne = ligne_valide(reference=" ref001 ", nom="  Souris  ", categorie="ecran",
                         seuil_alerte="", fournisseur="")
    copie = copy.deepcopy(ligne)
    resultat = valider_produit(ligne)
    assert ligne == copie
    assert resultat is not ligne


def test_fon04_valider_produit_types_corrects():
    produit = valider_produit(ligne_valide())
    assert isinstance(produit["prix"], float) and produit["prix"] == 19.9
    assert isinstance(produit["quantite"], int) and produit["quantite"] == 45
    assert isinstance(produit["seuil_alerte"], int)
    assert produit["reference"] == "REF001"
