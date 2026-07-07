# part3_mongodb/01_connection.py
# Connexion à MongoDB et vérification

import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_mongodb_url

load_dotenv()


def get_client(url: str) -> MongoClient:
    """Retourne un client MongoDB connecté."""
    client = MongoClient(url)
    client.admin.command("ping")
    print("Connexion MongoDB réussie")
    return client


def show_server_info(client: MongoClient) -> None:
    """Affiche les informations du serveur MongoDB."""
    info = client.server_info()
    print(f"Version MongoDB : {info['version']}")
    print(f"Bases disponibles : {client.list_database_names()}")


if __name__ == "__main__":
    config = load_config()
    url = get_mongodb_url(config)
    client = get_client(url)
    show_server_info(client)
    client.close()
