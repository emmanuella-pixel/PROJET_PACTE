
# Paramètres de la conduite principale

Q_M3_H = 110.46
Q = Q_M3_H / 3600

LONGUEUR = 300       # mètres
DIAMETRE = 0.160     # mètres
COEFFICIENT_C = 150  # PVC en bon état

# Formule de Hazen-Williams
J = (
    10.67 * (Q ** 1.852)
    / (COEFFICIENT_C ** 1.852 * DIAMETRE ** 4.87)
)

# Perte de charge totale
PERTE_CHARGE = J * LONGUEUR

print("=== PERTES DE CHARGE - CONDUITE PRINCIPALE ===")
print(f"Débit : {Q_M3_H} m3/h")
print(f"Longueur : {LONGUEUR} m")
print(f"Diamètre intérieur : {DIAMETRE * 1000:.0f} mm")
print(f"Coefficient C : {COEFFICIENT_C}")
print(f"Perte de charge linéaire : {J:.5f} m/m")
print(f"Perte de charge totale : {PERTE_CHARGE:.2f} m")
