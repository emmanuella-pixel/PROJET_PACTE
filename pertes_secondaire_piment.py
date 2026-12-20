
Q_M3_H = 32.82
Q = Q_M3_H / 3600

LONGUEUR = 100
DIAMETRE = 0.110
C = 150

J = (
    10.67 * (Q ** 1.852)
    / (C ** 1.852 * DIAMETRE ** 4.87)
)

PERTE_CHARGE = J * LONGUEUR

print("=== PERTES DE CHARGE - SECONDAIRE PIMENT ===")
print(f"Débit : {Q_M3_H} m3/h")
print(f"Longueur : {LONGUEUR} m")
print(f"Diamètre intérieur : {DIAMETRE * 1000:.0f} mm")
print(f"Perte linéaire : {J:.5f} m/m")
print(f"Perte totale : {PERTE_CHARGE:.2f} m")
