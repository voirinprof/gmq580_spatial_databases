# part1_spatialite/01_create_database.py
# Création et initialisation d'une base SpatiaLite

import sys
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config


def create_spatialite_db(db_path: str) -> None:
    """Crée une base SpatiaLite vide avec les métadonnées spatiales."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    conn.execute("SELECT InitSpatialMetaData(1);")
    conn.commit()
    conn.close()
    print(f"Base SpatiaLite créée : {db_path}")


def verify_db(db_path: str) -> None:
    """Vérifie que la base SpatiaLite est fonctionnelle."""
    conn = sqlite3.connect(db_path)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    version = conn.execute("SELECT spatialite_version();").fetchone()[0]
    nb_layers = conn.execute(
        "SELECT COUNT(*) FROM geometry_columns;"
    ).fetchone()[0]
    print(f"Version SpatiaLite : {version}")
    print(f"Couches spatiales enregistrées : {nb_layers}")
    conn.close()


if __name__ == "__main__":
    config = load_config()
    db_path = config["spatialite"]["chemin_base"]
    create_spatialite_db(db_path)
    verify_db(db_path)
