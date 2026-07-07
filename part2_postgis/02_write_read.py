# part2_postgis/02_write_read.py
# Écriture et lecture avec GeoPandas et PostGIS

import sys
from pathlib import Path

from dotenv import load_dotenv
import geopandas as gpd
from sqlalchemy import create_engine

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_postgis_url

load_dotenv()


def write_to_postgis(gdf: gpd.GeoDataFrame, url: str, table_name: str) -> None:
    """Écrit un GeoDataFrame dans une table PostGIS."""
    engine = create_engine(url)
    gdf.to_postgis(name=table_name, con=engine, if_exists="replace", index=False)
    print(f"Table écrite : {table_name} ({len(gdf)} entités)")


def read_from_postgis(
    url: str,
    query: str,
    geom_col: str = "geometry"
) -> gpd.GeoDataFrame:
    """Lit une table ou requête PostGIS et retourne un GeoDataFrame."""
    engine = create_engine(url)
    gdf = gpd.read_postgis(query, con=engine, geom_col=geom_col)
    print(f"Données lues : {len(gdf)} entités — CRS : {gdf.crs}")
    return gdf


if __name__ == "__main__":
    config = load_config()
    url = get_postgis_url(config)
    target_crs = config["crs_cible"]

    # Chargement et reprojection
    gdf = gpd.read_file(config["donnees"]["arrondissements"])
    gdf = gdf.to_crs(target_crs)
    gdf.columns = gdf.columns.str.lower()

    # Écriture dans PostGIS
    write_to_postgis(gdf, url, "arrondissements")

    # Lecture complète
    gdf_read = read_from_postgis(url, "SELECT * FROM arrondissements")

    # Lecture avec filtre SQL spatial
    gdf_filtered = read_from_postgis(
        url,
        "SELECT * FROM arrondissements WHERE ST_Area(geometry) > 10000000"
    )
    print(f"Arrondissements > 10 km² : {len(gdf_filtered)}")
