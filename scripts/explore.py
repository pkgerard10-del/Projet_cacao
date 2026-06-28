
import geopandas as gpd
import os

# 📂 Définir le chemin du projet

base_dir = os.path.dirname(os.path.dirname(__file__))

# 🗂️ Charger les fichiers GeoJSON

files = {
    "Cours d'eau": "cours_eau.geojson",
    "Maladies": "maladies_cacao.geojson",
    "Plantations": "plantations_cacao.geojson",
    "Zones de production": "zones_production.geojson"
}

# 🔍 Explorer chaque table

for name, filename in files.items():
    path = os.path.join(base_dir, filename)
    gdf = gpd.read_file(path)
    
    print(f"\n=== {name} ===")
    print("Dimensions :", gdf.shape)
    print("Colonnes :", list(gdf.columns))
    print("\nAperçu des données :")
    print(gdf.head())
    print("\nRésumé statistique :")
    print(gdf.describe(include="all"))
