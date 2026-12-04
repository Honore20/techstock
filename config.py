"""Paramètres de l'application TechStock (fichier fourni, aucune logique ici)."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
DB_PATH = BASE_DIR / "techstock.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

CSV_PRODUITS = DATA_DIR / "produits.csv"
CSV_VENTES = DATA_DIR / "ventes.csv"
SEPARATEUR = ";"

# Colonnes attendues dans l'en-tête de chaque fichier CSV
COLONNES_PRODUITS = ["reference", "nom", "categorie", "prix", "quantite", "seuil_alerte",
                     "fournisseur"]
COLONNES_VENTES = ["date", "reference", "quantite"]

SEUIL_ALERTE_DEFAUT = 5
FOURNISSEUR_DEFAUT = "Inconnu"

# TODO (étape 4) : compléter le dictionnaire des catégories autorisées.
# clé = catégorie écrite en minuscules, valeur = forme officielle.
# Parcourez TOUTE la colonne "categorie" de data/produits.csv : certaines catégories
# apparaissent avec et sans accent, ou sans majuscule (ex. "cable", "audio").
# Pensez aussi aux variantes sans accent des catégories accentuées.
CATEGORIES = {
    "périphérique": "Périphérique",
    "peripherique": "Périphérique",
    "écran": "Écran",
    "ecran": "Écran",
    "câble": "Câble",
    "cable": "Câble",
    "stockage": "Stockage",
    "audio": "Audio",
    "réseau": "Réseau",
    "reseau": "Réseau",
    "composant": "Composant",
    "accessoire": "Accessoire",
    "impression": "Impression",
    "énergie": "Énergie",
    "energie": "Énergie",
}
