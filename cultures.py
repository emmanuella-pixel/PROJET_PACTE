# Paramètres des cultures du projet 3PH
# Scénario de référence : Lixisol sablo-limoneux
# Bobo-Dioulasso
#
# Correspondance provisoire :
# 0 % relatif = 9 % volumique
# 100 % relatif = 21 % volumique

HUMIDITE_MIN_VOLUMIQUE = 9.0
HUMIDITE_MAX_VOLUMIQUE = 21.0

def convertir_seuil_relatif(seuil_volumique):
    return round(
        (seuil_volumique - HUMIDITE_MIN_VOLUMIQUE)
        / (HUMIDITE_MAX_VOLUMIQUE - HUMIDITE_MIN_VOLUMIQUE)
        * 100,
        1
    )


CULTURES = {
    "tomate": {
        "nom": "Tomate",
        "seuil_humidite_volumique": 16.2,
        "temperature_max": 36.0,
        "profondeur_racines": 700,
        "coefficient_cultural": 1.15
    },
    "oignon": {
        "nom": "Oignon",
        "seuil_humidite_volumique": 17.4,
        "temperature_max": 35.0,
        "profondeur_racines": 300,
        "coefficient_cultural": 0.95
    },
    "piment": {
        "nom": "Piment",
        "seuil_humidite_volumique": 17.4,
        "temperature_max": 35.0,
        "profondeur_racines": 500,
        "coefficient_cultural": 1.05
    }
}


for parametres in CULTURES.values():
    parametres["seuil_humidite_min"] = convertir_seuil_relatif(
        parametres["seuil_humidite_volumique"]
    )

def obtenir_parametres(culture):
    culture = culture.lower()
    if culture not in CULTURES:
        raise ValueError(f"Culture inconnue : {culture}")
    return CULTURES[culture]
