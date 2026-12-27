import pandas as pd
import pyet

# Chargement des donnees
df = pd.read_csv("resultats_et0_farako_ba.csv")

# Preparation des dates
df["Weather_Date"] = pd.to_datetime(df["Weather_Date"])
df = df.set_index("Weather_Date")

print("Bibliotheque PyEt importee avec succes !")
print("Nombre de donnees :", len(df))
print(df.head())

# Preparation des variables meteorologiques

Tmean = df["AirTemp_Avg-degC"]
Tmin = df["AirTemp_Min-degC"]
Tmax = df["AirTemp_Max-degC"]

RH = df["Humidity_Avg-%"]

# Conversion du rayonnement en MJ/m2/jour
Rs = df["Radiation-KJ-m-2"] / 1000

# Vitesse du vent mesuree a 2 metres
u2 = df["WindSpd_Avg-m.s-1"]

# Pression reelle de vapeur
ea = df["ActualVapourPressure_Avg-kpa"]

# Affichage des variables preparees
print("\n=== VERIFICATION DES VARIABLES ===")

print("Temperature moyenne :", Tmean.mean())
print("Humidite moyenne :", RH.mean())
print("Rayonnement moyen :", Rs.mean())
print("Vent moyen :", u2.mean())
print("Pression reelle de vapeur moyenne :", ea.mean())

# Calcul avec les memes donnees que notre premier script

et0_pyet = pyet.pm_fao56(
    tmean=Tmean,
    wind=u2,
    rn=df["Rn"],
    tmax=Tmax,
    tmin=Tmin,
    ea=ea,
    elevation=405,
    g=0
)

df["ET0_PyEt"] = et0_pyet

print("\n=== RESULTATS ET0 AVEC PYET ===")
print(df["ET0_PyEt"].describe().round(3))

# Comparaison journaliere des deux calculs

df["Difference"] = abs(df["ET0"] - df["ET0_PyEt"])

print("\n=== COMPARAISON JOURNALIERE ===")
print("Ecart moyen :", df["Difference"].mean())
print("Ecart maximal :", df["Difference"].max())

print("\n=== JOURNEES AVEC LES PLUS GRANDS ECARTS ===")
print(
    df.nlargest(10, "Difference")[
        ["ET0", "ET0_PyEt", "Difference"]
    ].to_string()
)