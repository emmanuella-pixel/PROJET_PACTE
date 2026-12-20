
print("=" * 65)
print("       PROJET PACTE - RECAPITULATIF GLOBAL")
print("       ETUDE HYDRIQUE ET DIMENSIONNEMENT")
print("=" * 65)

# =====================================================
# 1. DONNEES METEOROLOGIQUES
# =====================================================

print("\n1. DONNEES METEOROLOGIQUES")

print("Station : Farako-Ba")
print("Periode : 21/06/2013 au 08/03/2018")
print("Nombre d'observations : 1722 jours")
print("Jours manquants : 0")

print("ET0 moyenne : 3.961 mm/jour")
print("ET0 minimale : 0.855 mm/jour")
print("ET0 maximale : 6.311 mm/jour")

print("Pluie totale : 3983.6 mm")
print("Nombre de jours pluvieux : 349")
print("Nombre de jours secs : 1373")

# =====================================================
# 2. BESOINS EN EAU DES CULTURES
# =====================================================

print("\n2. BESOINS EN EAU DES CULTURES")

cultures = {
    "Tomate": {
        "Kc": 1.15,
        "ETc": 4.556,
        "RU": 84.0,
        "RFU": 33.6,
        "volume_net": 12581.5,
        "volume_brut": 13979.45
    },
    "Oignon": {
        "Kc": 0.95,
        "ETc": 3.763,
        "RU": 36.0,
        "RFU": 10.8,
        "volume_net": 11053.6,
        "volume_brut": 12281.78
    },
    "Piment": {
        "Kc": 1.05,
        "ETc": 4.159,
        "RU": 60.0,
        "RFU": 18.0,
        "volume_net": 11807.5,
        "volume_brut": 13119.44
    }
}

for nom, donnees in cultures.items():
    print(f"\n{nom}")
    print(f"  Kc : {donnees['Kc']}")
    print(f"  ETc moyenne : {donnees['ETc']} mm/jour")
    print(f"  RU : {donnees['RU']} mm")
    print(f"  RFU : {donnees['RFU']} mm")
    print(f"  Volume net : {donnees['volume_net']} m3/ha/an")
    print(f"  Volume brut (rendement 90 %) : {donnees['volume_brut']} m3/ha/an")

# =====================================================
# 3. HYPOTHESES DE DIMENSIONNEMENT
# =====================================================

print("\n3. HYPOTHESES DE DIMENSIONNEMENT")

print("Nombre de parcelles : 3")
print("Surface par parcelle : 1 hectare")
print("Surface totale : 3 hectares")
print("Dimensions d'une parcelle : 100 m x 100 m")
print("Type d'irrigation : goutte-a-goutte")
print("Duree de fonctionnement retenue : 8 heures/jour")
print("Rendement d'irrigation suppose : 90 %")
print("Terrain suppose plat")
print("Materiau des conduites : PVC")
print("Coefficient Hazen-Williams : 150")

# =====================================================
# 4. DEBITS DE DIMENSIONNEMENT
# =====================================================

print("\n4. DEBITS DE DIMENSIONNEMENT")

print("Tomate : 54.97 m3/h")
print("Oignon : 22.67 m3/h")
print("Piment : 32.82 m3/h")

print("\n--- RESULTATS DE LA SIMULATION ---")
print("Debit simultane maximal simule : 103.75 m3/h")
print("Equivalent : 28.82 L/s")
print("Date du maximum : 02/05/2016")
print("Volume brut journalier maximal : 829.97 m3/jour")

print("\n--- DEBIT RETENU POUR LE DIMENSIONNEMENT ---")
print("Somme des debits maximaux individuels : 110.46 m3/h")
print("Equivalent : 30.68 L/s")
print("Volume brut cumule des maxima individuels : 883.67 m3/jour")

# =====================================================
# 5. CONDUITE PRINCIPALE
# =====================================================

print("\n5. CONDUITE PRINCIPALE")

print("Longueur : 300 m")
print("Debit de dimensionnement : 110.46 m3/h")
print("Diametre interieur theorique : 161.38 mm")
print("Diametre interieur retenu : 160 mm")
print("Vitesse d'ecoulement : 1.53 m/s")
print("Perte de charge : 3.54 m")

# =====================================================
# 6. CONDUITES SECONDAIRES
# =====================================================

print("\n6. CONDUITES SECONDAIRES")

secondaires = {
    "Tomate": {
        "debit": 54.97,
        "diametre": 110,
        "perte": 2.01
    },
    "Oignon": {
        "debit": 22.67,
        "diametre": 110,
        "perte": 0.39
    },
    "Piment": {
        "debit": 32.82,
        "diametre": 110,
        "perte": 0.77
    }
}

for nom, donnees in secondaires.items():
    print(f"\n{nom}")
    print(f"  Debit : {donnees['debit']} m3/h")
    print("  Longueur : 100 m")
    print(f"  Diametre interieur : {donnees['diametre']} mm")
    print(f"  Perte de charge : {donnees['perte']} m")

# =====================================================
# 7. HAUTEUR MANOMETRIQUE TOTALE
# =====================================================

print("\n7. HAUTEUR MANOMETRIQUE TOTALE (HMT)")

perte_principale = 3.54
perte_secondaire = 2.01
denivele = 0

hmt = perte_principale + perte_secondaire + denivele

print(f"Perte principale : {perte_principale:.2f} m")
print(f"Perte secondaire : {perte_secondaire:.2f} m")
print(f"Denivele : {denivele:.2f} m")
print(f"HMT estimee : {hmt:.2f} m")

# =====================================================
# 8. BILAN FINAL
# =====================================================

print("\n8. BILAN FINAL")

print("Etude hydrique : effectuee")
print("Calcul des volumes d'irrigation : effectue")
print("Calcul des debits : effectue")
print("Dimensionnement preliminaire des conduites : effectue")
print("Calcul des pertes de charge : effectue")
print("Estimation simplifiee de la HMT : effectuee")

print("\nAttention : les resultats sont issus de simulations")
print("et d'hypotheses de dimensionnement, non de mesures")
print("effectuees sur une installation physique.")

print("\n" + "=" * 65)
print("             FIN DU RECAPITULATIF")
print("=" * 65)
