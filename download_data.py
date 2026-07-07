# download_data.py
# Téléchargement des données de démonstration (Sherbrooke)
# Utilisation : python download_data.py

import gdown
from pathlib import Path

# Répertoire de destination
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Identifiants Google Drive des fichiers de démonstration
FILES = {
    "arrondissements.gpkg": "1798O9tC79i6rhT2lIe8W4cI7ju5f_0us",
    "SegmentRue.gpkg":      "1Mz-0bicAGLSCD4HAKPaLpcHKNLPbQuyK",
}


def download_data() -> None:
    """Télécharge les données de démonstration depuis Google Drive."""
    for filename, gdrive_id in FILES.items():
        destination = RAW_DIR / filename
        if destination.exists():
            print(f"Déjà présent : {filename}")
            continue
        print(f"Téléchargement : {filename} ...")
        url = f"https://drive.google.com/uc?id={gdrive_id}"
        gdown.download(url, str(destination), quiet=False)
        print(f"  → {destination}")


if __name__ == "__main__":
    download_data()
    print("Données prêtes dans data/raw/")
