import pandas as pd
import joblib
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Charger les données préparées
donnees = pd.read_csv("donnees_simulation_preparees.csv")

# Charger le modèle IA
modele = joblib.load("app/modele_irrigation.pkl")

# Préparer les variables dans le même ordre que lors de l'entraînement
colonnes = [
    "humidite_sol",
    "AirTemp_Avg-degC",
    "Rainfall-mm",
    "code_culture"
]

X = donnees[colonnes].values

# Effectuer les prédictions
predictions = modele.predict(X)

# Référence du bilan hydrique :
# 0 = situation optimale
# 1 = irrigation déclenchée
reference = (
    donnees["État hydrique"] == "Irrigation déclenchée"
).astype(int)

# Regrouper les classes IA :
# 0 = optimal
# 1 et 2 = situation à risque
predictions_risque = (predictions != 0).astype(int)

# Afficher les résultats
print("\n=== RESULTATS DU TEST IA ===")

print("\nNombre de prédictions :", len(predictions))

print("\nRépartition des classes prédites :")
print(pd.Series(predictions).value_counts().sort_index())

print("\nMatrice de confusion :")
print(confusion_matrix(reference, predictions_risque))

print("\nRapport de classification :")
print(classification_report(
    reference,
    predictions_risque,
    labels=[0, 1],
    target_names=["Optimal", "Risque hydrique"],
    zero_division=0
))

print("\nExactitude globale :")
print(round(accuracy_score(reference, predictions_risque) * 100, 2), "%")

# Enregistrer les résultats
donnees["Classe_IA"] = predictions
donnees["Risque_IA"] = predictions_risque

donnees.to_csv(
    "resultats_test_ia.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nRésultats enregistrés dans resultats_test_ia.csv")
