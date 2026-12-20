import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# Reproductibilité
np.random.seed(42)
N = 3000

# Variables d'entrée :
# 1. humidite_sol (%) : entre 15 % et 95 %
# 2. temp_air (°C) : entre 20 °C et 45 °C
# 3. pluie_mm (mm) : 0 mm (80% du temps) ou pluie entre 2 et 25 mm
# 4. code_culture : 0 = Tomate (seuil 60%, 36°C), 1 = Oignon (70%, 35°C), 2 = Piment (70%, 35°C)

humidite = np.random.uniform(15.0, 95.0, N)
temp_air = np.random.uniform(20.0, 45.0, N)
pluie = np.where(np.random.rand(N) < 0.8, 0.0, np.random.uniform(2.0, 25.0, N))
culture = np.random.choice([0, 1, 2], size=N)

X = np.column_stack((humidite, temp_air, pluie, culture))
y = np.zeros(N, dtype=int)

# Étiquetage agronomique réaliste (0 = Optimal, 1 = Pré-alerte préventive, 2 = Irrigation urgente)
for i in range(N):
    h, t, p, c = X[i]
    seuil_h = 60.0 if c == 0 else 70.0
    seuil_t = 36.0 if c == 0 else 35.0

    # Risque critique (Classe 2) : sol déjà trop sec sans pluie suffisante
    if h < seuil_h and p < 5.0:
        y[i] = 2
    # Risque préventif / pré-alerte (Classe 1) : humidité proche du seuil + forte chaleur sans pluie
    elif (h < seuil_h + 6.0 and t > seuil_t - 2.0 and p == 0.0) or (t > seuil_t + 2.0 and h < seuil_h + 10.0):
        y[i] = 1
    # Situation normale (Classe 0)
    else:
        y[i] = 0

# Entraînement du modèle Random Forest
modele = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
modele.fit(X, y)

# Sauvegarde du dataset synthetique en CSV
dataset = pd.DataFrame({
    "humidite_sol": humidite,
    "temp_air": temp_air,
    "pluie_mm": pluie,
    "code_culture": culture,
    "classe": y
})

chemin_dataset = os.path.join(os.path.dirname(__file__), "dataset_synthetique.csv")
dataset.to_csv(chemin_dataset, index=False, encoding="utf-8")

print(f"Dataset sauvegarde dans : {chemin_dataset}")

# Création du dossier app s'il n'existe pas
dossier_app = os.path.join(os.path.dirname(__file__), "app")
os.makedirs(dossier_app, exist_ok=True)

# Sauvegarde du modèle
chemin_sortie = os.path.join(dossier_app, "modele_irrigation.pkl")
joblib.dump(modele, chemin_sortie)

print(f"Modèle IA entraîné (précision : {modele.score(X, y)*100:.1f}%) et sauvegardé dans : {chemin_sortie}")