from cultures import obtenir_parametres

for nom in ["tomate", "oignon", "piment"]:

    parametres = obtenir_parametres(nom)

    print("\nCulture :", parametres["nom"])
    print("Seuil d'humidité :", parametres["seuil_humidite_min"])
    print("Profondeur racinaire :", parametres["profondeur_racines"])
    print("Coefficient cultural :", parametres["coefficient_cultural"])
