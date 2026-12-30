import json
import os
import requests

# Chargement optionnel de backend/.env pour récupérer IOT_API_KEY sans la coder en dur
ENV_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "backend",
    ".env",
)
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, encoding="utf-8") as f:
        for ligne in f:
            if "=" in ligne and not ligne.strip().startswith("#"):
                k, v = ligne.strip().split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

API_URL = os.getenv("IOT_API_URL", "http://127.0.0.1:8000/iot/mesures").strip()
IOT_API_KEY = os.getenv("IOT_API_KEY", "3ph-pacte-iot-secret-2026").strip()


def envoyer_mesure(mesure):
    headers = {"X-API-Key": IOT_API_KEY}

    try:
        reponse = requests.post(
            API_URL,
            headers=headers,
            json={
                "id_capteur": mesure["id_capteur"],
                "valeur": mesure["valeur"],
            },
            timeout=5,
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