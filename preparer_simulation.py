
import pandas as pd

# Fichiers sources
FICHIER_METEO = "resultats_et0_farako_ba.csv"
FICHIER_BILAN = "resultats_bilan_hydrique_avec_irrigation.csv"

# Charger les données
meteo = pd.read_csv(FICHIER_METEO)
bilan = pd.read_csv(FICHIER_BILAN)

# Associer les données météo au bilan hydrique par date
donnees = bilan.merge(
    meteo,
    left_on="Date",
    right_on="Weather_Date",
    how="inner",
    validate="many_to_one"
)

# Codes utilisés par le modèle Random Forest
codes_cultures = {
    "Tomate": 0,
    "Oignon": 1,
    "Piment": 2
}

donnees["code_culture"] = donnees["Culture"].map(codes_cultures)

# Calcul de l'humidité relative estimée AVANT irrigation
donnees["humidite_sol"] = (
    100 * (
        1 - donnees["Déficit avant irrigation (mm)"]
        / donnees["RU (mm)"]
    )
).clip(0, 100)

# Vérifications
print("=== DONNEES PREPAREES ===")
print("Nombre total de lignes :", len(donnees))
print("\nRépartition par culture :")
print(donnees.groupby("Culture").size())

print("\nHumidité relative estimée :")
print(donnees["humidite_sol"].describe())

print("\nAperçu :")
print(donnees[
    [
        "Date",
        "Culture",
        "AirTemp_Avg-degC",
        "Rainfall-mm",
        "Déficit avant irrigation (mm)",
        "humidite_sol",
        "code_culture"
    ]
].head(10))

# Enregistrer les données préparées
donnees.to_csv(
    "donnees_simulation_preparees.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : donnees_simulation_preparees.csv")
