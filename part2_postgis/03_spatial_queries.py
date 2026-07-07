# part2_postgis/03_spatial_queries.py
# Requêtes spatiales avancées avec PostGIS

import sys
from pathlib import Path

from dotenv import load_dotenv
import geopandas as gpd
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_postgis_url

load_dotenv()


def get_area_by_district(engine) -> None:
    """Affiche la superficie de chaque arrondissement en km²."""
    with engine.connect() as conn:
        results = conn.execute(text("""
            SELECT nom,
                   ROUND(ST_Area(geometry)::numeric / 1000000, 2) AS superficie_km2
            FROM arrondissements
            ORDER BY superficie_km2 DESC;
        """)).fetchall()
    print("\n--- Superficie par arrondissement ---")
    for name, area in results:
        print(f"  {name} : {area} km²")


def get_centroid_buffer(engine, radius_m: int = 5000) -> gpd.GeoDataFrame:
    """Crée une zone tampon autour du centroïde de chaque arrondissement."""
    gdf = gpd.read_postgis(
        f"""
        SELECT nom,
               ST_Buffer(ST_Centroid(geometry), {radius_m}) AS geometry
        FROM arrondissements
        """,
        con=engine,
        geom_col="geometry"
    )
    print(f"Zones tampons créées : {len(gdf)} ({radius_m} m)")
    return gdf


def get_adjacent_districts(engine) -> None:
    """Identifie les paires d'arrondissements qui se touchent."""
    with engine.connect() as conn:
        results = conn.execute(text("""
            SELECT a.nom AS district_1,
                   b.nom AS district_2
            FROM arrondissements a
            JOIN arrondissements b
              ON ST_Touches(a.geometry, b.geometry)
             AND a.nom < b.nom
            ORDER BY district_1;
        """)).fetchall()
    print("\n--- Arrondissements adjacents ---")
    for d1, d2 in results:
        print(f"  {d1} ↔ {d2}")


if __name__ == "__main__":
    config = load_config()
    url = get_postgis_url(config)
    engine = create_engine(url)

    get_area_by_district(engine)
    get_adjacent_districts(engine)
    gdf_buffers = get_centroid_buffer(engine, radius_m=3000)
