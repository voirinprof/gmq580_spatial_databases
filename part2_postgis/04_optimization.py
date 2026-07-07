# part2_postgis/04_optimization.py
# Optimisations PostGIS : index spatial, vue matérialisée, tailles

import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config_loader import load_config, get_postgis_url

load_dotenv()


def create_spatial_index(engine, table_name: str) -> None:
    """Crée un index spatial GIST sur la colonne geometry."""
    with engine.connect() as conn:
        conn.execute(text(
            f"CREATE INDEX IF NOT EXISTS idx_{table_name}_geom "
            f"ON {table_name} USING GIST(geometry);"
        ))
        conn.commit()

    # VACUUM ne peut pas s'exécuter dans une transaction : connexion autocommit dédiée
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
        conn.execute(text("VACUUM ANALYZE;"))
    print(f"Index spatial créé sur : {table_name}")


def create_materialized_view(engine) -> None:
    """Crée une vue matérialisée pour les statistiques par arrondissement."""
    with engine.connect() as conn:
        conn.execute(text("""
            DROP MATERIALIZED VIEW IF EXISTS stats_arrondissements;
            CREATE MATERIALIZED VIEW stats_arrondissements AS
            SELECT nom,
                   ROUND(ST_Area(geometry)::numeric / 1000000, 2) AS superficie_km2,
                   ST_Centroid(geometry) AS centroide,
                   ST_Perimeter(geometry) AS perimetre_m
            FROM arrondissements;
        """))
        conn.commit()
    print("Vue matérialisée créée : stats_arrondissements")
    print("Rafraîchir avec : REFRESH MATERIALIZED VIEW stats_arrondissements;")


def show_table_sizes(engine) -> None:
    """Affiche la taille sur disque de chaque table spatiale."""
    with engine.connect() as conn:
        results = conn.execute(text("""
            SELECT relname AS table,
                   pg_size_pretty(pg_total_relation_size(relid)) AS taille
            FROM pg_catalog.pg_statio_user_tables
            ORDER BY pg_total_relation_size(relid) DESC;
        """)).fetchall()
    print("\n--- Taille des tables ---")
    for table, size in results:
        print(f"  {table} : {size}")


if __name__ == "__main__":
    config = load_config()
    url = get_postgis_url(config)
    engine = create_engine(url)

    create_spatial_index(engine, "arrondissements")
    create_materialized_view(engine)
    show_table_sizes(engine)
