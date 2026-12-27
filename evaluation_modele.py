import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Chargement du dataset
df = pd.read_csv("dataset_synthetique.csv")

# Séparation des variables
X = df[["humidite_sol", "temp_air", "pluie_mm", "code_culture"]]
y = df["classe"]

# Division : 80 % pour l'entraînement, 20 % pour le test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Création et entraînement du modèle de test
modele_test = RandomForestClassifier(
    n_estimators=100,
    max_depth=8,
    random_state=42
)

modele_test.fit(X_train, y_train)

# Prédictions sur les données de test
y_pred = modele_test.predict(X_test)

# Évaluation des performances
print("\n=== ÉVALUATION DU MODÈLE ===")

print("Précision globale :")
print(accuracy_score(y_test, y_pred))

print("\nRapport de classification :")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nMatrice de confusion :")
print(confusion_matrix(y_test, y_pred))

# Analyse des prédictions incorrectes
resultats = X_test.copy()

resultats["classe_reelle"] = y_test
resultats["classe_predite"] = y_pred

erreurs = resultats[
    resultats["classe_reelle"] != resultats["classe_predite"]
]

print("\n=== ANALYSE DES ERREURS ===")
print(erreurs.to_string())