
import geopandas as gpd
import os

# 📂 Définir le chemin du projet et du dossier outputs

base_dir = os.path.dirname(os.path.dirname(__file__))
output_dir = os.path.join(base_dir, "outputs")
os.makedirs(output_dir, exist_ok=True)

# 🗂️ Charger les fichiers GeoJSON

cours_eau = gpd.read_file(os.path.join(base_dir, "cours_eau.geojson"))
maladies = gpd.read_file(os.path.join(base_dir, "maladies_cacao.geojson"))
plantations = gpd.read_file(os.path.join(base_dir, "plantations_cacao.geojson"))
zones = gpd.read_file(os.path.join(base_dir, "zones_production.geojson"))

# 📑 Fichier de sortie

report_path = os.path.join(output_dir, "rapport_analyses.txt")

with open(report_path, "w", encoding="utf-8") as f:
    f.write("=== ANALYSE DES DONNÉES CACAO ===\n\n")

    # 🌱 1. Analyse plantations
    
    f.write("--- Plantations ---\n")
    f.write(f"Nombre de plantations : {len(plantations)}\n")
    f.write(f"Rendement moyen (kg/ha) : {plantations['rendement_kg_ha'].mean():.2f}\n")
    f.write(f"Âge moyen (ans) : {plantations['age_ans'].mean():.2f}\n")
    f.write(f"Rendement max : {plantations['rendement_kg_ha'].max()}\n")
    f.write(f"Rendement min : {plantations['rendement_kg_ha'].min()}\n\n")

    # 🦠 2. Analyse maladies
    
    f.write("--- Maladies ---\n")
    f.write(f"Nombre de foyers : {len(maladies)}\n")
    f.write(f"Sévérité moyenne : {maladies['severite'].mean():.2f}\n")
    f.write(f"Sévérité max : {maladies['severite'].max()}\n")
    f.write(f"Sévérité min : {maladies['severite'].min()}\n\n")

    # 💧 3. Distances aux cours d’eau
    
    f.write("--- Distances aux cours d'eau ---\n")
    plantations["dist_eau"] = plantations.geometry.apply(
        lambda geom: cours_eau.distance(geom).min()
    )
    f.write(str(plantations[["id", "dist_eau"]]) + "\n")
    f.write(f"Distance moyenne aux cours d'eau : {plantations['dist_eau'].mean():.2f}\n\n")

    # 📊 4. Zones de production
    
    f.write("--- Zones de production ---\n")
    zones["surface"] = zones.area
    f.write(str(zones[["zone", "surface"]]) + "\n\n")

    plantations_zones = gpd.sjoin(plantations, zones, how="left", predicate="within")
    f.write("Rendement moyen par zone :\n")
    f.write(str(plantations_zones.groupby("zone")["rendement_kg_ha"].mean()) + "\n\n")

    maladies_zones = gpd.sjoin(maladies, zones, how="left", predicate="within")
    f.write("Sévérité moyenne des maladies par zone :\n")
    f.write(str(maladies_zones.groupby("zone")["severite"].mean()) + "\n\n")

    # 🔗 5. Analyse combinée
    
    f.write("--- Analyse combinée ---\n")
    corr = plantations["rendement_kg_ha"].corr(plantations["dist_eau"])
    f.write(f"Corrélation rendement vs distance aux cours d'eau : {corr:.2f}\n\n")

    f.write("Comparaison zones :\n")
    for zone, group in plantations_zones.groupby("zone"):
        f.write(f"{zone} -> Rendement moyen : {group['rendement_kg_ha'].mean():.2f}, "
                f"Âge moyen : {group['age_ans'].mean():.2f}\n")

print(f"\n✅ Rapport sauvegardé dans : {report_path}")
