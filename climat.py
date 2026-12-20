import json
from pathlib import Path

# Charger les données climatiques calculées
CHEMIN = Path(__file__).with_name("climat_complet.json")

with open(CHEMIN, "r", encoding="utf-8") as fichier:
    CLIMAT = json.load(fichier)


if __name__ == "__main__":
    for mois, donnees in CLIMAT.items():
        print(f"\nMois : {mois}")
        print(donnees)
