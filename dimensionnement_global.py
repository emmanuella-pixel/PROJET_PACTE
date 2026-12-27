
import pandas as pd

df = pd.read_csv("resultats_besoins_journaliers.csv")

# Paramètres
RENDEMENT = 0.90
SUPERFICIE_M2 = 10000
DUREE_H = 8

# Calcul des volumes bruts pour chaque culture
df["Volume brut (m3/jour)"] = (
    df["Besoin net maximal (mm/jour)"]
    * SUPERFICIE_M2 / 1000 / RENDEMENT
)

print("\n=== VOLUMES BRUTS JOURNALIERS PAR PARCELLE ===")
print(df[["Culture", "Volume brut (m3/jour)"]].round(2).to_string(index=False))

# Total des trois parcelles
volume_total = df["Volume brut (m3/jour)"].sum()

# Débit si les trois parcelles sont irriguées ensemble
debit_simultane = volume_total / DUREE_H

print("\n=== DIMENSIONNEMENT GLOBAL ===")
print(f"Volume total : {volume_total:.2f} m3/jour")
print(f"Débit simultané sur 8 h : {debit_simultane:.2f} m3/h")
print(f"Débit simultané : {debit_simultane / 3.6:.2f} L/s")
