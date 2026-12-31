
import pandas as pd

# 1. Chargement des données historiques
df = pd.read_csv("donnees_simulation_preparees.csv")

# 2. Calcul des seuils de classification
df["Seuil_prealerte"] = 0.8 * df["RFU (mm)"]

# 3. Attribution des classes IA
def definir_classe(row):
    deficit = row["Déficit avant irrigation (mm)"]
    seuil_prealerte = row["Seuil_prealerte"]
    rfu = row["RFU (mm)"]

    if deficit < seuil_prealerte:
        return 0  # Optimal
    elif deficit < rfu:
        return 1  # Pré-alerte
    else:
        return 2  # Critique

df["Classe_IA"] = df.apply(definir_classe, axis=1)

# 4. Correspondance entre classes numériques et états
correspondance = {
    0: "Optimal",
    1: "Pré-alerte",
    2: "Critique"
}

df["Etat_IA"] = df["Classe_IA"].map(correspondance)

# 5. Sélection des colonnes utiles
dataset = df[
    [
        "Date",
        "Culture",
        "humidite_sol",
        "AirTemp_Avg-degC",
        "Rainfall-mm",
        "code_culture",
        "Classe_IA",
        "Etat_IA"
    ]
].copy()

# 6. Vérification du dataset
print("Dimensions du dataset :", dataset.shape)

print("\nRépartition des classes :")
print(dataset["Classe_IA"].value_counts().sort_index())

print("\nRépartition par culture :")
print(pd.crosstab(dataset["Culture"], dataset["Etat_IA"]))

print("\nValeurs manquantes :")
print(dataset.isnull().sum())

# 7. Export
dataset.to_csv("dataset_historique_ia.csv", index=False)

print("\nDataset créé : dataset_historique_ia.csv")
