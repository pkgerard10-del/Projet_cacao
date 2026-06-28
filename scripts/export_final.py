
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import pandas as pd
from sklearn.linear_model import LogisticRegression

# 📂 Dossier outputs
base_dir = os.path.dirname(os.path.dirname(__file__))
output_dir = os.path.join(base_dir, "outputs")
os.makedirs(output_dir, exist_ok=True)

# 🗂️ Charger les données
cours_eau = gpd.read_file(os.path.join(base_dir, "cours_eau.geojson"))
maladies = gpd.read_file(os.path.join(base_dir, "maladies_cacao.geojson"))
plantations = gpd.read_file(os.path.join(base_dir, "plantations_cacao.geojson"))
zones = gpd.read_file(os.path.join(base_dir, "zones_production.geojson"))

# 💧 Distances plantations ↔ cours d’eau
plantations["dist_eau"] = plantations.geometry.apply(
    lambda geom: cours_eau.distance(geom).min()
)

# 📊 Associer plantations et maladies aux zones
plantations_zones = gpd.sjoin(plantations, zones, how="left", predicate="within")
maladies_zones = gpd.sjoin(maladies, zones, how="left", predicate="within")

# 🤖 Modèle prédictif simple
plantations["risque_maladie"] = plantations.geometry.apply(
    lambda geom: any(geom.distance(m) < 0.1 for m in maladies.geometry)
).astype(int)
X = plantations[["rendement_kg_ha", "age_ans", "dist_eau"]]
y = plantations["risque_maladie"]
model = LogisticRegression()
model.fit(X, y)
plantations["prediction_risque"] = model.predict(X)

# 📑 Rapport texte
report_path = os.path.join(output_dir, "rapport_final.txt")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("=== RAPPORT FINAL DES ANALYSES CACAO ===\n\n")
    f.write("--- Plantations ---\n")
    f.write(f"Nombre : {len(plantations)}\n")
    f.write(f"Rendement moyen : {plantations['rendement_kg_ha'].mean():.2f}\n")
    f.write(f"Âge moyen : {plantations['age_ans'].mean():.2f}\n\n")
    f.write("--- Maladies ---\n")
    f.write(f"Nombre de foyers : {len(maladies)}\n")
    f.write(f"Sévérité moyenne : {maladies['severite'].mean():.2f}\n\n")
    f.write("--- Zones ---\n")
    f.write(str(plantations_zones.groupby('zone')["rendement_kg_ha"].mean()) + "\n\n")
    f.write(str(maladies_zones.groupby('zone')["severite"].mean()) + "\n\n")
    corr = plantations["rendement_kg_ha"].corr(plantations["dist_eau"])
    f.write("--- Analyse combinée ---\n")
    f.write(f"Corrélation rendement vs distance aux cours d'eau : {corr:.2f}\n")

# 📤 Export CSV
plantations.to_csv(os.path.join(output_dir, "plantations_final.csv"), index=False)
plantations_zones.to_csv(os.path.join(output_dir, "plantations_zones.csv"), index=False)
maladies_zones.to_csv(os.path.join(output_dir, "maladies_zones.csv"), index=False)

# 🎨 Cartes PNG
fig, ax = plt.subplots(figsize=(10, 8))
zones.plot(ax=ax, color="lightgreen", edgecolor="black", alpha=0.5)
plantations.plot(ax=ax, column="rendement_kg_ha", cmap="YlOrBr", legend=True, markersize=80)
plt.title("Carte des plantations (rendement)")
plt.savefig(os.path.join(output_dir, "carte_plantations.png"), dpi=300)
plt.close()

fig, ax = plt.subplots(figsize=(10, 8))
maladies.plot(ax=ax, color="red", markersize=100, marker="x")
plt.title("Carte des foyers de maladies")
plt.savefig(os.path.join(output_dir, "carte_maladies.png"), dpi=300)
plt.close()

fig, ax = plt.subplots(figsize=(10, 8))
plantations.plot(ax=ax, column="dist_eau", cmap="Blues", legend=True, markersize=80)
plt.title("Carte des distances aux cours d'eau")
plt.savefig(os.path.join(output_dir, "carte_distances.png"), dpi=300)
plt.close()

# 📊 Graphique statistique
plt.figure(figsize=(8,6))
sns.scatterplot(data=plantations, x="dist_eau", y="rendement_kg_ha", hue="age_ans", palette="viridis")
plt.title("Relation rendement vs distance aux cours d'eau")
plt.savefig(os.path.join(output_dir, "analyse_statistique.png"), dpi=300)
plt.close()

# 🌍 Rapport HTML
html_path = os.path.join(output_dir, "rapport_final.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write("<h1>Rapport final cacao</h1>")
    f.write("<p>Ce rapport inclut les analyses et les cartes générées.</p>")
    for img in ["carte_plantations.png", "carte_maladies.png", "carte_distances.png", "analyse_statistique.png"]:
        f.write(f"<h2>{img}</h2><img src='{img}' width='600'><br>")
    f.write("<p>Les prédictions de risque sont disponibles dans plantations_final.csv</p>")

print(f"✅ Export complet sauvegardé dans {output_dir}")
