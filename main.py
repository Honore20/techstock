"""Couche PRÉSENTATION – menu en ligne de commande.

Règles : pas de SQL ici, pas de règle de gestion. On appelle metier (et les lectures de
database), on affiche, et on attrape les erreurs. Une fois le code écrit, AUCUNE saisie
ne doit faire planter l'application.

Remarque : tant que get_connexion() et initialiser_base() ne sont pas écrites (étape 5),
lancer ce fichier s'arrête sur NotImplementedError. C'est normal.
"""
import sqlite3

import database
import metier
from metier import ErreurMetier


def afficher_produits(produits):
    """Affiche une liste de produits sous forme de tableau aligné (f-strings)."""
    # Version simple de l'étape 5, reprise à l'étape 8.
    # :<n aligne à gauche (texte), :>n à droite (nombres) sur n caractères.
    print(f"{'Réf.':<8}{'Nom':<32}{'Catégorie':<14}{'Prix':>9}{'Qté':>6}")
    print("-" * 69)
    for p in produits:
        print(f"{p['reference']:<8}{p['nom'][:31]:<32}{p['categorie']:<14}"
              f"{p['prix']:>9.2f}{p['quantite']:>6}")
    print(f"{len(produits)} produit(s).")


def saisir_entier(message):
    """Redemande la saisie tant que l'utilisateur ne tape pas un nombre entier."""
    # TODO (étape 8) – boucle while + try / except ValueError autour de int(input(...))
    raise NotImplementedError


def menu():
    print("""
===== TechStock =====
1. Importer le CSV des produits (réinitialise la base)
2. Lister les produits
3. Rechercher un produit
4. Enregistrer une vente
5. Alertes de stock
6. Statistiques
0. Quitter""")
    # BONUS : ajoutez une ligne de menu (et un elif ci-dessous) par fonctionnalité bonus réalisée.
    return input("Votre choix : ").strip()


def main():
    connexion = database.get_connexion()
    database.initialiser_base(connexion)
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
                pass  # TODO
            elif choix == "4":
                pass  # TODO : saisir la référence, la quantité avec saisir_entier, appeler metier.enregistrer_vente
            elif choix == "5":
                pass  # TODO
            elif choix == "6":
                pass  # TODO
            elif choix == "0":
                break
            else:
                print("Choix invalide.")
        except (ErreurMetier, FileNotFoundError) as e:
            print(f"Erreur : {e}")
        except UnicodeDecodeError:
            print("Erreur : un fichier CSV n'est pas encodé en UTF-8.")
        except sqlite3.Error as e:
            connexion.rollback()
            print(f"Erreur de base de données : {e}")
    connexion.close()
    print("Au revoir !")


if __name__ == "__main__":
    main()
