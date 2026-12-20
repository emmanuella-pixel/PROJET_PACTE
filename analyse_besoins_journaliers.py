import pandas as pd

# Lecture des résultats du bilan hydrique
df = pd.read_csv("resultats_bilan_hydrique_avec_irrigation.csv")

# Conversion de la date
df["Date"] = pd.to_datetime(df["Date"])

# Paramètres
SUPERFICIE_M2 = 10000
RENDEMENT = 0.90

resultats = []

for culture in df["Culture"].unique():

    donnees = df[df["Culture"] == culture]

    # Recherche du jour où l'irrigation nette est maximale
    indice = donnees["Irrigation nette (mm)"].idxmax()
    jour_max = donnees.loc[indice]

    besoin_net = jour_max["Irrigation nette (mm)"]
    besoin_brut = besoin_net / RENDEMENT
    volume_brut = besoin_brut * SUPERFICIE_M2 / 1000

    resultats.append({
        "Culture": culture,
        "Date du maximum": jour_max["Date"].date(),
        "Besoin net maximal (mm/jour)": round(besoin_net, 2),
        "Besoin brut maximal (mm/jour)": round(besoin_brut, 2),
        "Volume brut maximal (m3/jour)": round(volume_brut, 2)
    })

tableau = pd.DataFrame(resultats)

print("\n=== BESOINS JOURNALIERS MAXIMAUX ===")
print(tableau.to_string(index=False))

tableau.to_csv(
    "resultats_besoins_journaliers.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : resultats_besoins_journaliers.csv")
