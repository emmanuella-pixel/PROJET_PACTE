
import pandas as pd
import joblib

# Charger les données et le modèle
donnees = pd.read_csv("donnees_simulation_preparees.csv")
modele = joblib.load("app/modele_irrigation.pkl")

# Préparer les variables dans le même ordre que l'entraînement
colonnes = [
    "humidite_sol",
    "AirTemp_Avg-degC",
    "Rainfall-mm",
    "code_culture"
]

X = donnees[colonnes].values

# Calculer les probabilités
probabilites = modele.predict_proba(X)

# Ajouter les probabilités au tableau
for i, classe in enumerate(modele.classes_):
    donnees[f"Probabilite_classe_{classe}"] = probabilites[:, i] * 100

# Afficher les moyennes par culture
colonnes_prob = [
    "Probabilite_classe_0",
    "Probabilite_classe_1",
    "Probabilite_classe_2"
]

print("\n=== PROBABILITES MOYENNES PAR CULTURE ===")
print(donnees.groupby("Culture")[colonnes_prob].mean().round(2))

# Afficher la confiance moyenne de la prédiction
donnees["Confiance_modele"] = probabilites.max(axis=1) * 100

print("\n=== CONFIANCE MOYENNE PAR CULTURE ===")
print(donnees.groupby("Culture")["Confiance_modele"].mean().round(2))

# Enregistrer les résultats
donnees.to_csv(
    "resultats_probabilites_ia.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier enregistré : resultats_probabilites_ia.csv")
