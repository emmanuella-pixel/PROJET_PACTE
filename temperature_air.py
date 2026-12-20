import math
from climat import CLIMAT


def simuler_temperature(mois, heure):
    """Simule la température de l'air selon le mois et l'heure de la journée."""

    if mois not in CLIMAT:
        raise ValueError("Mois non disponible dans les paramètres climatiques.")

    if not 0 <= heure <= 23:
        raise ValueError("L'heure doit être comprise entre 0 et 23.")

    temperature_min = CLIMAT[mois]["temperature_min"]
    temperature_max = CLIMAT[mois]["temperature_max"]

    # Calcul de la température moyenne et de l'amplitude
    moyenne = (temperature_min + temperature_max) / 2
    amplitude = (temperature_max - temperature_min) / 2

    # La température atteint son maximum vers 15 h
    temperature = moyenne + amplitude * math.cos(
        2 * math.pi * (heure - 15) / 24
    )

    return round(temperature, 2)


if __name__ == "__main__":

    mois = "janvier"

    print(f"Simulation de la température en {mois}")
    print("--------------------------------------")

    heures = [0, 3, 6, 9, 12, 15, 18, 21, 23]

    for heure in heures:
        temperature = simuler_temperature(mois, heure)

        print(f"{heure:02d} h : {temperature} °C")
