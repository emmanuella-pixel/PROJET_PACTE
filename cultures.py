
# Paramètres des cultures du projet 3PH

CULTURES = {
    "tomate": {
        "nom": "Tomate",
        "seuil_humidite_min": 24.0,
        "temperature_max": 36.0,
        "profondeur_racines": 300,
        "coefficient_cultural": 1.15
    },
    "oignon": {
        "nom": "Oignon",
        "seuil_humidite_min": 12.3,
        "profondeur_racines": 300,
        "coefficient_cultural": 0.95
    },
    "piment": {
        "nom": "Piment",
        "seuil_humidite_min": 12.3,
        "profondeur_racines": 300,
        "coefficient_cultural": 1.05
    }
}

def obtenir_parametres(culture):

    culture = culture.lower()

    if culture not in CULTURES:
        raise ValueError(f"Culture inconnue : {culture}")

    return CULTURES[culture]
