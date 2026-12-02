
import requests
import json
import os

# Adresse provisoire de l'API
API_URL = "http://127.0.0.1:8000/iot/mesures"


def envoyer_mesure(mesure):

    try:
        reponse = requests.post(
            API_URL,
            json={
                "id_capteur": mesure["id_capteur"],
                "valeur": mesure["valeur"]
            },
            timeout=5
        )

        if reponse.status_code in (200, 201):
            print("Mesure envoyée :", mesure)
            print("Réponse du serveur :", reponse.json())
        else:
            print("Erreur HTTP :", reponse.status_code)
            print(reponse.text)

    except requests.exceptions.RequestException as erreur:
        print("Serveur indisponible :", erreur)


def envoyer_toutes_les_mesures():

    chemin = os.path.join(os.path.dirname(__file__), "mesures.json")

    with open(chemin, "r", encoding="utf-8") as fichier:
        donnees = json.load(fichier)

    for mesure in donnees["mesures"]:
        envoyer_mesure(mesure)


if __name__ == "__main__":
    envoyer_toutes_les_mesures()
