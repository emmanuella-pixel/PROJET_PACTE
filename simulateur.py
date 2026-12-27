
import pandas as pd
import joblib
from pathlib import Path

# ==================================================
# CONFIGURATION
# ==================================================

DOSSIER = Path(__file__).parent

FICHIER_DONNEES = DOSSIER / "donnees_simulation_preparees.csv"
FICHIER_MODELE = DOSSIER / "app" / "modele_irrigation.pkl"
FICHIER_SORTIE = DOSSIER / "mesures_simulation.csv"

CODES_CULTURES = {
    0: "Tomate",
    1: "Oignon",
    2: "Piment"
}

NOMS_CLASSES = {
    0: "Optimal",
    1: "Pré-alerte",
    2: "Critique"
}


# ==================================================
# CHARGEMENT DES DONNEES ET DU MODELE
# ==================================================

def charger_donnees():

    donnees = pd.read_csv(FICHIER_DONNEES)

    modele = joblib.load(FICHIER_MODELE)

    return donnees, modele


# ==================================================
# SIMULATION HISTORIQUE
# ==================================================

def lancer_simulation():

    donnees, modele = charger_donnees()

    colonnes = [
        "humidite_sol",
        "AirTemp_Avg-degC",
        "Rainfall-mm",
        "code_culture"
    ]

    X = donnees[colonnes].values

    # Prédictions IA
    predictions = modele.predict(X)

    probabilites = modele.predict_proba(X)

    donnees["Classe_IA"] = predictions

    donnees["Etat_IA"] = donnees["Classe_IA"].map(
        NOMS_CLASSES
    )

    donnees["Confiance_IA"] = (
        probabilites.max(axis=1) * 100
    ).round(2)

    # Préparer les mesures simulées
    donnees["temperature_air"] = donnees[
        "AirTemp_Avg-degC"
    ]

    donnees["pluie_mm"] = donnees["Rainfall-mm"]

    donnees["humidite_estimee"] = donnees[
        "humidite_sol"
    ]

    donnees["culture"] = donnees["Culture"]

    donnees["date_simulee"] = donnees["Date"]

    # Enregistrer les résultats
    donnees.to_csv(
        FICHIER_SORTIE,
        index=False,
        encoding="utf-8-sig"
    )

    # Résumé
    print("\n=== SIMULATION HISTORIQUE 3PH ===")

    print("Nombre total d'observations :", len(donnees))

    print("\nRépartition par culture :")
    print(donnees["culture"].value_counts())

    print("\nRépartition des prédictions IA :")
    print(donnees["Etat_IA"].value_counts())

    print("\nRépartition des états hydriques :")
    print(donnees["État hydrique"].value_counts())

    print("\nFichier généré :", FICHIER_SORTIE)


# ==================================================
# EXECUTION
# ==================================================

if __name__ == "__main__":

    lancer_simulation()
