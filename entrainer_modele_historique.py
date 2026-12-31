
import pandas as pd
import joblib
import os

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Chargement du dataset historique
df = pd.read_csv("dataset_historique_ia.csv")

# 2. Définition des variables d'entrée
features = [
    "humidite_sol",
    "AirTemp_Avg-degC",
    "Rainfall-mm",
    "code_culture"
]

X = df[features]
y = df["Classe_IA"]

# 3. Séparation des données par date
separateur = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_idx, test_idx = next(
    separateur.split(X, y, groups=df["Date"])
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

y_train = y.iloc[train_idx]
y_test = y.iloc[test_idx]

print("Nombre de données d'entraînement :", len(X_train))
print("Nombre de données de test :", len(X_test))

# 4. Création du modèle Random Forest
modele = RandomForestClassifier(
    n_estimators=100,
    max_depth=8,
    random_state=42,
    class_weight="balanced"
)

# 5. Entraînement
modele.fit(X_train, y_train)

# 6. Évaluation
y_pred = modele.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\n=== ÉVALUATION DU MODÈLE HISTORIQUE ===")
print(f"Accuracy : {accuracy * 100:.2f} %")

print("\nRapport de classification :")
print(
    classification_report(
        y_test,
        y_pred,
        labels=[0, 1, 2],
        target_names=["Optimal", "Pré-alerte", "Critique"],
        zero_division=0
    )
)

print("\nMatrice de confusion :")
print(confusion_matrix(y_test, y_pred, labels=[0, 1, 2]))

# 7. Importance des variables
print("\nImportance des variables :")

for nom, importance in zip(
    features,
    modele.feature_importances_
):
    print(f"{nom} : {importance * 100:.2f} %")

# 8. Sauvegarde du modèle
os.makedirs("app", exist_ok=True)

joblib.dump(modele, "app/modele_irrigation.pkl")

print("\nModèle sauvegardé dans app/modele_irrigation.pkl")
