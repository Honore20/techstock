"""Test de robustesse ROB-03 du menu (ticket QA-02) : saisies envoyées par un tube avec un BOM.

PowerShell 5.1 ajoute un BOM UTF-8 (EF BB BF) en tête du flux envoyé au programme.
La vraie techstock.db n'est jamais touchée : config.DB_PATH et config.EXPORT_DIR
sont redirigés vers tmp_path avant d'importer main.
"""
import subprocess
import sys
from pathlib import Path

RACINE_PROJET = Path(__file__).resolve().parent.parent
BOM_UTF8 = b"\xef\xbb\xbf"


def _lancer_menu(tmp_path, saisies_octets):
    """Lance main.main() dans un sous-processus avec une base et des exports temporaires."""
    base = tmp_path / "t.db"
    exports = tmp_path / "exports"
    code = (
        "import config; "
        f"config.DB_PATH = {str(base)!r}; "
        f"config.EXPORT_DIR = __import__('pathlib').Path({str(exports)!r}); "
        "import main; main.main()"
    )
    resultat = subprocess.run(
        [sys.executable, "-c", code],
        input=saisies_octets,
        capture_output=True,
        cwd=RACINE_PROJET,
        timeout=60,
    )
    return resultat.stdout.decode("utf-8", errors="replace"), base


def test_rob03_menu_stdin_avec_bom(tmp_path):
    saisies = BOM_UTF8 + "1\n6\n0\n".encode("utf-8")
    sortie, base = _lancer_menu(tmp_path, saisies)
    assert "Choix invalide" not in sortie
    assert "24 importés" in sortie
    # La base utilisée est bien celle du dossier temporaire
    assert base.exists()
