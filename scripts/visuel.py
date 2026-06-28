
import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from sklearn.linear_model import LogisticRegression
import pandas as pd

# 📂 Dossiers
base_dir = os.path.dirname(os.path.dirname(__file__))
output_dir = os.path.join(base_dir, "outputs")
os.makedirs(output_dir, exist_ok=True)

# 🗂️ Charger les données
cours_eau = gpd.read_file(os.path.join(base_dir, "cours_eau.geojson"))
maladies = gpd.read_file(os.path.join(base_dir, "maladies_cacao.geojson"))
plantations = gpd.read_file(os.path.join(base_dir, "plantations_cacao.geojson"))
zones = gpd.read_file(os.path.join(base_dir, "zones_production.geojson"))

# 💧 Distances aux cours d’eau
plantations["dist_eau"] = plantations.geometry.apply(
    lambda geom: cours_eau.distance(geom).min()
)

# 🌱 1. Carte des plantations (rendement par couleur)
fig, ax = plt.subplots(figsize=(10, 8))
zones.plot(ax=ax, color="lightgreen", edgecolor="black", alpha=0.5)
plantations.plot(ax=ax, column="rendement_kg_ha", cmap="YlOrBr", legend=True, markersize=80)
plt.title("Carte des plantations (rendement)")
plt.savefig(os.path.join(output_dir, "carte_plantations.png"), dpi=300)
plt.close()

# 🦠 2. Carte des foyers de maladies
fig, ax = plt.subplots(figsize=(10, 8))
zones.plot(ax=ax, color="lightgrey", edgecolor="black", alpha=0.5)
maladies.plot(ax=ax, color="red", markersize=100, marker="x")
plt.title("Carte des foyers de maladies")
plt.savefig(os.path.join(output_dir, "carte_maladies.png"), dpi=300)
plt.close()

# 💧 3. Carte des distances aux cours d’eau
fig, ax = plt.subplots(figsize=(10, 8))
cours_eau.plot(ax=ax, color="blue", linewidth=2)
plantations.plot(ax=ax, column="dist_eau", cmap="Blues", legend=True, markersize=80)
plt.title("Carte des distances aux cours d'eau")
plt.savefig(os.path.join(output_dir, "carte_distances.png"), dpi=300)
plt.close()

# 🔥 4. Carte des zones à risque (Heatmap simplifiée)
fig, ax = plt.subplots(figsize=(10, 8))
zones.plot(ax=ax, color="none", edgecolor="black")
sns.kdeplot(x=maladies.geometry.x, y=maladies.geometry.y, cmap="Reds", fill=True, ax=ax, alpha=0.5)
plt.title("Carte des zones à risque (Heatmap)")
plt.savefig(os.path.join(output_dir, "carte_risque.png"), dpi=300)
plt.close()

# 📊 5. Analyse statistique
plt.figure(figsize=(8,6))
sns.scatterplot(data=plantations, x="dist_eau", y="rendement_kg_ha", hue="age_ans", palette="viridis")
plt.title("Relation rendement vs distance aux cours d'eau")
plt.savefig(os.path.join(output_dir, "analyse_statistique.png"), dpi=300)
plt.close()

# 🤖 6. Modèle prédictif simple (risque de maladie)
# On crée une variable binaire : plantation proche d’un foyer (<0.1°)
plantations["risque_maladie"] = plantations.geometry.apply(
    lambda geom: any(geom.distance(m) < 0.1 for m in maladies.geometry)
).astype(int)

X = plantations[["rendement_kg_ha", "age_ans", "dist_eau"]]
y = plantations["risque_maladie"]

model = LogisticRegression()
model.fit(X, y)
plantations["prediction_risque"] = model.predict(X)

plantations.to_csv(os.path.join(output_dir, "plantations_predictions.csv"), index=False)

# 📑 7. Rapport automatique (texte + figures)
report_path = os.path.join(output_dir, "rapport_visualisation.html")
with open(report_path, "w", encoding="utf-8") as f:
    f.write("<h1>Rapport de visualisation cacao</h1>")
    f.write("<h2>Cartes générées</h2>")
    f.write("<ul>")
    f.write("<li>Carte des plantations (rendement)</li>")
    f.write("<li>Carte des foyers de maladies</li>")
    f.write("<li>Carte des distances aux cours d'eau</li>")
    f.write("<li>Carte des zones à risque (Heatmap)</li>")
    f.write("</ul>")
    f.write("<h2>Analyses statistiques</h2>")
    f.write("<p>Corrélation rendement vs distance aux cours d'eau : {:.2f}</p>".format(
        plantations["rendement_kg_ha"].corr(plantations["dist_eau"])
    ))
    f.write("<h2>Modèle prédictif</h2>")
    f.write("<p>Prédiction du risque de maladie sauvegardée dans plantations_predictions.csv</p>")
print(f"✅ Rapport et visuels sauvegardés dans {output_dir}")
