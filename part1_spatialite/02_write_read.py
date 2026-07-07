# part1_spatialite/02_write_read.py
# Écriture et lecture de GeoDataFrames avec SpatiaLite

import sys
from pathlib import Path

import geopandas as gpd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config


def write_layer(gdf: gpd.GeoDataFrame, db_path: str, layer_name: str) -> None:
    """Écrit un GeoDataFrame dans une table SpatiaLite."""
    gdf.to_file(db_path, layer=layer_name, driver="SQLite", spatialite=True)
    print(f"Couche écrite : {layer_name} ({len(gdf)} entités)")


def read_layer(db_path: str, layer_name: str) -> gpd.GeoDataFrame:
    """Lit une couche SpatiaLite complète."""
    gdf = gpd.read_file(db_path, layer=layer_name, driver="SQLite")
    print(f"Couche lue : {layer_name} — {len(gdf)} entités — CRS : {gdf.crs}")
    return gdf


def read_layer_bbox(db_path: str, layer_name: str, bbox: tuple) -> gpd.GeoDataFrame:
    """Lit une couche avec filtre spatial par boîte englobante."""
    gdf = gpd.read_file(db_path, layer=layer_name, driver="SQLite", bbox=bbox)
    print(f"Entités dans la bbox : {len(gdf)}")
    return gdf


if __name__ == "__main__":
    config = load_config()
    db_path = config["spatialite"]["chemin_base"]
    target_crs = config["crs_cible"]

    # Chargement et reprojection des arrondissements
    gdf = gpd.read_file(config["donnees"]["arrondissements"])
    gdf = gdf.to_crs(target_crs)
    print(f"Données chargées : {len(gdf)} arrondissements — CRS : {gdf.crs}")

    # Écriture dans SpatiaLite
    write_layer(gdf, db_path, "arrondissements")

    # Lecture complète
    gdf_read = read_layer(db_path, "arrondissements")

    # Lecture avec filtre bbox (emprise de Sherbrooke en EPSG:4326)
    sherbrooke_bbox = (-71.95, 45.38, -71.85, 45.45)
    gdf_filtered = read_layer_bbox(db_path, "arrondissements", sherbrooke_bbox)
