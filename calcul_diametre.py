
import math

# Débit simultané calculé
Q_M3_H = 110.46

# Conversion en m3/s
Q = Q_M3_H / 3600

# Vitesse de référence
V = 1.5

# Calcul du diamètre intérieur
D = math.sqrt((4 * Q) / (math.pi * V))

# Conversion en mm
D_MM = D * 1000

print("=== PRE-DIMENSIONNEMENT DE LA CONDUITE PRINCIPALE ===")
print(f"Débit : {Q_M3_H} m3/h")
print(f"Vitesse retenue : {V} m/s")
print(f"Diamètre intérieur calculé : {D_MM:.2f} mm")
