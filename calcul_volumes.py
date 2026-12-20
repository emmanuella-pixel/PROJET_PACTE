
import pandas as pd

# 1. Superficie de référence
SUPERFICIE_HA = 1
SUPERFICIE_M2 = SUPERFICIE_HA * 10000

# 2. Besoins nets mensuels moyens (mm/mois)
besoins = {
    "Oignon": [
        113.11, 117.95, 154.34, 129.90,
        118.10, 87.79, 55.07, 6.02,
        33.73, 87.83, 96.93, 104.59
    ],
    "Piment": [
        116.21, 140.59, 163.01, 144.15,
        131.50, 82.46, 59.51, 0,
        23.85, 93.30, 106.28, 119.89
    ],
    "Tomate": [
        142.25, 145.49, 171.93, 174.71,
        143.89, 73.18, 63.05, 0,
        18.29, 92.38, 107.20, 125.78
    ]
}

mois = [
    "Janvier", "Février", "Mars", "Avril",
    "Mai", "Juin", "Juillet", "Août",
    "Septembre", "Octobre", "Novembre", "Décembre"
]

# 3. Calcul des volumes
resultats = []

for culture, valeurs in besoins.items():

    for i, besoin_mm in enumerate(valeurs):

        volume_m3 = besoin_mm * SUPERFICIE_M2 / 1000

        resultats.append({
            "Mois": mois[i],
            "Culture": culture,
            "Besoin net (mm)": besoin_mm,
            "Volume net (m3)": round(volume_m3, 2)
        })

# 4. Affichage
df = pd.DataFrame(resultats)

print("\n=== VOLUMES NETS MENSUELS POUR 1 HECTARE ===")

tableau = df.pivot(
    index="Mois",
    columns="Culture",
    values="Volume net (m3)"
)

print(tableau.to_string())

# 5. Totaux annuels moyens
print("\n=== VOLUME NET ANNUEL MOYEN ===")

totaux = df.groupby("Culture")["Volume net (m3)"].sum()

print(totaux.round(2).to_string())

# 6. Enregistrement
df.to_csv(
    "resultats_volumes_irrigation.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : resultats_volumes_irrigation.csv")
