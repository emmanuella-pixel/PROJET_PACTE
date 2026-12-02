
import json
import math
import calendar

LATITUDE = math.radians(11.18)

def calculer_radiation_extraterrestre(jour_annee):
    constante_solaire = 0.0820

    distance = 1 + 0.033 * math.cos(
        2 * math.pi * jour_annee / 365
    )

    declinaison = 0.409 * math.sin(
        2 * math.pi * jour_annee / 365 - 1.39
    )

    angle_coucher = math.acos(
        max(-1, min(1, -math.tan(LATITUDE) * math.tan(declinaison)))
    )

    radiation = (
        (24 * 60 / math.pi)
        * constante_solaire
        * distance
        * (
            angle_coucher * math.sin(LATITUDE) * math.sin(declinaison)
            + math.cos(LATITUDE) * math.cos(declinaison)
            * math.sin(angle_coucher)
        )
    )

    return radiation * 0.408


def calculer_et0(tmin, tmax, jour_annee):
    t_moyenne = (tmin + tmax) / 2

    radiation = calculer_radiation_extraterrestre(jour_annee)

    et0 = (
        0.0023
        * (t_moyenne + 17.8)
        * math.sqrt(max(0, tmax - tmin))
        * radiation
    )

    return round(et0, 2)


with open("climat_moyennes.json", "r", encoding="utf-8") as fichier:
    climat = json.load(fichier)

for mois, valeurs in climat.items():

    numero_mois = list(climat.keys()).index(mois) + 1

    jour_annee = sum(
        calendar.monthrange(2025, m)[1]
        for m in range(1, numero_mois)
    ) + 15

    valeurs["et0"] = calculer_et0(
        valeurs["temperature_min"],
        valeurs["temperature_max"],
        jour_annee
    )

    print(f"{mois.capitalize()} : ET0 = {valeurs['et0']} mm/jour")

with open("climat_complet.json", "w", encoding="utf-8") as fichier:
    json.dump(climat, fichier, indent=4, ensure_ascii=False)

print("\nFichier créé : climat_complet.json")
