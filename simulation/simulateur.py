
import json
import os

from datetime import date, timedelta

from climat import CLIMAT
from temperature_air import simuler_temperature
from humidite_sol import simuler_humidite
from debitmetre import simuler_debit
from parcelles import obtenir_parcelle
from cultures import obtenir_parametres


# Configuration générale
MOIS = "mars"
HEURE = 15
ET0 = CLIMAT[MOIS]["et0"]

DATE_DEPART = date(2026, 3, 1)

# Parcelle à simuler
ID_PARCELLE = "P1"


def sauvegarder_mesures(mesures, date_simulee):

    chemin = os.path.join(os.path.dirname(__file__), "mesures.json")

    with open(chemin, "r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    for mesure in mesures:
        donnees["mesures"].append({
            "date_simulee": str(date_simulee),
            **mesure
        })

    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, indent=4, ensure_ascii=False)


def generer_mesures(
    parcelle,
    jour,
    humidite_surface,
    humidite_racines,
    pluie=0,
    irrigation=0,
    duree_irrigation=0
):
    culture = parcelle["culture"]
    capteurs = parcelle["capteurs"]

    temperature = simuler_temperature(MOIS, HEURE)

    humidite_surface, humidite_racines = simuler_humidite(
        culture=culture,
        et0=ET0,
        pluie=pluie,
        irrigation=irrigation,
        humidite_surface=humidite_surface,
        humidite_racines=humidite_racines
    )

    debit, volume = simuler_debit(
        irrigation_active=irrigation > 0,
        duree_minutes=duree_irrigation
    )

    mesures = [
        {
            "id_capteur": capteurs["humidite_surface"],
            "valeur": round(humidite_surface, 2)
        },
        {
            "id_capteur": capteurs["humidite_racines"],
            "valeur": round(humidite_racines, 2)
        },
        {
            "id_capteur": capteurs["temperature_air"],
            "valeur": round(temperature, 2)
        },
        {
            "id_capteur": capteurs["debitmetre"],
            "valeur": round(debit, 2)
        },
        {
            "id_capteur": capteurs["pluie"],
            "valeur": round(pluie, 2)
        }
    ]

    return mesures, volume, humidite_surface, humidite_racines


humidite_surface = 60.0
humidite_racines = 60.0


if __name__ == "__main__":

    parcelle = obtenir_parcelle(ID_PARCELLE)
    parametres = obtenir_parametres(parcelle["culture"])

    seuil_humidite = parametres["seuil_humidite_min"]
    temperature_max = parametres.get("temperature_max")

    chemin = os.path.join(os.path.dirname(__file__), "mesures.json")

    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump({"mesures": []}, fichier, indent=4)

    print("SIMULATEUR GLOBAL 3PH")
    print("Parcelle :", ID_PARCELLE)
    print("Culture :", parametres["nom"])
    print("Seuil humidité :", seuil_humidite, "% relatif")
    print("Seuil température :", temperature_max, "°C")

    scenarios = [
        {"jour": 1, "pluie": 0, "irrigation": 0, "duree": 0},
        {"jour": 2, "pluie": 0, "irrigation": 0, "duree": 0},
        {"jour": 3, "pluie": 10, "irrigation": 0, "duree": 0},
        {"jour": 4, "pluie": 0, "irrigation": 8, "duree": 15}
    ]

    for scenario in scenarios:

        date_simulee = DATE_DEPART + timedelta(
            days=scenario["jour"] - 1
        )

        mesures, volume, humidite_surface, humidite_racines = generer_mesures(
            parcelle=parcelle,
            jour=scenario["jour"],
            humidite_surface=humidite_surface,
            humidite_racines=humidite_racines,
            pluie=scenario["pluie"],
            irrigation=scenario["irrigation"],
            duree_irrigation=scenario["duree"]
        )

        sauvegarder_mesures(mesures, date_simulee)

        print(f"\nJOUR {scenario['jour']} - {date_simulee}")

        for mesure in mesures:
            print(mesure)

        print("Volume consommé :", volume, "litres")

        temperature = mesures[2]["valeur"]

        if humidite_surface <= seuil_humidite:
            print("ALERTE : humidité du sol insuffisante en surface !")

        if humidite_racines <= seuil_humidite:
            print("ALERTE : humidité du sol insuffisante en profondeur !")

        if temperature_max is not None and temperature >= temperature_max:
            print("ALERTE : température de l'air trop élevée !")
