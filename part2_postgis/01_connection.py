# part2_postgis/01_connection.py
# Connexion à PostGIS et vérification

import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_postgis_url

load_dotenv()


def test_connection(url: str) -> bool:
    """Teste la connexion PostGIS et affiche la version."""
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            pg_version = conn.execute(text("SELECT version();")).scalar()
            postgis_version = conn.execute(text("SELECT PostGIS_Version();")).scalar()
        print(f"PostgreSQL : {pg_version[:40]}...")
        print(f"PostGIS    : {postgis_version}")
        return True
    except Exception as e:
        print(f"Connexion échouée : {e}")
        return False


if __name__ == "__main__":
    config = load_config()
    url = get_postgis_url(config)
    print("Test de connexion PostGIS...")
    test_connection(url)
