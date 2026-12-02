
from climat import CLIMAT
from temperature_air import simuler_temperature
from humidite_sol import simuler_humidite
from cultures import obtenir_parametres

# Paramètres de simulation
CULTURE = "tomate"
NOM_SCENARIO = "irrigation_adaptee"

PARAMETRES = obtenir_parametres(CULTURE)
SEUIL_HUMIDITE = PARAMETRES["seuil_humidite_min"]

# Humidité initiale du sol
humidite_surface = 15.0
humidite_racines = 15.0

# Scénario agricole sur 4 jours


SCENARIOS = {
    "periode_seche": {
        "description": "Plusieurs jours sans pluie ni irrigation",
        "mois": "janvier",
        "jours": [
            {"jour": 1, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 2, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 3, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 4, "heure": 15, "pluie": 0, "irrigation": 0}
        ]
    },

    "forte_chaleur": {
        "description": "Période de forte chaleur sans pluie",
        "mois": "avril",
        "jours": [
            {"jour": 1, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 2, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 3, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 4, "heure": 15, "pluie": 0, "irrigation": 0}
        ]
    },

    "episodes_pluvieux": {
        "description": "Plusieurs épisodes de pluie",
        "mois": "aout",
        "jours": [
            {"jour": 1, "heure": 15, "pluie": 0, "irrigation": 0},
            {"jour": 2, "heure": 15, "pluie": 10, "irrigation": 0},
            {"jour": 3, "heure": 15, "pluie": 5, "irrigation": 0},
            {"jour": 4, "heure": 15, "pluie": 15, "irrigation": 0}
        ]
    },

    "irrigation_insuffisante": {
        "description": "Apports d'irrigation faibles",
        "mois": "mars",
        "jours": [
            {"jour": 1, "heure": 15, "pluie": 0, "irrigation": 1},
            {"jour": 2, "heure": 15, "pluie": 0, "irrigation": 1},
            {"jour": 3, "heure": 15, "pluie": 0, "irrigation": 1},
            {"jour": 4, "heure": 15, "pluie": 0, "irrigation": 1}
        ]
    },

    "irrigation_adaptee": {
        "description": "Apports d'irrigation plus importants",
        "mois": "juin",
        "jours": [
            {"jour": 1, "heure": 15, "pluie": 0, "irrigation": 8},
            {"jour": 2, "heure": 15, "pluie": 0, "irrigation": 8},
            {"jour": 3, "heure": 15, "pluie": 0, "irrigation": 8},
            {"jour": 4, "heure": 15, "pluie": 0, "irrigation": 8}
        ]
    }
}

SCENARIO_SELECTIONNE = SCENARIOS[NOM_SCENARIO]

MOIS = SCENARIO_SELECTIONNE["mois"]
ET0 = CLIMAT[MOIS]["et0"]

SCENARIO = SCENARIO_SELECTIONNE["jours"]

print("SIMULATION AGRICOLE")
print("===================")
print("Scénario :", NOM_SCENARIO)
print("Description :", SCENARIOS[NOM_SCENARIO]["description"])
print("Mois :", MOIS)
print("Culture :", PARAMETRES["nom"])
print(f"ET0 quotidienne : {ET0} mm")
print()

for donnees in SCENARIO:
    temperature = simuler_temperature(MOIS, donnees["heure"])

    humidite_surface, humidite_racines = simuler_humidite(
        culture=CULTURE,
        et0=ET0,
        pluie=donnees["pluie"],
        irrigation=donnees["irrigation"],
        humidite_surface=humidite_surface,
        humidite_racines=humidite_racines
    )

    print(f"JOUR {donnees['jour']}")
    print(f"Température : {temperature} °C")
    print(f"Pluie : {donnees['pluie']} mm")
    print(f"Irrigation : {donnees['irrigation']} mm")
    print(f"Humidité à 10 cm : {humidite_surface:.2f} %")
    print(f"Humidité à 30 cm : {humidite_racines:.2f} %")

    if humidite_surface <= SEUIL_HUMIDITE:
        print("ALERTE : humidité faible en surface")
    else:
        print("État : humidité de surface au-dessus du seuil")

    print("------------------------------------------")
