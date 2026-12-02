from humidite_sol import simuler_humidite

for culture in ["tomate", "oignon", "piment"]:

    surface, racines = simuler_humidite(
        culture=culture,
        et0=6.10,
        pluie=0,
        irrigation=0
    )

    print("\nCulture :", culture)
    print("Humidité surface :", round(surface, 2), "%")
    print("Humidité racines :", round(racines, 2), "%")
