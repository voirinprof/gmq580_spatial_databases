# part1_spatialite/03_spatial_queries.py
# Requêtes spatiales SQL directes avec SpatiaLite

import sys
import sqlite3
from pathlib import Path

import geopandas as gpd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config


def get_connection(db_path: str) -> sqlite3.Connection:
    """Retourne une connexion SpatiaLite avec l'extension chargée."""
    conn = sqlite3.connect(db_path)
    conn.enable_load_extension(True)
    conn.load_extension("mod_spatialite")
    return conn


def get_area_by_district(db_path: str) -> list:
    """Calcule la superficie de chaque arrondissement en km²."""
    conn = get_connection(db_path)
    results = conn.execute("""
        SELECT nom,
               ROUND(ST_Area(geometry) / 1000000.0, 2) AS superficie_km2
        FROM arrondissements
        ORDER BY superficie_km2 DESC;
    """).fetchall()
    conn.close()
    return results


def create_spatial_index(db_path: str, layer_name: str) -> None:
    """Crée un index spatial R-tree pour accélérer les requêtes."""
    conn = get_connection(db_path)
    conn.execute(f"SELECT CreateSpatialIndex('{layer_name}', 'geometry');")
    conn.commit()
    conn.close()
    print(f"Index spatial créé sur : {layer_name}")


def count_points_in_polygon(
    db_path: str,
    points_layer: str,
    polygons_layer: str
) -> list:
    """Compte les points dans chaque polygone (jointure spatiale SQL)."""
    conn = get_connection(db_path)
    results = conn.execute(f"""
        SELECT p.nom,
               COUNT(pt.ROWID) AS nb_points
        FROM {polygons_layer} p
        LEFT JOIN {points_layer} pt
          ON ST_Within(pt.geometry, p.geometry)
        GROUP BY p.nom
        ORDER BY nb_points DESC;
    """).fetchall()
    conn.close()
    return results


if __name__ == "__main__":
    config = load_config()
    db_path = config["spatialite"]["chemin_base"]

    create_spatial_index(db_path, "arrondissements")

    print("\n--- Superficie par arrondissement ---")
    for name, area in get_area_by_district(db_path):
        print(f"  {name} : {area} km²")
