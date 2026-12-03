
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
    }

}


def obtenir_parcelle(id_parcelle):

    if id_parcelle not in PARCELLES:
        raise ValueError(f"Parcelle inconnue : {id_parcelle}")

    return PARCELLES[id_parcelle]
