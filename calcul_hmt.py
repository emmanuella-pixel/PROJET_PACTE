
# Pertes de charge
PERTE_PRINCIPALE = 3.54
PERTE_SECONDAIRE_TOMATE = 2.01

# Difference de hauteur
DENIVELE = 0

# Calcul de la HMT
HMT = PERTE_PRINCIPALE + PERTE_SECONDAIRE_TOMATE + DENIVELE

print("=== CALCUL DE LA HMT ===")
print(f"Perte conduite principale : {PERTE_PRINCIPALE:.2f} m")
print(f"Perte conduite secondaire : {PERTE_SECONDAIRE_TOMATE:.2f} m")
print(f"Denivele : {DENIVELE:.2f} m")
print(f"HMT estimee : {HMT:.2f} m")
