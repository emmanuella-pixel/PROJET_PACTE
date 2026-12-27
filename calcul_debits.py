
import pandas as pd

# Lecture des besoins journaliers maximaux
df = pd.read_csv("resultats_besoins_journaliers.csv")

# Durée quotidienne de fonctionnement
DUREE_IRRIGATION = 8  # heures

# Calcul du débit
df["Débit nécessaire (m3/h)"] = (
    df["Volume brut maximal (m3/jour)"] / DUREE_IRRIGATION
)

df["Débit nécessaire (L/s)"] = (
    df["Débit nécessaire (m3/h)"] / 3.6
)

df["Débit nécessaire (m3/h)"] = df["Débit nécessaire (m3/h)"].round(2)
df["Débit nécessaire (L/s)"] = df["Débit nécessaire (L/s)"].round(2)

print("\n=== DEBITS NECESSAIRES POUR 8 HEURES D'IRRIGATION ===")
print(df[[
    "Culture",
    "Volume brut maximal (m3/jour)",
    "Débit nécessaire (m3/h)",
    "Débit nécessaire (L/s)"
]].to_string(index=False))

df.to_csv(
    "resultats_debits_irrigation.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : resultats_debits_irrigation.csv")
