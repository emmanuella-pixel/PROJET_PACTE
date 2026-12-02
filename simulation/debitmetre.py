
# Simulation du débitmètre de la parcelle 1

ID_CAPTEUR = 4
NOM_CAPTEUR = "CAPT-P1-DEB"

# Débit nominal fictif pour les tests
DEBIT_NOMINAL = 10.0


def simuler_debit(irrigation_active, duree_minutes=0):
    """
    Simule le débit d'eau et calcule le volume consommé.

    irrigation_active : indique si l'irrigation est activée
    duree_minutes : durée de l'irrigation en minutes
    """

    if duree_minutes < 0:
        raise ValueError("La durée ne peut pas être négative.")

    if not irrigation_active:
        debit = 0.0
        volume = 0.0

    else:
        debit = DEBIT_NOMINAL
        volume = debit * duree_minutes

    return debit, volume


if __name__ == "__main__":

    print("SIMULATION DU DEBITMETRE")
    print("------------------------")

    debit, volume = simuler_debit(
        irrigation_active=True,
        duree_minutes=15
    )

    print(f"Identifiant du capteur : {ID_CAPTEUR}")
    print(f"Nom du capteur : {NOM_CAPTEUR}")
    print(f"Débit mesuré : {debit} L/min")
    print(f"Durée d'irrigation : 15 minutes")
    print(f"Volume consommé : {volume} litres")

    print("\nTest sans irrigation")

    debit, volume = simuler_debit(
        irrigation_active=False
    )

    print(f"Débit mesuré : {debit} L/min")
    print(f"Volume consommé : {volume} litres")
