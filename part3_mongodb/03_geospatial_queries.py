# part3_mongodb/03_geospatial_queries.py
# Requêtes géospatiales avec index 2dsphere dans MongoDB
# Note : MongoDB exige EPSG:4326 (coordonnées lon/lat)

import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient, GEOSPHERE

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_mongodb_url

load_dotenv()


def create_geospatial_index(
    client: MongoClient,
    db_name: str,
    collection_name: str
) -> None:
    """Crée un index 2dsphere sur le champ geometry."""
    collection = client[db_name][collection_name]
    collection.create_index([("geometry", GEOSPHERE)])
    print(f"Index 2dsphere créé sur : {collection_name}.geometry")


def proximity_search(
    client: MongoClient,
    db_name: str,
    collection_name: str,
    longitude: float,
    latitude: float,
    radius_m: int
) -> list:
    """Trouve les documents dans un rayon autour d'un point (lon, lat)."""
    collection = client[db_name][collection_name]
    results = list(collection.find(
        {
            "geometry": {
                "$near": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [longitude, latitude]
                    },
                    "$maxDistance": radius_m
                }
            }
        },
        {"_id": 0, "properties.nom": 1}
    ))
    print(f"Documents dans un rayon de {radius_m} m : {len(results)}")
    return results


def search_within_polygon(
    client: MongoClient,
    db_name: str,
    collection_name: str,
    polygon_coords: list
) -> list:
    """Trouve les documents dont la géométrie est dans un polygone GeoJSON."""
    collection = client[db_name][collection_name]
    results = list(collection.find(
        {
            "geometry": {
                "$geoWithin": {
                    "$geometry": {
                        "type": "Polygon",
                        "coordinates": [polygon_coords]
                    }
                }
            }
        },
        {"_id": 0, "properties": 1}
    ))
    print(f"Documents dans le polygone : {len(results)}")
    return results


def when_to_use_mongodb() -> None:
    """Affiche un rappel pédagogique sur les cas d'usage MongoDB."""
    print("""
    MongoDB géospatial : cas d'usage pertinents
    ─────────────────────────────────────────────
    ✓ Données à schéma variable (capteurs IoT, flux)
    ✓ Documents GeoJSON hétérogènes
    ✓ Requêtes de proximité en temps réel
    ✓ Pipeline de données avec agrégation JSON

    Préférer PostGIS ou SpatiaLite si :
    → Données tabulaires structurées
    → Requêtes SQL complexes (jointures, agrégations)
    → Volume de polygones importants à croiser
    """)


if __name__ == "__main__":
    config = load_config()
    url = get_mongodb_url(config)
    db_name = config["mongodb"]["base"]
    collection_name = config["mongodb"]["collection"]

    client = MongoClient(url)

    create_geospatial_index(client, db_name, collection_name)

    # Recherche de proximité : centre-ville de Sherbrooke
    results = proximity_search(
        client, db_name, collection_name,
        longitude=-71.8957,
        latitude=45.4042,
        radius_m=3000
    )
    for doc in results:
        print(f"  {doc['properties']['nom']}")

    when_to_use_mongodb()
    client.close()
