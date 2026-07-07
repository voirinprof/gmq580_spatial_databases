# config_loader.py
# Chargement centralisé de la configuration

import os
import yaml


def load_config(path: str = "config.yaml") -> dict:
    """Charge et retourne la configuration depuis config.yaml."""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_postgis_url(config: dict) -> str:
    """Construit l'URL de connexion PostGIS depuis la config et .env."""
    pg = config["postgis"]
    password = os.environ.get("POSTGIS_PASSWORD", "")
    return (
        f"postgresql://{pg['utilisateur']}:{password}"
        f"@{pg['hote']}:{pg['port']}/{pg['base']}"
    )


def get_mongodb_url(config: dict) -> str:
    """Construit l'URL de connexion MongoDB depuis la config et .env."""
    mg = config["mongodb"]
    password = os.environ.get("MONGO_PASSWORD", "")
    if password:
        return f"mongodb://gmq580:{password}@{mg['hote']}:{mg['port']}/"
    return f"mongodb://{mg['hote']}:{mg['port']}/"
