
import math

# Débits maximaux par culture (m3/h)
debits = {
    "Tomate": 54.97,
    "Oignon": 22.67,
    "Piment": 32.82
}

# Diamètres intérieurs à comparer (mm)
diametres = [90, 110, 125]

for culture, debit in debits.items():
    print(f"\n=== CONDUITE SECONDAIRE - {culture.upper()} ===")
    print(f"Débit : {debit:.2f} m3/h")

    for diametre in diametres:
        # Conversion du débit en m3/s
        q = debit / 3600

        # Conversion du diamètre en mètres
        d = diametre / 1000

        # Calcul de la section
        section = math.pi * d**2 / 4

        # Calcul de la vitesse
        vitesse = q / section

        print(
            f"Diamètre : {diametre} mm | "
            f"Vitesse : {vitesse:.2f} m/s"
        )
