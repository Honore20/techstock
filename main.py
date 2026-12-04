"""Couche PRÉSENTATION – menu en ligne de commande.

Règles : pas de SQL ici, pas de règle de gestion. On appelle metier (et les lectures de
database), on affiche, et on attrape les erreurs. Une fois le code écrit, AUCUNE saisie
ne doit faire planter l'application.

Remarque : tant que get_connexion() et initialiser_base() ne sont pas écrites (étape 5),
lancer ce fichier s'arrête sur NotImplementedError. C'est normal.
"""
import sqlite3
import sys

import database
import metier
from metier import ErreurMetier
from validation import ErreurValidation


LARGEUR_NOM = 30  # largeur de la colonne « Nom » du tableau des produits


def afficher_produits(produits):
    """Affiche une liste de produits sous forme de tableau aligné (f-strings)."""
    if not produits:
        print("Aucun produit à afficher.")
        return
    # :<n aligne à gauche (texte), :>n à droite (nombres) sur n caractères
    print(f"{'Réf.':<8}{'Nom':<{LARGEUR_NOM}}{'Catégorie':<14}"
          f"{'Prix':>9}{'Qté':>6}{'Seuil':>7}")
    print("-" * (LARGEUR_NOM + 47))  # 8 + 14 + 9 + 6 + 7 + 3 (repère) = 47
    for p in produits:
        # Repère « ! » : la décision RG6 reste dans metier, main ne fait qu'afficher
        repere = "  !" if metier.est_en_alerte(p["quantite"], p["seuil_alerte"]) else ""
        print(f"{p['reference']:<8}{_tronquer(p['nom'], LARGEUR_NOM - 2):<{LARGEUR_NOM}}"
              f"{p['categorie']:<14}{p['prix']:>9.2f}{p['quantite']:>6}"
              f"{p['seuil_alerte']:>7}{repere}")
    print(f"{len(produits)} produit(s). ! = stock au seuil d'alerte ou en dessous.")


def _tronquer(texte, largeur):
    """Coupe un texte trop long et ajoute « ... » pour ne pas décaler les colonnes suivantes."""
    if len(texte) <= largeur:
        return texte
    return texte[:largeur - 3] + "..."


def saisir_entier(message):
    """Redemande la saisie tant que l'utilisateur ne tape pas un nombre entier."""
    while True:
        saisie = input(message).strip()
        try:
            return int(saisie)
        except ValueError:
            # int("abc"), int("2.5") ou int("") lèvent ValueError : on redemande au lieu de planter
            print(_message_entier_invalide(saisie))


def _message_entier_invalide(saisie):
    """Explique pourquoi la saisie n'est pas un entier (vide, décimal ou texte)."""
    if saisie == "":
        return "Saisie vide : tapez un nombre entier (ex. 5)."
    if "." in saisie or "," in saisie:
        return f"« {saisie} » est un nombre décimal : tapez un nombre entier (ex. 5)."
    return f"« {saisie} » n'est pas un nombre entier : tapez un nombre entier (ex. 5)."


def choix_rechercher(connexion):
    """Choix 3 : affiche les produits dont le nom ou la catégorie contient le mot-clé."""
    mot_cle = input("Mot-clé (nom ou catégorie) : ").strip()
    produits = database.rechercher_produits(connexion, mot_cle)
    if produits:
        afficher_produits(produits)
    else:
        print(f"Aucun produit ne correspond à « {mot_cle} ».")


def choix_vente(connexion):
    """Choix 4 : saisit une vente ; les règles (RG4, RG5, RG6) sont appliquées par metier."""
    reference = input("Référence du produit : ")
    quantite = saisir_entier("Quantité vendue : ")
    montant, stock_restant, alerte = metier.enregistrer_vente(connexion, reference, quantite)
    print(f"Vente OK : {montant:.2f} €. Stock restant : {stock_restant}.")
    if alerte:
        print("ATTENTION : stock sous le seuil d'alerte !")


def choix_alertes(connexion):
    """Choix 5 : liste des produits à recommander (RG6)."""
    produits = database.produits_en_alerte(connexion)
    if produits:
        afficher_produits(produits)
    else:
        print("Aucun produit en alerte de stock.")


def choix_statistiques(connexion):
    """Choix 6 : affiche les indicateurs calculés par metier.statistiques."""
    stats = metier.statistiques(connexion)
    # :.2f affiche toujours 2 décimales (0 -> 0.00, 99.5 -> 99.50)
    print(f"Produits : {stats['nb_produits']} | "
          f"Valeur du stock : {stats['valeur_stock']:.2f} € | "
          f"CA : {stats['ca_total']:.2f} € | Alertes : {stats['alertes']}")
    # Bonus : détails affichés seulement s'il y a des ventes (sinon listes vides)
    if stats["ca_par_categorie"]:
        afficher_ca_par_categorie(stats["ca_par_categorie"])
        afficher_top_produits(stats["top_produits"])


def afficher_ca_par_categorie(lignes):
    """Tableau aligné : catégorie, articles vendus, CA."""
    print()  # ligne vide pour séparer du résumé
    print(f"{'Catégorie':<15}{'Articles':>9}{'CA (€)':>12}")
    for ligne in lignes:
        print(f"{ligne['categorie']:<15}{ligne['nb_articles']:>9}{ligne['ca']:>12.2f}")


def afficher_top_produits(lignes):
    """Tableau aligné du top des produits les plus vendus en quantité."""
    print()
    print(f"Top {len(lignes)} des produits les plus vendus :")
    for rang, ligne in enumerate(lignes, start=1):
        print(f"{rang}. {ligne['reference']:<8}{ligne['nom']:<30}"
              f"{ligne['quantite_vendue']:>5} vendus{ligne['ca']:>11.2f} €")


def choix_exporter_rapports(connexion):
    """Choix 11 : écrit les rapports CSV dans exports/ et affiche leurs chemins."""
    chemins = metier.exporter_rapports(connexion)
    print("Rapports écrits :")
    for chemin in chemins:
        print(f"- {chemin}")


def choix_importer_ventes(connexion):
    """Choix 7 : importe ventes.csv (RG9 : le stock ne bouge pas, RG12 : remplace l'historique)."""
    nb_importees, rejets = metier.importer_ventes(connexion)
    print(f"Ventes : {nb_importees} importées, {len(rejets)} rejetées. "
          f"-> détail dans exports/rejets_ventes.csv")


# Libellés des champs saisis pour un nouveau produit (clés = colonnes de produits.csv)
CHAMPS_PRODUIT = [
    ("reference", "Référence"),
    ("nom", "Nom"),
    ("categorie", "Catégorie"),
    ("prix", "Prix"),
    ("quantite", "Quantité en stock"),
    ("seuil_alerte", "Seuil d'alerte (vide = 5)"),
    ("fournisseur", "Fournisseur (vide = Inconnu)"),
]


def choix_ajouter_produit(connexion):
    """Choix 8 : saisit les champs en texte brut ; metier les valide comme une ligne CSV (RG13)."""
    donnees = {}
    for champ, libelle in CHAMPS_PRODUIT:
        donnees[champ] = input(f"{libelle} : ")
    produit = metier.ajouter_produit(connexion, donnees)
    print(f"Produit {produit['reference']} ajouté ({produit['categorie']}, "
          f"{produit['prix']:.2f} €, seuil {produit['seuil_alerte']}).")


def choix_changer_prix(connexion):
    """Choix 9 : modifie le prix catalogue ; les ventes passées gardent leur prix (RG10)."""
    reference = input("Référence du produit : ")
    nouveau_prix = input("Nouveau prix : ")
    prix = metier.changer_prix(connexion, reference, nouveau_prix)
    print(f"Prix modifié : {prix:.2f} €.")


def choix_supprimer_produit(connexion):
    """Choix 10 : supprime un produit jamais vendu (RG7 vérifiée par metier)."""
    reference = input("Référence du produit à supprimer : ")
    metier.supprimer_produit(connexion, reference)
    print(f"Produit {reference.strip().upper()} supprimé.")


def menu():
    print("""
===== TechStock =====
1. Importer le CSV des produits (réinitialise la base)
2. Lister les produits
3. Rechercher un produit
4. Enregistrer une vente
5. Alertes de stock
6. Statistiques
7. Importer l'historique des ventes
8. Ajouter un produit
9. Modifier le prix d'un produit
10. Supprimer un produit
11. Exporter les rapports (CSV)
0. Quitter""")
    # BONUS : ajoutez une ligne de menu (et un elif ci-dessous) par fonctionnalité bonus réalisée.
    return input("Votre choix : ").strip()


def main():
    # Sous Windows, une sortie redirigée (tube, subprocess) est en cp1252 : « É » et « € »
    # seraient abîmés. On force l'UTF-8 dans les deux sens (stdin : saisie « écran »).
    sys.stdout.reconfigure(encoding="utf-8")
    # "utf-8-sig" retire le BOM qu'envoie PowerShell 5.1 en tête d'un tube (sinon la
    # 1re saisie vaut "\ufeff1" et non "1") ; sans BOM, il se comporte comme "utf-8".
    sys.stdin.reconfigure(encoding="utf-8-sig")
    connexion = database.get_connexion()
    database.initialiser_base(connexion)
    try:
        boucle_menu(connexion)
    except (EOFError, KeyboardInterrupt):
        # Fin de l'entrée standard (tube vide) ou Ctrl+C : on quitte proprement, sans traceback
        print()
    finally:
        # Une transaction non validée est abandonnée par close() : la base reste cohérente
        connexion.close()
    print("Au revoir !")


def boucle_menu(connexion):
    """Affiche le menu et exécute les choix jusqu'à « 0 » ; une erreur prévue ne l'arrête pas."""
    while True:
        choix = menu()
        try:
            if choix == "1":
                nb_importes, rejets = metier.reinitialiser_et_importer(connexion)
                print(f"Produits : {nb_importes} importés, {len(rejets)} rejetés. "
                      f"-> détail dans exports/rejets_produits.csv")
            elif choix == "2":
                afficher_produits(database.lister_produits(connexion))
            elif choix == "3":
                choix_rechercher(connexion)
            elif choix == "4":
                choix_vente(connexion)
            elif choix == "5":
                choix_alertes(connexion)
            elif choix == "6":
                choix_statistiques(connexion)
            elif choix == "7":
                choix_importer_ventes(connexion)
            elif choix == "8":
                choix_ajouter_produit(connexion)
            elif choix == "9":
                choix_changer_prix(connexion)
            elif choix == "10":
                choix_supprimer_produit(connexion)
            elif choix == "11":
                choix_exporter_rapports(connexion)
            elif choix == "0":
                break
            else:
                print("Choix invalide.")
        # ErreurValidation : un champ saisi refusé (choix 8, 9) s'affiche comme un refus métier
        except (ErreurMetier, ErreurValidation, FileNotFoundError) as e:
            print(f"Erreur : {e}")
        except UnicodeDecodeError:
            print("Erreur : un fichier CSV n'est pas encodé en UTF-8.")
        except sqlite3.Error as e:
            connexion.rollback()
            print(f"Erreur de base de données : {e}")


if __name__ == "__main__":
    main()
