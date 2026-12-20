import pandas as pd

# Chargement des resultats ET0
df = pd.read_csv("resultats_et0_farako_ba.csv")

# Coefficients culturaux retenus pour 3PH
KC_TOMATE = 1.15
KC_OIGNON = 0.95
KC_PIMENT = 1.05

# Calcul de l'ETc pour chaque culture
df["ETc_Tomate"] = df["ET0"] * KC_TOMATE
df["ETc_Oignon"] = df["ET0"] * KC_OIGNON
df["ETc_Piment"] = df["ET0"] * KC_PIMENT

# Enregistrement des resultats
df.to_csv("resultats_etc_cultures.csv", index=False)

print("Calcul de l'ETc termine !")
print("Nombre de jours :", len(df))
print("\nPremiers resultats :")

print(
    df[["Weather_Date", "ET0",
        "ETc_Tomate", "ETc_Oignon", "ETc_Piment"]]
    .head(10).to_string(index=False)
)

# Analyse statistique des besoins en eau

colonnes_etc = ["ETc_Tomate", "ETc_Oignon", "ETc_Piment"]

print("\n=== ANALYSE STATISTIQUE DES ETC ===")
print(df[colonnes_etc].describe().round(3))

# Analyse mensuelle
df["Mois"] = pd.to_datetime(df["Weather_Date"]).dt.month

analyse_mensuelle = df.groupby("Mois")[colonnes_etc].mean().round(3)

print("\n=== ETC MOYENNE PAR MOIS ===")
print(analyse_mensuelle)

# Calcul des besoins cumules par mois
df["Annee"] = pd.to_datetime(df["Weather_Date"]).dt.year

df_complete = df[df["Annee"].between(2014, 2017)]

totaux_mensuels = (
    df_complete.groupby(["Annee", "Mois"])[colonnes_etc]
    .sum()
)

moyennes_mensuelles = (
    totaux_mensuels.groupby("Mois").mean().round(1)
)

print("\n=== BESOINS MENSUELS CUMULES MOYENS (mm/mois) ===")
print(moyennes_mensuelles)

# Analyse des precipitations mensuelles (2014-2017)

pluie_mensuelle = (
    df_complete.groupby(["Annee", "Mois"])["Rainfall-mm"]
    .sum()
    .groupby("Mois")
    .mean()
    .round(1)
)

print("\n=== PRECIPITATIONS MENSUELLES MOYENNES ===")
print(pluie_mensuelle)

# Analyse des précipitations journalières

pluie = df["Rainfall-mm"]

print("\n=== ANALYSE DES PRECIPITATIONS JOURNALIERES ===")
print("Nombre de jours :", len(pluie))
print("Jours sans pluie :", (pluie == 0).sum())
print("Jours avec pluie :", (pluie > 0).sum())
print("Précipitation moyenne :", round(pluie.mean(), 2), "mm/jour")
print("Précipitation maximale :", round(pluie.max(), 2), "mm/jour")
print("Précipitation totale :", round(pluie.sum(), 2), "mm")