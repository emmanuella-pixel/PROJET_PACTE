
import math

Q_M3_H = 110.46
Q = Q_M3_H / 3600

diametres = [160, 180, 200]

print("=== COMPARAISON DES DIAMETRES ===")

for d_mm in diametres:
    d = d_mm / 1000
    section = math.pi * d**2 / 4
    vitesse = Q / section

    print(
        f"Diamètre intérieur : {d_mm} mm | "
        f"Vitesse : {vitesse:.2f} m/s"
    )
