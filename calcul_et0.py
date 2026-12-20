import pandas as pd
import numpy as np

# Chargement du fichier météorologique
df = pd.read_csv("donnees_farako_ba.csv", sep=None, engine="python")

# Vérification du chargement
print("Dimensions du dataset :", df.shape)
print("\nPremières observations :")
print(df.head())

# Coordonnées géographiques de la station Farako-Bâ
LATITUDE = 11.10       # Latitude en degrés Nord
LONGITUDE = -4.3333    # Longitude en degrés Ouest
ALTITUDE = 405         # Altitude en mètres

print("\nParamètres de la station :")
print("Latitude :", LATITUDE)
print("Longitude :", LONGITUDE)
print("Altitude :", ALTITUDE, "m")

# Conversion de la date
df["Weather_Date"] = pd.to_datetime(df["Weather_Date"])

# Extraction du jour de l'année (DOY)
df["DOY"] = df["Weather_Date"].dt.day_of_year

# Conversion du rayonnement de kJ/m² en MJ/m²/jour
df["Rs"] = df["Radiation-KJ-m-2"] / 1000

print("\nDonnées préparées :")
print(df[[
    "Weather_Date",
    "DOY",
    "AirTemp_Avg-degC",
    "AirTemp_Min-degC",
    "AirTemp_Max-degC",
    "Humidity_Avg-%",
    "WindSpd_Avg-m.s-1",
    "Rs",
    "ActualVapourPressure_Avg-kpa"
]].head())

# Calcul de la pression atmosphérique (kPa)
# Formule FAO-56 basée sur l'altitude de la station
P = 101.3 * (((293 - 0.0065 * ALTITUDE) / 293) ** 5.26)

print("\nPression atmosphérique :")
print(round(P, 3), "kPa")

# Constante psychrométrique (kPa/°C)
gamma = 0.000665 * P

print("\nConstante psychrométrique :")
print(round(gamma, 4), "kPa/°C")

# Pression de vapeur saturante à la température minimale
es_min = 0.6108 * np.exp(
    (17.27 * df["AirTemp_Min-degC"]) /
    (df["AirTemp_Min-degC"] + 237.3)
)

# Pression de vapeur saturante à la température maximale
es_max = 0.6108 * np.exp(
    (17.27 * df["AirTemp_Max-degC"]) /
    (df["AirTemp_Max-degC"] + 237.3)
)

# Pression de vapeur saturante moyenne
df["es"] = (es_min + es_max) / 2

print("\nPression de vapeur saturante :")
print(df["es"].describe().round(3))

# Pression réelle de vapeur d'eau
df["ea"] = df["ActualVapourPressure_Avg-kpa"]

# Déficit de pression de vapeur
df["VPD"] = df["es"] - df["ea"]

print("\nDéficit de pression de vapeur (VPD) :")
print(df["VPD"].describe().round(3))

# Température moyenne quotidienne
df["Tmean"] = df["AirTemp_Avg-degC"]

# Pente de la courbe de pression de vapeur saturante
df["Delta"] = (
    4098 * (0.6108 * np.exp(
        (17.27 * df["Tmean"]) / (df["Tmean"] + 237.3)
    ))
    / (df["Tmean"] + 237.3) ** 2
)

print("\nPente de la courbe de pression de vapeur (Delta) :")
print(df["Delta"].describe().round(4))

# Conversion de la latitude en radians
phi = np.radians(LATITUDE)

# Paramètres astronomiques
dr = 1 + 0.033 * np.cos(2 * np.pi * df["DOY"] / 365)

delta_s = 0.409 * np.sin(
    2 * np.pi * df["DOY"] / 365 - 1.39
)

# Angle horaire au coucher du soleil
ws = np.arccos(-np.tan(phi) * np.tan(delta_s))

# Rayonnement extraterrestre (MJ/m²/jour)
Gsc = 0.0820

df["Ra"] = (
    (24 * 60 / np.pi)
    * Gsc
    * dr
    * (
        ws * np.sin(phi) * np.sin(delta_s)
        + np.cos(phi) * np.cos(delta_s) * np.sin(ws)
    )
)

print("\nRayonnement extraterrestre (Ra) :")
print(df["Ra"].describe().round(3))

# Rayonnement solaire par ciel clair (MJ/m²/jour)
df["Rso"] = (0.75 + 2e-5 * ALTITUDE) * df["Ra"]

print("\nRayonnement de ciel clair (Rso) :")
print(df["Rso"].describe().round(3))

# Rayonnement net solaire (MJ/m²/jour)
df["Rns"] = 0.77 * df["Rs"]

print("\nRayonnement net solaire (Rns) :")
print(df["Rns"].describe().round(3))

# Conversion des températures en Kelvin
Tmax_K = df["AirTemp_Max-degC"] + 273.16
Tmin_K = df["AirTemp_Min-degC"] + 273.16

# Rapport entre le rayonnement mesuré et celui de ciel clair
# Limitation recommandée par la FAO-56
rapport = (df["Rs"] / df["Rso"]).clip(lower=0.3, upper=1.0)

# Constante de Stefan-Boltzmann
sigma = 4.903e-9

# Rayonnement net thermique (MJ/m²/jour)
df["Rnl"] = (
    sigma
    * ((Tmax_K**4 + Tmin_K**4) / 2)
    * (0.34 - 0.14 * np.sqrt(df["ea"]))
    * (1.35 * rapport - 0.35)
)

print("\nRayonnement net thermique (Rnl) :")
print(df["Rnl"].describe().round(3))

# Rayonnement net total (MJ/m²/jour)
df["Rn"] = df["Rns"] - df["Rnl"]

print("\nRayonnement net total (Rn) :")
print(df["Rn"].describe().round(3))

# Vitesse moyenne du vent à 2 mètres (m/s)
df["u2"] = df["WindSpd_Avg-m.s-1"]

# Flux de chaleur du sol pour un calcul journalier
df["G"] = 0

print("\nVitesse du vent à 2 mètres :")
print(df["u2"].describe().round(3))

print("\nFlux de chaleur du sol :")
print("G =", df["G"].iloc[0], "MJ/m²/jour")

# Calcul de l'évapotranspiration de référence ET0
df["ET0"] = (
    (
        0.408 * df["Delta"] * (df["Rn"] - df["G"])
    )
    +
    (
        gamma
        * (900 / (df["Tmean"] + 273))
        * df["u2"]
        * df["VPD"]
    )
) / (
    df["Delta"]
    + gamma * (1 + 0.34 * df["u2"])
)

# Statistiques de l'ET0
print("\nEvapotranspiration de référence ET0 (mm/jour) :")
print(df["ET0"].describe().round(3))

# Vérification finale des résultats
print("\n=== VERIFICATION FINALE ===")

print("Nombre total de jours :", len(df))
print("Valeurs ET0 manquantes :", df["ET0"].isna().sum())
print("Valeurs ET0 négatives :", (df["ET0"] < 0).sum())

print("\nPremières valeurs calculées :")
print(df[["Weather_Date", "ET0"]].head(10))

# Enregistrement des résultats dans un nouveau fichier
df.to_csv("resultats_et0_farako_ba.csv", index=False)

print("\nFichier resultats_et0_farako_ba.csv enregistré avec succès !")

# Analyse mensuelle de l'ET0
df["Mois"] = df["Weather_Date"].dt.month

analyse_mensuelle = df.groupby("Mois")["ET0"].agg(
    ["mean", "min", "max"]
).round(3)

print("\n=== ANALYSE MENSUELLE DE L'ET0 ===")
print(analyse_mensuelle)

# Analyse des 10 ET0 les plus elevees et les plus faibles

colonnes = ["Weather_Date", "Tmean", "AirTemp_Min-degC",
            "AirTemp_Max-degC", "Humidity_Avg-%",
            "Rainfall-mm", "ET0"]

print("\n=== LES 10 JOURNEES AVEC LES ET0 LES PLUS ELEVEES ===")
print(
    df.nlargest(10, "ET0")[colonnes].to_string(index=False)
)

print("\n=== LES 10 JOURNEES AVEC LES ET0 LES PLUS FAIBLES ===")
print(
    df.nsmallest(10, "ET0")[colonnes].to_string(index=False)
)

# Verification des facteurs influencant les ET0 extremes

colonnes_detaillees = [
    "Weather_Date",
    "Tmean",
    "Rs",
    "Rn",
    "u2",
    "VPD",
    "ea",
    "ET0"
]

print("\n=== FACTEURS DES 10 ET0 LES PLUS ELEVEES ===")
print(
    df.nlargest(10, "ET0")[colonnes_detaillees].to_string(index=False)
)

print("\n=== FACTEURS DES 10 ET0 LES PLUS FAIBLES ===")
print(
    df.nsmallest(10, "ET0")[colonnes_detaillees].to_string(index=False)
)