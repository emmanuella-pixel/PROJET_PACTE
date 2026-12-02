
import requests
import json

URL = "https://power.larc.nasa.gov/api/temporal/monthly/point"

PARAMETRES = {
    "parameters": "T2M_MIN,T2M_MAX,RH2M,PRECTOTCORR",
    "community": "AG",
    "longitude": -4.30,
    "latitude": 11.18,
    "start": 2001,
    "end": 2025,
    "format": "JSON"
}

print("Téléchargement des données climatiques...")

reponse = requests.get(URL, params=PARAMETRES, timeout=60)
reponse.raise_for_status()

donnees = reponse.json()
print("\nSTRUCTURE DES DONNEES NASA")
print("Clés principales :", donnees.keys())
print("\nEn-tête :")
print(donnees.get("header", {}))

with open("donnees_nasa.json", "w", encoding="utf-8") as fichier:
    json.dump(donnees, fichier, indent=4, ensure_ascii=False)

print("Téléchargement terminé !")
print("Fichier créé : donnees_nasa.json")

parametres = donnees["properties"]["parameter"]

metadonnees = donnees["parameters"]

for nom, valeurs in parametres.items():
    print("\nVariable :", nom)
    print("Unité :", metadonnees[nom]["units"])
    print("Description :", metadonnees[nom]["longname"])
    print("Exemple :", list(valeurs.items())[:3])
