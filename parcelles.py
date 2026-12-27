
PARCELLES = {

    "P1": {
        "culture": "tomate",
        "capteurs": {
            "humidite_surface": 1,
            "humidite_racines": 2,
            "temperature_air": 3,
            "debitmetre": 4,
            "pluie": 5
        }
    },

    "P2": {
        "culture": "oignon",
        "capteurs": {
            "humidite_surface": 6,
            "humidite_racines": 7,
            "temperature_air": 8,
            "debitmetre": 9,
            "pluie": 10
        }
    },

    "P3": {
        "culture": "piment",
        "capteurs": {
            "humidite_surface": 11,
            "humidite_racines": 12,
            "temperature_air": 13,
            "debitmetre": 14,
            "pluie": 15
        }
    }

}


def obtenir_parcelle(id_parcelle):

    if id_parcelle not in PARCELLES:
        raise ValueError(f"Parcelle inconnue : {id_parcelle}")

    return PARCELLES[id_parcelle]
