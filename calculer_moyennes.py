
import json
import calendar
from collections import defaultdict
from statistics import mean

# Charger les données NASA POWER
with open("donnees_nasa.json", "r", encoding="utf-8") as fichier:
    donnees = json.load(fichier)

parametres = donnees["properties"]["parameter"]

# Variables climatiques
variables = ["T2M_MIN", "T2M_MAX", "RH2M", "PRECTOTCORR"]

# Regrouper les valeurs par mois
resultats = defaultdict(lambda: defaultdict(list))

for variable in variables:
    for date, valeur in parametres[variable].items():

        # Ignorer les valeurs manquantes
        if valeur == -999.0:
            continue

        mois = date[4:6]
        resultats[mois][variable].append(valeur)

# Calculer les moyennes mensuelles
noms_mois = {
    "01": "janvier", "02": "fevrier",
    "03": "mars", "04": "avril",
    "05": "mai", "06": "juin",
    "07": "juillet", "08": "aout",
    "09": "septembre", "10": "octobre",
    "11": "novembre", "12": "decembre"
}

climat = {}

for numero, nom in noms_mois.items():

    donnees_mois = resultats[numero]

    climat[nom] = {
        "temperature_min": round(mean(donnees_mois["T2M_MIN"]), 2),
        "temperature_max": round(mean(donnees_mois["T2M_MAX"]), 2),
        "humidite_air": round(mean(donnees_mois["RH2M"]), 2),
        "precipitations": round(
            mean(donnees_mois["PRECTOTCORR"]) *
            calendar.monthrange(2025, int(numero))[1], 2
        )
    }

# Enregistrer les résultats
with open("climat_moyennes.json", "w", encoding="utf-8") as fichier:
    json.dump(climat, fichier, indent=4, ensure_ascii=False)

# Afficher les résultats
for mois, valeurs in climat.items():
    print(f"\n{mois.upper()}")
    for variable, valeur in valeurs.items():
        print(f"{variable} : {valeur}")
        
print("\nFichier créé : climat_moyennes.json")
