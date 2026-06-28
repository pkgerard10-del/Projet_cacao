#============================================================
# Importation des données 
#============================================================== 

# Appel des librairies necessaires

import geopandas as gpd
import matplotlib.pyplot as plt
import os

# 📂 Définir le chemin du projet

base_dir = os.path.dirname(os.path.dirname(__file__))  # remonte à Projet_cacao

# 🗂️ Charger les fichiers GeoJSON directement depuis Projet_cacao

cours_eau = gpd.read_file(os.path.join(base_dir, "cours_eau.geojson"))
maladies = gpd.read_file(os.path.join(base_dir, "maladies_cacao.geojson"))
plantations = gpd.read_file(os.path.join(base_dir, "plantations_cacao.geojson"))
zones_production = gpd.read_file(os.path.join(base_dir, "zones_production.geojson"))

# 🔍 Vérification

print("Cours d'eau :", cours_eau.shape)
print("Maladies :", maladies.shape)
print("Plantations :", plantations.shape)
print("Zones de production :", zones_production.shape)

# 🌍 Visualisation rapide

fig, ax = plt.subplots(figsize=(10, 8))
zones_production.plot(ax=ax, color="lightgreen", edgecolor="black")
cours_eau.plot(ax=ax, color="blue")
plantations.plot(ax=ax, color="brown", markersize=5)
maladies.plot(ax=ax, color="red", markersize=5)
plt.title("Carte des données cacao")
plt.show()

# Afficher les 5 premières lignes

print(cours_eau.head())
print(maladies.head())
print(plantations.head())
print(zones_production.head())


