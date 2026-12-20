
import pandas as pd

# 1. Paramètres du sol
FC = 21.0
PFP = 9.0
RU_volumique = (FC - PFP) / 100

# 2. Paramètres des cultures
cultures = {
    "Tomate": {
        "profondeur": 0.70,
        "p": 0.40,
        "ETc": "ETc_Tomate"
    },
    "Oignon": {
        "profondeur": 0.30,
        "p": 0.30,
        "ETc": "ETc_Oignon"
    },
    "Piment": {
        "profondeur": 0.50,
        "p": 0.30,
        "ETc": "ETc_Piment"
    }
}

# 3. Charger les données
df = pd.read_csv("resultats_etc_cultures.csv")
df["Weather_Date"] = pd.to_datetime(df["Weather_Date"])
df = df.sort_values("Weather_Date").reset_index(drop=True)

resultats = []

# 4. Simuler le bilan hydrique avec irrigation
for culture, parametres in cultures.items():

    RU = RU_volumique * parametres["profondeur"] * 1000
    RFU = parametres["p"] * RU

    deficit = 0.0

    for _, ligne in df.iterrows():

        ETc = ligne[parametres["ETc"]]
        pluie = ligne["Rainfall-mm"]

        # Calcul du déficit avant irrigation
        deficit = deficit + ETc - pluie
        deficit = max(0, min(deficit, RU))

        deficit_avant_irrigation = deficit
        irrigation = 0.0

        # Déclenchement de l'irrigation
        if deficit > RFU:

            # Quantité nécessaire pour revenir à la capacité au champ
            irrigation = deficit

            # Réinitialisation du déficit
            deficit = 0.0

            etat = "Irrigation déclenchée"

        else:
            etat = "Optimal"

        resultats.append({
            "Date": ligne["Weather_Date"],
            "Culture": culture,
            "ETc (mm)": ETc,
            "Pluie (mm)": pluie,
            "RU (mm)": RU,
            "RFU (mm)": RFU,
            "Déficit avant irrigation (mm)": deficit_avant_irrigation,
            "Irrigation nette (mm)": irrigation,
            "Déficit final (mm)": deficit,
            "État hydrique": etat
        })

# 5. Enregistrer les résultats
df_resultats = pd.DataFrame(resultats)

df_resultats.to_csv(
    "resultats_bilan_hydrique_avec_irrigation.csv",
    index=False,
    encoding="utf-8-sig"
)

# 6. Afficher les premières lignes
print("\n=== BILAN HYDRIQUE AVEC IRRIGATION ===")
print(df_resultats.head(10).to_string(index=False))

print("\n=== BILAN GLOBAL DES IRRIGATIONS ===")

bilan = df_resultats.groupby("Culture").agg(
    Jours_total=("Date", "count"),
    Jours_irrigation=("Irrigation nette (mm)",
                      lambda x: (x > 0).sum()),
    Irrigation_totale_mm=("Irrigation nette (mm)", "sum"),
    Irrigation_max_journaliere_mm=("Irrigation nette (mm)", "max")
)

print(bilan.round(2).to_string())

print("\nFichier créé : resultats_bilan_hydrique_avec_irrigation.csv")
