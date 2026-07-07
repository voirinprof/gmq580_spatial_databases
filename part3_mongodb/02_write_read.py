# part3_mongodb/02_write_read.py
# Écriture et lecture de documents GeoJSON dans MongoDB

import sys
import json
from pathlib import Path

from dotenv import load_dotenv
import geopandas as gpd
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_mongodb_url

load_dotenv()


def geodataframe_to_geojson(gdf: gpd.GeoDataFrame) -> list:
    """Convertit un GeoDataFrame en liste de documents GeoJSON."""
    geojson_str = gdf.to_json()
    geojson_collection = json.loads(geojson_str)
    return geojson_collection["features"]


def write_to_mongodb(
    documents: list,
    client: MongoClient,
    db_name: str,
    collection_name: str
) -> None:
    """Insère des documents GeoJSON dans une collection MongoDB."""
    collection = client[db_name][collection_name]
    collection.drop()
    collection.insert_many(documents)
    print(f"Documents insérés : {len(documents)} dans {collection_name}")


def read_from_mongodb(
    client: MongoClient,
    db_name: str,
    collection_name: str,
    filter_query: dict = None
) -> list:
    """Lit des documents depuis une collection MongoDB."""
    collection = client[db_name][collection_name]
    filter_query = filter_query or {}
    documents = list(collection.find(filter_query, {"_id": 0}))
    print(f"Documents lus : {len(documents)}")
    return documents


if __name__ == "__main__":
    config = load_config()
    url = get_mongodb_url(config)
    db_name = config["mongodb"]["base"]
    collection_name = config["mongodb"]["collection"]

    # Chargement en WGS84 — obligatoire pour les index géospatiaux MongoDB
    gdf = gpd.read_file(config["donnees"]["arrondissements"])
    gdf = gdf.to_crs("EPSG:4326")
    gdf.columns = gdf.columns.str.lower()

    client = MongoClient(url)

    # Écriture
    documents = geodataframe_to_geojson(gdf)
    write_to_mongodb(documents, client, db_name, collection_name)

    # Lecture complète
    docs = read_from_mongodb(client, db_name, collection_name)

    # Lecture avec filtre attributaire
    docs_filtered = read_from_mongodb(
        client, db_name, collection_name,
        filter_query={"properties.nom": {"$regex": "Fleurimont"}}
    )
    print(f"Arrondissement Fleurimont trouvé : {len(docs_filtered)}")

    client.close()
