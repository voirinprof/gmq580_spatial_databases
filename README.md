# Bases de données spatiales

Dépôt de démonstration pour le cours couvrant trois approches : SpatiaLite, PostGIS et MongoDB géospatial.

## Prérequis

- Docker Desktop installé et démarré
- Environnement conda `spatialpy310` activé
- Données de démonstration téléchargées (`python download_data.py`)

## Installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/voirin/gmq580_spatial_databases
cd gmq580_spatial_databases

# 2. Copier et remplir les variables d'environnement
cp .env.example .env
# Éditer .env avec vos mots de passe

# 3. Démarrer PostGIS et MongoDB
docker compose up -d

# 4. Installer les dépendances Python
pip install geopandas sqlalchemy geoalchemy2 psycopg2-binary pymongo python-dotenv pyyaml gdown

# 5. Installer l'extension SpatiaLite (non disponible via pip)
conda install -n spatialpy310 -c conda-forge libspatialite

# 6. Télécharger les données
python download_data.py
```

## Structure

```
gmq580_spatial_databases/
├── config.yaml              # Paramètres centralisés
├── config_loader.py         # Chargement de la config
├── download_data.py         # Téléchargement des données
├── docker-compose.yml       # PostGIS + MongoDB
├── .env.example             # Template des variables d'environnement
├── part1_spatialite/
│   ├── 01_create_database.py  # Création et initialisation
│   ├── 02_write_read.py       # Lecture/écriture GeoPandas
│   └── 03_spatial_queries.py  # Requêtes SQL spatiales
├── part2_postgis/
│   ├── 01_connection.py       # Connexion et vérification
│   ├── 02_write_read.py       # Lecture/écriture GeoPandas
│   ├── 03_spatial_queries.py  # ST_Within, ST_Buffer, etc.
│   └── 04_optimization.py     # Index, vues matérialisées, tailles
├── part3_mongodb/
│   ├── 01_connection.py       # Connexion et vérification
│   ├── 02_write_read.py       # Documents GeoJSON
│   └── 03_geospatial_queries.py  # Index 2dsphere, $near
└── data/
    └── raw/                 # Données source (ignorées par Git)
```

## Lancer les démonstrations

```bash
# SpatiaLite (aucun Docker requis)
python part1_spatialite/01_create_database.py
python part1_spatialite/02_write_read.py
python part1_spatialite/03_spatial_queries.py

# PostGIS (docker compose up -d requis)
python part2_postgis/01_connection.py
python part2_postgis/02_write_read.py
python part2_postgis/03_spatial_queries.py
python part2_postgis/04_optimization.py

# MongoDB (docker compose up -d requis)
python part3_mongodb/01_connection.py
python part3_mongodb/02_write_read.py
python part3_mongodb/03_geospatial_queries.py
```

**SpatiaLite**
- `01_create_database.py` — crée une base SQLite vide et y initialise les métadonnées SpatiaLite (`InitSpatialMetaData`).
- `02_write_read.py` — charge le GeoPackage des arrondissements avec GeoPandas, le reprojette et l'écrit comme couche SpatiaLite ; relit la couche entière puis filtrée par bbox.
- `03_spatial_queries.py` — requêtes SQL spatiales directes (superficie, index R-tree, comptage de points dans un polygone).

**PostGIS**
- `01_connection.py` — teste la connexion au serveur et affiche sa version.
- `02_write_read.py` — écrit le GeoDataFrame dans une table PostGIS (`to_postgis`) puis relit avec un filtre SQL spatial (`ST_Area`).
- `03_spatial_queries.py` — requêtes spatiales avancées : superficies, zones tampons (`ST_Buffer`), arrondissements adjacents (`ST_Touches`).
- `04_optimization.py` — optimisations serveur : index spatial GIST, vue matérialisée, taille des tables sur disque.

**MongoDB**
- `01_connection.py` — teste la connexion au serveur et affiche sa version.
- `02_write_read.py` — convertit le GeoDataFrame en documents GeoJSON et les insère dans une collection ; relit avec un filtre attributaire.
- `03_geospatial_queries.py` — index géospatial 2dsphere, recherche de proximité (`$near`) et confinement dans un polygone (`$geoWithin`).

## Arrêter les conteneurs

```bash
docker compose down          # Arrête les conteneurs (données conservées)
docker compose down -v       # Arrête et supprime les volumes (reset complet)
```

## Quand utiliser quoi ?

| Critère              | SpatiaLite      | PostGIS          | MongoDB          |
|----------------------|-----------------|------------------|------------------|
| Serveur requis       | Non             | Oui              | Oui              |
| Multi-utilisateur    | Non             | Oui              | Oui              |
| Requêtes SQL         | Oui             | Oui (avancé)     | Non (pipeline)   |
| Schéma variable      | Non             | Non              | Oui              |
| Volume               | < quelques Go   | Illimité         | Illimité         |
| Cas d'usage type     | Projet étudiant | Production       | IoT / flux JSON  |
