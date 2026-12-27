
# Simulation des débitmètres des trois parcelles

from parcelles import obtenir_parcelle

# Débits issus du dimensionnement des conduites secondaires (m³/h)
DEBITS_M3_H = {
    "P1": 54.97,  # Tomate
    "P2": 22.67,  # Oignon
    "P3": 32.82   # Piment
}


def simuler_debit(id_parcelle, irrigation_active, duree_minutes=0):

    if duree_minutes < 0:
        raise ValueError("La durée ne peut pas être négative.")

    parcelle = obtenir_parcelle(id_parcelle)
    id_capteur = parcelle["capteurs"]["debitmetre"]

    if not irrigation_active:
        debit = 0.0
        volume = 0.0
    else:
        # Conversion du débit de m³/h en L/min
        debit = DEBITS_M3_H[id_parcelle] * 1000 / 60

        # Calcul du volume consommé en litres
        volume = debit * duree_minutes

    return id_capteur, debit, volume


if __name__ == "__main__":

    print("SIMULATION DES DEBITMETRES")
    print("--------------------------")

    for id_parcelle in ["P1", "P2", "P3"]:

        id_capteur, debit, volume = simuler_debit(
            id_parcelle,
            True,
            15
        )

        print(f"\nParcelle : {id_parcelle}")
        print(f"Identifiant du capteur : {id_capteur}")
        print(f"Débit mesuré : {debit:.2f} L/min")
        print("Durée d'irrigation : 15 minutes")
        print(f"Volume consommé : {volume:.2f} litres")
