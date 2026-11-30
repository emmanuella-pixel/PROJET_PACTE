
# Paramètres climatiques de Bobo-Dioulasso
# Valeurs issues des recherches climatiques du projet

CLIMAT = {
    "novembre": {
        "temperature_min": 23,
        "temperature_max": 35,
        "humidite_air": 41,
        "precipitations": 0,
        "et0": 5.06
    },

    "decembre": {
        "temperature_min": 20,
        "temperature_max": 34,
        "humidite_air": 26,
        "precipitations": 0,
        "et0": 4.75
    },

    "janvier": {
        "temperature_min": 19,
        "temperature_max": 34,
        "humidite_air": 20,
        "precipitations": 0,
        "et0": 4.85
    },

    "fevrier": {
        "temperature_min": 22,
        "temperature_max": 36,
        "humidite_air": 24,
        "precipitations": 0,
        "et0": 5.56
    },

    "mars": {
        "temperature_min": 25,
        "temperature_max": 38,
        "humidite_air": 0,  # À compléter : valeur mensuelle non établie ici
        "precipitations": 17,
        "et0": 6.10
    }
}

if __name__ == "__main__":
    for mois, donnees in CLIMAT.items():
        print(f"\nMois : {mois}")
        print(donnees)
