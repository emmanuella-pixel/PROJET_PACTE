
import pandas as pd

# Lecture des volumes nets calculés précédemment
df = pd.read_csv("resultats_volumes_irrigation.csv")

# Rendements des systèmes d'irrigation
rendements = [0.85, 0.90, 0.95]

resultats = []

for rendement in rendements:
    for _, ligne in df.iterrows():
        volume_brut = ligne["Volume net (m3)"] / rendement

        resultats.append({
            "Mois": ligne["Mois"],
            "Culture": ligne["Culture"],
            "Rendement (%)": rendement * 100,
            "Volume brut (m3)": round(volume_brut, 2)
        })

df_brut = pd.DataFrame(resultats)

# Tableau comparatif des volumes annuels
print("\n=== VOLUMES BRUTS ANNUELS MOYENS POUR 1 HECTARE ===")

tableau = df_brut.groupby(
    ["Rendement (%)", "Culture"]
)["Volume brut (m3)"].sum().unstack()

print(tableau.round(2).to_string())

# Enregistrement des résultats
df_brut.to_csv(
    "resultats_volumes_bruts.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : resultats_volumes_bruts.csv")
